"""Reviewed MCP entry point: repair only saved L_Island gen:veg material overrides.

run('preflight'|'apply'|'verify', run_id, expected_map_sha256) accepts no paths/code.
All modes require a clean, already loaded editor map and no PIE. Apply preflights
every source slot before mutation, saves L_Island explicitly and keeps a byte backup.
Verify must run in a NEW editor process using the same run_id and saved map hash.
No reimport, geometry, asset material defaults, placement or collision mutations.
"""
from __future__ import annotations

from collections import Counter
import hashlib
import importlib.util
import json
import math
import os
from pathlib import Path
import re
import shutil
import struct
import traceback

ROOT = Path(__file__).resolve().parents[2]
MAP = "/Game/SeaplaneVR/Maps/L_Island"
PROJECT = ROOT / "unreal" / "SeaplaneVR"
MAP_FILE = PROJECT / "Content" / "SeaplaneVR" / "Maps" / "L_Island.umap"
HELPER = Path(__file__).with_name("foliage_material_slots.py")
spec = importlib.util.spec_from_file_location("_foliage_slot_repair", HELPER)
slots = importlib.util.module_from_spec(spec)
spec.loader.exec_module(slots)


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write(path, payload):
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    temporary.replace(path)


def object_path(obj):
    return str(obj.get_path_name()) if obj is not None else None


def xyz(value):
    return [float(value.x), float(value.y), float(value.z)]


def rpy(value):
    return [float(value.roll), float(value.pitch), float(value.yaw)]


def number_hash(values):
    values = list(map(float, values))
    require(all(math.isfinite(value) for value in values), "Non-finite instance data")
    return {"count": len(values), "sha256": hashlib.sha256(
        b"".join(struct.pack("<d", value) for value in values)).hexdigest()}


def snapshot(unreal):
    """Documented observed fields only; compare every static-mesh component."""
    result, refs = {}, {}
    actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
    for actor in actors:
        for component in actor.get_components_by_class(unreal.StaticMeshComponent):
            key = object_path(component)
            require(key not in result, "Duplicate component identity")
            row = {"actor": object_path(actor), "label": actor.get_actor_label(),
                   "actor_tags": sorted(str(v) for v in actor.get_editor_property("tags")),
                   "actor_location": xyz(actor.get_actor_location()),
                   "actor_rotation": rpy(actor.get_actor_rotation()),
                   "actor_scale": xyz(actor.get_actor_scale3d()),
                   "actor_hidden": bool(actor.get_editor_property("hidden")),
                   "mesh": object_path(component.get_editor_property("static_mesh")),
                   "relative_location": xyz(component.get_editor_property("relative_location")),
                   "relative_rotation": rpy(component.get_editor_property("relative_rotation")),
                   "relative_scale": xyz(component.get_editor_property("relative_scale3d")),
                   "flags": {name: str(component.get_editor_property(name)) for name in (
                       "visible", "hidden_in_game", "render_in_main_pass", "cast_shadow", "mobility")},
                   "collision_enabled": str(component.get_collision_enabled()),
                   "collision_profile": str(component.get_collision_profile_name()),
                   "collision_responses": component.get_editor_property("body_instance").get_editor_property(
                       "collision_responses").export_text(),
                   "materials": [object_path(v) for v in component.get_materials()]}
            if isinstance(component, unreal.InstancedStaticMeshComponent):
                count = int(component.get_instance_count())
                values = []
                for index in range(count):
                    t = component.get_instance_transform(index, False)
                    require(t is not None, "Missing instance transform: " + key)
                    q = t.get_editor_property("rotation")
                    values.extend(xyz(t.get_editor_property("translation")) +
                                  [float(q.x), float(q.y), float(q.z), float(q.w)] +
                                  xyz(t.get_editor_property("scale3d")))
                row.update(instance_count=count, instance_transforms=number_hash(values),
                           custom_data=number_hash(component.get_editor_property("per_instance_sm_custom_data")),
                           instance_settings={name: str(component.get_editor_property(name)) for name in (
                               "num_custom_data_floats", "instancing_random_seed",
                               "instance_lod_distance_scale", "instance_start_cull_distance",
                               "instance_end_cull_distance")})
            result[key], refs[key] = row, (actor, component)
    return dict(sorted(result.items())), refs


def preserved(before, after, targets):
    require(set(before) == set(after), "Static-mesh component inventory changed")
    for key in before:
        left, right = dict(before[key]), dict(after[key])
        if key in targets:
            left.pop("materials")
            right.pop("materials")
        require(left == right, "Non-material observable changed: " + key)


def plan(unreal, manifest, before, refs):
    expected = set(manifest["foliage_sources"]["objects"])
    rows, seen, counts = {}, set(), Counter()
    for key, record in before.items():
        if "gen:veg" not in record["actor_tags"]:
            continue
        actor, component = refs[key]
        require(isinstance(component, unreal.HierarchicalInstancedStaticMeshComponent),
                "gen:veg component is not HISM: " + key)
        mesh = component.get_editor_property("static_mesh")
        mesh_name = str(mesh.get_name())
        if mesh_name.startswith("Foliage_Sources_"):
            mesh_name = mesh_name[len("Foliage_Sources_"):]
        require(mesh_name in expected and mesh_name not in seen, "Missing/extra/duplicate prototype: " + mesh_name)
        require(record["mesh"] == "/Game/Generated/Island/Foliage/%s.%s" % (mesh.get_name(), mesh.get_name()),
                "Foliage mesh is outside direct generated destination")
        placements = [name for name, item in manifest["placements"].items()
                      if mesh_name.startswith(item["source_prefix"])]
        require(len(placements) == 1, "Ambiguous placement family")
        placement = placements[0]
        require(record["label"] == "GEN_Veg_%s_%s" % (placement, mesh_name), "Unexpected foliage label")
        count = record.get("instance_count", 0)
        require(count > 0, "Empty HISM: " + key)
        mapping = slots.mesh_slot_plan(mesh_name, mesh)
        require(len(mapping) == len(record["materials"]), "Override/mesh slot count mismatch")
        rows[key] = {"prototype": mesh_name, "placement": placement, "instance_count": count, "slots": mapping}
        seen.add(mesh_name)
        counts[placement] += count
    require(seen == expected and len(rows) == 41, "Expected exactly 41 pinned foliage prototypes")
    require(dict(counts) == {k: v["count"] for k, v in manifest["placements"].items()},
            "Per-family saved instance counts differ from the pinned manifest")
    return rows


def run(mode: str, run_id: str, expected_map_sha256: str) -> dict:
    require(mode in {"preflight", "apply", "verify"}, "Unknown repair mode")
    require(isinstance(run_id, str) and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,79}", run_id), "Invalid run ID")
    require(isinstance(expected_map_sha256, str) and re.fullmatch(r"[a-fA-F0-9]{64}", expected_map_sha256), "Map SHA256 required")
    directory = ROOT / "gates" / "foliage-materials" / run_id
    directory.mkdir(parents=True, exist_ok=True)
    output = directory / (mode + ".json")
    require(not output.exists(), "This run/phase already has a receipt")
    report = {"schema_version": 1, "result": "FAIL", "mode": mode, "run_id": run_id,
              "pid": os.getpid(), "map": MAP, "acceptance_eligible": False,
              "save_called": False, "save_result": None, "observed_fields": "snapshot() fields only"}
    try:
        import unreal
        require(unreal.is_editor(), "Interactive editor required")
        project = Path(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())).resolve()
        require(project == PROJECT.resolve(), "Loaded project differs from the script root")
        editor = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
        require(editor.get_game_world() is None, "Stop PIE before repair")
        world = editor.get_editor_world()
        require(world and world.get_outermost().get_path_name() == MAP, "Load L_Island before repair")
        dirty = list(unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()) + list(
            unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages())
        require(not dirty, "Save/reconcile dirty packages before repair: " + str([object_path(p) for p in dirty]))
        bundle = ROOT / "artifacts" / "island" / slots.BUNDLE_ID
        inputs = [Path(__file__).resolve(), HELPER, bundle / "manifest.json", bundle / "foliage_meshes" / "Foliage_Sources.fbx", slots.SOURCE_SLOTS_PATH]
        hashes = {str(p.relative_to(ROOT)): sha(p) for p in inputs}
        report["input_sha256"] = hashes
        require(sha(inputs[2]) == slots.MANIFEST_SHA256 and sha(inputs[3]) == slots.FOLIAGE_FBX_SHA256, "Pinned source identity mismatch")
        report["map_sha256_before"] = sha(MAP_FILE)
        require(report["map_sha256_before"] == expected_map_sha256.lower(), "Saved map changed since inspection")
        manifest = json.loads(inputs[2].read_text())
        before, refs = snapshot(unreal)
        report["before"] = before
        targets = plan(unreal, manifest, before, refs)
        report["targets"] = targets
        asset_paths = {before[key]["mesh"] for key in targets} | set(slots.SOURCE_TO_TARGET.values())
        asset_files = [PROJECT / "Content" / (path.split(".")[0][len("/Game/"):] + ".uasset")
                       for path in sorted(asset_paths)]
        asset_hashes = {str(path.relative_to(ROOT)): sha(path) for path in asset_files}
        report["asset_sha256_before"] = asset_hashes
        materials = {path: unreal.EditorAssetLibrary.load_asset(path) for path in set(slots.SOURCE_TO_TARGET.values())}
        require(all(materials.values()), "A required existing material is missing")
        wrong = [key for key, row in targets.items() if before[key]["materials"] != [s["target"] for s in row["slots"]]]
        report["components_needing_change"] = wrong
        if mode == "verify":
            applied = json.loads((directory / "apply.json").read_text())
            require(applied.get("result") == "PASS" and applied.get("pid") != os.getpid(), "Successful apply from a different editor process required")
            require(applied["input_sha256"] == hashes and applied["map_sha256_after"] == sha(MAP_FILE), "Apply input/map binding mismatch")
            require(applied["asset_sha256_before"] == asset_hashes, "Mesh/material assets changed after apply")
            require(applied["targets"] == targets and not wrong, "Persisted material assignments differ")
            preserved(applied["before"], before, targets)
        elif mode == "apply":
            backup = directory / "L_Island.before.umap"
            require(not backup.exists(), "Backup already exists")
            shutil.copy2(MAP_FILE, backup)
            require(sha(backup) == report["map_sha256_before"], "Map backup verification failed")
            originals = {key: list(refs[key][1].get_editor_property("override_materials")) for key in wrong}
            try:
                for key in wrong:
                    actor, component = refs[key]
                    actor.modify()
                    component.modify()
                    for item in targets[key]["slots"]:
                        component.set_material(item["index"], materials[item["target"]])
                after, _ = snapshot(unreal)
                report["after"] = after
                preserved(before, after, targets)
                require(all(after[key]["materials"] == [s["target"] for s in row["slots"]]
                            for key, row in targets.items()), "Material readback mismatch")
                require(hashes == {str(p.relative_to(ROOT)): sha(p) for p in inputs}, "Inputs changed during repair")
                require(asset_hashes == {str(p.relative_to(ROOT)): sha(p) for p in asset_files}, "Mesh/material asset bytes changed")
            except Exception:
                for key, original in originals.items():
                    refs[key][1].set_editor_property("override_materials", original)
                report["rollback"] = "Restored original override arrays in memory; map not saved"
                raise
            if wrong:
                report["save_called"] = True
                report["save_result"] = bool(unreal.EditorLoadingAndSavingUtils.save_map(world, MAP))
                require(report["save_result"], "Explicit SaveMap failed; retained byte backup")
            report["persisted_verification_required"] = True
        report["map_sha256_after"] = sha(MAP_FILE)
        report["asset_sha256_after"] = {str(p.relative_to(ROOT)): sha(p) for p in asset_files}
        require(report["asset_sha256_after"] == asset_hashes, "Mesh/material asset bytes changed during phase")
        require(not unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages(), "Repair left dirty content assets")
        if mode != "apply":
            require(report["map_sha256_before"] == report["map_sha256_after"], "Read-only phase changed saved map")
        report["result"] = "PASS"
    except Exception as error:
        report.update(error=str(error), traceback=traceback.format_exc())
        write(output, report)
        raise
    write(output, report)
    return report


if __name__ == "__main__":
    run(os.environ.get("SEAPLANE_FOLIAGE_MATERIAL_MODE", "preflight"),
        os.environ.get("SEAPLANE_FOLIAGE_MATERIAL_RUN_ID", ""),
        os.environ.get("SEAPLANE_FOLIAGE_MATERIAL_MAP_SHA256", ""))
