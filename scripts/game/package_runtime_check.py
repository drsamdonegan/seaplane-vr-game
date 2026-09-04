#!/usr/bin/env python3
"""Compose fail-closed P0.J1 evidence for the fresh packaged runtime.

This gate deliberately separates the scoped launch/loop result from G-BUILD
provenance.  A healthy packaged run cannot make referenced untracked assets clean.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re
from typing import Any

from PIL import Image


EXPECTED_SMOKE_TESTS = {
    "SeaplaneVR.Smoke.ChaosLifetime",
    "SeaplaneVR.Smoke.ModuleLoad",
    "SeaplaneVR.Smoke.RendererBaseline",
    "SeaplaneVR.Smoke.XRPluginPolicy",
}

EXPECTED_MISSING_S21 = {
    "AileronL",
    "AileronR",
    "CockpitWell",
    "Elevator",
    "Fin",
    "FloatL",
    "FloatR",
    "Hull",
    "Nacelle",
    "Panel",
    "PropHub",
    "Pylon",
    "Rudder",
    "Seat",
    "Stabiliser",
    "Stick",
    "Throttle",
    "Windscreen",
    "Wing",
}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def artifact(path: Path) -> dict[str, Any]:
    return {
        "path": str(path),
        "bytes": path.stat().st_size,
        "mtime_utc_ns": path.stat().st_mtime_ns,
        "sha256": sha256(path),
    }


def write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    with temporary.open("w", encoding="utf-8", newline="\n") as stream:
        json.dump(payload, stream, indent=2, sort_keys=True)
        stream.write("\n")
    temporary.replace(path)


def command_line(log_text: str) -> str:
    matches = re.findall(r"LogInit: Command Line:\s*(.+)", log_text)
    return matches[-1].strip() if matches else ""


def base_directory(log_text: str) -> str:
    matches = re.findall(r"LogInit: Base Directory:\s*(.+)", log_text)
    return matches[-1].strip() if matches else ""


def normalized_command_line(value: str | None) -> str:
    # Unreal removes the launcher's protective quotes when it echoes arguments.
    unquoted = re.sub(r'"([^"]*)"', r"\1", str(value or ""))
    return " ".join(unquoted.split())


def command_option(value: str | None, name: str) -> str | None:
    match = re.search(
        rf'(?:^|\s)-{re.escape(name)}=(?:"([^"]*)"|(\S+))',
        str(value or ""),
        flags=re.IGNORECASE,
    )
    return (match.group(1) or match.group(2)) if match else None


def normalized_path(value: str | None) -> str:
    if not value:
        return ""
    return str(Path(value).absolute()).replace("/", "\\").rstrip("\\").casefold()


def engine_init_seconds(log_text: str) -> float | None:
    matches = re.findall(r"\(Engine Initialization\) Total time:\s*([0-9.]+) seconds", log_text)
    return float(matches[-1]) if matches else None


def launcher_transcript(path: Path, mode: str) -> dict[str, Any]:
    text = path.read_text(encoding="utf-8", errors="replace")
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    launched = re.fullmatch(
        rf"SEAPLANE_LAUNCHED mode={mode} pid=(\d+) exe=(.+?) args=(.+)",
        lines[0] if lines else "",
    )
    exited = re.fullmatch(
        rf"SEAPLANE_EXITED_CLEANLY mode={mode} pid=(\d+)",
        lines[1] if len(lines) > 1 else "",
    )
    return {
        "artifact": artifact(path),
        "line_count": len(lines),
        "launched": bool(launched),
        "exited": bool(exited),
        "pid_matches": bool(launched and exited and launched.group(1) == exited.group(1)),
        "pid": int(launched.group(1)) if launched else None,
        "executable": launched.group(2) if launched else None,
        "arguments": launched.group(3) if launched else None,
    }


def current_recorded_artifact(recorded: dict[str, Any]) -> dict[str, Any]:
    path = Path(recorded["path"])
    current = artifact(path) if path.is_file() else None
    return {
        "recorded": recorded,
        "current": current,
        "hash_matches": current is not None and current["sha256"] == recorded["sha256"],
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--package-report", required=True)
    parser.add_argument("--dependency-report", required=True)
    parser.add_argument("--boot-report", required=True)
    parser.add_argument("--dry-launcher-log", required=True)
    parser.add_argument("--flat-launcher-log", required=True)
    parser.add_argument("--default-launcher-log", required=True)
    parser.add_argument("--failure-log", required=True)
    parser.add_argument("--flat-log", required=True)
    parser.add_argument("--flat-image", required=True)
    parser.add_argument("--default-log", required=True)
    parser.add_argument("--default-image", required=True)
    parser.add_argument("--smoke-log", required=True)
    parser.add_argument("--manual-visual-pass", action="store_true")
    parser.add_argument("--out", required=True)
    args = parser.parse_args()

    repo = Path(__file__).absolute().parents[2]
    output = Path(args.out).absolute()
    paths = {
        name: Path(value).absolute()
        for name, value in vars(args).items()
        if name not in {"manual_visual_pass", "out"}
    }
    result: dict[str, Any] = {
        "schema_version": 1,
        "result": "FAIL",
        "ok": False,
        "scope_note": (
            "PASS is the scoped P0.J1 packaged launch/loop result. G-BUILD remains FAIL while "
            "L_Island reaches cooked untracked source packages; this is not live-HMD proof."
        ),
    }

    try:
        package_report = json.loads(paths["package_report"].read_text(encoding="utf-8"))
        dependency_report = json.loads(paths["dependency_report"].read_text(encoding="utf-8"))
        boot_report = json.loads(paths["boot_report"].read_text(encoding="utf-8"))
        flat_log = paths["flat_log"].read_text(encoding="utf-8", errors="replace")
        default_log = paths["default_log"].read_text(encoding="utf-8", errors="replace")
        smoke_log = paths["smoke_log"].read_text(encoding="utf-8", errors="replace")
        dry_log = paths["dry_launcher_log"].read_text(encoding="utf-8", errors="replace")
        failure_log = paths["failure_log"].read_text(encoding="utf-8", errors="replace")
        flat_launcher = launcher_transcript(paths["flat_launcher_log"], "flat")
        default_launcher = launcher_transcript(paths["default_launcher_log"], "vr")

        root_executable = package_report["build"]["root_executable"]
        expected_executable = str(Path(root_executable["path"]).absolute())
        recorded_package_artifacts = [
            root_executable,
            package_report["build"]["runtime_executable"],
            *package_report["build"]["containers"],
        ]
        current_package_artifacts = [
            current_recorded_artifact(row) for row in recorded_package_artifacts
        ]
        current_package_inputs = [
            current_recorded_artifact(row) for row in package_report["inputs"].values()
        ]
        boot_provenance_records = [
            boot_report["provenance"]["game_tunables"],
            boot_report["provenance"]["default_engine_ini"],
            boot_report["provenance"]["default_game_ini"],
            boot_report["provenance"]["island_map"],
            boot_report["provenance"]["boot_scene_audit"],
            *boot_report["provenance"]["runtime_sources"].values(),
        ]
        dependency_provenance_records = [
            *(row["current"] for row in dependency_report["input"]["bound_artifacts"]),
            *(row["artifact"] for row in dependency_report["target_artifacts"]),
            dependency_report["island_map"],
        ]
        current_child_artifacts = [
            current_recorded_artifact(row)
            for row in boot_provenance_records + dependency_provenance_records
        ]
        island_dependencies = dependency_report["maps"][
            "/Game/SeaplaneVR/Maps/L_Island"
        ]["untracked_dependencies"]
        direct_island_dependencies = [
            row for row in island_dependencies if row.get("direct") is True
        ]

        flat_command = command_line(flat_log)
        default_command = command_line(default_log)
        flat_base_directory = base_directory(flat_log)
        default_base_directory = base_directory(default_log)
        flat_init = engine_init_seconds(flat_log)
        default_init = engine_init_seconds(default_log)
        flat_name = paths["flat_image"].stem
        default_name = paths["default_image"].stem
        flat_size = list(Image.open(paths["flat_image"]).size)
        default_size = list(Image.open(paths["default_image"]).size)
        expected_runtime_directory = normalized_path(
            Path(package_report["build"]["runtime_executable"]["path"]).parent
        )
        package_completion_ns = package_report["inputs"]["package_log"]["mtime_utc_ns"]
        timestamp_tolerance_ns = 2 * 1_000_000_000

        completed_smoke = set(
            re.findall(
                r"Test Completed\. Result=\{Success\} Name=\{[^}]+\} "
                r"Path=\{(SeaplaneVR\.Smoke\.[^}]+)\}",
                smoke_log,
            )
        )
        failed_smoke = set(
            re.findall(
                r"Test Completed\. Result=\{(?!Success\})([^}]+)\} Name=\{[^}]+\} "
                r"Path=\{(SeaplaneVR\.Smoke\.[^}]+)\}",
                smoke_log,
            )
        )
        missing_skip = set(
            re.findall(
                r"SkipPackage: /Game/SeaplaneVR/Aircraft/S21/([^\s]+)", smoke_log
            )
        )
        missing_find = set(
            re.findall(
                r"Failed to find object 'StaticMesh /Game/SeaplaneVR/Aircraft/S21/([^.]+)\.",
                smoke_log,
            )
        )
        smoke_error_lines = sorted(
            {
                line.strip()
                for line in smoke_log.splitlines()
                if re.search(
                    r"Fatal error:|Assertion failed:|Unhandled Exception|Access violation|"
                    r"Log[A-Za-z0-9_]+: Error(?: |:)",
                    line,
                )
            }
        )
        allowed_synthetic_errors = {
            "LogTemp: Error test: UE::UnifiedErrorTest::Empty: [Empty error]",
            "LogTemp: Error with param: UE::UnifiedErrorTest::WithInt: [Error with int -7]",
            "LogTemp: Error with context: UE::UnifiedErrorTest::Empty: [Empty error]",
        }
        unclassified_smoke_errors = [
            line
            for line in smoke_error_lines
            if not any(allowed in line for allowed in allowed_synthetic_errors)
        ]
        runtime_error_lines = {
            mode: sorted(
                {
                    line.strip()
                    for line in log.splitlines()
                    if re.search(r"\bLog[A-Za-z0-9_]+: Error(?: |:)", line)
                }
            )
            for mode, log in (("flat", flat_log), ("default_vr", default_log))
        }

        smoke_alias = re.search(
            r"GAUNTLET_BUILD_ALIAS (.+Windows-Development-[0-9a-f]{32}) -> (.+)",
            smoke_log,
        )
        smoke_alias_removed = re.search(
            r"GAUNTLET_BUILD_ALIAS_REMOVED (.+Windows-Development-[0-9a-f]{32})",
            smoke_log,
        )
        launcher_path = repo / "scripts/game/launch.ps1"
        package_check_path = repo / "scripts/game/package_check.py"
        dependency_check_path = repo / "scripts/game/audit_map_dependencies.py"
        boot_check_path = repo / "scripts/game/boot_check.py"
        packaged_tests_path = repo / "unreal/SeaplaneVR/BuildScripts/RunPackagedTests.ps1"
        default_game_path = repo / "unreal/SeaplaneVR/Config/DefaultGame.ini"
        default_game = default_game_path.read_text(encoding="utf-8", errors="replace")

        common_boot_tokens = (
            'Browse: "/Game/SeaplaneVR/Maps/L_Island?Name=Player?game='
            '/Script/SeaplaneVR.SeaplaneFlightGameMode"',
            "Game class is 'SeaplaneFlightGameMode'",
            "P0_J1_RESET engine=off pilot=stopped",
            "P0_J1_BOOT PASS map=L_Island aircraft_count=1 possessed=true engine=off "
            "camera_at_seat=true",
            "P0_J1_COCKPIT_PROXY parts=7",
        )
        forbidden_runtime_tokens = (
            "Fatal error:",
            "Assertion failed:",
            "Unhandled Exception",
            "Access violation",
            "P0_J1_BOOT FAIL",
            "P0_J1_BOOT_INVARIANT_FAILED",
        )
        dry_lines = [line.strip() for line in dry_log.splitlines() if line.strip()]
        expected_dry = [
            f"SEAPLANE_LAUNCH_DRY_RUN mode=vr exe={expected_executable} args=-log",
            f"SEAPLANE_LAUNCH_DRY_RUN mode=flat exe={expected_executable} args=-log -nohmd",
        ]

        checks = {
            "package_report_schema1_pass": package_report.get("schema_version") == 1
            and package_report.get("result") == "PASS"
            and package_report.get("ok") is True,
            "package_report_all_named_checks_pass": len(package_report.get("checks", {})) == 20
            and all(package_report["checks"].values()),
            "package_g_build_provenance_fail": package_report.get("g_build_provenance", {}).get(
                "status"
            )
            == "FAIL",
            "package_artifact_hashes_current": all(
                row["hash_matches"]
                for row in current_package_artifacts + current_package_inputs
            ),
            "dependency_report_schema1_pass": dependency_report.get("schema_version") == 1
            and dependency_report.get("result") == "PASS"
            and dependency_report.get("ok") is True,
            "dependency_report_all_eight_checks_pass": len(
                dependency_report.get("checks", {})
            )
            == 8
            and all(dependency_report["checks"].values()),
            "dependency_report_binds_package_report": dependency_report.get("input", {}).get(
                "sha256"
            )
            == sha256(paths["package_report"]),
            "dependency_report_exact_50_island_targets": dependency_report.get("target_count")
            == 50
            and dependency_report.get("affected_target_count") == 50
            and dependency_report.get("unmatched_target_count") == 0
            and len(island_dependencies) == 50
            and len({row.get("package") for row in island_dependencies}) == 50
            and dependency_report.get("maps", {})
            .get("/Game/SeaplaneVR/Maps/L_Island", {})
            .get("untracked_dependency_count")
            == 50,
            "dependency_report_exact_five_direct_all_hard_chains": len(
                direct_island_dependencies
            )
            == 5
            and all(row.get("direct_edge_types") == ["hard"] for row in direct_island_dependencies)
            and all(
                edge_types == ["hard"]
                for row in island_dependencies
                for edge_types in row.get("witness", {}).get("edge_types", [])
            ),
            "dependency_g_build_provenance_fail": dependency_report.get(
                "g_build_provenance", {}
            ).get("status")
            == "FAIL",
            "boot_report_schema1_pass": boot_report.get("schema_version") == 1
            and boot_report.get("result") == "PASS"
            and boot_report.get("ok") is True,
            "boot_report_all_35_checks_pass": len(boot_report.get("checks", {})) == 35
            and all(boot_report["checks"].values()),
            "boot_report_binds_flat_log": boot_report.get("log", {}).get("sha256")
            == sha256(paths["flat_log"]),
            "boot_report_binds_flat_image": boot_report.get("image", {}).get("sha256")
            == sha256(paths["flat_image"]),
            "child_report_provenance_current": all(
                row["hash_matches"] for row in current_child_artifacts
            )
            and paths["package_report"].stat().st_mtime_ns + timestamp_tolerance_ns
            >= package_check_path.stat().st_mtime_ns
            and paths["dependency_report"].stat().st_mtime_ns + timestamp_tolerance_ns
            >= max(
                paths["package_report"].stat().st_mtime_ns,
                dependency_check_path.stat().st_mtime_ns,
            )
            and paths["boot_report"].stat().st_mtime_ns + timestamp_tolerance_ns
            >= boot_check_path.stat().st_mtime_ns,
            "manual_visual_review_pass": args.manual_visual_pass,
            "all_harness_sources_exist": all(
                path.is_file()
                for path in (
                    launcher_path,
                    package_check_path,
                    dependency_check_path,
                    boot_check_path,
                    packaged_tests_path,
                )
            ),
            "default_game_start_in_vr": "bStartInVR=True" in default_game,
            "dry_launcher_contract_exact": dry_lines == expected_dry,
            "flat_launcher_two_markers": flat_launcher["line_count"] == 2
            and flat_launcher["launched"]
            and flat_launcher["exited"]
            and flat_launcher["pid_matches"],
            "default_launcher_two_markers": default_launcher["line_count"] == 2
            and default_launcher["launched"]
            and default_launcher["exited"]
            and default_launcher["pid_matches"],
            "launcher_uses_fresh_root_executable": all(
                str(row["executable"]).lower() == expected_executable.lower()
                for row in (flat_launcher, default_launcher)
            ),
            "runtime_command_lines_match_launchers": normalized_command_line(
                flat_launcher["arguments"]
            )
            == normalized_command_line(flat_command)
            and normalized_command_line(default_launcher["arguments"])
            == normalized_command_line(default_command),
            "runtime_base_directories_match_package": normalized_path(flat_base_directory)
            == expected_runtime_directory
            and normalized_path(default_base_directory) == expected_runtime_directory,
            "runtime_arguments_bind_logs_and_images": all(
                normalized_path(command_option(launcher["arguments"], "abslog"))
                == normalized_path(log_path)
                and normalized_path(command_option(runtime_command, "abslog"))
                == normalized_path(log_path)
                and command_option(launcher["arguments"], "StereoShotName") == image_name
                and command_option(runtime_command, "StereoShotName") == image_name
                for launcher, runtime_command, log_path, image_name in (
                    (flat_launcher, flat_command, paths["flat_log"], flat_name),
                    (default_launcher, default_command, paths["default_log"], default_name),
                )
            ),
            "runtime_evidence_follows_package_completion": all(
                paths[name].stat().st_mtime_ns + timestamp_tolerance_ns
                >= package_completion_ns
                for name in (
                    "flat_launcher_log",
                    "flat_log",
                    "flat_image",
                    "default_launcher_log",
                    "default_log",
                    "default_image",
                    "smoke_log",
                )
            )
            and paths["smoke_log"].stat().st_mtime_ns + timestamp_tolerance_ns
            >= packaged_tests_path.stat().st_mtime_ns,
            "flat_launcher_has_nohmd": bool(
                re.search(r"(?:^|\s)-nohmd(?:\s|$)", str(flat_launcher["arguments"]))
            ),
            "default_launcher_omits_nohmd": not bool(
                re.search(r"(?:^|\s)-nohmd(?:\s|$)", str(default_launcher["arguments"]))
            ),
            "launchers_have_no_explicit_map": all(
                "/Game/" not in str(row["arguments"])
                for row in (flat_launcher, default_launcher)
            ),
            "failure_path_exact": "FAILURE_PATH_RESULT PASS" in failure_log
            and "EXPECTED_LAUNCH_FAILURE SeaplaneVR.exe was not found under:" in failure_log
            and "unexpected_success" not in failure_log,
            "flat_command_has_nohmd": bool(re.search(r"(?:^|\s)-nohmd(?:\s|$)", flat_command)),
            "default_command_omits_nohmd": not bool(
                re.search(r"(?:^|\s)-nohmd(?:\s|$)", default_command)
            ),
            "runtime_commands_have_no_explicit_map": "/Game/" not in flat_command
            and "/Game/" not in default_command,
            "both_runtime_boot_invariants_pass": all(
                all(token in log for token in common_boot_tokens)
                for log in (flat_log, default_log)
            ),
            "both_runtime_logs_clean_of_fatal_signatures": all(
                all(token not in log for token in forbidden_runtime_tokens)
                for log in (flat_log, default_log)
            ),
            "both_runtime_logs_clean_of_error_lines": all(
                not lines for lines in runtime_error_lines.values()
            ),
            "both_runtime_d3d11_sm5": all(
                "LogRHI: Using Forced RHI: D3D11" in log
                and "LogRHI: Using Forced Feature Level the Game is configured for: SM5" in log
                for log in (flat_log, default_log)
            ),
            "both_runtime_boot_under_60_seconds": flat_init is not None
            and default_init is not None
            and flat_init < 60.0
            and default_init < 60.0,
            "flat_runtime_explicit_fallback": "P0_J1_XR_MODE mode=flat_cockpit_fallback"
            in flat_log
            and "stereo_after=false camera_lock=false nohmd_arg=true" in flat_log,
            "default_runtime_attempts_openxr": "xrCreateInstance succeeded with XR_API_VERSION_1_0"
            in default_log
            and "Initialized OpenXR on SteamVR/OpenXR runtime version" in default_log,
            "default_runtime_handles_no_viable_hmd": "Instance does not support expected usage of "
            "xrStringToPath. Instance is not viable." in default_log
            and "P0_J1_XR_MODE mode=flat_cockpit_fallback" in default_log
            and "stereo_after=false camera_lock=false nohmd_arg=false" in default_log,
            "flat_screenshot_exact_and_processed": flat_size == [1280, 720]
            and f"-StereoShot: processed name={flat_name}" in flat_log
            and str(paths["flat_image"]).replace("\\", "/") in flat_log,
            "default_screenshot_exact_and_processed": default_size == [1280, 720]
            and f"-StereoShot: processed name={default_name}" in default_log
            and str(paths["default_image"]).replace("\\", "/") in default_log,
            "smoke_selected_staged_build": "Selected build Gauntlet.StagedBuild for test run."
            in smoke_log,
            "smoke_exact_four_successes": completed_smoke == EXPECTED_SMOKE_TESTS
            and not failed_smoke,
            "smoke_summary_four_of_four": "* 4 Test(s) Requested" in smoke_log
            and "* 4 Test(s) Passed" in smoke_log,
            "smoke_gauntlet_and_uat_pass": "result=Passed" in smoke_log
            and "BUILD SUCCESSFUL" in smoke_log
            and "AutomationTool exiting with ExitCode=0 (Success)" in smoke_log,
            "smoke_wrapper_done_marker": (
                f"PACKAGED_TESTS_DONE SeaplaneVR.Smoke {package_report['build']['path']}"
                in smoke_log
            ),
            "smoke_alias_exact_and_removed": smoke_alias is not None
            and smoke_alias_removed is not None
            and smoke_alias.group(1) == smoke_alias_removed.group(1)
            and Path(smoke_alias.group(2)).absolute()
            == Path(package_report["build"]["path"]).absolute()
            and not Path(smoke_alias.group(1)).exists(),
            "smoke_only_known_engine_synthetic_errors": len(smoke_error_lines) == 3
            and not unclassified_smoke_errors,
            "smoke_missing_s21_scope_exact": missing_skip == EXPECTED_MISSING_S21
            and missing_find == EXPECTED_MISSING_S21,
        }
        ok = all(checks.values())
        result.update(
            {
                "result": "PASS" if ok else "FAIL",
                "ok": ok,
                "checks": checks,
                "package_artifacts": current_package_artifacts,
                "bound_artifacts": [
                    *current_package_artifacts,
                    *current_package_inputs,
                    *current_child_artifacts,
                ],
                "evidence": {name: artifact(path) for name, path in paths.items()},
                "harness": {
                    "package_runtime_check": artifact(Path(__file__).absolute()),
                    "launcher": artifact(launcher_path),
                    "package_check": artifact(package_check_path),
                    "dependency_check": artifact(dependency_check_path),
                    "boot_check": artifact(boot_check_path),
                    "packaged_tests": artifact(packaged_tests_path),
                    "default_game": artifact(default_game_path),
                },
                "launches": {
                    "flat": {
                        **flat_launcher,
                        "command_line": flat_command,
                        "base_directory": flat_base_directory,
                        "engine_initialization_seconds": flat_init,
                        "image_size": flat_size,
                    },
                    "default_vr": {
                        **default_launcher,
                        "command_line": default_command,
                        "base_directory": default_base_directory,
                        "engine_initialization_seconds": default_init,
                        "image_size": default_size,
                        "outcome": "OpenXR runtime initialized; no viable HMD; safe flat fallback",
                    },
                },
                "runtime_error_lines": runtime_error_lines,
                "smoke": {
                    "expected_tests": sorted(EXPECTED_SMOKE_TESTS),
                    "completed_tests": sorted(completed_smoke),
                    "failed_tests": sorted([list(row) for row in failed_smoke]),
                    "synthetic_engine_error_lines": smoke_error_lines,
                    "unclassified_error_lines": unclassified_smoke_errors,
                    "missing_s21_meshes": sorted(missing_skip),
                    "alias": smoke_alias.group(1) if smoke_alias else None,
                    "alias_target": smoke_alias.group(2) if smoke_alias else None,
                    "alias_removed": smoke_alias_removed.group(1) if smoke_alias_removed else None,
                },
                "manual_visual_review": {
                    "status": "PASS" if args.manual_visual_pass else "required",
                    "finding": (
                        "Both 1280x720 frames visibly show cove water/rock/foliage and the "
                        "seven-part cockpit proxy; the retained static red Hero_Seaplane is also visible."
                    ),
                    "count_scope": "aircraft_count=1 means spawned gameplay aircraft pawn only",
                },
                "g_build_provenance": {
                    "status": "FAIL",
                    "reason": (
                        "L_Island reaches all 50 cooked untracked source packages; five are direct hard "
                        "dependencies. See map_dependency_audit.json."
                    ),
                },
                "known_cross_gates": {
                    "live_hmd": "not tested; no viable headset was present",
                    "pier_alignment": "blocked by parked P0.B2 world rebuild",
                    "s21_art": "blocked by parked P0.G1 scale/import defect; proxy is intentional",
                },
            }
        )
    except Exception as exc:
        result["error"] = f"{type(exc).__name__}: {exc}"

    write_json(output, result)
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
