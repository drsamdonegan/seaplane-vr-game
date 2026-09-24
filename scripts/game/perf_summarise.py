"""Validate and summarise one Unreal CSV-profiler capture.

The result is evidence, not merely a convenience summary: it rejects truncated captures,
missing timing columns, stale/wrong launch arguments, a fixed sequence camera, and content
changes that make consecutive runs incomparable.
"""
import argparse
import csv
import datetime
import hashlib
import json
import math
import os
import statistics
import subprocess
import sys


TIMINGS = {
    "frame": "FrameTime",
    "game": "GameThreadTime",
    "render": "RenderThreadTime",
    "gpu": "GPUTime",
    "rhi": "RHIThreadTime",
}
CORE = ("frame", "game", "render", "gpu")
CAMERA = {axis: "View/Pos%s" % axis.upper() for axis in ("x", "y", "z")}
ACTOR_COUNT = "ActorCount/TotalActorCount"
METADATA_KEYS = (
    "hasheaderrowatend", "seaplaneprobeid", "platform", "config", "buildversion", "engineversion",
    "systemresolution.resx", "systemresolution.resy", "verbatimrhiname", "rhiname",
    "rhifeaturelevel", "shaderplatform", "gpu", "gpudriver", "deviceprofile",
    "vsyncenabled", "captureduration", "csvmaxfilebytesreached", "commandline",
)


def percentile(values, fraction):
    ordered = sorted(values)
    position = (len(ordered) - 1) * fraction
    low = int(position)
    high = min(low + 1, len(ordered) - 1)
    return ordered[low] + (ordered[high] - ordered[low]) * (position - low)


def sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def artifact(path):
    absolute = os.path.abspath(path)
    if not os.path.isfile(absolute):
        return {"path": absolute, "missing": True}
    stat = os.stat(absolute)
    return {
        "path": absolute,
        "sha256": sha256(absolute),
        "bytes": stat.st_size,
        "mtime_utc": datetime.datetime.fromtimestamp(
            stat.st_mtime, datetime.timezone.utc
        ).isoformat(timespec="seconds"),
    }


def git_info(path):
    try:
        commit = subprocess.check_output(
            ["git", "-C", path, "rev-parse", "HEAD"], text=True
        ).strip()
        dirty_lines = subprocess.check_output(
            ["git", "-C", path, "status", "--porcelain"], text=True
        ).splitlines()
        return {"commit": commit, "dirty": bool(dirty_lines), "dirty_paths": dirty_lines}
    except Exception as exc:
        return {"commit": None, "dirty": None, "error": str(exc)}


def parse_metadata(rows):
    for row in reversed(rows):
        if row and row[0].strip() == "[HasHeaderRowAtEnd]":
            result = {}
            for index in range(0, len(row) - 1, 2):
                key = row[index].strip().strip("[]").lower()
                result[key] = row[index + 1].strip()
            return result
    return {}


def finite_number(value):
    number = float(value)
    if not math.isfinite(number):
        raise ValueError("not finite")
    return number


def stats(values):
    return {
        "median": round(statistics.median(values), 3),
        "p95": round(percentile(values, 0.95), 3),
        "p99": round(percentile(values, 0.99), 3),
        "max": round(max(values), 3),
        "n": len(values),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source_csv")
    parser.add_argument("out_json")
    parser.add_argument("--warmup", type=int, default=300)
    parser.add_argument("--frames", type=int, required=True)
    parser.add_argument("--res-x", type=int, required=True)
    parser.add_argument("--res-y", type=int, required=True)
    parser.add_argument("--label", default="")
    parser.add_argument("--mode", choices=("static", "sequence", "autofly"), required=True)
    parser.add_argument("--emulated", action="store_true")
    parser.add_argument("--command", default="")
    parser.add_argument("--require-motion", action="store_true")
    parser.add_argument("--map", dest="map_file", required=True)
    parser.add_argument("--sequence", required=True)
    parser.add_argument("--spec", required=True)
    parser.add_argument("--actor-evidence", required=True)
    parser.add_argument("--probe-id", required=True)
    parser.add_argument("--background-gpu-percent", type=int)
    options = parser.parse_args()

    csv.field_size_limit(min(sys.maxsize, 2 ** 31 - 1))
    with open(options.source_csv, newline="", encoding="utf-8-sig") as handle:
        rows = list(csv.reader(handle))

    errors = []
    if not rows:
        errors.append("CSV is empty")
        header = []
        body = []
    else:
        header_indices = [
            index for index, row in enumerate(rows)
            if row and row[0].strip().upper() == "EVENTS" and "FrameTime" in row
        ]
        if len(header_indices) < 2:
            errors.append("CSV does not have both opening and finalized EVENTS headers")
            header = []
            body = []
        else:
            # UE can add stat series during capture. HasHeaderRowAtEnd makes the last header
            # authoritative; the first header can be shorter and bind the wrong indices.
            header = [name.strip() for name in rows[header_indices[-1]]]
            # The exact frame count is the number of raw rows between the two headers. Early
            # boot rows can be shorter than the final dynamic-stat header, so length is not a
            # valid completeness test. Those rows are discarded by the 300-frame warm-up.
            body = rows[header_indices[0] + 1:header_indices[-1]]

    indices = {}
    for name in list(TIMINGS.values()) + list(CAMERA.values()) + [ACTOR_COUNT]:
        indices[name] = header.index(name) if name in header else None
    for key in CORE:
        name = TIMINGS[key]
        if indices[name] is None:
            errors.append("missing required column %s" % name)

    aligned = []
    if header and all(indices[TIMINGS[key]] is not None for key in CORE):
        for row in body:
            try:
                for key in CORE:
                    finite_number(row[indices[TIMINGS[key]]])
            except (ValueError, TypeError, IndexError):
                continue
            aligned.append(row)

    if len(body) != options.frames:
        errors.append(
            "expected exactly %d raw frame rows, found %d" % (options.frames, len(body))
        )
    used = body[options.warmup:]
    expected_used = max(0, options.frames - options.warmup)
    if len(used) != expected_used:
        errors.append(
            "expected exactly %d post-warmup rows, found %d" % (expected_used, len(used))
        )

    timing_stats = {}
    for key, name in TIMINGS.items():
        index = indices.get(name)
        if index is None:
            timing_stats[key] = {"missing": True}
            continue
        values = []
        for row in used:
            try:
                values.append(finite_number(row[index]))
            except (ValueError, TypeError, IndexError):
                pass
        timing_stats[key] = stats(values) if values else {"missing": True}
        if key in CORE:
            if len(values) != expected_used:
                errors.append("%s has %d/%d valid warm samples" % (name, len(values), expected_used))
            elif any(value <= 0.0 for value in values):
                errors.append("%s has non-positive warm samples" % name)

    metadata_all = parse_metadata(rows)
    metadata = {key: metadata_all.get(key) for key in METADATA_KEYS if key in metadata_all}
    if metadata_all.get("hasheaderrowatend") != "1":
        errors.append("missing finalized CSV footer (HasHeaderRowAtEnd=1)")
    if metadata_all.get("csvmaxfilebytesreached") != "0":
        errors.append("CSV footer reports truncation or omits csvmaxfilebytesreached=0")
    try:
        if finite_number(metadata_all["captureduration"]) <= 0:
            raise ValueError
    except (KeyError, ValueError):
        errors.append("missing or invalid captureduration footer metadata")

    actual_x = metadata_all.get("systemresolution.resx")
    actual_y = metadata_all.get("systemresolution.resy")
    if actual_x != str(options.res_x) or actual_y != str(options.res_y):
        errors.append(
            "CSV resolution is %sx%s, expected %dx%d"
            % (actual_x, actual_y, options.res_x, options.res_y)
        )
    metadata_command = metadata_all.get("commandline", "").lower()
    if metadata_all.get("seaplaneprobeid") != options.probe_id:
        errors.append("CSV probe id does not match this invocation")
    if options.emulated and "-emulatestereo" not in metadata_command:
        errors.append("CSV command line does not contain -emulatestereo")
    for expected_flag in ("-resx=%d" % options.res_x, "-resy=%d" % options.res_y):
        if expected_flag not in metadata_command:
            errors.append("CSV command line does not contain %s" % expected_flag)

    camera_path = {"available": False}
    camera_indices = [indices.get(CAMERA[axis]) for axis in ("x", "y", "z")]
    if all(index is not None for index in camera_indices):
        axes = {axis: [] for axis in ("x", "y", "z")}
        for row in used:
            try:
                values = [finite_number(row[index]) for index in camera_indices]
            except (ValueError, TypeError, IndexError):
                continue
            for axis, value in zip(("x", "y", "z"), values):
                axes[axis].append(value)
        if axes["x"]:
            ranges = {
                axis: {
                    "min_cm": round(min(values), 3),
                    "max_cm": round(max(values), 3),
                    "span_cm": round(max(values) - min(values), 3),
                }
                for axis, values in axes.items()
            }
            max_span = max(value["span_cm"] for value in ranges.values())
            camera_path = {
                "available": True,
                "samples": len(axes["x"]),
                "axes": ranges,
                "max_span_cm": max_span,
                "motion_verified": max_span >= 1000.0,
            }
            if len(axes["x"]) != expected_used:
                errors.append(
                    "camera position has %d/%d valid warm samples"
                    % (len(axes["x"]), expected_used)
                )
    if options.require_motion and not camera_path.get("motion_verified", False):
        errors.append("recorded view did not move by at least 1000 cm after warm-up")

    actor_count = {"missing": True}
    actor_index = indices.get(ACTOR_COUNT)
    if actor_index is not None:
        values = []
        for row in used:
            try:
                values.append(finite_number(row[actor_index]))
            except (ValueError, TypeError, IndexError):
                pass
        if values:
            actor_count = {
                "column": ACTOR_COUNT,
                "median": round(statistics.median(values), 1),
                "min": round(min(values), 1),
                "max": round(max(values), 1),
                "n": len(values),
            }
            if len(values) != expected_used:
                errors.append(
                    "level actor count has %d/%d valid warm samples"
                    % (len(values), expected_used)
                )
            elif max(values) <= 0:
                errors.append("level actor count is zero")
    if actor_count.get("missing"):
        errors.append("missing numeric level actor-count evidence")

    game_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
    sibling_root = os.path.abspath(os.path.join(game_root, "legacy", "Seaplanes"))
    artifacts = {
        "csv": artifact(options.source_csv),
        "map": artifact(options.map_file),
        "sequence": artifact(options.sequence),
        "spec": artifact(options.spec),
        "actor_evidence": artifact(options.actor_evidence),
    }
    try:
        with open(options.actor_evidence, encoding="utf-8") as handle:
            actor_evidence = json.load(handle)
    except (OSError, ValueError) as exc:
        actor_evidence = {"ok": False, "error": str(exc)}
    if options.mode == "sequence" and not actor_evidence.get("ok"):
        errors.append("perf actor evidence is missing or not verified")
    if options.mode == "sequence":
        evidence_artifacts = actor_evidence.get("artifacts", {})
        for key in ("map", "sequence", "spec"):
            expected_hash = evidence_artifacts.get(key, {}).get("sha256")
            actual_hash = artifacts[key].get("sha256")
            if expected_hash != actual_hash:
                errors.append("%s hash differs from perf actor evidence" % key)

    result = {
        "status": "PASS" if not errors else "FAIL",
        "errors": errors,
        "captured_at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
        "label": options.label,
        "mode": options.mode,
        "command": options.command,
        "background_gpu_percent": options.background_gpu_percent,
        "emulated": bool(options.emulated),
        "resolution": {
            "width": options.res_x,
            "height": options.res_y,
            "per_eye_width": options.res_x // 2 if options.emulated else None,
            "per_eye_height": options.res_y if options.emulated else None,
            "metadata_width": int(actual_x) if actual_x and actual_x.isdigit() else actual_x,
            "metadata_height": int(actual_y) if actual_y and actual_y.isdigit() else actual_y,
        },
        "frames": {
            "requested": options.frames,
            "raw": len(body),
            "core_numeric": len(aligned),
            "warmup_dropped": options.warmup,
            "used": len(used),
        },
        "columns_found": {
            key: (name if indices.get(name) is not None else None)
            for key, name in TIMINGS.items()
        },
        "ms": timing_stats,
        "level_actor_count": actor_count,
        "camera_path": camera_path,
        "metadata": metadata,
        "actor_evidence": actor_evidence,
        "artifacts": artifacts,
        "git": {
            "seaplane-vr-game": git_info(game_root),
            "Seaplanes": git_info(sibling_root),
        },
    }

    output = os.path.abspath(options.out_json)
    os.makedirs(os.path.dirname(output), exist_ok=True)
    with open(output, "w", encoding="utf-8") as handle:
        json.dump(result, handle, indent=2, sort_keys=True)
        handle.write("\n")
    print(json.dumps({"status": result["status"], "errors": errors, "ms": timing_stats}, indent=2))
    print("wrote", output)
    return 0 if not errors else 1


if __name__ == "__main__":
    sys.exit(main())
