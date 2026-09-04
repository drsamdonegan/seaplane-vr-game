"""Read-only L_Island boot-placement audit for P0.J1.

Run with UnrealEditor-Cmd.exe -ExecutePythonScript=<this file>. The script loads
the current map, measures world-space bounds for start/cove/pier landmarks, and
writes a deterministic JSON report without saving an Unreal package.
"""

from __future__ import annotations

import json
from pathlib import Path

import unreal


MAP_PATH = "/Game/SeaplaneVR/Maps/L_Island"
LABEL_TERMS = (
    "playerstart",
    "pier",
    "lagoon",
    "cove",
    "seaplane",
    "water",
    "ocean",
    "beach",
)


def _vector(value: unreal.Vector) -> list[float]:
    return [round(float(value.x), 3), round(float(value.y), 3), round(float(value.z), 3)]


def _rotator(value: unreal.Rotator) -> list[float]:
    return [round(float(value.roll), 3), round(float(value.pitch), 3), round(float(value.yaw), 3)]


def _object_path(value: object) -> str | None:
    if value is None:
        return None
    try:
        return str(value.get_path_name())
    except Exception:
        return str(value)


def _property(obj: object, name: str, default: object = None) -> object:
    try:
        return obj.get_editor_property(name)
    except Exception:
        return default


def _actor_record(actor: unreal.Actor) -> dict[str, object]:
    origin, extent = actor.get_actor_bounds(False)
    record: dict[str, object] = {
        "label": actor.get_actor_label(),
        "class": actor.get_class().get_path_name(),
        "location_cm": _vector(actor.get_actor_location()),
        "rotation_deg_rpy": _rotator(actor.get_actor_rotation()),
        "scale3d": _vector(actor.get_actor_scale3d()),
        "bounds_origin_cm": _vector(origin),
        "bounds_extent_cm": _vector(extent),
        "bounds_min_cm": _vector(origin - extent),
        "bounds_max_cm": _vector(origin + extent),
        "hidden_in_game": bool(_property(actor, "hidden", False)),
        "tags": sorted(str(tag) for tag in (_property(actor, "tags", []) or [])),
    }

    component_rows: list[dict[str, object]] = []
    for component in actor.get_components_by_class(unreal.StaticMeshComponent):
        mesh = _property(component, "static_mesh")
        component_rows.append(
            {
                "name": component.get_name(),
                "class": component.get_class().get_path_name(),
                "mesh": _object_path(mesh),
                "visible": bool(_property(component, "visible", False)),
                "hidden_in_game": bool(_property(component, "hidden_in_game", False)),
                "collision_enabled": str(component.get_collision_enabled()),
            }
        )
    record["static_mesh_components"] = sorted(component_rows, key=lambda row: str(row["name"]))
    return record


def main() -> None:
    level_subsystem = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    if not level_subsystem.load_level(MAP_PATH):
        raise RuntimeError(f"Could not load {MAP_PATH}")

    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    world_settings = world.get_world_settings()
    actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
    landmarks = [
        _actor_record(actor)
        for actor in actors
        if any(term in actor.get_actor_label().lower() for term in LABEL_TERMS)
        or actor.get_class().get_name() == "PlayerStart"
    ]
    landmarks.sort(key=lambda row: (str(row["label"]).lower(), str(row["class"])))

    report = {
        "schema_version": 1,
        "result": "PASS",
        "map": MAP_PATH,
        "world_to_metres": float(_property(world_settings, "world_to_meters", 0.0)),
        "world_default_game_mode": _object_path(_property(world_settings, "default_game_mode")),
        "actor_count": len(actors),
        "landmark_count": len(landmarks),
        "landmarks": landmarks,
    }
    repo_root = Path(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())).resolve().parents[1]
    output = repo_root / "gates" / "boot_scene_audit.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    unreal.log(f"P0_J1_BOOT_SCENE_AUDIT PASS landmarks={len(landmarks)} report={output}")


try:
    main()
except Exception as exc:
    unreal.log_error(f"P0_J1_BOOT_SCENE_AUDIT FAIL {exc}")
    raise
