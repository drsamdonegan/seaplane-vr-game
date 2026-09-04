"""Remove physics collision from the legacy visual ocean in L_Island.

The active Pass-0 map predates ``build_island_level.py``'s generated ``GEN_Sea`` actors and
still uses ``A_Island_Ocean``.  Hydrodynamics sample ``IWaterSurfaceProvider``; the rendered
ocean must never participate in scene queries or rigid-body collision.  This migration changes
only the legacy ocean component's collision profile/enabled state and explicitly saves only the
loaded map.  ``repair_water_collision.ps1`` runs APPLY and then VERIFY in separate editor
processes so serialized state, not an in-memory readback, is the gate.
"""
from __future__ import annotations

import datetime
import hashlib
import json
import os
import traceback

import unreal


SCHEMA_VERSION = 1
MODE = os.environ.get("SEAPLANE_WATER_COLLISION_MODE", "VERIFY").strip().upper()
MAP_PATH = "/Game/SeaplaneVR/Maps/L_Island"
OCEAN_LABEL = "A_Island_Ocean"
OCEAN_MESH = "/Game/Generated/Island/Geometry/SM_Island_Ocean.SM_Island_Ocean"

PROJECT_DIR = os.path.abspath(
    unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()))
GAME_ROOT = os.path.abspath(os.path.join(PROJECT_DIR, "..", ".."))
MAP_FILE = os.path.join(PROJECT_DIR, "Content", "SeaplaneVR", "Maps", "L_Island.umap")
SCRIPT_FILE = os.path.abspath(__file__)
EVIDENCE_FILE = os.path.abspath(os.environ.get(
    "SEAPLANE_WATER_COLLISION_EVIDENCE",
    os.path.join(GAME_ROOT, "gates", "water_collision_repair.json")))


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


def static_mesh_components(actor) -> list:
    return list(actor.get_components_by_class(unreal.StaticMeshComponent) or [])


def find_ocean() -> tuple[object, object]:
    actors = list(unreal.get_editor_subsystem(
        unreal.EditorActorSubsystem).get_all_level_actors() or [])
    matches = [actor for actor in actors if str(actor.get_actor_label()) == OCEAN_LABEL]
    require(len(matches) == 1,
            "expected exactly one %s actor; found %d" % (OCEAN_LABEL, len(matches)))
    actor = matches[0]
    require(isinstance(actor, unreal.StaticMeshActor),
            "%s is not a StaticMeshActor: %s" %
            (OCEAN_LABEL, actor.get_class().get_path_name()))
    components = static_mesh_components(actor)
    require(len(components) == 1,
            "%s must contain exactly one StaticMeshComponent; found %d" %
            (OCEAN_LABEL, len(components)))
    component = components[0]
    require(object_path(component.get_editor_property("static_mesh")) == OCEAN_MESH,
            "%s has the wrong mesh: %s" %
            (OCEAN_LABEL, object_path(component.get_editor_property("static_mesh"))))
    return actor, component


def snapshot(actor, component) -> dict:
    materials = [object_path(material) for material in list(component.get_materials() or [])]
    return {
        "actor": object_path(actor),
        "actor_class": object_path(actor.get_class()),
        "label": str(actor.get_actor_label()),
        "location_cm": vector(actor.get_actor_location()),
        "rotation_roll_pitch_yaw_deg": rotation(actor.get_actor_rotation()),
        "scale": vector(actor.get_actor_scale3d()),
        "tags": sorted(str(tag) for tag in list(actor.get_editor_property("tags") or [])),
        "component": object_path(component),
        "component_class": object_path(component.get_class()),
        "mesh": object_path(component.get_editor_property("static_mesh")),
        "materials": materials,
        "visible": bool(component.get_editor_property("visible")),
        "hidden_in_game": bool(component.get_editor_property("hidden_in_game")),
        "render_in_main_pass": bool(component.get_editor_property("render_in_main_pass")),
        "cast_shadow": bool(component.get_editor_property("cast_shadow")),
        "collision_enabled": enum_name(component.get_collision_enabled()),
        "collision_profile": collision_profile(component),
    }


def semantic_snapshot(row: dict) -> dict:
    return {key: value for key, value in row.items()
            if key not in {"collision_enabled", "collision_profile"}}


def collision_is_disabled(row: dict) -> bool:
    return (row["collision_enabled"] == "NO_COLLISION"
            and row["collision_profile"] == "NoCollision")


def main() -> dict:
    require(MODE in {"APPLY", "VERIFY"},
            "SEAPLANE_WATER_COLLISION_MODE must be APPLY or VERIFY; got " + MODE)
    map_before = sha256_file(MAP_FILE)
    require(map_before is not None, "saved L_Island map is missing: " + MAP_FILE)

    level = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    require(bool(level.load_level(MAP_PATH)), "could not load " + MAP_PATH)
    actor, component = find_ocean()
    before = snapshot(actor, component)
    changed = not collision_is_disabled(before)
    save_called = False
    save_result = None

    if MODE == "VERIFY":
        require(not changed,
                "%s still collides: enabled=%s profile=%s" %
                (OCEAN_LABEL, before["collision_enabled"], before["collision_profile"]))
    elif changed:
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

    after = snapshot(*find_ocean())
    require(collision_is_disabled(after),
            "%s collision did not become NoCollision: enabled=%s profile=%s" %
            (OCEAN_LABEL, after["collision_enabled"], after["collision_profile"]))
    require(semantic_snapshot(before) == semantic_snapshot(after),
            "ocean migration changed a non-collision field")

    map_after = sha256_file(MAP_FILE)
    require(map_after is not None, "L_Island disappeared after collision migration")
    if MODE == "VERIFY" or not changed:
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
        "actor_label": OCEAN_LABEL,
        "expected_mesh": OCEAN_MESH,
        "changed": changed,
        "idempotent_noop": not changed,
        "save_called": save_called,
        "save_result": None if save_result is None else bool(save_result),
        "semantic_fields_preserved": True,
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
    unreal.log_error("WATER_COLLISION_FAIL " + str(error))
    raise
else:
    result["started_utc"] = started
    write_json(EVIDENCE_FILE, result)
    unreal.log("WATER_COLLISION_PASS mode=%s changed=%s map=%s evidence=%s" %
               (MODE, result["changed"], result["map_sha256_after"], EVIDENCE_FILE))
