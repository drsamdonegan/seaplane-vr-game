"""Disable rigid-body collision on the exact Pass-0 visual foliage inventory.

The Pass-0 F-L0 contract says plants do not collide.  L_Island currently contains 49
BP_VegHISM batches whose inherited QueryAndPhysics bodies make distant instances contact the
aircraft simultaneously.  This migration is deliberately narrower than the eventual foliage
runtime work: it changes only collision profile/enabled state, saves only L_Island, and proves
the 8,086-instance semantic inventory is unchanged.  The PowerShell harness runs APPLY and a
fresh-process VERIFY so serialized state, not an in-memory readback, is the gate.
"""
from __future__ import annotations

import datetime
import hashlib
import json
import os
import traceback

import unreal


SCHEMA_VERSION = 1
MODE = os.environ.get("SEAPLANE_FOLIAGE_COLLISION_MODE", "VERIFY").strip().upper()
MAP_PATH = "/Game/SeaplaneVR/Maps/L_Island"
EXPECTED_COMPONENTS = 49
EXPECTED_INSTANCES = 8086
EXPECTED_INVENTORY_SHA256 = "39089f7f2bce94530ee4c95a88347f856ea397c453dfbb530e077f4e4ad7f48e"

PROJECT_DIR = os.path.abspath(
    unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()))
GAME_ROOT = os.path.abspath(os.path.join(PROJECT_DIR, "..", ".."))
MAP_FILE = os.path.join(PROJECT_DIR, "Content", "SeaplaneVR", "Maps", "L_Island.umap")
SCRIPT_FILE = os.path.abspath(__file__)
EVIDENCE_FILE = os.path.abspath(os.environ.get(
    "SEAPLANE_FOLIAGE_COLLISION_EVIDENCE",
    os.path.join(GAME_ROOT, "gates", "foliage_collision_repair.json")))


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def sha256_file(path: str) -> str | None:
    if not os.path.isfile(path):
        return None
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def write_json(path: str, payload: dict) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    temporary = path + ".tmp"
    with open(temporary, "w", encoding="utf-8", newline="\n") as handle:
        json.dump(payload, handle, indent=2, sort_keys=True)
        handle.write("\n")
    os.replace(temporary, path)


def object_path(value) -> str | None:
    return str(value.get_path_name()) if value is not None else None


def enum_name(value) -> str:
    text = str(value)
    for name in (
        "NO_COLLISION", "QUERY_ONLY", "PHYSICS_ONLY", "QUERY_AND_PHYSICS",
        "PROBE_ONLY", "QUERY_AND_PROBE",
    ):
        if name in text:
            return name
    return text


def collision_profile(component) -> str:
    try:
        return str(component.get_collision_profile_name())
    except Exception:
        body = component.get_editor_property("body_instance")
        return str(body.get_editor_property("collision_profile_name"))


def q(value: float) -> float:
    rounded = round(float(value), 6)
    return 0.0 if rounded == -0.0 else rounded


def vector(value) -> list[float]:
    return [q(value.x), q(value.y), q(value.z)]


def rotation(value) -> list[float]:
    return [q(value.roll), q(value.pitch), q(value.yaw)]


def quaternion(value) -> list[float]:
    return [q(value.x), q(value.y), q(value.z), q(value.w)]


def instance_transform_sha256(component) -> str:
    digest = hashlib.sha256()
    for index in range(int(component.get_instance_count())):
        transform = component.get_instance_transform(index, False)
        require(transform is not None,
                "%s returned no local transform for instance %d" %
                (object_path(component), index))
        translation = transform.get_editor_property("translation")
        orientation = transform.get_editor_property("rotation")
        scale = transform.get_editor_property("scale3d")
        values = vector(translation) + quaternion(orientation) + vector(scale)
        digest.update(("\t".join("%.6f" % value for value in values) + "\n").encode("ascii"))
    return digest.hexdigest()


def custom_data_snapshot(component) -> dict:
    try:
        values = [q(value) for value in list(
            component.get_editor_property("per_instance_sm_custom_data") or [])]
    except Exception as error:
        raise RuntimeError(
            "%s custom-data array is not inspectable: %s: %s" %
            (object_path(component), type(error).__name__, error)) from error
    canonical = "".join("%.6f\n" % value for value in values).encode("ascii")
    return {
        "count": len(values),
        "sha256": hashlib.sha256(canonical).hexdigest(),
    }


def find_foliage() -> list[tuple[object, object]]:
    actors = list(unreal.get_editor_subsystem(
        unreal.EditorActorSubsystem).get_all_level_actors() or [])
    pairs: list[tuple[object, object]] = []
    for actor in actors:
        components = list(actor.get_components_by_class(
            unreal.HierarchicalInstancedStaticMeshComponent) or [])
        for component in components:
            pairs.append((actor, component))
    pairs.sort(key=lambda pair: (str(pair[0].get_actor_label()), object_path(pair[1]) or ""))
    require(len(pairs) == EXPECTED_COMPONENTS,
            "expected %d HISM components; found %d" % (EXPECTED_COMPONENTS, len(pairs)))
    labels = [str(actor.get_actor_label()) for actor, _ in pairs]
    require(len(set(labels)) == EXPECTED_COMPONENTS,
            "expected exactly one HISM component per foliage actor label")
    require(all(label.startswith("VegHISM_") for label in labels),
            "L_Island contains a HISM outside the expected VegHISM_* actor inventory")
    instances = sum(int(component.get_instance_count()) for _, component in pairs)
    require(instances == EXPECTED_INSTANCES,
            "expected %d HISM instances; found %d" % (EXPECTED_INSTANCES, instances))
    return pairs


def identity_inventory(pairs: list[tuple[object, object]]) -> tuple[list[dict], str]:
    rows = []
    for actor, component in pairs:
        mesh = component.get_editor_property("static_mesh")
        rows.append({
            "actor": str(actor.get_actor_label()),
            "mesh": object_path(mesh),
            "instance_count": int(component.get_instance_count()),
        })
    rows.sort(key=lambda row: row["actor"])
    canonical = "".join(
        "%s\t%s\t%d\n" % (row["actor"], row["mesh"], row["instance_count"])
        for row in rows)
    return rows, hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def snapshot(actor, component) -> dict:
    try:
        cull_start, cull_end = component.get_cull_distances()
    except Exception:
        cull_start = component.get_editor_property("instance_start_cull_distance")
        cull_end = component.get_editor_property("instance_end_cull_distance")
    return {
        "actor": str(actor.get_actor_label()),
        "actor_path": object_path(actor),
        "actor_class": object_path(actor.get_class()),
        "actor_location_cm": vector(actor.get_actor_location()),
        "actor_rotation_roll_pitch_yaw_deg": rotation(actor.get_actor_rotation()),
        "actor_scale": vector(actor.get_actor_scale3d()),
        "actor_hidden": bool(actor.get_editor_property("hidden")),
        "actor_tags": sorted(str(tag) for tag in list(actor.get_editor_property("tags") or [])),
        "component": object_path(component),
        "component_class": object_path(component.get_class()),
        "component_tags": sorted(str(tag) for tag in list(
            component.get_editor_property("component_tags") or [])),
        "relative_location_cm": vector(component.get_editor_property("relative_location")),
        "relative_rotation_roll_pitch_yaw_deg": rotation(
            component.get_editor_property("relative_rotation")),
        "relative_scale": vector(component.get_editor_property("relative_scale3d")),
        "mobility": str(component.get_editor_property("mobility")),
        "mesh": object_path(component.get_editor_property("static_mesh")),
        "materials": [object_path(material) for material in list(component.get_materials() or [])],
        "num_custom_data_floats": int(component.get_editor_property("num_custom_data_floats")),
        "instancing_random_seed": int(component.get_editor_property("instancing_random_seed")),
        "instance_lod_distance_scale": q(
            component.get_editor_property("instance_lod_distance_scale")),
        "instance_count": int(component.get_instance_count()),
        "instance_transform_sha256": instance_transform_sha256(component),
        "custom_data": custom_data_snapshot(component),
        "cull_start_cm": int(cull_start),
        "cull_end_cm": int(cull_end),
        "visible": bool(component.get_editor_property("visible")),
        "hidden_in_game": bool(component.get_editor_property("hidden_in_game")),
        "render_in_main_pass": bool(component.get_editor_property("render_in_main_pass")),
        "cast_shadow": bool(component.get_editor_property("cast_shadow")),
        "collision": {
            "enabled": enum_name(component.get_collision_enabled()),
            "profile": collision_profile(component),
        },
    }


def semantic_snapshot(rows: list[dict]) -> list[dict]:
    return [{key: value for key, value in row.items() if key != "collision"} for row in rows]


def semantic_sha256(rows: list[dict]) -> str:
    canonical = json.dumps(
        semantic_snapshot(rows), sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def collision_is_disabled(row: dict) -> bool:
    return (row["collision"]["enabled"] == "NO_COLLISION"
            and row["collision"]["profile"] == "NoCollision")


def main() -> dict:
    require(MODE in {"APPLY", "VERIFY"},
            "SEAPLANE_FOLIAGE_COLLISION_MODE must be APPLY or VERIFY; got " + MODE)
    map_before = sha256_file(MAP_FILE)
    require(map_before is not None, "saved L_Island map is missing: " + MAP_FILE)

    level = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    require(bool(level.load_level(MAP_PATH)), "could not load " + MAP_PATH)
    pairs = find_foliage()
    inventory, inventory_sha256 = identity_inventory(pairs)
    require(inventory_sha256 == EXPECTED_INVENTORY_SHA256,
            "foliage identity inventory mismatch: expected %s, found %s" %
            (EXPECTED_INVENTORY_SHA256, inventory_sha256))
    before = [snapshot(actor, component) for actor, component in pairs]
    semantic_sha256_before = semantic_sha256(before)
    changed_labels = [row["actor"] for row in before if not collision_is_disabled(row)]
    save_called = False
    save_result = None

    if MODE == "VERIFY":
        require(not changed_labels,
                "%d foliage HISM components still collide: %s" %
                (len(changed_labels), ", ".join(changed_labels[:8])))
    elif changed_labels:
        for (actor, component), row in zip(pairs, before):
            if collision_is_disabled(row):
                continue
            actor.modify()
            component.modify()
            component.set_collision_profile_name(unreal.Name("NoCollision"))
            component.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
        save_called = True
        world = unreal.get_editor_subsystem(
            unreal.UnrealEditorSubsystem).get_editor_world()
        require(world is not None, "loaded editor world is unavailable")
        save_result = unreal.EditorLoadingAndSavingUtils.save_map(world, MAP_PATH)
        require(bool(save_result), "explicit SaveMap failed for " + MAP_PATH)

    after_pairs = find_foliage()
    after_inventory, after_inventory_sha256 = identity_inventory(after_pairs)
    require(after_inventory_sha256 == EXPECTED_INVENTORY_SHA256,
            "foliage identity changed after collision migration")
    after = [snapshot(actor, component) for actor, component in after_pairs]
    require(all(collision_is_disabled(row) for row in after),
            "one or more foliage HISM components did not become NoCollision")
    require(semantic_snapshot(before) == semantic_snapshot(after),
            "foliage migration changed a non-collision field")
    semantic_sha256_after = semantic_sha256(after)
    require(semantic_sha256_before == semantic_sha256_after,
            "foliage semantic digest changed in process")

    map_after = sha256_file(MAP_FILE)
    require(map_after is not None, "L_Island disappeared after foliage collision migration")
    if MODE == "VERIFY" or not changed_labels:
        require(map_before == map_after,
                "%s mode changed L_Island unexpectedly: %s -> %s" %
                (MODE, map_before, map_after))
    else:
        require(map_before != map_after,
                "collision changed in memory but the saved L_Island hash did not change")

    return {
        "schema_version": SCHEMA_VERSION,
        "result": "PASS",
        "ok": True,
        "mode": MODE,
        "map": MAP_PATH,
        "map_file": MAP_FILE,
        "map_sha256_before": map_before,
        "map_sha256_after": map_after,
        "expected_component_count": EXPECTED_COMPONENTS,
        "expected_instance_count": EXPECTED_INSTANCES,
        "expected_inventory_sha256": EXPECTED_INVENTORY_SHA256,
        "inventory": inventory,
        "inventory_sha256": inventory_sha256,
        "after_inventory": after_inventory,
        "after_inventory_sha256": after_inventory_sha256,
        "changed": bool(changed_labels),
        "changed_component_count": len(changed_labels),
        "changed_actor_labels": changed_labels,
        "idempotent_noop": not changed_labels,
        "save_called": save_called,
        "save_result": None if save_result is None else bool(save_result),
        "all_collision_disabled": True,
        "semantic_fields_preserved": True,
        "semantic_sha256_before": semantic_sha256_before,
        "semantic_sha256_after": semantic_sha256_after,
        "before": before,
        "after": after,
        "script": {"path": SCRIPT_FILE, "sha256": sha256_file(SCRIPT_FILE)},
        "completed_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
    }


started = datetime.datetime.now(datetime.timezone.utc).isoformat()
try:
    result = main()
except Exception as error:
    result = {
        "schema_version": SCHEMA_VERSION,
        "result": "FAIL",
        "ok": False,
        "mode": MODE,
        "started_utc": started,
        "completed_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "map_file": MAP_FILE,
        "map_sha256": sha256_file(MAP_FILE),
        "script": {"path": SCRIPT_FILE, "sha256": sha256_file(SCRIPT_FILE)},
        "error": str(error),
        "traceback": traceback.format_exc(),
    }
    write_json(EVIDENCE_FILE, result)
    unreal.log_error("FOLIAGE_COLLISION_FAIL " + str(error))
    raise
else:
    result["started_utc"] = started
    write_json(EVIDENCE_FILE, result)
    unreal.log("FOLIAGE_COLLISION_PASS mode=%s changed=%s components=%d instances=%d map=%s evidence=%s" %
               (MODE, result["changed"], EXPECTED_COMPONENTS, EXPECTED_INSTANCES,
                result["map_sha256_after"], EVIDENCE_FILE))
