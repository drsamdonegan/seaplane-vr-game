"""Pure deterministic placement plan for a separate playable-world candidate map.

No Unreal import, map edit, material authoring or runtime acceptance occurs here.
"""
from __future__ import annotations
import argparse
from collections import Counter
import itertools
import math
from pathlib import Path
import navigation_import_profile as C

SOURCE_MAP = "/Game/SeaplaneVR/Maps/L_Island"
DESTINATION_MAP = "/Game/SeaplaneVR/Maps/L_IslandJourney_V1"
BOARDING_SHA = "eaa86b9dbcd8765bc68b90d6f83e28e8c328b37dccd105110098c444b1c41d46"
STOW = [[0, 0, -1], [0, 1, 0], [1, 0, 0]]
IDENTITY = [[1, 0, 0], [0, 1, 0], [0, 0, 1]]
GANGWAY_COMPONENTS = {
    "SM_NAV_Dock_Crossarm": "CrossarmRender", "COLQ_SM_NAV_Dock_Crossarm": "CrossarmQuery",
    "COLV_SM_NAV_Dock_Crossarm": "CrossarmVehicle", "SM_NAV_Dock_BoardingStep_Proposed": "BoardingStepRender",
    "COLQ_SM_NAV_Dock_BoardingStep_Proposed": "BoardingStepQuery", "COLV_SM_NAV_Dock_BoardingStep_Proposed": "BoardingStepVehicle",
}
MATERIALS = {
    "MAT_Limestone_Layered": "/Game/SeaplaneVR/Environment/Materials/MI_Rock_Island.MI_Rock_Island",
    "MAT_Sand_Seabed": "/Game/SeaplaneVR/Environment/Materials/MI_Sand_Island.MI_Sand_Island",
    "MAT_Dock_Wood": None,  # Root must select/author a reviewed dock material through MCP.
}


def transform_point(point, matrix, translation):
    return [sum(matrix[i][j] * point[j] for j in range(3)) + translation[i] for i in range(3)]


def transformed_bounds(bounds, matrix, translation):
    corners = [transform_point(p, matrix, translation) for p in itertools.product(*zip(*bounds))]
    return [[min(p[i] for p in corners) for i in range(3)], [max(p[i] for p in corners) for i in range(3)]]


def build(profile, runtime, boarding):
    C.require(len(profile["assets"]) == 107 and profile["destination"] == C.DESTINATION, "fixed107 profile required")
    C.require(runtime["world_profile_id"] == C.PROFILE_ID and runtime["candidate_revision"] == "uv2-normalfix2", "wrong runtime source")
    C.require(boarding["berth"]["navigation_profile"]["sha256"] == profile["bundle_profile_sha256"], "boarding uses another world")
    gangway = runtime["gangway"]
    C.require(gangway == boarding["berth"]["gangway"] and gangway["mesh_vertices_are_hinge_local"]
              and gangway["placement_apply_once"], "boarding/gangway source mismatch")
    C.require(gangway["stow_local_rotation_column_vector_unreal"] == STOW, "unreviewed stow rotation")
    pivot = gangway["pivot_unreal_cm"]
    moving = sorted(prefix + name for name in gangway["render_meshes"] for prefix in ("", "COLQ_", "COLV_"))
    C.require(len(moving) == 6 and set(moving) <= set(profile["assets"]), "six authored gangway meshes required")
    C.require(set(moving) == set(GANGWAY_COMPONENTS), "native gangway component inventory differs")
    static, components = [], []
    for name, asset in sorted(profile["assets"].items()):
        is_moving = name in moving
        C.require(asset["moving_with_gangway"] is is_moving, "moving role differs: " + name)
        C.require(asset["placement_unreal_cm"] == (pivot if is_moving else [0, 0, 0]), "unexpected source placement")
        slots = asset["material_slots"]
        C.require(all(slot in MATERIALS for slot in slots), "unknown material role")
        row = {"mesh": name, "asset": C.DESTINATION + "/" + name, "role": asset["role"],
            "component_tag": "navruntime-part:" + name, "relative_location_cm": [0, 0, 0],
            "relative_rotation_matrix": IDENTITY, "scale": [1, 1, 1],
            "collision": asset["collision_contract"], "material_bindings": {slot: MATERIALS[slot] for slot in slots},
            "mobility": "Movable" if is_moving else "Static", "lod_count": len(asset["lods"]),
            "board_world_bounds_cm": transformed_bounds(asset["lods"][0]["bounds_unreal_cm"], IDENTITY, pivot if is_moving else [0, 0, 0])}
        if is_moving:
            row.update(native_component=GANGWAY_COMPONENTS[name], attach_parent="MovingRoot")
            row["stow_world_bounds_cm"] = transformed_bounds(asset["lods"][0]["bounds_unreal_cm"], STOW, pivot)
            components.append(row)
        else:
            row.update(actor_tag="navruntime:asset:" + name, actor_class="/Script/Engine.StaticMeshActor",
                       world_location_cm=[0, 0, 0], world_rotation_matrix=IDENTITY)
            static.append(row)
    C.require(len(static) == 101 and len(components) == 6, "actor partition differs")
    C.require(dict(Counter(row["role"] for row in static + components)) == C.COUNTS, "role count differs")
    # Physical consequence of the pinned matrix: the outer deck retracts UP, not below water.
    C.require(transform_point([510, 0, 0], STOW, pivot) == [pivot[0], pivot[1], pivot[2] + 510], "stow direction differs")
    spawn = runtime["markers"]["beach_spawn"]
    halfheight = boarding["clearance"]["standing_capsule_halfheight_cm"]
    center = list(spawn["position_unreal_cm"])
    center[2] += halfheight
    waypoints = runtime["shore_route"]["waypoints_source_m"]
    length = sum(math.dist(a, b) for a, b in zip(waypoints, waypoints[1:]))
    return {"schema": "navigation-scene-source-candidate-v1", "status": "SOURCE_PLACEMENT_PLAN_ONLY",
        "acceptance_eligible": False, "source_map": SOURCE_MAP, "candidate_map": DESTINATION_MAP,
        "default_map_change": False, "static_actors": static,
        "gangway_actor": {"actor_tag": "navruntime:gangway", "class": "/Script/SeaplaneVR.SeaplaneGangway",
            "root_component": "HingeRoot", "moving_root": "MovingRoot",
            "bidirectional_binding": {"gangway.Aircraft": "JourneyAircraft", "aircraft.Gangway": "GangwayActor"},
            "world_location_cm": pivot, "world_rotation_matrix": IDENTITY, "scale": [1, 1, 1],
            "components": components, "board_rotation_matrix": IDENTITY, "stow_rotation_matrix": STOW,
            "release_requires_runtime_stow_and_empty_readback": True,
            "editor_boolean_cannot_authorize_release": True},
        "expected_counts": {"static_actors": 101, "gangway_actors": 1, "mesh_components": 107,
                            "render": 36, "traversal_query": 36, "aircraft_safety": 35},
        "material_roles": MATERIALS,
        "shore_spawn": {"floor_marker_cm": spawn["position_unreal_cm"], "capsule_center_cm": center,
                        "capsule_halfheight_cm": halfheight, "yaw_deg": spawn["heading_unreal_yaw_deg"],
                        "actual_floor_and_capsule_sweep_required": True},
        "shore_route": {**runtime["shore_route"], "polyline_length_m": length},
        "aircraft": {"world_pose": boarding["aircraft_pose"], "anchors": boarding["anchors"],
                     "reuse_reviewed_visual_traversal_and_mooring_receipts": True,
                     "start_moored": True, "gangway_start": "BOARD", "release_initially_blocked": True},
        "departure_lane": runtime["lane"],
        "preservation": {"source_map_bytes_unchanged": True, "clone_before_actor_changes": True,
            "retirement_requires_exact_audited_actor_paths_meshes_and_tags": True,
            "expected_old_tag_counts": {"gen:sector": 22, "gen:prop": 26, "gen:colq": 44, "gen:colv": 3, "gen:veg": 41},
            "retired_actor_total": 136, "preserve_tag_counts": {"gen:sea": 2},
            "preserve_unselected_actors_material_assets_and_package_hashes": True,
            "forbid_old_build_island_cleanup_or_build": True},
        "unresolved": ["Compile B gangway source, bind class/components and verify actual occupancy/sweep/STOW interlock",
            "Full107 current saved-package receipt collection before scene mutation",
            "Current L_Island exact136 retirement snapshot plus protected actor/material/sky/water snapshot",
            "Root-selected dock wood material and native material slot readback; no Bark fallback",
            "Source foliage relocation/rescatter on reshaped terrain at unchanged physical prototype scales",
            "Live beach floor/capsule, entire shore path, collision roles and departure/return checks",
            "Lower-LOD overlaps, lighting bake quality, graphics/performance and PSVR2 acceptance"]}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    for name in ("bundle", "profile", "boarding-profile", "output"):
        parser.add_argument("--" + name, required=True, type=Path)
    args = parser.parse_args()
    C.require(not args.output.exists(), "preserve existing plan")
    profile = C.load(args.profile)
    C.validate(args.bundle, profile)
    runtime_path = args.bundle / "runtime-profile.json"
    C.require(C.sha(args.boarding_profile) == BOARDING_SHA, "wrong frozen boarding source")
    result = build(profile, C.load(runtime_path), C.load(args.boarding_profile))
    result["source_sha256"] = {str(p.resolve()): C.sha(p) for p in
        (Path(__file__), Path(C.__file__), args.profile, runtime_path, args.boarding_profile)}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_bytes(C.encoded(result))
    print(C.encoded({"status": result["status"], "expected_counts": result["expected_counts"],
                    "shore_path_m": result["shore_route"]["polyline_length_m"]}).decode())
