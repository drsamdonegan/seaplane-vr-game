"""Read existing null captures; write a descriptive summary only under docs/audits.

No engine, source/content mutation, image editing or acceptance decision. Requires Pillow
and NumPy. Explicit capture IDs prevent an unfinished concurrent capture entering the audit.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
SHOTS = ("ue01-cove-from-water", "ue02-island-from-sea", "ue03-aerial-into-cove")
FILES: dict[Path, str] = {}


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def record(path: Path) -> dict:
    path = path.resolve()
    value = digest(path)
    if path in FILES and FILES[path] != value:
        raise ValueError(f"Evidence changed during collection: {path}")
    FILES[path] = value
    return {"path": path.relative_to(ROOT).as_posix(), "sha256": value}


def read_json(path: Path) -> dict:
    record(path)
    return json.loads(path.read_text(encoding="utf-8-sig"))


def image_array(path: Path, expected_hash: str) -> np.ndarray:
    if record(path)["sha256"] != expected_hash.lower():
        raise ValueError(f"PNG differs from manifest: {path}")
    with Image.open(path) as image:
        return np.asarray(image.convert("RGB"), dtype=np.int16)


def collect(capture_id: str, baseline: dict | None) -> tuple[dict, dict]:
    if not capture_id.startswith("capture-") or Path(capture_id).name != capture_id:
        raise ValueError("Use a capture directory ID, not a path")
    directory = ROOT / "diagnostics/null-modes" / capture_id
    manifest_path = directory / "shots/_manifest.json"
    manifest = read_json(manifest_path)
    if (manifest["status"] != "DIAGNOSTIC_COMPLETE" or
            manifest["acceptance_eligible"] is not False or
            set(manifest["shots"]) != set(SHOTS)):
        raise ValueError(f"Not a completed three-shot diagnostic: {capture_id}")
    mode = manifest["diagnostic"]["mode"]
    if baseline is None and mode != "disabled":
        raise ValueError("First capture must be the disabled baseline")
    request = read_json(directory / "request.json")
    config_path = directory / "runtime-config.json"
    if record(config_path)["sha256"] != request["config_sha256"].lower():
        raise ValueError("Top-level request/config binding mismatch")
    comparisons = {}
    if baseline is not None:
        comparisons = {
            "same_content_identity": manifest["content_identity"]["sha256"] == baseline["content_identity"]["sha256"],
            "same_settings": manifest["settings"] == baseline["settings"],
            "same_sources": manifest["sources"] == baseline["sources"],
        }
        if not all(comparisons.values()):
            raise ValueError(f"Capture/baseline input identity mismatch: {comparisons}")
    output = {"capture_id": capture_id, "mode": mode,
              "manifest": record(manifest_path), "status": manifest["status"],
              "acceptance_eligible": False, "completed_at": manifest["completed_at"],
              "content_sha256": manifest["content_identity"]["sha256"],
              "settings": manifest["settings"], "sources": manifest["sources"],
              "baseline_comparison": comparisons, "shots": []}
    for name in SHOTS:
        shot = manifest["shots"][name]
        ack_path = Path(shot["diagnostic"]["acknowledgement"])
        receipt = read_json(ack_path)
        ack_rows = receipt["acknowledgement"]
        if (receipt["status"] != "DIAGNOSTIC_COMPLETE" or
                receipt["acceptance_eligible"] is not False or receipt["mode"] != mode or
                not ack_rows or any(row["status"] != "PASS" for row in ack_rows)):
            raise ValueError(f"Incomplete host acknowledgement: {ack_path}")
        shot_request = read_json(ack_path.parent / "request.json")
        shot_config = record(ack_path.parent / "runtime-config.json")
        if shot_config["sha256"] != shot_request["config_sha256"].lower():
            raise ValueError("Shot request/config binding mismatch")
        for log in receipt["logs"]:
            record(Path(log))
        pixels = image_array(directory / "shots" / f"{name}.png", shot["png_sha256"])
        row = {"name": name, "png_sha256": shot["png_sha256"].lower(),
               "size": [pixels.shape[1], pixels.shape[0]], "frames": shot["frames"],
               "selected_frame": shot["source"], "acknowledgement": record(ack_path),
               "host_status": receipt["status"], "runtime_acks": [
                   {key: ack[key] for key in ("status", "expected_components", "applied_components",
                    "component_records", "expected_instances", "applied_instances", "comparison_batches",
                    "component_comparisons", "unselected_component_comparisons", "out_of_scope_changes")}
                   for ack in ack_rows],
               "component_record_count": len(receipt["components"])}
        if baseline is not None:
            previous = baseline["shots"][name]
            if shot["sequence_sha256"] != previous["sequence_sha256"]:
                raise ValueError(f"Different camera sequence for {name}")
            control = image_array(Path(baseline["_directory"]) / "shots" / f"{name}.png", previous["png_sha256"])
            if control.shape != pixels.shape:
                raise ValueError("Image dimensions differ")
            delta = np.abs(pixels - control)
            row["difference_from_disabled"] = {
                "mean_absolute_channel_difference_0_255": round(float(delta.mean()), 6),
                "rms_channel_difference_0_255": round(float(np.sqrt(np.mean(delta.astype(np.float64) ** 2))), 6),
                "pixels_any_channel_changed_percent": round(float(np.any(delta > 0, axis=2).mean() * 100), 6),
                "pixels_any_channel_delta_gt_8_percent": round(float(np.any(delta > 8, axis=2).mean() * 100), 6),
            }
        output["shots"].append(row)
    manifest["_directory"] = str(directory)
    return output, manifest


def collect_physics(path: Path) -> dict:
    summary = read_json(path)
    diagnostic = summary["diagnostic"]
    if (summary["status"] != "DIAGNOSTIC_COMPLETE" or summary["acceptance_eligible"] is not False
            or diagnostic["mode"] != "physics_kinematic"):
        raise ValueError("Not a completed physics diagnostic")
    ack_path = Path(diagnostic["acknowledgement"])
    receipt = read_json(ack_path)
    request = read_json(ack_path.parent / "request.json")
    config = record(ack_path.parent / "runtime-config.json")
    if (config["sha256"] != request["config_sha256"].lower()
            or config["sha256"] != receipt["config_sha256"].lower()
            or receipt["status"] != "DIAGNOSTIC_COMPLETE" or receipt["acceptance_eligible"] is not False
            or receipt["mode"] != "physics_kinematic"):
        raise ValueError("Physics request/config/receipt mismatch")
    for log in receipt["logs"]:
        record(Path(log))
    csv = summary["artifacts"]["csv"]
    if record(Path(csv["path"]))["sha256"] != csv["sha256"].lower():
        raise ValueError("Physics CSV differs from summary")
    acks = receipt["acknowledgement"]
    if not acks or any(ack["status"] != "PASS" for ack in acks):
        raise ValueError("Physics runtime acknowledgement did not pass")
    return {"summary": record(path), "status": summary["status"], "acceptance_eligible": False,
            "mode": diagnostic["mode"], "frames": summary["frames"],
            "stationary_camera": diagnostic["stationary_camera"],
            "background_gpu_percent": summary["background_gpu_percent"],
            "timing_eligible_for_performance_acceptance": False,
            "timing_exclusion": "Explicit AllowBusyGpu functional run after default guard refusal; no performance gate or timing comparison.",
            "acknowledgement": record(ack_path), "runtime_acks": [
                {key: ack[key] for key in ("status", "expected_components", "applied_components",
                    "component_records", "component_comparisons", "unselected_component_comparisons", "out_of_scope_changes")}
                for ack in acks],
            "observed_physics_changes": [{"component": row["component"],
                "simulating_before": row["before"]["simulating_physics"],
                "simulating_after": row["after"]["simulating_physics"]} for row in receipt["components"]]}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("captures", nargs="+", help="Disabled baseline first, then completed capture IDs")
    parser.add_argument("--output", required=True)
    parser.add_argument("--physics-summary", type=Path)
    args = parser.parse_args()
    destination = Path(args.output).resolve()
    destination.relative_to((ROOT / "docs/audits").resolve())
    baseline = None
    captures = []
    for capture_id in args.captures:
        result, manifest = collect(capture_id, baseline)
        captures.append(result)
        if baseline is None:
            baseline = manifest
    if len({row["mode"] for row in captures}) != len(captures):
        raise ValueError("Duplicate modes supplied")
    physics = collect_physics(args.physics_summary) if args.physics_summary else None
    if physics is not None:
        for relative in ("gates/p1a1-null-physics-perf.log", "gates/p1a1-null-physics-perf-busy.log"):
            record(ROOT / relative)
    for relative in (
        "gates/null_materials.json", "gates/null_materials_reload.json",
        "gates/mcp/p1a_null_material_reload_20260905/receipt.json",
        "docs/audits/2026-09-05-test-coverage-13/editor/report.json",
        "docs/audits/2026-09-05-null-mode-diagnostics/game_tunables.json",
        "scripts/game/null_modes.ps1", "scripts/game/null_modes_selftest.ps1",
        "diagnostics/null-modes/capture-3f370e7ece7d4dfe8c344217ca990692/shot-8acca7996c164a0a85ecbb3150a1f694/acknowledgement.json",
    ):
        record(ROOT / relative)
    for path, expected in FILES.items():
        if digest(path) != expected:
            raise ValueError(f"Evidence changed during collection: {path}")
    payload = {"schema_version": 1, "kind": "historical_diagnostic_summary", "acceptance_eligible": False,
               "captures": captures, "physics": physics, "evidence_files": [record(path) for path in sorted(FILES)],
               "limitations": ["Summarizes accepted host receipts; does not rerun their full validators.",
                   "Full-frame RGB differences are descriptive and have no pass threshold.",
                   "Separate runtime processes may differ in time-dependent rendering and simulation.",
                   "No repeated disabled control or region mask: perfect pixel isolation is unproven.",
                   "No visual quality, performance, flight, package or PSVR2 acceptance is implied.",
                   "Hashes bind this checkpoint; later source or artifact changes need new evidence."]}
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"output": str(destination), "modes": [row["mode"] for row in captures],
                      "evidence_files": len(FILES), "sha256": digest(destination)}))


if __name__ == "__main__":
    main()
