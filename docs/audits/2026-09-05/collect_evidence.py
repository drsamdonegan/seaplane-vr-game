"""Read-only repository audit; writes only this dated audit's evidence snapshot.

Run from the game checkout with python docs/audits/2026-09-05/collect_evidence.py.
This does not launch an engine, alter gates, or claim a new runtime test result.
"""
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

OUT = Path(__file__).resolve().parent
GAME = OUT.parents[2]
UNITY = GAME.parent / "Seaplanes"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(rel):
    return json.loads((GAME / rel).read_text(encoding="utf-8-sig"))


def record(path):
    return {"path": str(path), "bytes": path.stat().st_size,
            "mtime_utc": datetime.fromtimestamp(path.stat().st_mtime, timezone.utc).isoformat(),
            "sha256": sha(path)}


def git(repo, *args):
    p = subprocess.run(["git", "-c", "safe.directory=" + repo.as_posix(), "-C", str(repo), *args],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    if p.returncode:
        raise RuntimeError(p.stderr)
    return p.stdout.strip()


def bindings(value, prefix=""):
    found = []
    if isinstance(value, dict):
        if isinstance(value.get("path"), str) and isinstance(value.get("sha256"), str):
            path = Path(value["path"])
            if not path.is_absolute():
                path = GAME / path
            exists = path.is_file()
            current = sha(path) if exists else None
            found.append({"field": prefix, "path": str(path), "recorded": value["sha256"].lower(),
                          "current": current, "matches": current == value["sha256"].lower()})
        for key, child in value.items():
            found.extend(bindings(child, prefix + "." + key))
    elif isinstance(value, list):
        for index, child in enumerate(value):
            found.extend(bindings(child, prefix + "[" + str(index) + "]"))
    return found


files = ["gates/latest.json", "gates/level_audit.json", "gates/flight_test.json",
         "gates/world_build.json", "gates/aircraft_import.json", "gates/water_mpc.json",
         "gates/vr_pair.json", "gates/package_runtime.json", "gates/map_dependency_audit.json",
         "perf/latest.json", "renders/game/_manifest.json", "gates/flight_smoke.csv",
         "unreal/SeaplaneVR/Saved/AutomationReports/index.json",
         "unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_Island.umap",
         "scripts/game/run_gates.ps1", "scripts/game/capture_shots.ps1",
         "scripts/game/audit_level.py", "scripts/game/level_audit_check.py",
         "unreal/SeaplaneVR/Source/SeaplaneVRTests/Public/Audit/SeaplaneAuditLibrary.h",
         "unreal/SeaplaneVR/Source/SeaplaneVRTests/Private/Audit/SeaplaneAuditLibrary.cpp"]
suite = read("gates/latest.json")
capture = read("renders/game/_manifest.json")
level = read("gates/level_audit.json")
flight = read("gates/flight_test.json")
automation = read("unreal/SeaplaneVR/Saved/AutomationReports/index.json")
level_bindings = bindings(level.get("harness", {}))
tests = []
for path in sorted((GAME / "unreal/SeaplaneVR/Source").rglob("*.cpp")):
    source = path.read_text(encoding="utf-8-sig")
    for match in re.finditer(r'IMPLEMENT_[A-Z_]*AUTOMATION_TEST\s*\(\s*\w+\s*,\s*"([^"]+)"\s*,(.*?)\)', source, re.S):
        tests.append({"name": match.group(1), "flags": " ".join(match.group(2).split()),
                      "file": str(path.relative_to(GAME))})
runtime = list((GAME / "unreal/SeaplaneVR/Source/SeaplaneVR").rglob("*.cpp"))
snapshot = {
    "audited_utc": datetime.now(timezone.utc).isoformat(),
    "scope": "read-only code, saved evidence and reference review; no engine/HMD/package test executed",
    "git": {"game_head": git(GAME, "rev-parse", "HEAD"), "unity_head": git(UNITY, "rev-parse", "HEAD"),
            "game_tracked_dirty": git(GAME, "status", "--short", "--untracked-files=no"),
            "unity_tracked_dirty": git(UNITY, "status", "--short", "--untracked-files=no")},
    "files": [record(GAME / p) for p in files],
    "suite": {"run_at": suite["run_at"], "counts": dict(Counter(g["state"] for g in suite["gates"])),
              "look_failures": sum(g["state"] == "FAIL" and g["gate"].startswith("LOOK.") for g in suite["gates"]),
              "nonpassing": [g for g in suite["gates"] if g["state"] != "PASS"]},
    "capture": {"captured_at": capture["captured_at"], "map_binding": bindings(capture["map"]),
                "images": [record(GAME / "renders/game" / (name + ".png")) for name in capture["shots"]]},
    "level": {"recorded_result": level["result"], "run": level["run"], "inventory": level["inventory"],
              "harness_bindings": level_bindings,
              "harness_current_at_audit": all(b["matches"] for b in level_bindings)},
    "flight_artifact": {"recorded_result": flight["result"], "filter": flight["filter"], "tests": flight["tests"]},
    "automation_report": {k: automation.get(k) for k in ("succeeded", "succeededWithWarnings", "failed", "notRun")},
    "reported_tests": [{"name": t.get("fullTestPath"), "state": t.get("state")} for t in automation["tests"]],
    "source_test_inventory": tests,
    "runtime_cpp": {"files": len(runtime), "lines": sum(len(p.read_text(encoding="utf-8-sig").splitlines()) for p in runtime)},
}
output_name = sys.argv[1] if len(sys.argv) > 1 else "evidence.json"
if Path(output_name).name != output_name or not output_name.endswith(".json"):
    raise ValueError("Output must be a JSON filename in this audit directory")
(OUT / output_name).write_text(json.dumps(snapshot, indent=2) + "\n", encoding="utf-8")
print(json.dumps({"suite": snapshot["suite"]["counts"], "capture_map_current": snapshot["capture"]["map_binding"][0]["matches"],
                  "level_harness_current": snapshot["level"]["harness_current_at_audit"],
                  "stale_level_fields": [b["field"] for b in level_bindings if not b["matches"]],
                  "automation_report": snapshot["automation_report"], "source_tests": tests,
                  "runtime_cpp": snapshot["runtime_cpp"]}, indent=2))
