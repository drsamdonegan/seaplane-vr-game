#!/usr/bin/env python3
"""Audit P0.J1 normal-boot log and seated-view screenshot evidence.

Usage:
    python boot_check.py --log <boot.log> --image <boot.png> --out <report.json>

This is a mechanical evidence check.  The colour/edge regions prove that the
capture is usable and has the expected broad composition; they do not replace
the runbook's manual visual review of the cove and cockpit.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re
from typing import Any

import numpy as np
from PIL import Image


EXPECTED_SIZE = (1280, 720)
MIN_LUMA_MEAN = 20.0
MIN_LUMA_STD = 15.0
MAX_BLACK_FRACTION = 0.50
MIN_EDGE_FRACTION = 0.01
MIN_WATER_FRACTION = 0.05
MIN_WARM_ROCK_FRACTION = 0.10
MIN_PROXY_LOW_SAT_FRACTION = 0.60
MIN_PROXY_LUMA_DROP = 15.0


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    with temporary.open("w", encoding="utf-8", newline="\n") as stream:
        json.dump(payload, stream, indent=2, sort_keys=True)
        stream.write("\n")
    temporary.replace(path)


def expected_pose(repo: Path) -> tuple[list[float], list[float]]:
    tunables = json.loads((repo / "scripts/game/game_tunables.json").read_text(encoding="utf-8"))
    mooring = tunables["mooring"]
    location = [float(value) for value in mooring["location_cm_unreal"]]
    rotation = [float(value) for value in mooring["rotation_deg_rpy_unreal"]]
    return location, rotation


def pose_tokens(location: list[float], rotation: list[float]) -> tuple[str, str]:
    location_token = "location_cm=(X={:.3f},Y={:.3f},Z={:.3f})".format(*location)
    roll, pitch, yaw = rotation
    rotation_token = "rotation_deg=(P={:.3f},Y={:.3f},R={:.3f})".format(pitch, yaw, roll)
    return location_token, rotation_token


def command_line(log_text: str) -> str:
    matches = re.findall(r"LogInit: Command Line:\s*(.+)", log_text)
    return matches[-1].strip() if matches else ""


def provenance_row(path: Path) -> dict[str, Any]:
    return {
        "path": str(path),
        "bytes": path.stat().st_size,
        "sha256": sha256(path),
    }


def image_metrics(path: Path) -> dict[str, Any]:
    pixels = np.asarray(Image.open(path).convert("RGB"), dtype=np.float32)
    height, width, channels = pixels.shape
    luma = 0.2126 * pixels[..., 0] + 0.7152 * pixels[..., 1] + 0.0722 * pixels[..., 2]
    black_fraction = float((luma < 5.0).mean())

    horizontal = np.abs(luma[:, 1:] - luma[:, :-1])
    vertical = np.abs(luma[1:, :] - luma[:-1, :])
    edge_fraction = float(
        (float((horizontal > 20.0).sum()) + float((vertical > 20.0).sum()))
        / float(horizontal.size + vertical.size)
    )

    red, green, blue = pixels[..., 0], pixels[..., 1], pixels[..., 2]
    water = (blue > 80.0) & (green > red * 1.04) & (blue > red * 1.04)
    warm_rock = (red > 60.0) & (red > green * 1.02) & (red > blue * 1.05)

    proxy = pixels[int(height * 0.70):, int(width * 0.15):int(width * 0.85)]
    proxy_luma = 0.2126 * proxy[..., 0] + 0.7152 * proxy[..., 1] + 0.0722 * proxy[..., 2]
    proxy_low_sat = (proxy.max(axis=2) - proxy.min(axis=2)) < 30.0

    return {
        "bytes": path.stat().st_size,
        "sha256": sha256(path),
        "size": [width, height],
        "channels": channels,
        "mean_rgb": [round(float(value), 3) for value in pixels.mean(axis=(0, 1))],
        "luma_mean": round(float(luma.mean()), 3),
        "luma_std": round(float(luma.std()), 3),
        "black_fraction": round(black_fraction, 6),
        "edge_fraction": round(edge_fraction, 6),
        "water_colour_fraction": round(float(water.mean()), 6),
        "warm_rock_colour_fraction": round(float(warm_rock.mean()), 6),
        "bottom_centre_proxy": {
            "fractional_xyxy": [0.15, 0.70, 0.85, 1.00],
            "luma_mean": round(float(proxy_luma.mean()), 3),
            "low_saturation_fraction": round(float(proxy_low_sat.mean()), 6),
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--log", required=True)
    parser.add_argument("--image", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()

    log_path = Path(args.log).absolute()
    image_path = Path(args.image).absolute()
    output_path = Path(args.out).absolute()
    repo = Path(__file__).absolute().parents[2]
    result: dict[str, Any] = {
        "schema_version": 1,
        "result": "FAIL",
        "ok": False,
        "manual_visual_review": {
            "status": "required",
            "question": "Does the frame visibly show both the island cove and cockpit/aircraft structure?",
        },
    }

    try:
        log_text = log_path.read_text(encoding="utf-8", errors="replace")
        location, rotation = expected_pose(repo)
        location_token, rotation_token = pose_tokens(location, rotation)
        default_engine_path = repo / "unreal/SeaplaneVR/Config/DefaultEngine.ini"
        default_engine_text = default_engine_path.read_text(encoding="utf-8", errors="replace")
        default_game_path = repo / "unreal/SeaplaneVR/Config/DefaultGame.ini"
        default_game_text = default_game_path.read_text(encoding="utf-8", errors="replace")
        tunables_path = repo / "scripts/game/game_tunables.json"
        scene_audit_path = repo / "gates/boot_scene_audit.json"
        scene_audit = json.loads(scene_audit_path.read_text(encoding="utf-8"))
        map_path = repo / "unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_Island.umap"
        source_paths = {
            "game_mode_cpp": repo / "unreal/SeaplaneVR/Source/SeaplaneVR/Private/Core/SeaplaneFlightGameMode.cpp",
            "game_mode_h": repo / "unreal/SeaplaneVR/Source/SeaplaneVR/Public/Core/SeaplaneFlightGameMode.h",
            "aircraft_cpp": repo / "unreal/SeaplaneVR/Source/SeaplaneVR/Private/Flight/SeaplaneAircraft.cpp",
            "aircraft_h": repo / "unreal/SeaplaneVR/Source/SeaplaneVR/Public/Flight/SeaplaneAircraft.h",
        }
        location_config_token = "MooringLocationCm=(X={:.3f},Y={:.3f},Z={:.3f})".format(*location)
        roll, pitch, yaw = rotation
        rotation_config_token = "MooringRotation=(Pitch={:.3f},Yaw={:.3f},Roll={:.3f})".format(
            pitch, yaw, roll
        )
        image = image_metrics(image_path)
        proxy = image["bottom_centre_proxy"]
        command = command_line(log_text)

        required_log_tokens = {
            "forced_d3d11": "LogRHI: Using Forced RHI: D3D11",
            "forced_sm5": "LogRHI: Using Forced Feature Level in Editor: SM5",
            "normal_default_map_with_flight_mode": (
                'Browse: "/Game/SeaplaneVR/Maps/L_Island?Name=Player?game='
                '/Script/SeaplaneVR.SeaplaneFlightGameMode"'
            ),
            "flight_game_class": "Game class is 'SeaplaneFlightGameMode'",
            "reset_engine_off": "P0_J1_RESET engine=off pilot=stopped",
            "boot_pass": "P0_J1_BOOT PASS map=L_Island aircraft_count=1 possessed=true engine=off camera_at_seat=true",
            "mooring_location": location_token,
            "mooring_rotation": rotation_token,
            "cockpit_proxy": "P0_J1_COCKPIT_PROXY parts=7",
            "flat_no_hmd_fallback": "P0_J1_XR_MODE mode=flat_cockpit_fallback",
            "stereo_disabled": "stereo_after=false camera_lock=false nohmd_arg=true",
            "screenshot_processed": "-StereoShot: processed name=",
        }
        forbidden_log_tokens = {
            "fatal": "Fatal error:",
            "assertion": "Assertion failed:",
            "boot_fail": "P0_J1_BOOT FAIL",
            "boot_invariant_fail": "P0_J1_BOOT_INVARIANT_FAILED",
            "python_error": "LogPython: Error:",
            "game_mode_error": "LogGameMode: Error:",
        }
        checks = {
            **{name: token in log_text for name, token in required_log_tokens.items()},
            **{f"no_{name}": token not in log_text for name, token in forbidden_log_tokens.items()},
            "default_engine_uses_island": (
                "GameDefaultMap=/Game/SeaplaneVR/Maps/L_Island" in default_engine_text
            ),
            "default_engine_uses_flight_local_option": (
                "LocalMapOptions=?game=/Script/SeaplaneVR.SeaplaneFlightGameMode"
                in default_engine_text
            ),
            "default_game_location_matches_tunables": location_config_token in default_game_text,
            "default_game_rotation_matches_tunables": rotation_config_token in default_game_text,
            "scene_audit_pass": scene_audit.get("result") == "PASS",
            "scene_audit_is_island": scene_audit.get("map") == "/Game/SeaplaneVR/Maps/L_Island",
            "scene_audit_world_scale_100": scene_audit.get("world_to_metres") == 100.0,
            "command_uses_nohmd": "-nohmd" in command.lower(),
            "command_has_no_explicit_map": "/Game/" not in command,
            "image_exact_1280x720": image["size"] == list(EXPECTED_SIZE),
            "image_luma_mean": image["luma_mean"] > MIN_LUMA_MEAN,
            "image_luma_variation": image["luma_std"] > MIN_LUMA_STD,
            "image_not_mostly_black": image["black_fraction"] < MAX_BLACK_FRACTION,
            "image_has_edges": image["edge_fraction"] > MIN_EDGE_FRACTION,
            "image_has_water_colour": image["water_colour_fraction"] > MIN_WATER_FRACTION,
            "image_has_warm_rock_colour": image["warm_rock_colour_fraction"] > MIN_WARM_ROCK_FRACTION,
            "image_has_low_saturation_bottom_centre": (
                proxy["low_saturation_fraction"] > MIN_PROXY_LOW_SAT_FRACTION
            ),
            "bottom_centre_is_darker_than_scene": (
                image["luma_mean"] - proxy["luma_mean"] > MIN_PROXY_LUMA_DROP
            ),
        }
        ok = all(checks.values())
        result.update(
            {
                "result": "PASS" if ok else "FAIL",
                "ok": ok,
                "log": {
                    "path": str(log_path),
                    "bytes": log_path.stat().st_size,
                    "sha256": sha256(log_path),
                    "command_line": command,
                },
                "image": {"path": str(image_path), **image},
                "expected_mooring": {
                    "location_cm_unreal": location,
                    "rotation_deg_rpy_unreal": rotation,
                    "default_game_ini": {
                        "path": str(default_game_path),
                        "sha256": sha256(default_game_path),
                    },
                },
                "provenance": {
                    "game_tunables": provenance_row(tunables_path),
                    "default_engine_ini": provenance_row(default_engine_path),
                    "default_game_ini": provenance_row(default_game_path),
                    "island_map": provenance_row(map_path),
                    "boot_scene_audit": provenance_row(scene_audit_path),
                    "runtime_sources": {
                        label: provenance_row(path) for label, path in source_paths.items()
                    },
                },
                "scope_note": (
                    "The scene audit proves map load, scale, and landmark inventory only. The pose is "
                    "derived from the authoritative bundle pier; physical alignment to the current visible "
                    "legacy pier remains cross-blocked by parked P0.B2."
                ),
                "thresholds": {
                    "exact_size": list(EXPECTED_SIZE),
                    "luma_mean_gt": MIN_LUMA_MEAN,
                    "luma_std_gt": MIN_LUMA_STD,
                    "black_fraction_lt": MAX_BLACK_FRACTION,
                    "edge_fraction_gt": MIN_EDGE_FRACTION,
                    "water_colour_fraction_gt": MIN_WATER_FRACTION,
                    "warm_rock_colour_fraction_gt": MIN_WARM_ROCK_FRACTION,
                    "proxy_low_saturation_fraction_gt": MIN_PROXY_LOW_SAT_FRACTION,
                    "proxy_luma_drop_gt": MIN_PROXY_LUMA_DROP,
                },
                "checks": checks,
            }
        )
    except Exception as exc:
        result["error"] = f"{type(exc).__name__}: {exc}"

    write_json(output_path, result)
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
