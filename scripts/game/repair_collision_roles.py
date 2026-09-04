"""Apply the audited render/COLQ/COLV collision policy to the exact Pass-0 map.

Targets come from the immutable pre-repair collision-role audit: 109 visual components use
NoCollision, 44 actor/mesh-agreeing COLQ proxies use IslandTraversalQuery/QueryOnly, and three
actor/mesh-agreeing COLV proxies use IslandAircraftSafety/QueryAndPhysics.  No visibility,
transform, material, instance, cull, shadow, or asset property is intentionally changed.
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
MODE = os.environ.get("SEAPLANE_COLLISION_ROLE_MODE", "VERIFY").strip().upper()
MAP_PATH = "/Game/SeaplaneVR/Maps/L_Island"
EXPECTED_INPUT_MAP_SHA256 = "8ed6362de46af4976c2668f69cdedd53b57b80c8a9d72dac84c39896c06155a4"
EXPECTED_AUDIT_INVENTORY_SHA256 = "29fbe2f4b9ef75f9eb15401831fa7ffc7794df5638c716bc76e0615abd628828"
EXPECTED_COMPONENTS = 156
EXPECTED_INITIAL_VIOLATIONS = 106
EXPECTED_ROLES = {"visual": 109, "traversal_query": 44, "vehicle_safety": 3}
DESIRED = {
    "visual": ("NO_COLLISION", "NoCollision", unreal.CollisionEnabled.NO_COLLISION),
    "traversal_query": ("QUERY_ONLY", "IslandTraversalQuery", unreal.CollisionEnabled.QUERY_ONLY),
    "vehicle_safety": (
        "QUERY_AND_PHYSICS", "IslandAircraftSafety", unreal.CollisionEnabled.QUERY_AND_PHYSICS),
}

PROJECT_DIR = os.path.abspath(
    unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()))
GAME_ROOT = os.path.abspath(os.path.join(PROJECT_DIR, "..", ".."))
MAP_FILE = os.path.join(PROJECT_DIR, "Content", "SeaplaneVR", "Maps", "L_Island.umap")
SCRIPT_FILE = os.path.abspath(__file__)
AUDIT_SCRIPT = os.path.join(GAME_ROOT, "scripts", "game", "audit_collision_roles.py")
AUDIT_FILE = os.path.join(GAME_ROOT, "gates", "collision_roles_audit.json")
EVIDENCE_FILE = os.path.abspath(os.environ.get(
    "SEAPLANE_COLLISION_ROLE_EVIDENCE",
    os.path.join(GAME_ROOT, "gates", "collision_role_repair.json")))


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


def quaternion(value) -> list[float]:
    return [q(value.x), q(value.y), q(value.z), q(value.w)]


def actor_tags(actor) -> list[str]:
    return sorted(str(tag) for tag in list(actor.get_editor_property("tags") or []))


def render_eligible(actor, component) -> bool:
    return (
        bool(component.get_editor_property("visible"))
        and not bool(component.get_editor_property("hidden_in_game"))
        and bool(component.get_editor_property("render_in_main_pass"))
        and not bool(actor.get_editor_property("hidden"))
        and not bool(actor.get_editor_property("is_editor_only_actor"))
        and not bool(component.get_editor_property("is_editor_only"))
    )


def instance_transform_sha256(component) -> str | None:
    if not isinstance(component, unreal.InstancedStaticMeshComponent):
        return None
    digest = hashlib.sha256()
    for index in range(int(component.get_instance_count())):
        transform = component.get_instance_transform(index, False)
        require(transform is not None,
                "%s returned no local transform for instance %d" %
                (object_path(component), index))
        values = (
            vector(transform.get_editor_property("translation"))
            + quaternion(transform.get_editor_property("rotation"))
            + vector(transform.get_editor_property("scale3d")))
        digest.update(("\t".join("%.6f" % value for value in values) + "\n").encode("ascii"))
    return digest.hexdigest()


def custom_data_snapshot(component) -> dict | None:
    if not isinstance(component, unreal.InstancedStaticMeshComponent):
        return None
    try:
        values = [q(value) for value in list(
            component.get_editor_property("per_instance_sm_custom_data") or [])]
    except Exception as error:
        raise RuntimeError(
            "%s custom-data array is not inspectable: %s: %s" %
            (object_path(component), type(error).__name__, error)) from error
    canonical = "".join("%.6f\n" % value for value in values).encode("ascii")
    return {"count": len(values), "sha256": hashlib.sha256(canonical).hexdigest()}


def hism_snapshot(component) -> dict | None:
    if not isinstance(component, unreal.HierarchicalInstancedStaticMeshComponent):
        return None
    try:
        cull_start, cull_end = component.get_cull_distances()
    except Exception:
        cull_start = component.get_editor_property("instance_start_cull_distance")
        cull_end = component.get_editor_property("instance_end_cull_distance")
    return {
        "cull_start_cm": int(cull_start),
        "cull_end_cm": int(cull_end),
        "num_custom_data_floats": int(component.get_editor_property("num_custom_data_floats")),
        "instancing_random_seed": int(component.get_editor_property("instancing_random_seed")),
        "instance_lod_distance_scale": q(
            component.get_editor_property("instance_lod_distance_scale")),
        "instance_transform_sha256": instance_transform_sha256(component),
        "custom_data": custom_data_snapshot(component),
    }


def load_audit() -> dict:
    require(os.path.isfile(AUDIT_FILE), "pre-repair collision audit is missing: " + AUDIT_FILE)
    with open(AUDIT_FILE, encoding="utf-8") as handle:
        audit = json.load(handle)
    require(audit.get("ok") is True and audit.get("result") == "PASS",
            "pre-repair collision audit is not a successful inventory")
    require(audit.get("script", {}).get("sha256") == sha256_file(AUDIT_SCRIPT),
            "pre-repair collision audit is stale relative to its script")
    require(audit.get("map_sha256_before") == EXPECTED_INPUT_MAP_SHA256
            and audit.get("map_sha256_after") == EXPECTED_INPUT_MAP_SHA256,
            "pre-repair collision audit does not bind the expected input map")
    require(audit.get("inventory_sha256") == EXPECTED_AUDIT_INVENTORY_SHA256,
            "pre-repair collision inventory digest mismatch")
    require(int(audit.get("component_count", 0)) == EXPECTED_COMPONENTS,
            "pre-repair collision component count mismatch")
    require(audit.get("counts_by_role") == EXPECTED_ROLES,
            "pre-repair role partition mismatch")
    require(int(audit.get("policy_violation_count", -1)) == EXPECTED_INITIAL_VIOLATIONS,
            "pre-repair violation count mismatch")
    require(int(audit.get("unclassified_collider_count", -1)) == 0,
            "pre-repair audit contains unclassified colliders")
    rows = list(audit.get("components") or [])
    require(len(rows) == EXPECTED_COMPONENTS, "pre-repair audit component table is incomplete")
    paths = [row.get("component_path") for row in rows]
    require(all(paths) and len(set(paths)) == EXPECTED_COMPONENTS,
            "pre-repair audit component paths are missing or duplicated")
    require(sum(not bool(row.get("is_hism")) for row in rows) == 107,
            "expected the exact 107 StaticMeshActor component partition")
    require(sum(row.get("role") == "visual" and not bool(row.get("is_hism")) for row in rows) == 60,
            "expected 60 non-HISM visual components")
    proxies = [row for row in rows if row.get("role") != "visual"]
    require(all(
        row.get("role_basis") in {
            "legacy_colq_actor_mesh_agree", "legacy_colv_actor_mesh_agree",
            "generated_tag_and_colq_names", "generated_tag_and_colv_names",
        }
        and not row.get("visible") and row.get("hidden_in_game")
        and not row.get("render_in_main_pass") and not row.get("cast_shadow")
        and not row.get("render_eligible")
        for row in proxies),
        "proxy actor/mesh role agreement or hidden-render flags are invalid")
    for row in rows:
        desired = DESIRED.get(row.get("role"))
        require(desired is not None, "audit contains unsupported role: %r" % row.get("role"))
        require(row.get("expected_collision_enabled") == desired[0]
                and row.get("expected_collision_profile") == desired[1],
                "audit expected collision does not match the engineering contract")
    return audit


def live_components() -> dict[str, tuple[object, object]]:
    actors = list(unreal.get_editor_subsystem(
        unreal.EditorActorSubsystem).get_all_level_actors() or [])
    pairs = {}
    for actor in actors:
        for component in list(actor.get_components_by_class(unreal.StaticMeshComponent) or []):
            path = object_path(component)
            require(path not in pairs, "duplicate live component path: " + str(path))
            pairs[path] = (actor, component)
    require(len(pairs) == EXPECTED_COMPONENTS,
            "expected %d live StaticMeshComponents; found %d" %
            (EXPECTED_COMPONENTS, len(pairs)))
    return pairs


def snapshot(actor, component, manifest: dict) -> dict:
    mesh = component.get_editor_property("static_mesh")
    is_ism = isinstance(component, unreal.InstancedStaticMeshComponent)
    return {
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
        "mobility": str(component.get_editor_property("mobility")),
        "mesh": object_path(mesh),
        "materials": [object_path(material) for material in list(component.get_materials() or [])],
        "is_hism": isinstance(component, unreal.HierarchicalInstancedStaticMeshComponent),
        "instance_count": int(component.get_instance_count()) if is_ism else None,
        "hism": hism_snapshot(component),
        "visible": bool(component.get_editor_property("visible")),
        "hidden_in_game": bool(component.get_editor_property("hidden_in_game")),
        "render_in_main_pass": bool(component.get_editor_property("render_in_main_pass")),
        "cast_shadow": bool(component.get_editor_property("cast_shadow")),
        "render_eligible": render_eligible(actor, component),
        "simulate_physics": bool(component.is_simulating_physics()),
        "role": manifest["role"],
        "role_basis": manifest["role_basis"],
        "expected_collision_enabled": manifest["expected_collision_enabled"],
        "expected_collision_profile": manifest["expected_collision_profile"],
        "collision": {
            "enabled": enum_name(component.get_collision_enabled()),
            "profile": collision_profile(component),
            "object_type": collision_object_type(component),
        },
    }


AUDIT_IDENTITY_KEYS = (
    "actor_label", "actor_name", "actor_path", "actor_class", "actor_tags", "actor_hidden",
    "actor_location_cm", "actor_rotation_roll_pitch_yaw_deg", "actor_scale",
    "component_name", "component_path", "component_class", "component_tags",
    "relative_location_cm", "relative_rotation_roll_pitch_yaw_deg", "relative_scale",
    "mesh", "materials", "is_hism", "instance_count", "visible", "hidden_in_game",
    "render_in_main_pass", "cast_shadow", "render_eligible",
)


def validate_live_identity(snapshot_row: dict, audit_row: dict) -> None:
    mismatches = {
        key: {"audit": audit_row.get(key), "live": snapshot_row.get(key)}
        for key in AUDIT_IDENTITY_KEYS if audit_row.get(key) != snapshot_row.get(key)
    }
    require(not mismatches,
            "%s no longer matches the audited identity: %s" %
            (snapshot_row["component_path"], json.dumps(mismatches, sort_keys=True)))


def semantic_snapshot(rows: list[dict]) -> list[dict]:
    return [{key: value for key, value in row.items() if key != "collision"} for row in rows]


def semantic_sha256(rows: list[dict]) -> str:
    canonical = json.dumps(
        semantic_snapshot(rows), sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def policy_ok(row: dict) -> bool:
    desired = DESIRED[row["role"]]
    return (row["collision"]["enabled"], row["collision"]["profile"]) == desired[:2]


def main() -> dict:
    require(MODE in {"APPLY", "VERIFY"},
            "SEAPLANE_COLLISION_ROLE_MODE must be APPLY or VERIFY; got " + MODE)
    audit = load_audit()
    map_before = sha256_file(MAP_FILE)
    require(map_before is not None, "saved L_Island is missing: " + MAP_FILE)
    level = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    require(bool(level.load_level(MAP_PATH)), "could not load " + MAP_PATH)

    pairs = live_components()
    audit_rows = sorted(audit["components"], key=lambda row: row["component_path"])
    require(set(pairs) == {row["component_path"] for row in audit_rows},
            "live component paths no longer match the pre-repair audit")
    before = []
    for manifest in audit_rows:
        actor, component = pairs[manifest["component_path"]]
        row = snapshot(actor, component, manifest)
        validate_live_identity(row, manifest)
        if map_before == EXPECTED_INPUT_MAP_SHA256:
            require(row["collision"]["enabled"] == manifest["collision_enabled"]
                    and row["collision"]["profile"] == manifest["collision_profile"],
                    "%s collision no longer matches the audited input" % row["component_path"])
        before.append(row)
    semantic_sha256_before = semantic_sha256(before)
    changed_paths = [row["component_path"] for row in before if not policy_ok(row)]
    changed_by_role = Counter(row["role"] for row in before if not policy_ok(row))
    save_called = False
    save_result = None

    if MODE == "VERIFY":
        require(not changed_paths,
                "%d components still violate collision roles" % len(changed_paths))
    elif changed_paths:
        before_by_path = {row["component_path"]: row for row in before}
        for manifest in audit_rows:
            path = manifest["component_path"]
            row = before_by_path[path]
            if policy_ok(row):
                continue
            actor, component = pairs[path]
            desired = DESIRED[row["role"]]
            actor.modify()
            component.modify()
            component.set_collision_profile_name(unreal.Name(desired[1]))
            component.set_collision_enabled(desired[2])
        save_called = True
        world = unreal.get_editor_subsystem(
            unreal.UnrealEditorSubsystem).get_editor_world()
        require(world is not None, "loaded editor world is unavailable")
        save_result = unreal.EditorLoadingAndSavingUtils.save_map(world, MAP_PATH)
        require(bool(save_result), "explicit SaveMap failed for " + MAP_PATH)

    after_pairs = live_components()
    require(set(after_pairs) == set(pairs), "component paths changed during role migration")
    after = []
    for manifest in audit_rows:
        actor, component = after_pairs[manifest["component_path"]]
        row = snapshot(actor, component, manifest)
        validate_live_identity(row, manifest)
        after.append(row)
    require(all(policy_ok(row) for row in after),
            "one or more collision components did not reach their documented role")
    require(semantic_snapshot(before) == semantic_snapshot(after),
            "collision-role migration changed a non-collision field")
    semantic_sha256_after = semantic_sha256(after)
    require(semantic_sha256_before == semantic_sha256_after,
            "collision-role semantic digest changed in process")

    map_after = sha256_file(MAP_FILE)
    require(map_after is not None, "L_Island disappeared after role migration")
    if MODE == "VERIFY" or not changed_paths:
        require(map_before == map_after,
                "%s mode changed L_Island unexpectedly: %s -> %s" %
                (MODE, map_before, map_after))
    else:
        require(map_before != map_after,
                "collision roles changed in memory but the saved map hash did not change")

    return {
        "schema_version": SCHEMA_VERSION,
        "result": "PASS",
        "ok": True,
        "mode": MODE,
        "map": MAP_PATH,
        "map_file": MAP_FILE,
        "map_sha256_before": map_before,
        "map_sha256_after": map_after,
        "audit": {
            "path": AUDIT_FILE,
            "sha256": sha256_file(AUDIT_FILE),
            "script_path": AUDIT_SCRIPT,
            "script_sha256": sha256_file(AUDIT_SCRIPT),
            "inventory_sha256": audit["inventory_sha256"],
        },
        "expected_component_count": EXPECTED_COMPONENTS,
        "counts_by_role": dict(sorted(Counter(row["role"] for row in after).items())),
        "changed": bool(changed_paths),
        "changed_component_count": len(changed_paths),
        "changed_by_role": dict(sorted(changed_by_role.items())),
        "changed_component_paths": changed_paths,
        "idempotent_noop": not changed_paths,
        "save_called": save_called,
        "save_result": None if save_result is None else bool(save_result),
        "all_roles_satisfied": True,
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
    unreal.log_error("COLLISION_ROLE_REPAIR_FAIL " + str(error))
    raise
else:
    result["started_utc"] = started
    write_json(EVIDENCE_FILE, result)
    unreal.log("COLLISION_ROLE_REPAIR_PASS mode=%s changed=%s components=%d map=%s evidence=%s" %
               (MODE, result["changed"], result["changed_component_count"],
                result["map_sha256_after"], EVIDENCE_FILE))
