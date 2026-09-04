"""Read-only collision-role inventory for the exact saved L_Island map.

The runtime contract separates visual StaticMesh/HISM components from hidden COLQ traversal
queries and smooth COLV aircraft-safety bodies.  This audit inventories every static-mesh
component, maps runtime object names back to editor labels, derives only evidence-backed role
hints, and reports policy violations without changing or saving any package.
"""
from __future__ import annotations

import datetime
import hashlib
import json
import os
import traceback
from collections import Counter

import unreal


SCHEMA_VERSION = 1
MAP_PATH = "/Game/SeaplaneVR/Maps/L_Island"
PROJECT_DIR = os.path.abspath(
    unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()))
GAME_ROOT = os.path.abspath(os.path.join(PROJECT_DIR, "..", ".."))
MAP_FILE = os.path.join(PROJECT_DIR, "Content", "SeaplaneVR", "Maps", "L_Island.umap")
SCRIPT_FILE = os.path.abspath(__file__)
EVIDENCE_FILE = os.path.abspath(os.environ.get(
    "SEAPLANE_COLLISION_AUDIT_EVIDENCE",
    os.path.join(GAME_ROOT, "gates", "collision_roles_audit.json")))

GENERATED_ROLES = {
    "gen:colq": "traversal_query",
    "gen:colv": "vehicle_safety",
    "gen:sector": "visual",
    "gen:prop": "visual",
    "gen:sea": "visual",
    "gen:veg": "visual",
}
LEGACY_EXACT_VISUAL_LABELS = {
    "A_Island_T3_Reference_UV",
    "T3_Reference_Island",
    "T3_Reference_Seabed",
    "A_Island_Ocean",
    "A_Island_DeepPlane",
    "A_T3_SurfBand",
}
LEGACY_VISUAL_LABEL_PREFIXES = (
    "A_Island_Sectors_SM_Island_",
    "Veg_Cliff_",
    "Veg_Plateau_",
    "Canopy_Fill_",
    "VegHISM_",
    "ZZZ_HISM_Probe",
    "ZZZPROBE_",
)
LEGACY_VISUAL_ASSET_ROOTS = (
    "/Game/Generated/UnityIsland/",
    "/Game/Generated/Island/Geometry/",
)
LEGACY_VISUAL_MESH_PREFIXES = (
    "Island_Sectors_",
    "Lagoon_Props_",
    "Foliage_Sources_",
    "SM_Island_T3",
    "SM_Seabed_T3",
    "SM_T3_PebbleBeach_Crescent",
    "SM_T3_LagoonJetty",
    "SM_T3_SurfBand",
)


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


def collision_object_type(component) -> str:
    try:
        return str(component.get_collision_object_type())
    except Exception:
        return str(component.get_editor_property("collision_object_type"))


def q(value: float) -> float:
    rounded = round(float(value), 6)
    return 0.0 if rounded == -0.0 else rounded


def vector(value) -> list[float]:
    return [q(value.x), q(value.y), q(value.z)]


def rotation(value) -> list[float]:
    return [q(value.roll), q(value.pitch), q(value.yaw)]


def dirty_content_packages() -> list[str]:
    return sorted(str(package.get_path_name()) for package in
                  unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages())


def actor_tags(actor) -> list[str]:
    return sorted(str(tag) for tag in list(actor.get_editor_property("tags") or []))


def mesh_name(path: str | None) -> str:
    return path.rsplit("/", 1)[-1].split(".", 1)[0] if path else ""


def has_collision_token(value: str, token: str) -> bool:
    return token in value


def render_eligible(actor, component) -> bool:
    return (
        bool(component.get_editor_property("visible"))
        and not bool(component.get_editor_property("hidden_in_game"))
        and bool(component.get_editor_property("render_in_main_pass"))
        and not bool(actor.get_editor_property("hidden"))
        and not bool(actor.get_editor_property("is_editor_only_actor"))
        and not bool(component.get_editor_property("is_editor_only"))
    )


def role_hint(actor, component, mesh_path: str | None) -> tuple[str, str]:
    label = str(actor.get_actor_label())
    tags = actor_tags(actor)
    generated = [tag for tag in tags if tag.startswith("gen:")]
    recognized = [(tag, GENERATED_ROLES[tag]) for tag in generated if tag in GENERATED_ROLES]
    name = mesh_name(mesh_path)
    actor_colq = has_collision_token(label, "COLQ_")
    actor_colv = has_collision_token(label, "COLV_")
    mesh_colq = has_collision_token(name, "COLQ_")
    mesh_colv = has_collision_token(name, "COLV_")
    if len(recognized) == 1:
        tag, role = recognized[0]
        if role == "traversal_query" and actor_colq and mesh_colq and not (actor_colv or mesh_colv):
            return role, "generated_tag_and_colq_names"
        if role == "vehicle_safety" and actor_colv and mesh_colv and not (actor_colq or mesh_colq):
            return role, "generated_tag_and_colv_names"
        if role == "visual" and not (actor_colq or actor_colv or mesh_colq or mesh_colv):
            return role, "generated_visual_tag_and_names"
        return "unclassified", "generated_tag_name_role_mismatch"
    if actor_colq and mesh_colq and not (actor_colv or mesh_colv):
        return "traversal_query", "legacy_colq_actor_mesh_agree"
    if actor_colv and mesh_colv and not (actor_colq or mesh_colq):
        return "vehicle_safety", "legacy_colv_actor_mesh_agree"
    if actor_colq or actor_colv or mesh_colq or mesh_colv:
        return "unclassified", "legacy_proxy_actor_mesh_mismatch"
    if isinstance(component, unreal.HierarchicalInstancedStaticMeshComponent):
        return "visual", "hism_visual"
    if render_eligible(actor, component):
        return "visual", "render_eligible_static_mesh"
    if (label in LEGACY_EXACT_VISUAL_LABELS
            or label.startswith(LEGACY_VISUAL_LABEL_PREFIXES)
            or any((mesh_path or "").startswith(root) for root in LEGACY_VISUAL_ASSET_ROOTS)
            or name.startswith(LEGACY_VISUAL_MESH_PREFIXES)):
        return "visual", "legacy_visual_allowlist"
    return "unclassified", "no_explicit_role_evidence"


def body_setup_snapshot(mesh) -> dict | None:
    if mesh is None:
        return None
    try:
        body = mesh.get_editor_property("body_setup")
    except Exception:
        body = None
    if body is None:
        return {"present": False}
    result = {
        "present": True,
        "collision_trace_flag": str(body.get_editor_property("collision_trace_flag")),
    }
    try:
        geometry = body.get_editor_property("agg_geom")
        result["simple_shapes"] = {
            "boxes": len(list(geometry.get_editor_property("box_elems") or [])),
            "capsules": len(list(geometry.get_editor_property("sphyl_elems") or [])),
            "convex": len(list(geometry.get_editor_property("convex_elems") or [])),
            "spheres": len(list(geometry.get_editor_property("sphere_elems") or [])),
        }
    except Exception as error:
        result["simple_shapes_error"] = "%s: %s" % (type(error).__name__, error)
    return result


def expected_collision(role: str) -> tuple[str, str] | None:
    if role == "visual":
        return "NO_COLLISION", "NoCollision"
    if role == "traversal_query":
        return "QUERY_ONLY", "IslandTraversalQuery"
    if role == "vehicle_safety":
        return "QUERY_AND_PHYSICS", "IslandAircraftSafety"
    return None


def component_snapshot(actor, component) -> dict:
    mesh = component.get_editor_property("static_mesh")
    mesh_path = object_path(mesh)
    role, basis = role_hint(actor, component, mesh_path)
    enabled = enum_name(component.get_collision_enabled())
    profile = collision_profile(component)
    expected = expected_collision(role)
    row = {
        "actor_label": str(actor.get_actor_label()),
        "actor_name": str(actor.get_name()),
        "actor_path": object_path(actor),
        "actor_class": object_path(actor.get_class()),
        "actor_tags": actor_tags(actor),
        "actor_hidden": bool(actor.get_editor_property("hidden")),
        "actor_location_cm": vector(actor.get_actor_location()),
        "actor_rotation_roll_pitch_yaw_deg": rotation(actor.get_actor_rotation()),
        "actor_scale": vector(actor.get_actor_scale3d()),
        "component_name": str(component.get_name()),
        "component_path": object_path(component),
        "component_class": object_path(component.get_class()),
        "component_tags": sorted(str(tag) for tag in list(
            component.get_editor_property("component_tags") or [])),
        "relative_location_cm": vector(component.get_editor_property("relative_location")),
        "relative_rotation_roll_pitch_yaw_deg": rotation(
            component.get_editor_property("relative_rotation")),
        "relative_scale": vector(component.get_editor_property("relative_scale3d")),
        "mesh": mesh_path,
        "materials": [object_path(material) for material in list(component.get_materials() or [])],
        "is_hism": isinstance(component, unreal.HierarchicalInstancedStaticMeshComponent),
        "instance_count": (int(component.get_instance_count())
                           if isinstance(component, unreal.InstancedStaticMeshComponent) else None),
        "visible": bool(component.get_editor_property("visible")),
        "hidden_in_game": bool(component.get_editor_property("hidden_in_game")),
        "render_in_main_pass": bool(component.get_editor_property("render_in_main_pass")),
        "cast_shadow": bool(component.get_editor_property("cast_shadow")),
        "render_eligible": render_eligible(actor, component),
        "simulate_physics": bool(component.is_simulating_physics()),
        "collision_enabled": enabled,
        "collision_profile": profile,
        "collision_object_type": collision_object_type(component),
        "role": role,
        "role_basis": basis,
        "expected_collision_enabled": expected[0] if expected else None,
        "expected_collision_profile": expected[1] if expected else None,
        "policy_ok": expected is not None and (enabled, profile) == expected,
        "body_setup": body_setup_snapshot(mesh),
    }
    return row


def main() -> dict:
    map_before = sha256_file(MAP_FILE)
    require(map_before is not None, "saved L_Island is missing: " + MAP_FILE)
    dirty_before = dirty_content_packages()
    level = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    require(bool(level.load_level(MAP_PATH)), "could not load " + MAP_PATH)
    actors = list(unreal.get_editor_subsystem(
        unreal.EditorActorSubsystem).get_all_level_actors() or [])
    rows = []
    for actor in actors:
        for component in list(actor.get_components_by_class(unreal.StaticMeshComponent) or []):
            rows.append(component_snapshot(actor, component))
    rows.sort(key=lambda row: (row["actor_label"], row["actor_name"], row["component_path"]))
    require(rows, "L_Island contains no StaticMeshComponents")
    map_after = sha256_file(MAP_FILE)
    dirty_after = dirty_content_packages()
    require(map_before == map_after, "read-only collision audit changed L_Island on disk")
    require(dirty_before == dirty_after,
            "read-only collision audit changed dirty-package state: %s -> %s" %
            (dirty_before, dirty_after))
    canonical = json.dumps(rows, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    violations = [row for row in rows if row["role"] != "unclassified" and not row["policy_ok"]]
    unclassified_colliders = [row for row in rows
                              if row["role"] == "unclassified"
                              and row["collision_enabled"] != "NO_COLLISION"]
    return {
        "schema_version": SCHEMA_VERSION,
        "result": "PASS",
        "ok": True,
        "map": MAP_PATH,
        "map_file": MAP_FILE,
        "map_sha256_before": map_before,
        "map_sha256_after": map_after,
        "script": {"path": SCRIPT_FILE, "sha256": sha256_file(SCRIPT_FILE)},
        "actor_count": len(actors),
        "component_count": len(rows),
        "inventory_sha256": hashlib.sha256(canonical.encode("utf-8")).hexdigest(),
        "counts_by_role": dict(sorted(Counter(row["role"] for row in rows).items())),
        "counts_by_collision_enabled": dict(sorted(
            Counter(row["collision_enabled"] for row in rows).items())),
        "policy_ok": not violations and not unclassified_colliders,
        "policy_violation_count": len(violations),
        "unclassified_collider_count": len(unclassified_colliders),
        "violations": violations,
        "unclassified_colliders": unclassified_colliders,
        "components": rows,
        "dirty_content_packages_before": dirty_before,
        "dirty_content_packages_after": dirty_after,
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
        "started_utc": started,
        "completed_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "map_file": MAP_FILE,
        "map_sha256": sha256_file(MAP_FILE),
        "script": {"path": SCRIPT_FILE, "sha256": sha256_file(SCRIPT_FILE)},
        "error": str(error),
        "traceback": traceback.format_exc(),
    }
    write_json(EVIDENCE_FILE, result)
    unreal.log_error("COLLISION_ROLE_AUDIT_FAIL " + str(error))
    raise
else:
    result["started_utc"] = started
    write_json(EVIDENCE_FILE, result)
    unreal.log("COLLISION_ROLE_AUDIT_PASS components=%d violations=%d unclassified_colliders=%d evidence=%s" %
               (result["component_count"], result["policy_violation_count"],
                result["unclassified_collider_count"], EVIDENCE_FILE))
