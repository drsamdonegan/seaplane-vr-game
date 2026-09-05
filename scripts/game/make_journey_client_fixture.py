"""Fixed MCP entrypoint for a separately authored, boarding-only client fixture.

No frozen integration profile exists yet. Missing profile/clearance/import evidence fails
before asset or level mutation. APPLY creates the dedicated map once; subsequent calls
audit it. Never creates an explorer in the editor: the production game mode owns spawning.
"""
from pathlib import Path
import hashlib
import importlib.util
import json
import math
import os
import runpy
import traceback
import unreal

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
MAP = "/Game/SeaplaneVR/Maps/L_JourneyClientFixture"
BLUEPRINT = "/Game/SeaplaneVR/Fixtures/Journey/BP_S21_JourneyFixture"
HULL = "/Game/SeaplaneVR/Aircraft/Journey/SM_S21_JourneyHull"
DATA = "/Game/SeaplaneVR/Fixtures/Journey/DA_JourneyFixtureAircraft"
INPUT = "/Game/SeaplaneVR/Input/Journey/DA_JourneyInput"
PROFILE = Path(os.environ.get("SEAPLANE_JOURNEY_FIXTURE_PROFILE", ROOT / "artifacts/aircraft/journey-fixture-profile.json"))
MODE = os.environ.get("SEAPLANE_JOURNEY_FIXTURE_MODE", "AUDIT").upper()
EVIDENCE = Path(os.environ.get("SEAPLANE_JOURNEY_FIXTURE_EVIDENCE", ROOT / "gates/journey_fixture.json"))
ANCHORS = ("seat_base_in_physics", "seat_eye_in_physics", "approach_in_physics", "exit_left_in_physics",
           "exit_right_in_physics", "stick_grip_in_physics", "throttle_grip_in_physics")
SCALARS = ("mass_kg", "wing_area_m2", "wing_span_m", "wing_chord_m", "air_density", "cl_alpha_per_rad",
           "cl_max", "cl0", "cd0", "induced_k", "cy_beta", "cm0", "cm_alpha", "cm_q", "cm_delta_e",
           "cl_beta", "cl_p", "cl_delta_a", "cn_beta", "cn_r", "cn_delta_r", "pitch_torque_sign",
           "roll_torque_sign", "yaw_torque_sign", "thrust_max_n", "thrust_falloff", "thrust_v_ref_mps",
           "prop_rpm_max", "water_density", "planing_wetting_depth_m", "planing_skin_friction_cd",
           "water_lateral_drag_multiplier", "water_reference_volume_m3", "probe_damping_ns_per_m",
           "water_linear_drag_ns_per_m", "water_quad_drag_cd_a", "max_probe_force_n", "max_control_deflection_deg")


def require(value, message):
    if not value:
        raise RuntimeError(message)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def package_file(package):
    require(package.startswith("/Game/") and "." not in package and ".." not in package, "Expected /Game package path")
    return ROOT / "unreal/SeaplaneVR/Content" / (package[6:] + (".umap" if package == MAP else ".uasset"))


def xyz(value):
    return [float(value.x), float(value.y), float(value.z)]


def pose(value):
    require(set(value) == {"location_cm", "rotation_deg"}, "Pose must be rigid centimetres/pitch-yaw-roll")
    require(all(isinstance(v, (int, float)) and math.isfinite(v) for key in value for v in value[key])
            and len(value["location_cm"]) == len(value["rotation_deg"]) == 3, "Invalid pose")
    return unreal.Transform(location=unreal.Vector(*value["location_cm"]),
                            rotation=unreal.Rotator(*value["rotation_deg"]), scale=unreal.Vector(1, 1, 1))


def pose_readback(transform):
    rotation = transform.rotation.rotator()
    return {"location_cm": xyz(transform.translation), "rotation_deg": [rotation.pitch, rotation.yaw, rotation.roll],
            "scale": xyz(transform.scale3d)}


def require_pose(transform, expected, description):
    # Quaternions avoid Euler wrapping at +/-180 degrees.
    target = pose(expected)
    require(max(abs(a-b) for a, b in zip(xyz(transform.translation), expected["location_cm"])) < 0.01,
            description + " location differs")
    actual_q, expected_q = transform.rotation, target.rotation
    dot = abs(actual_q.x*expected_q.x + actual_q.y*expected_q.y + actual_q.z*expected_q.z + actual_q.w*expected_q.w)
    require(abs(dot - 1) < 1e-6 and max(abs(v-1) for v in xyz(transform.scale3d)) < 1e-6,
            description + " rotation/scale differs")


def defaults_snapshot(asset):
    result = {name: float(asset.get_editor_property(name)) for name in SCALARS}
    require(all(math.isfinite(v) for v in result.values()), "Nonfinite aircraft defaults")
    result["hull_half_extent_m"] = xyz(asset.get_editor_property("hull_half_extent_m"))
    result["water_panels"] = [{"offset_m": xyz(row.get_editor_property("offset_m")),
        **{key: float(row.get_editor_property(key)) for key in ("volume_m3", "height_m", "area_m2")},
        "planing": bool(row.get_editor_property("planing"))} for row in asset.get_editor_property("water_panels")]
    result["planing_lift_curve"] = [[float(v.x), float(v.y)] for v in asset.get_editor_property("planing_lift_curve")]
    return result


def load_asset(package, cls, frozen):
    require(package in frozen, "Asset missing frozen package hash: " + package)
    require(package_file(package).is_file() and sha(package_file(package)) == frozen[package], "Frozen asset changed: " + package)
    asset = unreal.load_asset(package)
    require(isinstance(asset, cls), "Missing/wrong asset class: " + package)
    return asset


def readback_helpers():
    spec = importlib.util.spec_from_file_location("journey_fixture_l1_readback", HERE / "import_s21_l1.py")
    importer = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(importer)
    return importer


def collision_snapshot(mesh, common):
    facts = common.collision_facts(mesh)
    aggregate = mesh.get_editor_property("body_setup").get_editor_property("agg_geom")
    return {"facts": facts, "convex_serialized": [str(row.export_text())
            for row in aggregate.get_editor_property("convex_elems")]}


def audit_input(assets):
    keys = {"SEAPLANE_JOURNEY_INPUT_MODE": "AUDIT",
            "SEAPLANE_JOURNEY_INPUT_EVIDENCE": str(EVIDENCE.with_name(EVIDENCE.stem + "-input.json"))}
    previous = {key: os.environ.get(key) for key in keys}
    try:
        os.environ.update(keys)
        namespace = runpy.run_path(str(HERE / "make_journey_input.py"), run_name="__journey_fixture_input_audit__")
    finally:
        for key, value in previous.items():
            if value is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = value
    recipe = namespace["profile"]
    names = ["IA_" + name for name, _ in recipe.ACTIONS] + [name for _, name in recipe.CONTEXTS] + ["DA_JourneyInput"]
    require(len(names) == 27 and all(recipe.PACKAGE + "/" + name in assets for name in names),
            "All 27 canonical input packages must be frozen")


def blueprint_prerequisites(blueprint, p, importer, report):
    aircraft_class = unreal.EditorAssetLibrary.load_blueprint_class(BLUEPRINT)
    require(aircraft_class is not None and isinstance(unreal.get_default_object(aircraft_class), unreal.SeaplaneJourneyAircraft),
            "Fixture Blueprint must derive from production JourneyAircraft")
    require(blueprint.get_editor_property("status") == unreal.BlueprintStatus.BS_UP_TO_DATE,
            "Fixture Blueprint must already compile and save")
    profile = importer.contract.validated_profile(importer.SOURCE, importer.PROFILE)
    load_asset("/Game/SeaplaneVR/Aircraft/Journey/BP_S21_Journey", unreal.Blueprint, p["frozen_assets"])
    subsystem = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    require(subsystem is not None, "SubobjectDataSubsystem unavailable")
    library = unreal.SubobjectDataBlueprintFunctionLibrary
    objects, parts, seen = [], {}, set()
    for handle in subsystem.k2_gather_subobject_data_for_blueprint(blueprint):
        data = library.get_data(handle)
        obj = library.get_object_for_blueprint(data, blueprint)
        if not obj or obj.get_path_name() in seen:
            continue
        seen.add(obj.get_path_name())
        objects.append(obj)
        if isinstance(obj, unreal.StaticMeshComponent):
            tags = [str(tag) for tag in obj.get_editor_property("component_tags") if str(tag).startswith("seaplane-part:")]
            if tags:
                require(len(tags) == 1 and tags[0][len("seaplane-part:"):] not in parts, "Ambiguous visual template tags")
                parts[tags[0][len("seaplane-part:"):]] = (obj, data)
    require(set(parts) == set(profile["meshes"]), "Fixture requires all 28 authored visual templates")
    roots = [obj for obj in objects if obj.get_name() == "PhysicsBody"]
    require(len(roots) == 1, "Fixture requires one native PhysicsBody template")
    require(len([obj for obj in objects if isinstance(obj, unreal.SeaplaneAircraftPresentationComponent)]) == 1,
            "Fixture requires the native presentation component")
    for name, (component, data) in parts.items():
        expected = HULL if name == "Hull" else profile["destination"] + "/" + profile["asset_names"][name]
        mesh = load_asset(expected, unreal.StaticMesh, p["frozen_assets"])
        require(component.get_editor_property("static_mesh") == mesh, "Fixture visual mesh differs: " + name)
        require(component.get_collision_enabled() == unreal.CollisionEnabled.NO_COLLISION
                and not component.get_editor_property("body_instance").get_editor_property("simulate_physics")
                and not component.get_editor_property("body_instance").get_editor_property("auto_weld"), "Visual must remain nonphysical: " + name)
        identity = profile["identities"][name]
        parent_name = identity["parent"]
        expected_parent = parts[parent_name][0] if parent_name in parts else roots[0]
        parent = library.get_object_for_blueprint(library.get_data(library.get_parent_handle(data)), blueprint)
        require(parent == expected_parent, "Visual parent differs: " + name)
        location = identity["local_origin_cm"] if parent_name in parts else identity["world_origin_cm"]
        require_pose(component.get_relative_transform(), {"location_cm": location, "rotation_deg": [0, 0, 0]}, name)
    require(p["mooring"]["component_tag"] == "seaplane-part:Hull" and p["mooring"]["socket_name"] == "MooringSocket",
            "Fixture must bind the source-derived Hull mooring socket")
    receipt_path = p["mooring"]["reload_receipt"]
    require(receipt_path in p["frozen_files"], "Mooring reload receipt must be hash-bound")
    receipt = json.loads(Path(receipt_path).read_text(encoding="utf-8-sig"))
    require(receipt.get("schema") == "journey-mooring-socket-v1" and receipt.get("result") == "PASS"
            and receipt.get("mode") == "AUDIT" and receipt.get("idempotent_noop") is True
            and receipt.get("original_32_packages_unchanged") is True, "Completed socket reload audit is required")
    require(receipt.get("destination") == HULL and receipt.get("derivative_sha256") == p["frozen_assets"][HULL],
            "Mooring receipt does not bind the actual Hull derivative")
    require(receipt.get("original_files_after") == importer.common.file_inventory(), "Original L1 packages changed since socket audit")
    for path, digest in receipt["source_hashes"].items():
        require(sha(ROOT / path) == digest, "Socket authoring input changed: " + path)
    component = parts["Hull"][0]
    socket = component.get_editor_property("static_mesh").find_socket(unreal.Name("MooringSocket"))
    require(socket is not None and socket.get_outer() == component.get_editor_property("static_mesh"), "Actual Hull socket/outer missing")
    local = unreal.Transform(location=socket.get_editor_property("relative_location"),
                             rotation=socket.get_editor_property("relative_rotation"), scale=socket.get_editor_property("relative_scale"))
    # Direct PhysicsBody parent is checked above. A*B applies local socket then
    # component pose, avoiding unregistered-template world/owner transforms.
    actual = unreal.MathLibrary.compose_transforms(local, component.get_relative_transform())
    require_pose(actual, p["mooring"]["in_physics"], "Actual template mooring socket")
    report["mooring_template"] = pose_readback(actual)


def flat_readback(world):
    subsystem = unreal.SubsystemBlueprintLibrary.get_world_subsystem(world, unreal.WaterSurfaceSubsystem)
    require(subsystem is not None, "Default water subsystem unavailable")
    provider = subsystem.get_editor_property("provider_object")
    require(isinstance(provider, unreal.FlatWaterProvider), "Fixture requires actual default flat provider")
    require(float(provider.get_editor_property("sea_level_cm")) == 0.0, "Fixture flat sea level is not zero")
    return {"provider": provider.get_class().get_path_name(), "sea_level_cm": 0.0,
            "scope": "editor provider readback; client completed-step proof still required"}


def preflight(report):
    require(MODE in ("APPLY", "AUDIT"), "Unknown fixture mode")
    require(Path(unreal.Paths.project_dir()).resolve() == (ROOT / "unreal/SeaplaneVR").resolve(), "Wrong loaded project")
    require((ROOT / "unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_Island.umap").is_file(), "Production map must exist before fixture mutation")
    require(PROFILE.is_file(), "Frozen aircraft traversal/anchor integration profile is not available; no mutation")
    p = json.loads(PROFILE.read_text(encoding="utf-8-sig"))
    require(p.get("schema") == "seaplane-journey-client-fixture-v1", "Unsupported frozen fixture profile")
    require(p.get("map") == MAP and p.get("blueprint") == BLUEPRINT, "Fixture destinations are fixed")
    require(set(p["anchors"]) == set(ANCHORS), "All seven measured physics-relative anchors are required")
    require(p.get("units") == "centimetres" and p.get("sea_level_cm") == 0, "Fixture units/flat sea-level contract differs")
    for path, digest in p["frozen_files"].items():
        require(Path(path).is_file() and sha(path) == digest, "Frozen source/receipt changed: " + path)
    required_sources = [HERE / "make_journey_input.py", HERE / "journey_input_profile.py", Path(__file__),
        ROOT / "unreal/SeaplaneVR/Binaries/Win64/UnrealEditor-SeaplaneVR.dll",
        ROOT / "unreal/SeaplaneVR/Source/SeaplaneVR/Public/Flight/SeaplaneAircraftDataAsset.h",
        ROOT / "unreal/SeaplaneVR/Source/SeaplaneVR/Private/Flight/SeaplaneFlightKernel.cpp",
        ROOT / "unreal/SeaplaneVR/Source/SeaplaneVR/Private/Water/WaterSurfaceSubsystem.cpp"]
    bound_paths = {Path(path).resolve() for path in p["frozen_files"]}
    require(all(path.resolve() in bound_paths for path in required_sources), "Compiled defaults/water/input/authoring sources are not frozen")
    # The G integration profile binds actual imported package bytes to A's source
    # clearance receipt. It is not a switch that invents a review from mesh presence.
    clearance_path = p["clearance_receipt"]
    require(clearance_path in p["frozen_files"], "Clearance receipt is not hash-bound")
    clearance = json.loads(Path(clearance_path).read_text(encoding="utf-8-sig"))
    require(clearance.get("schema") == "journey-local-clearance-v1" and clearance.get("result") == "PASS",
            "Measured local cockpit/anchor clearance has not passed")
    require(clearance.get("anchors") == p["anchors"] and clearance.get("traversal") == p["traversal"],
            "Clearance proof does not describe these exact anchors and imported traversal")
    require(all(clearance.get("checks", {}).get(name) is True for name in
                ("open_cockpit", "seat_eye", "left_exit", "right_exit", "controls_reach")), "Incomplete measured clearance receipt")
    for value in [p["aircraft_world"], p["player_start_world"], p["traversal"]["relative_pose"],
                  p["mooring"]["in_physics"], *p["anchors"].values(), *(row["world_pose"] for row in p["supports"])]:
        pose(value)
    require(p["supports"] and len({r["name"] for r in p["supports"]}) == len(p["supports"]), "Named authored support geometry is required")
    require(all(r["name"].isalnum() for r in p["supports"]), "Support labels must be simple names")
    assets = p["frozen_assets"]
    blueprint = load_asset(BLUEPRINT, unreal.Blueprint, assets)
    importer = readback_helpers()
    blueprint_prerequisites(blueprint, p, importer, report)
    config = load_asset(INPUT, unreal.JourneyInputConfig, assets)
    audit_input(assets)
    require(len(config.get_editor_property("actions")) == 20 and len(config.get_editor_property("contexts")) == 6, "Canonical input inventory missing")
    traversal = load_asset(p["traversal"]["asset"], unreal.StaticMesh, assets)
    require(collision_snapshot(traversal, importer.common) == p["traversal"]["collision_readback"], "Imported simple collision readback differs")
    facts = p["traversal"]["collision_readback"]["facts"]
    require(facts["convex_count"] > 0 and facts["simple_count"] == facts["convex_count"]
            and "USE_COMPLEX_AS_SIMPLE" not in facts["complexity"].upper(), "Open cockpit must use measured simple convex pieces")
    support_assets = {row["name"]: load_asset(row["asset"], unreal.StaticMesh, assets) for row in p["supports"]}
    for row in p["supports"]:
        require(collision_snapshot(support_assets[row["name"]], importer.common) == row["collision_readback"], "Support collision readback differs: " + row["name"])
        require(row["collision_readback"]["facts"]["simple_count"] > 0
                and "USE_COMPLEX_AS_SIMPLE" not in row["collision_readback"]["facts"]["complexity"].upper(), "Support requires actual simple collision")
    level = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    require(not level.is_in_play_in_editor(), "End play/simulation before fixture authoring")
    require(not unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()
            and not unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages(), "Save current editor work before switching maps")
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    report["previous_map"] = world.get_path_name()
    report["preflight_water"] = flat_readback(world)
    report["defaults"] = defaults_snapshot(unreal.get_default_object(unreal.SeaplaneAircraftDataAsset))
    report["profile_sha256"] = sha(PROFILE)
    report["frozen_assets"] = assets
    return p, level, blueprint, traversal, support_assets


def mesh_components(actor):
    return list(actor.get_components_by_class(unreal.StaticMeshComponent))


def mooring_component(actor, p):
    matches = [c for c in mesh_components(actor) if unreal.Name(p["mooring"]["component_tag"]) in c.get_editor_property("component_tags")]
    require(len(matches) == 1, "Actual bow visual component tag is missing/ambiguous")
    c = matches[0]
    require(c.does_socket_exist(p["mooring"]["socket_name"]), "Actual bow mesh socket is missing")
    require(c.get_collision_enabled() == unreal.CollisionEnabled.NO_COLLISION
            and not c.get_editor_property("body_instance").get_editor_property("simulate_physics"), "Bow source must remain nonphysical")
    actual = c.get_socket_transform(p["mooring"]["socket_name"], unreal.RelativeTransformSpace.RTS_ACTOR)
    require_pose(actual, p["mooring"]["in_physics"], "Measured actual bow socket")
    return c


def configure_query(component, dynamic=False):
    component.set_collision_enabled(unreal.CollisionEnabled.QUERY_ONLY)
    component.set_collision_object_type(unreal.CollisionChannel.WORLD_DYNAMIC if dynamic else unreal.CollisionChannel.WORLD_STATIC)
    component.set_collision_response_to_all_channels(unreal.CollisionResponse.IGNORE)
    for channel in (unreal.CollisionChannel.PAWN, unreal.CollisionChannel.CAMERA, unreal.CollisionChannel.VISIBILITY):
        component.set_collision_response_to_channel(channel, unreal.CollisionResponse.BLOCK)
    body = component.get_editor_property("body_instance")
    body.set_editor_property("auto_weld", False)
    body.set_editor_property("simulate_physics", False)
    component.set_editor_property("body_instance", body)
    component.set_editor_property("generate_overlap_events", False)


def verify_scene(p, report):
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    require(world.get_outermost().get_name() == MAP, "Fixture world mismatch")
    settings = world.get_world_settings()
    require(settings.get_editor_property("default_game_mode") == unreal.SeaplaneJourneyGameMode.static_class()
            and settings.get_editor_property("world_to_meters") == 100.0, "Wrong world mode or scale")
    require(unreal.Name("journey-profile:" + report["profile_sha256"]) in settings.get_editor_property("tags"), "Map belongs to a different frozen profile")
    actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
    planes = [a for a in actors if isinstance(a, unreal.SeaplaneJourneyAircraft)]
    starts = [a for a in actors if isinstance(a, unreal.PlayerStart)]
    require(len(planes) == len(starts) == 1 and not any(isinstance(a, (unreal.SeaplaneAircraft, unreal.VRExplorerCharacter)) for a in actors),
            "Editor fixture must contain one aircraft/start and no manually spawned player or legacy pawn")
    aircraft, start = planes[0], starts[0]
    require_pose(aircraft.get_actor_transform(), p["aircraft_world"], "Aircraft")
    require_pose(start.get_actor_transform(), p["player_start_world"], "PlayerStart")
    require(unreal.Name("JourneyClientStart") in start.get_editor_property("tags"), "Missing fixture start tag")
    for name in ANCHORS:
        require_pose(aircraft.get_editor_property(name), p["anchors"][name], name)
    require(aircraft.get_editor_property("data").get_path_name() == DATA + "." + DATA.rsplit("/", 1)[1]
            and defaults_snapshot(aircraft.get_editor_property("data")) == report["defaults"], "Fixture data changed from frozen compiled defaults")
    require(aircraft.get_editor_property("reviewed_anchors_and_cockpit_clearance")
            and aircraft.get_editor_property("start_with_dock_fixture")
            and aircraft.get_editor_property("reviewed_mooring_socket"), "Measured fixture review fields did not persist")
    require(not aircraft.get_editor_property("reviewed_gangway_stowed")
            and not aircraft.get_editor_property("reviewed_gangway_clearance_volume"), "Boarding fixture cannot claim departure interlock proof")
    require(aircraft.get_editor_property("mooring_socket_source") == mooring_component(aircraft, p), "Mooring source reference changed")
    require(aircraft.get_editor_property("mooring_socket_name") == unreal.Name(p["mooring"]["socket_name"]), "Mooring socket name changed")
    require_pose(aircraft.get_editor_property("mooring_socket_in_physics"), p["mooring"]["in_physics"], "Reviewed mooring transform")
    traversal = aircraft.get_editor_property("traversal_collision")
    require(traversal.get_editor_property("static_mesh").get_path_name().split(".")[0] == p["traversal"]["asset"], "Traversal mesh changed")
    require_pose(traversal.get_relative_transform(), p["traversal"]["relative_pose"], "Traversal local pose")
    components = [traversal]
    for row in p["supports"]:
        selected = [a for a in actors if a.get_actor_label() == "JourneySupport_" + row["name"]]
        require(len(selected) == 1 and isinstance(selected[0], unreal.StaticMeshActor), "Missing/duplicate authored support")
        require_pose(selected[0].get_actor_transform(), row["world_pose"], row["name"])
        comp = selected[0].static_mesh_component
        require(comp.get_editor_property("static_mesh").get_path_name().split(".")[0] == row["asset"], "Support mesh changed")
        components.append(comp)
    for comp in components:
        require(comp.get_collision_enabled() == unreal.CollisionEnabled.QUERY_ONLY
                and not comp.get_editor_property("body_instance").get_editor_property("auto_weld")
                and not comp.get_editor_property("body_instance").get_editor_property("simulate_physics"), "Query support/traversal body contract changed")
        require(all(comp.get_collision_response_to_channel(channel) == unreal.CollisionResponse.BLOCK
                    for channel in (unreal.CollisionChannel.PAWN, unreal.CollisionChannel.CAMERA)), "Query clearance channel changed")
    actual_static = [a for a in actors if isinstance(a, unreal.StaticMeshActor)]
    require(len(actual_static) == len(p["supports"]), "Unexpected static mesh actors in isolated fixture")
    report["water"] = flat_readback(world)
    report["scene"] = {"aircraft": aircraft.get_path_name(), "player_start": start.get_path_name(),
                       "support_count": len(p["supports"]), "editor_player_count": 0,
                       "player_spawn_owner": "production JourneyGameMode at client BeginPlay"}


def main():
    report = {"ok": False, "result": "FAIL", "acceptance_eligible": False, "mode": MODE,
              "map": MAP, "mutation_started": False, "created_assets": [], "source_sha256": sha(__file__),
              "limits": ["Authoring/readback only: client focus, spawn, collision sweeps, seat/input loop and prompt pixels remain unverified.",
                         "Source-measured clearance is bounded to the exact frozen imported traversal and anchors.",
                         "Gangway departure flags remain false; no mooring release, production shore route, visual-quality or PSVR2 acceptance."]}
    production = ROOT / "unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_Island.umap"
    protected_before = sha(production) if production.is_file() else None
    try:
        p, level, blueprint, traversal_mesh, supports = preflight(report)
        exists = unreal.EditorAssetLibrary.does_asset_exist(MAP)
        require(exists == package_file(MAP).is_file(), "Fixture map registry/disk mismatch")
        before_map = sha(package_file(MAP)) if exists else None
        before_data = sha(package_file(DATA)) if exists and package_file(DATA).is_file() else None
        require(exists or MODE == "APPLY", "Fixture map absent; APPLY is required to construct it")
        if not exists:
            require(not unreal.EditorAssetLibrary.does_asset_exist(DATA) and not package_file(DATA).exists(), "Partial fixture data exists; inspect before retry")
            require(sha(PROFILE) == report["profile_sha256"]
                    and all(sha(path) == digest for path, digest in p["frozen_files"].items())
                    and all(sha(package_file(package)) == digest for package, digest in p["frozen_assets"].items()),
                    "Fixture inputs changed before mutation")
            # Every external/source/asset/clearance prerequisite has now passed.
            report["mutation_started"] = True
            factory = unreal.DataAssetFactory()
            factory.set_editor_property("data_asset_class", unreal.SeaplaneAircraftDataAsset)
            data = unreal.AssetToolsHelpers.get_asset_tools().create_asset(DATA.rsplit("/", 1)[1], DATA.rsplit("/", 1)[0], unreal.SeaplaneAircraftDataAsset, factory)
            require(data is not None and defaults_snapshot(data) == report["defaults"], "Fixture data creation/default readback failed")
            require(unreal.EditorAssetLibrary.save_loaded_asset(data, False), "Fixture data save failed")
            report["created_assets"].append(DATA)
            require(level.new_level(MAP), "Could not create dedicated fixture map")
            report["created_assets"].append(MAP)
            world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
            settings = world.get_world_settings()
            settings.set_editor_property("default_game_mode", unreal.SeaplaneJourneyGameMode)
            settings.set_editor_property("world_to_meters", 100.0)
            settings.set_editor_property("tags", [unreal.Name("journey-profile:" + report["profile_sha256"])])
            actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
            transform = pose(p["aircraft_world"])
            aircraft_class = unreal.EditorAssetLibrary.load_blueprint_class(BLUEPRINT)
            aircraft = actors.spawn_actor_from_class(aircraft_class, transform.translation, transform.rotation.rotator())
            require(aircraft is not None, "Could not spawn saved Journey Blueprint")
            aircraft.set_actor_label("JourneyClientAircraft")
            aircraft.set_editor_property("data", data)
            for name in ANCHORS:
                aircraft.set_editor_property(name, pose(p["anchors"][name]))
            aircraft.set_editor_property("reviewed_anchors_and_cockpit_clearance", True)
            aircraft.set_editor_property("start_with_dock_fixture", True)
            aircraft.set_editor_property("reviewed_gangway_stowed", False)
            aircraft.set_editor_property("reviewed_gangway_clearance_volume", False)
            collider = aircraft.get_editor_property("traversal_collision")
            require(collider.set_static_mesh(traversal_mesh), "Traversal mesh assignment failed")
            collider.set_relative_transform(pose(p["traversal"]["relative_pose"]), False, True)
            configure_query(collider, dynamic=True)
            aircraft.set_editor_property("mooring_socket_name", p["mooring"]["socket_name"])
            aircraft.set_editor_property("mooring_socket_in_physics", pose(p["mooring"]["in_physics"]))
            aircraft.set_editor_property("mooring_socket_source", mooring_component(aircraft, p))
            aircraft.set_editor_property("reviewed_mooring_socket", True)
            for row in p["supports"]:
                support_pose = pose(row["world_pose"])
                actor = actors.spawn_actor_from_class(unreal.StaticMeshActor, support_pose.translation, support_pose.rotation.rotator())
                require(actor is not None, "Could not spawn support " + row["name"])
                actor.set_actor_label("JourneySupport_" + row["name"])
                require(actor.static_mesh_component.set_static_mesh(supports[row["name"]]), "Support mesh assignment failed")
                configure_query(actor.static_mesh_component)
            start_pose = pose(p["player_start_world"])
            start = actors.spawn_actor_from_class(unreal.PlayerStart, start_pose.translation, start_pose.rotation.rotator())
            require(start is not None, "Could not spawn fixture PlayerStart")
            start.set_actor_label("JourneyClientStart")
            start.set_editor_property("tags", [unreal.Name("JourneyClientStart")])
            actors.spawn_actor_from_class(unreal.DirectionalLight, unreal.Vector(0, 0, 1000), unreal.Rotator(-45, -30, 0))
            actors.spawn_actor_from_class(unreal.SkyAtmosphere, unreal.Vector(0, 0, 0))
            verify_scene(p, report)
            require(level.save_current_level(), "Fixture map save failed")
            report["action"] = "created"
        else:
            require(level.load_level(MAP), "Could not load existing fixture for audit")
            report["action"] = "audit_existing"
        # Reload saved bytes even on first construction; this is still editor readback,
        # not a fresh-process or playable-journey pass.
        require(level.load_level(MAP), "Saved fixture reload failed")
        verify_scene(p, report)
        require(sha(PROFILE) == report["profile_sha256"], "Fixture profile changed during operation")
        require(all(sha(package_file(package)) == digest for package, digest in p["frozen_assets"].items()), "An input asset changed while authoring fixture")
        require(all(sha(path) == digest for path, digest in p["frozen_files"].items()), "A source/receipt changed while authoring fixture")
        require(protected_before is not None and sha(production) == protected_before, "Production L_Island changed or is missing")
        require(not unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()
                and not unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages(), "Unexpected dirty packages after fixture readback")
        require(not exists or (sha(package_file(MAP)) == before_map and sha(package_file(DATA)) == before_data),
                "Existing fixture audit changed saved bytes")
        report.update(ok=True, result="PASS", map_sha256=sha(package_file(MAP)), data_sha256=sha(package_file(DATA)),
                      protected_production_sha256=protected_before)
    except Exception as error:
        report.update(error=str(error), traceback=traceback.format_exc(), partial_work_requires_inspection=report["mutation_started"])
        raise
    finally:
        EVIDENCE.parent.mkdir(parents=True, exist_ok=True)
        EVIDENCE.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")


if __name__ in ("__main__", "__seaplane_mcp_builder__"):
    main()
