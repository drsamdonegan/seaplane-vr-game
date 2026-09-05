"""Fixed MCP fixture from pinned actual boarding source and native import receipts.

Missing source/import/audit evidence fails before map mutation. APPLY creates the
dedicated map once; subsequent calls audit it. Production mode owns player spawning.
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
RECOVERY_PLANS = {attempt: HERE / ("aircraft_profiles/journey_fixture_failed_create_%d.json" % attempt) for attempt in (2, 4)}
_identity_spec = importlib.util.spec_from_file_location("journey_fixture_identity", HERE / "journey_fixture_identity.py")
identity = importlib.util.module_from_spec(_identity_spec)
_identity_spec.loader.exec_module(identity)
_pose_spec = importlib.util.spec_from_file_location("journey_pose_math", HERE / "journey_pose_math.py")
pose_math = importlib.util.module_from_spec(_pose_spec)
_pose_spec.loader.exec_module(pose_math)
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


def collision_api_preflight():
    # EngineTypes.h uses ECC_* entries and ScriptName="CollisionResponseType".
    # PyGenUtil preserves those entry prefixes while converting to upper snake case.
    expected = {"CollisionChannel": ("ECC_WORLD_DYNAMIC", "ECC_WORLD_STATIC", "ECC_PAWN", "ECC_VISIBILITY", "ECC_CAMERA"),
                "CollisionResponseType": ("ECR_IGNORE", "ECR_BLOCK"),
                "CollisionEnabled": ("NO_COLLISION", "QUERY_ONLY")}
    result = {}
    for type_name, members in expected.items():
        enum_type = getattr(unreal, type_name, None)
        require(enum_type is not None, "Required Unreal collision enum absent: " + type_name)
        for member in members:
            require(hasattr(enum_type, member), "Required Unreal collision member absent: " + type_name + "." + member)
            result[type_name + "." + member] = str(getattr(enum_type, member))
    return result


def recovery_archive(attempt):
    require(attempt in RECOVERY_PLANS, "Only the two exact archived failure pairs may be recovered")
    plan_path = RECOVERY_PLANS[attempt]
    plan = json.loads(plan_path.read_text(encoding="utf-8-sig"))
    require(plan["schema"] == "journey-fixture-failed-create-%d-recovery-v1" % attempt
            and plan["packages"] == [MAP, DATA], "Recovery may only target the exact blank fixture map/data pair")
    archive = ROOT / ("docs/audits/2026-09-05-journey-client-fixture/failed-create-%d" % attempt)
    manifest_path = archive / "manifest.json"
    require(sha(manifest_path) == plan["archive_manifest_sha256"], "Fixture recovery archive manifest changed")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8-sig"))
    require(manifest["schema"] == "fixture-partial-archive-v1", "Wrong recovery archive schema")
    files, records = [plan_path, manifest_path], {}
    for row in manifest["payloads"]:
        path = (ROOT / row["archive"]).resolve()
        require(path.is_relative_to(archive.resolve()) and row["source"] not in records,
                "Recovery archive path escaped or source repeated")
        require(path.is_file() and path.stat().st_size == row["bytes"] and sha(path) == row["sha256"], "Recovery archive payload changed")
        files.append(path)
        records[row["source"]] = row
    for package in plan["packages"]:
        relative = package_file(package).relative_to(ROOT).as_posix()
        require(relative in records and records[relative]["sha256"] == plan["package_sha256"][package], "Recovery target is not the archived pair")
    failure_key = "gates/mcp/p1j-client-fixture-create-%d/builder.json" % attempt
    failure = json.loads((ROOT / records[failure_key]["archive"]).read_text(encoding="utf-8-sig"))
    require(failure["schema"] == "journey-client-fixture-v2" and failure["result"] == "FAIL" and failure["ok"] is False
            and failure["mode"] == "APPLY" and failure["mutation_started"] is True
            and failure["created_assets"] == [DATA, MAP]
            and failure["error"] == {2: "type object 'CollisionChannel' has no attribute 'WORLD_DYNAMIC'",
                                     4: "Mooring source reference changed"}[attempt],
            "Recovery archive does not describe the exact known failed creation")
    return plan, files


def recover_archived_blank_fixture(report, profile):
    # Different bytes follow normal read-only verification, never this recovery.
    if MODE != "APPLY":
        return
    candidates = [(attempt, *recovery_archive(attempt)) for attempt in RECOVERY_PLANS]
    matched = [(attempt, plan, files) for attempt, plan, files in candidates
               if all(package_file(p).is_file() and sha(package_file(p)) == plan["package_sha256"][p] for p in plan["packages"])]
    require(len(matched) <= 1, "Ambiguous archived recovery pair")
    if not matched:
        return
    attempt, plan, files = matched[0]
    targets = plan["packages"]
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    require(world.get_path_name() == "/Game/SeaplaneVR/Maps/L_Island.L_Island", "Recover only from the clean production map")
    require(not unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()
            and not unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages(), "Discard transient failed fixture before recovery")
    # Confirming package references loads the target map (EditorAssetSubsystem.cpp).
    # Check pre-existing failed actors first; its own readback may load WorldSettings.
    require(not any(item.get_path_name().startswith(MAP + ".") for item in unreal.ObjectIterator(unreal.Actor)),
            "Failed fixture actors are still loaded; reopen before recovery")
    for package in targets:
        require(unreal.EditorAssetLibrary.does_asset_exist(package), "Recovery registry/disk pair differs")
        require(not unreal.EditorAssetLibrary.find_package_referencers_for_asset(package, True), "Recovery target has an external package referencer")
    require(unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world() == world
            and not unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()
            and not unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages(), "Reference confirmation changed the clean editor state")
    require(all(sha(package_file(p)) == plan["package_sha256"][p] for p in targets), "Recovery targets changed during reference confirmation")
    require(all(sha(path) == digest for path, digest in profile["frozen_files"].items())
            and all(sha(package_file(package)) == digest for package, digest in profile["frozen_assets"].items()),
            "Fixture inputs changed before checked recovery")
    report["recovery"] = {"action": "delete_exact_archived_blank_map_and_default_data_then_recreate",
        "failed_creation_attempt": attempt, "archive_manifest_sha256": plan["archive_manifest_sha256"], "package_sha256": plan["package_sha256"], "deleted": []}
    report["mutation_started"] = True
    for package in targets:
        require(sha(package_file(package)) == plan["package_sha256"][package]
                and all(sha(path) == profile["frozen_files"][str(path.resolve())] for path in files), "Recovery bytes changed before deletion")
        require(not unreal.EditorAssetLibrary.find_package_referencers_for_asset(package, True), "Recovery referencers changed")
        require(unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world() == world
                and not unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()
                and not unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()
                and sha(package_file(package)) == plan["package_sha256"][package], "Recovery state changed during final reference confirmation")
        require(unreal.EditorAssetLibrary.delete_asset(package), "Checked fixture recovery deletion failed: " + package)
        require(not unreal.EditorAssetLibrary.does_asset_exist(package) and not package_file(package).exists(), "Recovery package remains after deletion")
        report["recovery"]["deleted"].append(package)


def xyz(value):
    return [float(value.x), float(value.y), float(value.z)]


def pose(value):
    require(set(value) == {"location_cm", "rotation_deg"}, "Pose must be rigid centimetres/pitch-yaw-roll")
    require(all(isinstance(v, (int, float)) and math.isfinite(v) for key in value for v in value[key])
            and len(value["location_cm"]) == len(value["rotation_deg"]) == 3, "Invalid pose")
    pitch, yaw, roll = value["rotation_deg"]
    # Python FRotator construction routes through MakeRotator(Roll,Pitch,Yaw),
    # unlike the semantic array and C++ FRotator(Pitch,Yaw,Roll). Name every angle.
    rotation = unreal.Rotator(pitch=pitch, yaw=yaw, roll=roll)
    require(max(abs(a-b) for a,b in zip((rotation.pitch,rotation.yaw,rotation.roll),(pitch,yaw,roll))) < 1e-5,
            "Native named Rotator fields differ")
    return unreal.Transform(location=unreal.Vector(*value["location_cm"]), rotation=rotation, scale=unreal.Vector(1, 1, 1))


def pose_readback(transform):
    rotation = transform.rotation.rotator()
    return {"location_cm": xyz(transform.translation), "rotation_deg": [rotation.pitch, rotation.yaw, rotation.roll],
            "scale": xyz(transform.scale3d)}


def require_pose(transform, expected, description):
    # Never use pose(expected) here: authoring and verification previously shared
    # the same erroneous positional constructor and accepted yaw90 as pitch90.
    require(max(abs(a-b) for a, b in zip(xyz(transform.translation), expected["location_cm"])) < 0.01,
            description + " location differs")
    require(max(abs(v-1) for v in xyz(transform.scale3d)) < 1e-6, description + " scale differs")
    q = transform.rotation
    native_axes = [xyz(q.rotate_vector(unreal.Vector(*v))) for v in ((1,0,0),(0,1,0),(0,0,1))]
    try:
        return pose_math.verify([q.x,q.y,q.z,q.w], expected["rotation_deg"], native_axes)
    except ValueError as error:
        raise RuntimeError(description + " orientation differs: " + str(error)) from error


def verify_rotation_api():
    # Known cardinal axes plus a mixed-angle case exercise all named constructor
    # arguments independently before any authoring is permitted.
    return [require_pose(pose({"location_cm":[0,0,0],"rotation_deg":angles}),
            {"location_cm":[0,0,0],"rotation_deg":angles}, "Native rotation API")
            for angles in ([0,90,0],[90,0,0],[0,0,90],[17,31,-23])]


def defaults_snapshot(asset):
    # Historical v2 authored tag covers this frozen airframe/hydrodynamics set.
    # Later runtime control fields are audited separately below, without silently
    # rewriting the saved fixture's reviewed identity.
    result = {name: float(asset.get_editor_property(name)) for name in SCALARS}
    require(all(math.isfinite(v) for v in result.values()), "Nonfinite aircraft defaults")
    result["hull_half_extent_m"] = xyz(asset.get_editor_property("hull_half_extent_m"))
    result["water_panels"] = [{"offset_m": xyz(row.get_editor_property("offset_m")),
        **{key: float(row.get_editor_property(key)) for key in ("volume_m3", "height_m", "area_m2")},
        "planing": bool(row.get_editor_property("planing"))} for row in asset.get_editor_property("water_panels")]
    result["planing_lift_curve"] = [[float(v.x), float(v.y)] for v in asset.get_editor_property("planing_lift_curve")]
    return result


def trim_snapshot(asset):
    result = {name: float(asset.get_editor_property(name))
              for name in ("max_pitch_trim", "pitch_trim_per_second")}
    require(all(math.isfinite(v) and 0 < v <= 1 for v in result.values()),
            "Fixture requires finite enabled trim limits/rate")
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
    layout = p["visual_relative_cm"]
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
        location = layout[name]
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


def bound_profile(report):
    """Derive transforms from frozen A source; selections contain receipt paths only."""
    selection = json.loads(PROFILE.read_text(encoding="utf-8-sig"))
    require(selection.get("schema") == "journey-fixture-bindings-v2", "Use receipt-only fixture bindings v2")
    spec = importlib.util.spec_from_file_location("journey_fixture_source", HERE / "journey_boarding_profile.py")
    contract = importlib.util.module_from_spec(spec); spec.loader.exec_module(contract)
    runtime, expected, pins = contract.validate()
    importer = readback_helpers()
    l1 = importer.contract.validated_profile(importer.SOURCE, importer.PROFILE)
    frozen_files, frozen_assets = {}, {}

    def bind_file(path, expected_hash=None):
        path = Path(path)
        if not path.is_absolute(): path = ROOT / path
        path = path.resolve(); digest = sha(path)
        require(expected_hash is None or digest == expected_hash, "Receipt/source bytes changed: " + str(path))
        frozen_files[str(path)] = digest
        return path

    def receipt(path):
        path = bind_file(path)
        value = json.loads(path.read_text(encoding="utf-8-sig"))
        for source, digest in value.get("source_hashes", {}).items(): bind_file(source, digest)
        return value, str(path)

    def bind_asset(package, digest=None):
        actual = sha(package_file(package))
        require(digest is None or digest == actual, "Asset differs from native receipt: " + package)
        frozen_assets[package] = actual

    for relative, digest in pins.items(): bind_file(contract.SOURCE / relative, digest)
    bind_file(contract.EXPECTATIONS, contract.EXPECTATIONS_SHA)
    for path in (Path(__file__), HERE / "journey_fixture_identity.py", HERE / "journey_pose_math.py", HERE / "journey_boarding_profile.py", HERE / "make_journey_input.py", HERE / "journey_input_profile.py",
        ROOT / "unreal/SeaplaneVR/Binaries/Win64/UnrealEditor-SeaplaneVR.dll",
        ROOT / "unreal/SeaplaneVR/Config/DefaultEngine.ini",
        ROOT / "unreal/SeaplaneVR/Source/SeaplaneVR/Public/Flight/SeaplaneAircraftDataAsset.h",
        ROOT / "unreal/SeaplaneVR/Source/SeaplaneVR/Private/Flight/SeaplaneFlightKernel.cpp",
        ROOT / "unreal/SeaplaneVR/Source/SeaplaneVR/Public/Water/WaterSurfaceSubsystem.h",
        ROOT / "unreal/SeaplaneVR/Source/SeaplaneVR/Private/Water/WaterSurfaceSubsystem.cpp",
        ROOT / "unreal/SeaplaneVR/Source/SeaplaneVR/Public/Journey/SeaplaneJourneyAircraft.h",
        ROOT / "unreal/SeaplaneVR/Source/SeaplaneVR/Private/Journey/SeaplaneJourneyAircraft.cpp"):
        bind_file(path)
    for attempt in RECOVERY_PLANS:
        for path in recovery_archive(attempt)[1]:
            bind_file(path)
    for path in identity.legacy_archive(ROOT)[1]:
        bind_file(path)
    traversal, traversal_receipt = receipt(selection["traversal_audit"])
    socket, socket_receipt = receipt(selection["socket_audit"])
    visual, visual_receipt = receipt(selection["visual_audit"])
    for value, schema, destination in ((traversal, "journey-traversal-import-v1", contract.ASSET),
            (socket, "journey-mooring-socket-v1", HULL), (visual, "journey-fixture-visual-v1", BLUEPRINT)):
        require(value.get("schema") == schema and value.get("result") == "PASS" and value.get("ok") is True
                and value.get("mode") == "AUDIT" and value.get("idempotent_noop") is True
                and value.get("destination") == destination, "Completed saved-asset AUDIT required: " + schema)
    bind_asset(contract.ASSET, traversal["package_sha256"])
    bind_asset(HULL, socket["derivative_sha256"])
    bind_asset(BLUEPRINT, visual["package_sha256"])
    bind_asset("/Game/SeaplaneVR/Aircraft/Journey/BP_S21_Journey")
    for name, asset in l1["asset_names"].items():
        if name != "Hull": bind_asset(l1["destination"] + "/" + asset)
    spec_input = importlib.util.spec_from_file_location("fixture_input_recipe_names", HERE / "journey_input_profile.py")
    recipe = importlib.util.module_from_spec(spec_input); spec_input.loader.exec_module(recipe)
    for name in ["IA_" + n for n, _ in recipe.ACTIONS] + [n for _, n in recipe.CONTEXTS] + ["DA_JourneyInput"]:
        bind_asset(recipe.PACKAGE + "/" + name)
    # The two source-measured floor points are on this authored crossarm. Its render
    # and query surfaces are separate assets; the query peer intentionally uses the
    # verified NavRuntime complex surface, not the aircraft's simple-UCX policy.
    wanted_supports = {"SM_NAV_Dock_Crossarm": "render", "COLQ_SM_NAV_Dock_Crossarm": "query"}
    source_support = next(row for row in runtime["berth"]["dock_source_assets"] if row["mesh_name"] == "SM_NAV_Dock_Crossarm")
    support_pose = {"location_cm": source_support["placement_unreal_cm"], "rotation_deg": [0, 0, 0]}
    support_rows = {}
    for selection_row in selection["navigation_receipts"]:
        native, native_path = receipt(selection_row["native"])
        verification, verification_path = receipt(selection_row["verification"])
        require(verification.get("status") == "PASS_SCOPED_IMPORT_CORRESPONDENCE"
                and verification.get("receipt_sha256") == sha(native_path), "Native navigation correspondence has not passed")
        require(native.get("status") == "SCOPED_NATIVE_READBACK_COLLECTED_HOST_VERIFICATION_PENDING", "Failed native navigation receipt")
        navigation_profile_path = bind_file(native["profile_file"], native["profile_sha256"])
        navigation_profile = json.loads(navigation_profile_path.read_text(encoding="utf-8-sig"))
        require(navigation_profile.get("bundle_profile_sha256") == runtime["berth"]["navigation_profile"]["sha256"],
                "Native support does not use the source-measured berth bundle")
        for name in wanted_supports.keys() & native["assets"].keys():
            require(name in verification["assets"] and name not in support_rows, "Missing/duplicate Crossarm native verification")
            row = native["assets"][name]
            package = "/Game/SeaplaneVR/Island/NavRuntime_V1/" + name
            bind_asset(package, row["package_sha256"])
            require(len(row["readbacks"]) == 1 and row["readbacks"][0]["render_triangles"] == 12,
                    "Crossarm source LOD/triangles differ")
            for readback in row["readbacks"]: bind_file(readback["file"], readback["sha256"])
            support_rows[name] = {"name": name.replace("_", ""), "asset": package, "world_pose": support_pose,
                                  "role": wanted_supports[name], "collision_facts": row["collision"],
                                  "bounds_cm": row["readbacks"][0]["render_bounds_cm"]}
    require(set(support_rows) == set(wanted_supports), "Native Crossarm render + query support proof required")
    clearance_path = contract.SOURCE / runtime["clearance"]["report"]["path"]
    result = {"schema": "seaplane-journey-client-fixture-v2", "map": MAP, "blueprint": BLUEPRINT,
        "units": "centimetres", "sea_level_cm": 0, "runtime_profile": runtime,
        "runtime_profile_sha256": contract.RUNTIME_SHA, "visual_relative_cm": contract.visual_locations(runtime, l1),
        "anchors": {name: contract.pose_from_record(value) for name, value in runtime["anchors"].items()},
        "aircraft_world": {"location_cm": runtime["aircraft_pose"]["physics_world_unreal_cm"],
                           "rotation_deg": [0, runtime["aircraft_pose"]["heading_unreal_yaw_deg"], 0]},
        "player_start_world": {"location_cm": runtime["berth"]["near_approach_capsule_center_unreal_cm"],
                               "rotation_deg": [0, runtime["aircraft_pose"]["heading_unreal_yaw_deg"], 0]},
        "traversal": {"asset": contract.ASSET, "relative_pose": {"location_cm": [0,0,0], "rotation_deg": [0,0,0]},
            "collision_readback": {"facts": traversal["verification"]["collision"],
                "convex_serialized": [row["serialized"] for row in traversal["verification"]["matched_ucx"]]}},
        "mooring": {"component_tag": "seaplane-part:Hull", "socket_name": "MooringSocket",
                    "in_physics": {"location_cm": runtime["bow_mooring"]["translation_in_physics_cm"], "rotation_deg": [0,0,0]},
                    "reload_receipt": socket_receipt}, "supports": list(support_rows.values()),
        "clearance_receipt": str(clearance_path.resolve()), "frozen_assets": frozen_assets, "frozen_files": frozen_files}
    clearance_spec = importlib.util.spec_from_file_location("journey_spawn_clearance", HERE / "journey_spawn_clearance.py")
    spawn_clearance = importlib.util.module_from_spec(clearance_spec); clearance_spec.loader.exec_module(spawn_clearance)
    result, spawn_probe = spawn_clearance.measured_profile(ROOT, result)
    bind_file(HERE / "journey_spawn_clearance.py")
    bind_file(spawn_probe, spawn_clearance.PROBE_SHA)
    # measured_profile copies the source profile so the frozen source berth is
    # never modified; include the newly bound evidence in that copied result.
    result["frozen_files"] = frozen_files
    report["bindings_sha256"] = sha(PROFILE)
    report["derived_profile"] = result
    report["execution_binding_sha256"] = hashlib.sha256(json.dumps(result, sort_keys=True, allow_nan=False).encode()).hexdigest()
    return result


def flat_readback(world):
    # UE5.8's SubsystemBlueprintLibrary functions are BlueprintInternalUseOnly
    # and have no Python wrapper. Inspect the unique existing world-owned
    # instance; do not instantiate a subsystem or infer an active provider by name.
    matches = [item for item in unreal.ObjectIterator(unreal.WaterSurfaceSubsystem)
               if item.get_outer() == world]
    require(len(matches) == 1, "Expected one existing water subsystem owned by the exact editor world")
    subsystem = matches[0]
    require(hasattr(subsystem, "get_active_provider_object"), "Compile and reload the active-provider readback getter before fixture authoring")
    provider = subsystem.get_active_provider_object()
    require(isinstance(provider, unreal.FlatWaterProvider), "Fixture requires actual default flat provider")
    require(float(provider.get_editor_property("sea_level_cm")) == 0.0, "Fixture flat sea level is not zero")
    return {"provider": provider.get_class().get_path_name(), "sea_level_cm": 0.0,
            "scope": "editor provider readback; client completed-step proof still required"}


def preflight(report):
    report["collision_api"] = collision_api_preflight()
    report["rotation_api"] = verify_rotation_api()
    report["rotation_contract"] = pose_math.CONTRACT
    require(hasattr(unreal.SeaplaneJourneyAircraft, "resolve_mooring_socket_source"), "Compile/restart the durable canonical Hull resolver before fixture audit")
    require(MODE in ("APPLY", "AUDIT", "REPAIR_RENDER"), "Unknown fixture mode")
    require(Path(unreal.Paths.project_dir()).resolve() == (ROOT / "unreal/SeaplaneVR").resolve(), "Wrong loaded project")
    require((ROOT / "unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_Island.umap").is_file(), "Production map must exist before fixture mutation")
    require(PROFILE.is_file(), "Native receipt selection file is not available; no mutation")
    p = bound_profile(report)
    require(p.get("schema") == "seaplane-journey-client-fixture-v2", "Unsupported derived fixture profile")
    require(p.get("map") == MAP and p.get("blueprint") == BLUEPRINT, "Fixture destinations are fixed")
    require(set(p["anchors"]) == set(ANCHORS), "All seven measured physics-relative anchors are required")
    require(p.get("units") == "centimetres" and p.get("sea_level_cm") == 0, "Fixture units/flat sea-level contract differs")
    for path, digest in p["frozen_files"].items():
        require(Path(path).is_file() and sha(path) == digest, "Frozen source/receipt changed: " + path)
    required_sources = [HERE / "make_journey_input.py", HERE / "journey_input_profile.py", Path(__file__),
        ROOT / "unreal/SeaplaneVR/Binaries/Win64/UnrealEditor-SeaplaneVR.dll",
        ROOT / "unreal/SeaplaneVR/Source/SeaplaneVR/Public/Flight/SeaplaneAircraftDataAsset.h",
        ROOT / "unreal/SeaplaneVR/Source/SeaplaneVR/Private/Flight/SeaplaneFlightKernel.cpp",
        ROOT / "unreal/SeaplaneVR/Source/SeaplaneVR/Public/Water/WaterSurfaceSubsystem.h",
        ROOT / "unreal/SeaplaneVR/Source/SeaplaneVR/Private/Water/WaterSurfaceSubsystem.cpp"]
    bound_paths = {Path(path).resolve() for path in p["frozen_files"]}
    require(all(path.resolve() in bound_paths for path in required_sources), "Compiled defaults/water/input/authoring sources are not frozen")
    # This is the pinned A source report, retaining its known upper/standing failures.
    # Native traversal vertex correspondence is independently required above.
    clearance_path = p["clearance_receipt"]
    require(clearance_path in p["frozen_files"], "Clearance receipt is not hash-bound")
    clearance = json.loads(Path(clearance_path).read_text(encoding="utf-8-sig"))
    require(clearance.get("head_nominal", {}).get("clear") is True
            and clearance.get("standing_cockpit_capsule", {}).get("clear") is False,
            "Source nominal/standing clearance facts differ")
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
        asset = support_assets[row["name"]]
        facts = importer.common.collision_facts(asset)
        require(facts == row["collision_facts"] and asset.get_num_lods() == 1 and asset.get_num_triangles(0) == 12,
                "Support native facts differ: " + row["name"])
        bound = importer.common.mesh_bounds(asset)
        require(max(abs(a-b) for actual,target in zip((bound["min_cm"],bound["max_cm"]),row["bounds_cm"])
                    for a,b in zip(actual,target)) <= .02, "Support live native bounds differ")
        require(facts["simple_count"] == 0 and (row["role"] != "query" or "USE_COMPLEX_AS_SIMPLE" in facts["complexity"].upper()),
                "Crossarm query must retain source-bound NavRuntime complex surface")
    level = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    require(not level.is_in_play_in_editor(), "End play/simulation before fixture authoring")
    require(not unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()
            and not unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages(), "Save current editor work before switching maps")
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    report["previous_map"] = world.get_path_name()
    report["preflight_water"] = flat_readback(world)
    report["defaults"] = defaults_snapshot(unreal.get_default_object(unreal.SeaplaneAircraftDataAsset))
    report["runtime_trim_defaults"] = trim_snapshot(unreal.get_default_object(unreal.SeaplaneAircraftDataAsset))
    report["authored_identity"] = identity.authored(p, report["defaults"])
    report["profile_sha256"] = identity.digest(report["authored_identity"])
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


def configure_query(component, dynamic=False, camera=True):
    component.set_collision_enabled(unreal.CollisionEnabled.QUERY_ONLY)
    component.set_collision_object_type(unreal.CollisionChannel.ECC_WORLD_DYNAMIC if dynamic else unreal.CollisionChannel.ECC_WORLD_STATIC)
    component.set_collision_response_to_all_channels(unreal.CollisionResponseType.ECR_IGNORE)
    channels = [unreal.CollisionChannel.ECC_PAWN, unreal.CollisionChannel.ECC_VISIBILITY]
    if camera: channels.append(unreal.CollisionChannel.ECC_CAMERA)
    for channel in channels:
        component.set_collision_response_to_channel(channel, unreal.CollisionResponseType.ECR_BLOCK)
    body = component.get_editor_property("body_instance")
    body.set_editor_property("auto_weld", False)
    body.set_editor_property("simulate_physics", False)
    component.set_editor_property("body_instance", body)
    component.set_editor_property("generate_overlap_events", False)


def configure_aircraft(aircraft, data, p, traversal_mesh):
    # Actor property notifications may reconstruct SCS components. Complete all
    # scalar/transform settings before obtaining any component handles.
    aircraft.set_editor_property("data", data)
    for name in ANCHORS:
        aircraft.set_editor_property(name, pose(p["anchors"][name]))
    for name, value in (("reviewed_anchors_and_cockpit_clearance", True), ("start_with_dock_fixture", True),
                        ("reviewed_gangway_stowed", False), ("reviewed_gangway_clearance_volume", False),
                        ("mooring_socket_name", p["mooring"]["socket_name"]),
                        ("mooring_socket_in_physics", pose(p["mooring"]["in_physics"])), ("reviewed_mooring_socket", True)):
        aircraft.set_editor_property(name, value)
    collider = aircraft.get_editor_property("traversal_collision")
    require(collider.set_static_mesh(traversal_mesh), "Traversal mesh assignment failed")
    collider.set_relative_transform(pose(p["traversal"]["relative_pose"]), False, True)
    configure_query(collider, dynamic=True)
    # Re-fetch the final canonical Hull after every actor/component edit. Native
    # lookup survives reconstruction; no instance pointer is assigned/serialized.
    source = mooring_component(aircraft, p)
    require(source.get_name() == "Hull", "Expected current canonical Hull component")
    require(aircraft.resolve_mooring_socket_source() == source == mooring_component(aircraft, p),
            "Final mooring reference/socket readback differs")
    require(aircraft.get_editor_property("traversal_collision") == collider
            and collider.get_editor_property("static_mesh") == traversal_mesh, "Traversal component changed during final mooring assignment")
    require_pose(collider.get_relative_transform(), p["traversal"]["relative_pose"], "Final traversal local pose")
    return {"source_component": source.get_path_name(), "socket": p["mooring"]["socket_name"],
            "resolution": "CURRENT_OWNED_CANONICAL_HULL", "serialized_instance_pointer_used": False,
            "immediate_pointer_and_socket_readback": True}


def configure_render_support(component):
    # Set the persisted named profile, not only the live collision-enabled flag.
    component.modify()
    component.set_collision_profile_name(unreal.Name("NoCollision"), False)
    body = component.get_editor_property("body_instance")
    body.set_editor_property("auto_weld", False)
    body.set_editor_property("simulate_physics", False)
    component.set_editor_property("body_instance", body)
    component.set_editor_property("generate_overlap_events", False)
    component.set_editor_property("visible", True)
    component.set_editor_property("hidden_in_game", False)
    component.set_collision_profile_name(unreal.Name("NoCollision"), False)
    component.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)


def verify_scene(p, report, allow_exact_archived_render=False):
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    require(world.get_outermost().get_name() == MAP, "Fixture world mismatch")
    settings = world.get_world_settings()
    require(settings.get_editor_property("default_game_mode") == unreal.SeaplaneJourneyGameMode.static_class()
            and settings.get_editor_property("world_to_meters") == 100.0, "Wrong world mode or scale")
    identity_tags = sorted(str(tag) for tag in settings.get_editor_property("tags")
                           if str(tag).startswith(("journey-profile:", "journey-authored:")))
    if identity_tags == ["journey-authored:" + report["profile_sha256"]]:
        report["fixture_identity"] = {"mode": "STABLE_AUTHORED_IDENTITY", "sha256": report["profile_sha256"]}
    else:
        report["fixture_identity"] = identity.verify_legacy(ROOT, p, report["defaults"], identity_tags)
    actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
    planes = [a for a in actors if isinstance(a, unreal.SeaplaneJourneyAircraft)]
    starts = [a for a in actors if isinstance(a, unreal.PlayerStart)]
    require(len(planes) == len(starts) == 1 and not any(isinstance(a, (unreal.SeaplaneAircraft, unreal.VRExplorerCharacter)) for a in actors),
            "Editor fixture must contain one aircraft/start and no manually spawned player or legacy pawn")
    aircraft, start = planes[0], starts[0]
    report["orientation_readback"] = {
        "aircraft": require_pose(aircraft.get_actor_transform(), p["aircraft_world"], "Aircraft"),
        "player_start": require_pose(start.get_actor_transform(), p["player_start_world"], "PlayerStart")}
    require(unreal.Name("JourneyClientStart") in start.get_editor_property("tags"), "Missing fixture start tag")
    for name in ANCHORS:
        require_pose(aircraft.get_editor_property(name), p["anchors"][name], name)
    require(aircraft.get_editor_property("data").get_path_name() == DATA + "." + DATA.rsplit("/", 1)[1]
            and defaults_snapshot(aircraft.get_editor_property("data")) == report["defaults"], "Fixture data changed from frozen compiled defaults")
    report["runtime_trim_actual"] = trim_snapshot(aircraft.get_editor_property("data"))
    require(report["runtime_trim_actual"] == report["runtime_trim_defaults"],
            "Actual fixture trim tuning differs from the current compiled defaults")
    require(aircraft.get_editor_property("reviewed_anchors_and_cockpit_clearance")
            and aircraft.get_editor_property("start_with_dock_fixture")
            and aircraft.get_editor_property("reviewed_mooring_socket"), "Measured fixture review fields did not persist")
    require(not aircraft.get_editor_property("reviewed_gangway_stowed")
            and not aircraft.get_editor_property("reviewed_gangway_clearance_volume"), "Boarding fixture cannot claim departure interlock proof")
    require(aircraft.resolve_mooring_socket_source() == mooring_component(aircraft, p), "Current canonical Mooring source reference differs")
    require(aircraft.get_editor_property("mooring_socket_name") == unreal.Name(p["mooring"]["socket_name"]), "Mooring socket name changed")
    require_pose(aircraft.get_editor_property("mooring_socket_in_physics"), p["mooring"]["in_physics"], "Reviewed mooring transform")
    traversal = aircraft.get_editor_property("traversal_collision")
    require(traversal.get_editor_property("static_mesh").get_path_name().split(".")[0] == p["traversal"]["asset"], "Traversal mesh changed")
    require_pose(traversal.get_relative_transform(), p["traversal"]["relative_pose"], "Traversal local pose")
    components = [(traversal, True)]
    for row in p["supports"]:
        selected = [a for a in actors if a.get_actor_label() == "JourneySupport_" + row["name"]]
        require(len(selected) == 1 and isinstance(selected[0], unreal.StaticMeshActor), "Missing/duplicate authored support")
        require_pose(selected[0].get_actor_transform(), row["world_pose"], row["name"])
        comp = selected[0].static_mesh_component
        require(comp.get_editor_property("static_mesh").get_path_name().split(".")[0] == row["asset"], "Support mesh changed")
        if row["role"] == "query":
            components.append((comp, False))
            require(comp.get_editor_property("hidden_in_game") and not comp.get_editor_property("visible"), "Query support must be hidden")
            require(comp.get_collision_profile_name() == unreal.Name("IslandTraversalQuery"), "Crossarm must retain the configured navigation query profile")
        else:
            require(not comp.get_editor_property("hidden_in_game") and comp.get_editor_property("visible"),
                    "Render support must remain visible")
            body = comp.get_editor_property("body_instance")
            if allow_exact_archived_render:
                report["render_repair_observation"] = {"component": comp.get_path_name(), "asset": row["asset"],
                    "enabled": str(comp.get_collision_enabled()), "profile": str(comp.get_collision_profile_name()),
                    "auto_weld": bool(body.get_editor_property("auto_weld")),
                    "simulate_physics": bool(body.get_editor_property("simulate_physics")),
                    "map_sha256": sha(package_file(MAP)), "data_sha256": sha(package_file(DATA))}
                require(MODE == "REPAIR_RENDER" and sha(package_file(MAP)) == identity.MAP_SHA
                        and sha(package_file(DATA)) == identity.DATA_SHA
                        and comp.get_path_name() == MAP + ".L_JourneyClientFixture:PersistentLevel.StaticMeshActor_1.StaticMeshComponent0"
                        and row["asset"] == "/Game/SeaplaneVR/Island/NavRuntime_V1/SM_NAV_Dock_Crossarm"
                        and comp.get_collision_enabled() == unreal.CollisionEnabled.QUERY_AND_PHYSICS
                        # The saved raw BodyInstance is Custom, but the mesh default is
                        # still inherited: the effective native getter returns BlockAll.
                        and comp.get_collision_profile_name() == unreal.Name("BlockAll")
                        and body.get_editor_property("auto_weld") and not body.get_editor_property("simulate_physics"),
                        "Repair requires the exact observed saved render-profile defect")
            else:
                require(comp.get_collision_enabled() == unreal.CollisionEnabled.NO_COLLISION
                        and comp.get_collision_profile_name() == unreal.Name("NoCollision")
                        and not body.get_editor_property("auto_weld") and not body.get_editor_property("simulate_physics"),
                        "Render support must retain saved NoCollision/nonwelded profile")
    for comp, camera in components:
        require(comp.get_collision_enabled() == unreal.CollisionEnabled.QUERY_ONLY
                and not comp.get_editor_property("body_instance").get_editor_property("auto_weld")
                and not comp.get_editor_property("body_instance").get_editor_property("simulate_physics"), "Query support/traversal body contract changed")
        require(comp.get_collision_response_to_channel(unreal.CollisionChannel.ECC_PAWN) == unreal.CollisionResponseType.ECR_BLOCK,
                "Query Pawn channel changed")
        require(comp.get_collision_response_to_channel(unreal.CollisionChannel.ECC_CAMERA) ==
                (unreal.CollisionResponseType.ECR_BLOCK if camera else unreal.CollisionResponseType.ECR_IGNORE), "Query Camera channel changed")
    actual_static = [a for a in actors if isinstance(a, unreal.StaticMeshActor)]
    require(len(actual_static) == len(p["supports"]), "Unexpected static mesh actors in isolated fixture")
    report["water"] = flat_readback(world)
    report["scene"] = {"aircraft": aircraft.get_path_name(), "player_start": start.get_path_name(),
                       "support_count": len(p["supports"]), "editor_player_count": 0,
                       "player_spawn_owner": "production JourneyGameMode at client BeginPlay"}


def main():
    report = {"schema": "journey-client-fixture-v2", "ok": False, "result": "FAIL", "acceptance_eligible": False, "mode": MODE,
              "map": MAP, "mutation_started": False, "created_assets": [], "source_sha256": sha(__file__),
              "limits": ["Authoring/readback only: client focus, spawn, collision sweeps, seat/input loop and prompt pixels remain unverified.",
                         "Source-measured clearance is bounded to the exact frozen imported traversal and anchors.",
                         "Gangway departure flags remain false; no mooring release, production shore route, visual-quality or PSVR2 acceptance."]}
    production = ROOT / "unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_Island.umap"
    protected_before = sha(production) if production.is_file() else None
    try:
        p, level, blueprint, traversal_mesh, supports = preflight(report)
        recover_archived_blank_fixture(report, p)
        exists = unreal.EditorAssetLibrary.does_asset_exist(MAP)
        require(exists == package_file(MAP).is_file(), "Fixture map registry/disk mismatch")
        before_map = sha(package_file(MAP)) if exists else None
        before_data = sha(package_file(DATA)) if exists and package_file(DATA).is_file() else None
        require(exists or MODE == "APPLY", "Fixture map absent; APPLY is required to construct it")
        if MODE == "REPAIR_RENDER":
            require(exists and before_map == identity.MAP_SHA and before_data == identity.DATA_SHA,
                    "Saved render repair only permits the archived full fixture pair")
            require(level.load_level(MAP), "Could not load exact saved fixture for component repair")
            verify_scene(p, report, allow_exact_archived_render=True)
            require(report["fixture_identity"]["mode"] == "READ_ONLY_LEGACY_IDENTITY_RECOGNITION",
                    "Repair requires full legacy authored/default identity recognition")
            actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
            render = [a for a in actors if a.get_actor_label() == "JourneySupport_SMNAVDockCrossarm"]
            require(len(render) == 1, "Repair support selection changed")
            require(sha(PROFILE) == report["bindings_sha256"]
                    and all(sha(path) == digest for path, digest in p["frozen_files"].items())
                    and all(sha(package_file(package)) == digest for package, digest in p["frozen_assets"].items()),
                    "Fixture inputs changed before saved component repair")
            report["mutation_started"] = True
            report["repair"] = {"action": "persist_one_render_profile_and_migrate_identity_tag", "before_map_sha256": before_map,
                                "before_data_sha256": before_data, "component": render[0].static_mesh_component.get_path_name(),
                                "new_map_created": False, "retired_or_spawned_actors": 0}
            configure_render_support(render[0].static_mesh_component)
            settings = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_world_settings()
            tags = [tag for tag in settings.get_editor_property("tags")
                    if not str(tag).startswith(("journey-profile:", "journey-authored:"))]
            settings.set_editor_property("tags", tags + [unreal.Name("journey-authored:" + report["profile_sha256"])])
            verify_scene(p, report)
            require(level.save_current_level(), "Saved render profile repair could not save its map")
            report["action"] = "repaired_saved_render_profile"
        elif not exists:
            require(not unreal.EditorAssetLibrary.does_asset_exist(DATA) and not package_file(DATA).exists(), "Partial fixture data exists; inspect before retry")
            require(sha(PROFILE) == report["bindings_sha256"]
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
            settings.set_editor_property("tags", [unreal.Name("journey-authored:" + report["profile_sha256"])])
            actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
            transform = pose(p["aircraft_world"])
            aircraft_class = unreal.EditorAssetLibrary.load_blueprint_class(BLUEPRINT)
            aircraft = actors.spawn_actor_from_class(aircraft_class, transform.translation, transform.rotation.rotator())
            require(aircraft is not None, "Could not spawn saved Journey Blueprint")
            aircraft.set_actor_label("JourneyClientAircraft")
            report["mooring_assignment"] = configure_aircraft(aircraft, data, p, traversal_mesh)
            for row in p["supports"]:
                support_pose = pose(row["world_pose"])
                actor = actors.spawn_actor_from_class(unreal.StaticMeshActor, support_pose.translation, support_pose.rotation.rotator())
                require(actor is not None, "Could not spawn support " + row["name"])
                actor.set_actor_label("JourneySupport_" + row["name"])
                require(actor.static_mesh_component.set_static_mesh(supports[row["name"]]), "Support mesh assignment failed")
                component = actor.static_mesh_component
                if row["role"] == "query":
                    # Preserve the source navigation contract including its configured
                    # VRHand/AircraftBody responses, not an aircraft Camera-block profile.
                    component.set_collision_profile_name(unreal.Name("IslandTraversalQuery"), False)
                    body = component.get_editor_property("body_instance")
                    body.set_editor_property("auto_weld", False)
                    body.set_editor_property("simulate_physics", False)
                    component.set_editor_property("body_instance", body)
                    component.set_editor_property("generate_overlap_events", False)
                    component.set_editor_property("visible", False)
                    component.set_editor_property("hidden_in_game", True)
                else:
                    configure_render_support(component)
            start_pose = pose(p["player_start_world"])
            start = actors.spawn_actor_from_class(unreal.PlayerStart, start_pose.translation, start_pose.rotation.rotator())
            require(start is not None, "Could not spawn fixture PlayerStart")
            start.set_actor_label("JourneyClientStart")
            start.set_editor_property("tags", [unreal.Name("JourneyClientStart")])
            actors.spawn_actor_from_class(unreal.DirectionalLight, unreal.Vector(0, 0, 1000), unreal.Rotator(pitch=-45, yaw=-30, roll=0))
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
        require(sha(PROFILE) == report["bindings_sha256"], "Fixture receipt selections changed during operation")
        require(all(sha(package_file(package)) == digest for package, digest in p["frozen_assets"].items()), "An input asset changed while authoring fixture")
        require(all(sha(path) == digest for path, digest in p["frozen_files"].items()), "A source/receipt changed while authoring fixture")
        require(protected_before is not None and sha(production) == protected_before, "Production L_Island changed or is missing")
        require(not unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()
                and not unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages(), "Unexpected dirty packages after fixture readback")
        require(not exists or (sha(package_file(DATA)) == before_data
                and (MODE == "REPAIR_RENDER" or sha(package_file(MAP)) == before_map)),
                "Existing fixture audit changed saved bytes")
        report.update(ok=True, result="PASS", idempotent_noop=exists and MODE != "REPAIR_RENDER", map_sha256=sha(package_file(MAP)), data_sha256=sha(package_file(DATA)),
                      protected_production_sha256=protected_before)
    except Exception as error:
        report.update(error=str(error), traceback=traceback.format_exc(), partial_work_requires_inspection=report["mutation_started"])
        raise
    finally:
        EVIDENCE.parent.mkdir(parents=True, exist_ok=True)
        EVIDENCE.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")


if __name__ in ("__main__", "__seaplane_mcp_builder__"):
    main()
