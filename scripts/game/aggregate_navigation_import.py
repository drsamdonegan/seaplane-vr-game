"""Host-only full navigation correspondence and separate fresh-process audit collection."""
from __future__ import annotations
import argparse
from datetime import datetime
import json
from pathlib import Path
import re
import navigation_import_profile as C
import verify_navigation_import as V


def need(ok, message):
    C.require(ok, message)


def timestamp(value):
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    need(parsed.utcoffset() is not None, "receipt time needs an explicit offset")
    return parsed


def unique(seen, kind, value):
    key = (kind, value)
    need(key not in seen, "duplicate/shadowed " + kind + ": " + str(value))
    seen.add(key)


def complete_inventory(rows, expected):
    need(set(rows) == set(expected), "phase inventory incomplete: missing=" + str(sorted(set(expected) - set(rows)))
         + " unexpected=" + str(sorted(set(rows) - set(expected))))


def assign_assets(index, names, row, expected):
    need(isinstance(names, list) and 1 <= len(names) <= 8 and len(names) == len(set(names)), "invalid scoped name inventory")
    for name in names:
        need(name in expected and name not in index, "unknown or shadowed asset in phase: " + name)
        index[name] = row


def check_reopen(imports, reopens):
    complete_inventory(reopens, imports)
    latest_import = max(timestamp(row["completed_utc"]) for row in imports.values())
    pids = {row["pid"] for row in imports.values()}
    sessions = {row["session_id"] for row in imports.values()}
    for name, row in reopens.items():
        need(row["pid"] not in pids and row["session_id"] not in sessions, "reopen reused an initial process/session")
        need(timestamp(row["started_utc"]) > latest_import, "reopen collection began before import collection completed")
        need(row["package_hashes"][name] == imports[name]["package_hashes"][name], "package changed between import and reopen: " + name)


def aggregate(bundle, profile_path, imports_path, reopens_path):
    profile_path = Path(profile_path).resolve()
    project = profile_path.parents[3]
    need(profile_path == project / "scripts/game/navigation_profiles/island_nav_runtime_v1.json", "fixed navigation profile path required")
    profile = C.load(profile_path)
    C.validate(bundle, profile)
    need(len(profile["assets"]) == 107, "exact 107-asset profile required")
    files_seen, runs_seen, snapshots = set(), set(), []
    bound_files = {str(profile_path): C.sha(profile_path), str(Path(imports_path).resolve()): C.sha(imports_path),
                   str(Path(reopens_path).resolve()): C.sha(reopens_path)}
    result_phases = {}

    def bind(path, expected=None):
        path = Path(path).resolve()
        need(path.is_file(), "missing bound file: " + str(path))
        actual = C.sha(path)
        need(expected is None or actual.lower() == expected.lower(), "stale bound file: " + str(path))
        need(str(path) not in bound_files or bound_files[str(path)] == actual, "file changed during collection")
        bound_files[str(path)] = actual
        return actual

    def local_file(value):
        need(isinstance(value, str) and value, "explicit file path required")
        raw = Path(value)
        path = (raw if raw.is_absolute() else project / raw).resolve()
        need(path.is_relative_to(project.resolve()) and path.is_file(), "receipt path escaped project or is missing")
        return path

    def current_hashes(values):
        need(isinstance(values, dict) and values, "missing source/input hash map")
        for relative, expected in values.items():
            bind(C.relative_file(project, relative.replace("\\", "/")), expected)

    for relative, digest in profile["source_pins"].items():
        bind(C.relative_file(bundle, relative), digest)
    for source in (Path(__file__), Path(V.__file__), Path(C.__file__)):
        bind(source)

    def collect_phase(label, manifest_path, created):
        items = C.load(manifest_path)
        need(isinstance(items, list) and items, "explicit nonempty receipt list required")
        index, accepted = {}, []
        for item in items:
            need(isinstance(item, dict) and set(item) == {"recipe", "correspondence", "mcp"}, "each entry must explicitly name recipe/correspondence/mcp JSONs")
            paths = {key: local_file(value) for key, value in item.items()}
            hashes = {}
            for key, path in paths.items():
                need(path.suffix.lower() == ".json", "receipt must be JSON")
                unique(files_seen, "receipt path", str(path).casefold())
                hashes[key] = bind(path)
                unique(files_seen, key + " bytes", hashes[key])
            raw, correspondence, mcp = (C.load(paths[key]) for key in ("recipe", "correspondence", "mcp"))
            pending = "SCOPED_NATIVE_READBACK_COLLECTED_HOST_VERIFICATION_PENDING"
            need(mcp["schema_version"] == 1 and mcp["status"] == pending
                 and mcp["native_readback_status"] == pending and mcp["host_verification_required"] is True
                 and mcp["operation"] == "import_navigation_runtime"
                 and mcp["acceptance_eligible"] is False, "enclosing MCP native operation did not complete")
            need(raw["status"] == "SCOPED_NATIVE_READBACK_COLLECTED_HOST_VERIFICATION_PENDING"
                 and raw["acceptance_eligible"] is False and raw["destination"] == C.DESTINATION, "wrong recipe status/scope")
            need(raw["run_id"] == mcp["run_id"] and mcp["builder_result_sha256"] == hashes["recipe"], "recipe and MCP envelope differ")
            need(re.fullmatch(r"[A-Za-z0-9_-]{1,80}", raw["run_id"]), "unsafe run ID")
            need(raw["requested_assets"] == mcp["requested_assets"], "MCP requested names differ")
            need(Path(mcp["builder_result_path"]).resolve() == paths["recipe"]
                 and Path(mcp["receipt_path"]).resolve() == paths["mcp"], "shadowed receipt location")
            unique(runs_seen, "run ID", mcp["run_id"])
            need(type(mcp["pid"]) is int and mcp["pid"] > 0 and isinstance(mcp["session_id"], str) and mcp["session_id"], "process/session identity missing")
            need(timestamp(mcp["completed_utc"]) >= timestamp(mcp["started_utc"]), "receipt time regressed")
            for key in ("world", "map", "actor_count", "selected_actors", "dirty_packages"):
                need(mcp["before"][key] == mcp["after"][key], "MCP scene changed: " + key)
            need(not mcp["before"]["dirty_packages"], "MCP audit began with dirty packages")
            need(Path(raw["profile_file"]).resolve() == profile_path and raw["profile_sha256"] == C.sha(profile_path), "recipe profile differs")
            current_hashes(mcp["source_hashes"])
            current_hashes(mcp["input_hashes"])
            current_hashes(raw["source_hashes"])
            native = mcp["compiled_native"]
            logical = project / "unreal/SeaplaneVR/Binaries/Win64/UnrealEditor-SeaplaneVRTests.dll"
            need(Path(native["logical_path"]) == logical and Path(native["resolved_path"]).resolve() == logical.resolve(), "wrong compiled native module")
            bind(logical, native["sha256"])
            snapshots.append({"source": mcp["source_hashes"], "input": mcp["input_hashes"], "native_sha256": native["sha256"]})
            names = raw["requested_assets"]
            need(set(raw["assets"]) == set(names), "incomplete native asset rows")
            packages = {}
            for name, row in raw["assets"].items():
                need(row["created"] is created, "wrong import/reopen action for " + name)
                package = project / "unreal/SeaplaneVR/Content/SeaplaneVR/Island/NavRuntime_V1" / (name + ".uasset")
                need(Path(row["package_file"]).resolve() == package.resolve(), "shadowed package path")
                packages[name] = bind(package, row["package_sha256"])
                for facts in row["readbacks"]:
                    expected_file = project / "unreal/SeaplaneVR/Saved/NavigationImport" / raw["run_id"] / (name + "_LOD" + str(facts["lod"]) + ".bin")
                    need(Path(facts["file"]).resolve() == expected_file.resolve(), "shadowed native readback path")
                    bind(expected_file, facts["sha256"])
            raw["receipt_file"] = str(paths["recipe"])
            recomputed = V.verify(bundle, profile, raw)
            need(correspondence == recomputed, "scoped correspondence differs from current host recomputation")
            row = {"run_id": raw["run_id"], "pid": mcp["pid"], "session_id": mcp["session_id"],
                   "started_utc": mcp["started_utc"], "completed_utc": mcp["completed_utc"],
                   "receipt_files": {key: str(path) for key, path in paths.items()}, "receipt_sha256": hashes,
                   "package_hashes": packages, "assets": names}
            assign_assets(index, names, row, profile["assets"])
            accepted.append(row)
        complete_inventory(index, profile["assets"])
        result_phases[label] = {"asset_count": len(index), "receipt_count": len(accepted), "receipts": accepted}
        return index

    imports = collect_phase("initial_import", imports_path, True)
    reopens = collect_phase("fresh_reopen", reopens_path, False)
    check_reopen(imports, reopens)
    need(all(snapshot == snapshots[0] for snapshot in snapshots), "receipt collection mixes source/input/native snapshots")
    destination = project / "unreal/SeaplaneVR/Content/SeaplaneVR/Island/NavRuntime_V1"
    need({path.resolve() for path in destination.rglob("*.uasset")} ==
         {(destination / (name + ".uasset")).resolve() for name in profile["assets"]},
         "saved destination package inventory differs from the exact 107 assets")
    # Refuse a file changing while a later receipt is being checked.
    for path, digest in bound_files.items():
        need(C.sha(path) == digest, "bound file changed during aggregation: " + path)
    return {"schema_version": 1, "status": "PASS_FULL_107_ASSET_CORRESPONDENCE_AND_FRESH_REOPEN",
            "acceptance_eligible": False, "profile_sha256": C.sha(profile_path),
            "bundle_profile_sha256": profile["bundle_profile_sha256"], "phases": result_phases,
            "current_bound_file_sha256": bound_files, "source_sha256": {Path(__file__).name: C.sha(__file__),
                Path(V.__file__).name: C.sha(V.__file__), Path(C.__file__).name: C.sha(C.__file__)},
            "limits": ["Full standalone mesh/LOD correspondence only; no authored collision component channels or production map proof.",
                       "Fresh process/session audit verifies unchanged saved package bytes; no graphics, physics, PSVR2 or gameplay acceptance."]}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    for name in ("bundle", "profile", "imports", "reopens", "output"):
        parser.add_argument("--" + name, required=True, type=Path)
    args = parser.parse_args()
    need(not args.output.exists(), "preserve existing aggregate output")
    result = aggregate(args.bundle, args.profile, args.imports, args.reopens)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_bytes(C.encoded(result))
    print(json.dumps({"status": result["status"], "assets_per_phase": 107, "acceptance_eligible": False}))
