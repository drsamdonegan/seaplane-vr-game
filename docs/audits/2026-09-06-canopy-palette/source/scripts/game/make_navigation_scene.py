"""Fixed MCP COPY / ASSEMBLE / AUDIT of L_IslandJourney_V1 only.

No import, material-package edits, default-map change, foliage scatter or runtime PASS.
Every failed mutation is parked for inspection; this recipe has no retry cleanup.
"""
from pathlib import Path
import importlib.util
import os
import traceback

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
PROJECT = ROOT / "unreal/SeaplaneVR"


def module(name):
    spec = importlib.util.spec_from_file_location("_navworld_" + name, HERE / (name + ".py"))
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


C = module("navigation_scene_contract")
A = module("audit_navigation_scene")


def world(unreal):
    return unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()


def clean(unreal):
    C.require(not unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor()
              and unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world() is None, "End PIE before authoring")
    dirty = list(unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()) + list(unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages())
    C.require(not dirty, "Clean saved editor required; dirty packages: " + str([p.get_path_name() for p in dirty]))


def actors(unreal):
    editable = {a.get_path_name(): a for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()}
    all_actors = {a.get_path_name(): a for a in unreal.GameplayStatics.get_all_actors_of_class(world(unreal), unreal.Actor)}
    all_actors.update(editable)
    return all_actors, editable


def components(actor):
    return {c.get_path_name(): c for c in actor.get_components_by_class(__import__("unreal").ActorComponent)}


def observe_component(unreal, component, actor_row, expected):
    """Read the exact archived field set; unknown getters never authorize mutation."""
    c = component
    row = {"actor": c.get_owner().get_path_name(), "class": c.get_class().get_path_name(),
           "tags": sorted(str(t) for t in c.get_editor_property("component_tags"))}
    if isinstance(c, unreal.SceneComponent):
        row.update(relative_transform=A.transform(c.get_relative_transform()), world_transform=A.transform(c.get_world_transform()),
            attach_parent=A.object_path(c.get_attach_parent()), attach_socket=str(c.get_attach_socket_name()),
            mobility=str(c.get_editor_property("mobility")), visible=bool(c.get_editor_property("visible")),
            hidden_in_game=bool(c.get_editor_property("hidden_in_game")))
    if isinstance(c, unreal.PrimitiveComponent):
        row.update(render_in_main_pass=bool(c.get_editor_property("render_in_main_pass")),
            cast_shadow=bool(c.get_editor_property("cast_shadow")), simulating_physics=bool(c.is_simulating_physics()),
            collision_enabled=str(c.get_collision_enabled()), collision_profile=str(c.get_collision_profile_name()),
            collision_object_type=str(c.get_collision_object_type()), registered=None,
            collision_responses=c.get_editor_property("body_instance").get_editor_property("collision_responses").export_text(),
            materials=[A.object_path(c.get_material(i)) for i in range(c.get_num_materials())])
        row["observable_render_eligible"] = row["visible"] and not row["hidden_in_game"] and not actor_row["hidden"] and row["render_in_main_pass"]
    if isinstance(c, unreal.StaticMeshComponent):
        row["mesh"] = A.object_path(c.get_editor_property("static_mesh"))
    if isinstance(c, unreal.InstancedStaticMeshComponent):
        values = [A.transform(c.get_instance_transform(i, False)) for i in range(c.get_instance_count())]
        row.update(instance_count=int(c.get_instance_count()), instance_local_transforms=values,
            instance_transforms_sha256=C.digest(values),
            instance_settings={name: str(c.get_editor_property(name)) for name in expected["instance_settings"]},
            instance_custom_data_sha256=C.digest([float(v) for v in c.get_editor_property("per_instance_sm_custom_data")]))
    if "lighting_settings" in expected:
        row["lighting_settings"] = {}
        for name in expected["lighting_settings"]:
            try:
                value = c.get_editor_property(name)
                row["lighting_settings"][name] = A.object_path(value) if isinstance(value, unreal.Object) else str(value)
            except Exception as error:
                row["lighting_settings"][name] = None
                row.setdefault("observation_errors", []).append(name + ": " + str(error))
    return row


def verify_preserved(unreal, expected):
    actual, editable = actors(unreal)
    records = {"actors": {}, "components": {}}
    for path, target in expected["actors"].items():
        C.require(path in actual, "Protected/copied actor missing: " + path)
        actor = actual[path]
        parts = components(actor)
        row = {"label": actor.get_actor_label(), "class": actor.get_class().get_path_name(),
            "tags": sorted(str(t) for t in actor.get_editor_property("tags")),
            "world_transform": A.transform(actor.get_actor_transform()), "hidden": bool(actor.get_editor_property("hidden")),
            "in_get_all_level_actors": path in editable, "components": sorted(parts)}
        C.equal(row, target, path)
        records["actors"][path] = row
        for key in target["components"]:
            item = observe_component(unreal, parts[key], row, expected["components"][key])
            C.equal(item, expected["components"][key], key)
            records["components"][key] = item
    return {"actor_count": len(records["actors"]), "component_count": len(records["components"]),
            "observable_state_sha256": C.digest(records), "registered_state_verified": False}


def supplemental(unreal):
    """New exact-copy observations cover fields absent from the historical snapshot."""
    all_actors, _ = actors(unreal)
    result = {}
    for path, actor in all_actors.items():
        if isinstance(actor, unreal.PostProcessVolume):
            result[path] = {"settings": actor.get_editor_property("settings").export_text(),
                **{name: str(actor.get_editor_property(name)) for name in ("priority", "blend_radius", "blend_weight", "enabled", "unbound")}}
        for key, c in components(actor).items():
            if isinstance(c, unreal.ExponentialHeightFogComponent):
                result[key] = {"enable_volumetric_fog": bool(c.get_editor_property("enable_volumetric_fog"))}
    return result


def world_defaults(unreal):
    settings = world(unreal).get_world_settings()
    return {"default_game_mode": A.object_path(settings.get_editor_property("default_game_mode")),
            "world_to_meters": float(settings.get_editor_property("world_to_meters"))}


def verify_source_bytes(bindings):
    for path, expected in bindings.items():
        C.require(C.sha(path) == expected, "Bound source/package changed: " + path)


def enum_preflight(unreal):
    required = {"CollisionChannel": ("ECC_WORLD_STATIC", "ECC_PAWN", "ECC_VISIBILITY", "ECC_CAMERA", "ECC_PHYSICS_BODY",
                                    "ECC_VR_HAND", "ECC_AIRCRAFT_BODY"),
        "CollisionEnabled": ("NO_COLLISION", "QUERY_ONLY", "QUERY_AND_PHYSICS"),
        "CollisionResponseType": ("ECR_IGNORE", "ECR_BLOCK"), "ComponentMobility": ("STATIC", "MOVABLE")}
    for enum, names in required.items():
        C.require(hasattr(unreal, enum) and all(hasattr(getattr(unreal, enum), n) for n in names), "Missing native enum: " + enum)
    C.require(hasattr(unreal, "SeaplaneGangway") and hasattr(unreal.SeaplaneJourneyAircraft, "resolve_mooring_socket_source"),
              "Build/restart current gangway and durable Hull resolver first")


def fixture_audit(F, run_id, p, prerequisite_report):
    path = ROOT / "gates/mcp" / C.safe_id(run_id) / "builder.json"
    C.require(run_id == C.FIXTURE_AUDIT_RUN and C.sha(path) == C.FIXTURE_AUDIT_SHA, "Use the frozen repaired-fixture fresh AUDIT")
    r = C.load(path)
    C.require(r.get("schema") == "journey-client-fixture-v2" and r.get("ok") is True and r.get("result") == "PASS"
              and r.get("mode") == "AUDIT" and r.get("idempotent_noop") is True and r.get("acceptance_eligible") is False
              and r.get("map") == F.MAP and r.get("profile_sha256") == prerequisite_report["profile_sha256"],
              "Completed saved fixture AUDIT with matching authored identity required")
    for key, package in (("map_sha256", F.MAP), ("data_sha256", F.DATA)):
        C.require(r.get(key) == C.sha(C.package_file(ROOT, package)), "Saved fixture package differs from AUDIT")
    C.equal(r["defaults"], prerequisite_report["defaults"], "Fixture compiled defaults")
    C.equal(r["derived_profile"]["frozen_assets"], p["frozen_assets"], "Fixture input packages")
    C.require(r.get("rotation_contract") == F.pose_math.CONTRACT, "Historical shared-constructor pose audit is insufficient; pin corrected fresh fixture AUDIT")
    for key, field in (("aircraft", "aircraft_world"), ("player_start", "player_start_world")):
        proof = r.get("orientation_readback", {}).get(key, {})
        C.require(proof.get("contract") == F.pose_math.CONTRACT and proof.get("native_transformed_basis_columns") is not None,
                  "Independent fixture native basis evidence missing")
        F.pose_math.verify(proof["actual_quaternion_xyzw"], p[field]["rotation_deg"], proof["native_transformed_basis_columns"])
    return {str(path): C.sha(path), str(C.package_file(ROOT, F.MAP)): r["map_sha256"],
            str(C.package_file(ROOT, F.DATA)): r["data_sha256"]}


def preflight(unreal, fixture_run_id, report):
    clean(unreal)
    C.require(Path(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())).resolve() == PROJECT.resolve(), "Wrong editor project")
    enum_preflight(unreal)
    archive, bindings = C.archive(ROOT)
    proof, nav_bindings = A.historical_navigation(ROOT)
    bindings.update(nav_bindings)
    F = module("make_journey_client_fixture")
    # Match the actual fixed MCP registration, not the fixture module's unused
    # historical artifacts/ default or any inherited environment override.
    F.PROFILE = ROOT / "gates/journey-fixture-bindings-v2.json"
    C.require(C.sha(F.PROFILE) == C.FIXTURE_BINDINGS_SHA, "Fixed actual fixture receipt selections changed")
    report["fixture_prerequisites"] = {}
    p, _, blueprint, traversal, _ = F.preflight(report["fixture_prerequisites"])
    bindings.update(p["frozen_files"])
    bindings.update({str(C.package_file(ROOT, name)): h for name, h in p["frozen_assets"].items()})
    bindings.update(fixture_audit(F, fixture_run_id, p, report["fixture_prerequisites"]))
    data = unreal.load_asset(F.DATA)
    C.require(isinstance(data, unreal.SeaplaneAircraftDataAsset), "Existing compiled-default fixture data required")
    C.equal(F.defaults_snapshot(data), report["fixture_prerequisites"]["defaults"], "Saved aircraft data")
    # The plan module uses a conventional local import; load its exact dependency
    # into sys.modules briefly rather than adding a user-controlled search path.
    import sys
    nav = module("navigation_import_profile")
    old = sys.modules.get("navigation_import_profile")
    try:
        sys.modules["navigation_import_profile"] = nav
        planner = module("navigation_scene_profile")
    finally:
        if old is None: sys.modules.pop("navigation_import_profile", None)
        else: sys.modules["navigation_import_profile"] = old
    profile_path = ROOT / A.PROFILE
    profile = C.load(profile_path)
    runtime_path = ROOT / "artifacts/navigation" / A.NAV_ID / "runtime-profile.json"
    plan = planner.build(profile, C.load(runtime_path), p["runtime_profile"])
    plan["material_roles"]["MAT_Dock_Wood"] = C.TIMBER
    for row in plan["static_actors"] + plan["gangway_actor"]["components"]:
        if "MAT_Dock_Wood" in row["material_bindings"]:
            row["material_bindings"]["MAT_Dock_Wood"] = C.TIMBER
    material_assets = {key: unreal.load_asset(path) for key, path in plan["material_roles"].items()}
    C.require(all(isinstance(v, unreal.MaterialInterface) for v in material_assets.values()), "Reviewed role material missing")
    meshes = {}
    importer = F.readback_helpers()
    common = importer.common
    for helper in (importer, common, importer.contract, F.identity):
        file = Path(helper.__file__)
        bindings[str(file)] = C.sha(file)
    native_rows = {}
    for name, spec in profile["assets"].items():
        mesh = unreal.load_asset(nav.DESTINATION + "/" + name)
        C.require(isinstance(mesh, unreal.StaticMesh) and mesh.get_name() == name, "Fixed imported mesh missing: " + name)
        C.require(mesh.get_num_lods() == len(spec["lods"])
                  and [mesh.get_num_triangles(i) for i in range(mesh.get_num_lods())] == [r["triangles"] for r in spec["lods"]], "Native LOD inventory differs: " + name)
        slots = [str(s.get_editor_property("material_slot_name")) for s in mesh.get_editor_property("static_materials")]
        C.require(slots == (spec["material_slots"] if spec["role"] == "render" else ["Material_0"]), "Exact native slot inventory differs: " + name)
        imported = [str(s.get_editor_property("imported_material_slot_name")) for s in mesh.get_editor_property("static_materials")]
        C.require(imported == slots, "Native imported/material slot identities disagree: " + name)
        bounds, collision = common.mesh_bounds(mesh), common.collision_facts(mesh)
        expected = spec["lods"][0]["bounds_unreal_cm"]
        C.require(max(abs(a-b) for v,t in zip((bounds["min_cm"],bounds["max_cm"]),expected) for a,b in zip(v,t)) <= .02,
                  "Native local bounds differ: " + name)
        if spec["role"] != "render":
            C.require(collision["simple_count"] == 0 and "USE_COMPLEX_AS_SIMPLE" in collision["complexity"].upper(), "Native complex collision differs: " + name)
        meshes[name] = mesh
        native_rows[name] = {"bounds": bounds, "collision": collision, "slots": slots, "lods": len(spec["lods"])}
    for name in ("make_navigation_scene", "navigation_scene_contract", "audit_navigation_scene", "navigation_scene_profile", "navigation_import_profile"):
        file = HERE / (name + ".py")
        bindings[str(file)] = C.sha(file)
    for name in ("SeaplaneGangway.h", "SeaplaneGangwayMath.h"):
        file = PROJECT / "Source/SeaplaneVR/Public/Journey" / name
        bindings[str(file)] = C.sha(file)
    for file in (PROJECT / "Source/SeaplaneVR/Private/Journey/SeaplaneGangway.cpp", F.PROFILE):
        bindings[str(file)] = C.sha(file)
    material_packages = {k: C.sha(C.package_file(ROOT, v.split(".")[0])) for k,v in plan["material_roles"].items()}
    authored = {"schema": "navigation-scene-authored-v1", "source_map_sha256": C.SOURCE_SHA,
        "source_observation_sha256": C.OBSERVATION_SHA, "retire": C.selection(archive["observation"]),
        "navigation_profile_sha256": C.sha(profile_path), "boarding_profile_sha256": p["runtime_profile_sha256"],
        "fixture_authored_sha256": report["fixture_prerequisites"]["profile_sha256"],
        "navigation_package_sha256": proof["current_package_sha256"], "material_role_package_sha256": material_packages,
        "plan": {k: plan[k] for k in ("static_actors", "gangway_actor", "shore_spawn", "aircraft", "material_roles")}}
    report.update(authored_identity=authored, authored_sha256=C.digest(authored), navigation_geometry_proof=proof,
                  native_asset_preflight=native_rows, input_sha256=bindings)
    verify_source_bytes(bindings)
    return archive["observation"], plan, F, p, blueprint, traversal, data, meshes, material_assets, bindings


def channels(unreal):
    # CollisionProfile.cpp sets ScriptName=ECC_<configured display name> for
    # custom channels; hidden native GameTraceChannel1/2 names are not wrappers.
    return {"Pawn": unreal.CollisionChannel.ECC_PAWN, "Visibility": unreal.CollisionChannel.ECC_VISIBILITY,
        "Camera": unreal.CollisionChannel.ECC_CAMERA, "PhysicsBody": unreal.CollisionChannel.ECC_PHYSICS_BODY,
        "VRHand": unreal.CollisionChannel.ECC_VR_HAND, "AircraftBody": unreal.CollisionChannel.ECC_AIRCRAFT_BODY}


def configure_part(unreal, component, row, mesh, materials):
    render = row["role"] == "render"
    component.set_mobility(unreal.ComponentMobility.MOVABLE if row["mobility"] == "Movable" else unreal.ComponentMobility.STATIC)
    C.require(component.set_static_mesh(mesh), "Mesh assignment failed: " + row["mesh"])
    component.set_relative_transform(unreal.Transform(), False, True)
    component.set_editor_property("component_tags", [unreal.Name(row["component_tag"])])
    # A saved Custom profile can restore QueryAndPhysics on reload. Persist the
    # actual named NoCollision profile as well as its immediate enabled state.
    profile = "NoCollision" if render else ("IslandTraversalQuery" if row["role"] == "traversal_query" else "IslandAircraftSafety")
    component.set_collision_profile_name(unreal.Name(profile), False)
    if render: component.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    body = component.get_editor_property("body_instance")
    body.set_editor_property("auto_weld", False)
    body.set_editor_property("simulate_physics", False)
    component.set_editor_property("body_instance", body)
    component.set_editor_property("generate_overlap_events", False)
    for key, value in (("visible", render), ("hidden_in_game", not render), ("render_in_main_pass", render), ("cast_shadow", render)):
        component.set_editor_property(key, value)
    component.set_collision_profile_name(unreal.Name(profile), False)
    if render: component.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    if render:
        names = [str(s.get_editor_property("material_slot_name")) for s in mesh.get_editor_property("static_materials")]
        C.require(set(names) == set(row["material_bindings"]) and len(names) == len(set(names)), "Exact unique source slots required")
        for i, name in enumerate(names): component.set_material(i, materials[name])


def verify_part(unreal, component, row, meshes, materials, parent):
    render, query = row["role"] == "render", row["role"] == "traversal_query"
    C.require(component.get_editor_property("static_mesh") == meshes[row["mesh"]], "Wrong component mesh")
    C.require(component.get_attach_parent() == parent, "Wrong component parent")
    C.equal(A.transform(component.get_relative_transform()), C.IDENTITY, "Native part local pose")
    C.require(sorted(str(t) for t in component.get_editor_property("component_tags")) == [row["component_tag"]], "Wrong canonical part tag")
    C.require(component.get_editor_property("mobility") == (unreal.ComponentMobility.MOVABLE if parent else unreal.ComponentMobility.STATIC), "Wrong part mobility")
    for key,value in (("visible",render),("hidden_in_game",not render),("render_in_main_pass",render),("cast_shadow",render),("generate_overlap_events",False)):
        C.require(bool(component.get_editor_property(key)) is value, "Part flag differs: " + key)
    body = component.get_editor_property("body_instance")
    C.require(not body.get_editor_property("auto_weld") and not body.get_editor_property("simulate_physics") and not component.is_simulating_physics(), "Part cannot simulate/weld")
    profile = "NoCollision" if render else ("IslandTraversalQuery" if query else "IslandAircraftSafety")
    enabled = unreal.CollisionEnabled.NO_COLLISION if render else (unreal.CollisionEnabled.QUERY_ONLY if query else unreal.CollisionEnabled.QUERY_AND_PHYSICS)
    C.require(str(component.get_collision_profile_name()) == profile and component.get_collision_enabled() == enabled, "Persisted profile/enabled mismatch")
    C.require(component.get_collision_object_type() == unreal.CollisionChannel.ECC_WORLD_STATIC, "Part object channel differs")
    # NoCollision disables the body; its engine-default dormant Pawn response is
    # Block. Do not turn a named NoCollision profile into Custom to change it.
    if not render:
        for name, channel in channels(unreal).items():
            block = name in row["collision"]["block"]
            C.require(component.get_collision_response_to_channel(channel) == (unreal.CollisionResponseType.ECR_BLOCK if block else unreal.CollisionResponseType.ECR_IGNORE), "Part channel differs: " + name)
    if render:
        names = [str(s.get_editor_property("material_slot_name")) for s in meshes[row["mesh"]].get_editor_property("static_materials")]
        C.require(component.get_num_materials() == len(names) and all(component.get_material(i) == materials[n] for i,n in enumerate(names)), "Saved role material assignment differs")
    return {"component": component.get_path_name(), "mesh": row["mesh"], "profile": profile,
            "world_transform": A.transform(component.get_world_transform()), "materials": [A.object_path(component.get_material(i)) for i in range(component.get_num_materials())]}


def verify_aircraft(unreal, F, p, aircraft, data, traversal):
    F.require_pose(aircraft.get_actor_transform(), p["aircraft_world"], "Production aircraft")
    C.require(aircraft.get_class() == unreal.EditorAssetLibrary.load_blueprint_class(F.BLUEPRINT), "Wrong reviewed visual Blueprint")
    C.require(aircraft.get_editor_property("data") == data, "Wrong aircraft data")
    for name in F.ANCHORS: F.require_pose(aircraft.get_editor_property(name), p["anchors"][name], name)
    for name in ("reviewed_anchors_and_cockpit_clearance", "start_with_dock_fixture", "reviewed_mooring_socket"):
        C.require(aircraft.get_editor_property(name) is True, "Missing measured aircraft fixture property: " + name)
    for name in ("reviewed_gangway_stowed", "reviewed_gangway_clearance_volume"):
        C.require(aircraft.get_editor_property(name) is False, "Editor flag must not authorize departure")
    C.require(aircraft.resolve_mooring_socket_source() == F.mooring_component(aircraft, p), "Current canonical bow source differs")
    C.require(str(aircraft.get_editor_property("mooring_socket_name")) == p["mooring"]["socket_name"], "Mooring socket name changed")
    F.require_pose(aircraft.get_editor_property("mooring_socket_in_physics"), p["mooring"]["in_physics"], "Reviewed bow")
    collider = aircraft.get_editor_property("traversal_collision")
    C.require(collider.get_editor_property("static_mesh") == traversal, "Cockpit traversal mesh changed")
    F.require_pose(collider.get_relative_transform(), p["traversal"]["relative_pose"], "Traversal local pose")
    C.require(collider.get_collision_enabled() == unreal.CollisionEnabled.QUERY_ONLY
              and collider.get_collision_object_type() == unreal.CollisionChannel.ECC_WORLD_DYNAMIC
              and not collider.get_editor_property("body_instance").get_editor_property("auto_weld")
              and not collider.get_editor_property("body_instance").get_editor_property("simulate_physics"), "Aircraft traversal collision differs")
    for name, channel in channels(unreal).items():
        expected = unreal.CollisionResponseType.ECR_BLOCK if name in ("Pawn", "Visibility", "Camera") else unreal.CollisionResponseType.ECR_IGNORE
        C.require(collider.get_collision_response_to_channel(channel) == expected, "Aircraft traversal channel differs")
    return {"actor": aircraft.get_path_name(), "mooring_source": aircraft.resolve_mooring_socket_source().get_path_name(),
            "traversal": collider.get_path_name()}


def verify_assembled(unreal, observed, plan, F, p, data, meshes, materials, traversal, authored_sha, supplemental_expected,
                     expected_start_transform=None):
    C.require(world(unreal).get_outermost().get_path_name() == C.DEST, "Wrong candidate world")
    # Only the fixed archived rotation migration supplies an override for its
    # nonaccepting BEFORE check. Normal assembly/AUDIT always uses the source pose.
    expected = C.expected_observation(observed, True,
        start_array(plan) if expected_start_transform is None else expected_start_transform, authored_sha)
    preserved = verify_preserved(unreal, expected)
    C.equal(supplemental(unreal), supplemental_expected, "Protected postprocess/fog")
    all_actors, editable = actors(unreal)
    C.require(len(editable) == 266 and len(all_actors) == 273, "Exact resulting266+7 actor inventory required")
    added = set(all_actors) - set(expected["actors"])
    C.require(len(added) == 103 and added <= editable.keys(), "Unexpected added/noneditable actor")
    by_tag = {}
    for path in added:
        tags = [str(t) for t in all_actors[path].get_editor_property("tags")]
        C.require(len(tags) == 1 and tags[0] not in by_tag, "New actor canonical tag ambiguous")
        by_tag[tags[0]] = all_actors[path]
    wanted = {row["actor_tag"] for row in plan["static_actors"]} | {"navruntime:gangway", "navruntime:aircraft"}
    C.require(set(by_tag) == wanted, "New actor semantic inventory differs")
    rows = {}
    for row in plan["static_actors"]:
        actor = by_tag[row["actor_tag"]]
        C.require(type(actor) is unreal.StaticMeshActor and not actor.get_editor_property("hidden"), "Wrong static actor class/visibility")
        C.equal(A.transform(actor.get_actor_transform()), C.IDENTITY, "World-baked static actor pose")
        C.require(len(components(actor)) == 1, "Static actor has unexpected components")
        rows[row["mesh"]] = verify_part(unreal, actor.static_mesh_component, row, meshes, materials, None)
    gangway, aircraft = by_tag["navruntime:gangway"], by_tag["navruntime:aircraft"]
    C.require(isinstance(gangway, unreal.SeaplaneGangway) and isinstance(aircraft, unreal.SeaplaneJourneyAircraft), "Wrong journey actor classes")
    C.require(gangway.get_editor_property("aircraft") == aircraft and aircraft.get_editor_property("gangway") == gangway, "Bidirectional gangway link lost")
    C.equal(A.transform(gangway.get_actor_transform()), [*plan["gangway_actor"]["world_location_cm"], *C.IDENTITY[3:]], "Pinned gangway hinge")
    parts = components(gangway)
    roots = {c.get_name(): c for c in parts.values() if isinstance(c, unreal.SceneComponent)}
    C.require(set(roots) == {"HingeRoot", "MovingRoot", *(r["native_component"] for r in plan["gangway_actor"]["components"])}, "Gangway exact native component inventory differs")
    C.require(gangway.get_editor_property("root_component") == roots["HingeRoot"]
              and roots["MovingRoot"].get_attach_parent() == roots["HingeRoot"] and roots["HingeRoot"].get_attach_parent() is None, "Gangway root hierarchy differs")
    C.equal(A.transform(roots["MovingRoot"].get_relative_transform()), C.IDENTITY, "Initial BOARD pose")
    for row in plan["gangway_actor"]["components"]:
        rows[row["mesh"]] = verify_part(unreal, roots[row["native_component"]], row, meshes, materials, roots["MovingRoot"])
    C.require(len(rows) == 107, "Exact107 navigation components required")
    C.require(len([a for a in all_actors.values() if isinstance(a, unreal.PlayerStart)]) == 1
              and not any(isinstance(a, (unreal.SeaplaneAircraft, unreal.VRExplorerCharacter)) for a in all_actors.values()), "Duplicate or manually spawned player/diagnostic aircraft")
    settings = world(unreal).get_world_settings()
    C.require(settings.get_editor_property("default_game_mode") == unreal.SeaplaneJourneyGameMode.static_class()
              and settings.get_editor_property("world_to_meters") == 100., "Wrong candidate mode or scale")
    return {"preserved": preserved, "navigation_components": rows, "aircraft": verify_aircraft(unreal, F, p, aircraft, data, traversal),
            "editor_actors": 266, "supplemental_world_actors": 7, "water": F.flat_readback(world(unreal)),
            "runtime_STOW_or_playable_acceptance": False}


def start_array(plan):
    import math
    yaw = math.radians(plan["shore_spawn"]["yaw_deg"]) / 2
    return [*plan["shore_spawn"]["capsule_center_cm"], 0., 0., math.sin(yaw), math.cos(yaw), 1., 1., 1.]


def assemble(unreal, observed, plan, F, p, blueprint, traversal, data, meshes, materials, authored_sha, report):
    editor = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    current, _ = actors(unreal)
    report["mutation_started"] = True
    report["retired_actor_paths"] = []
    for path in C.selection(observed):
        target = C.remap(path)
        C.require(editor.destroy_actor(current[target]), "Exact actor retirement failed: " + target)
        report["retired_actor_paths"].append(target)
    for row in plan["static_actors"]:
        actor = editor.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(), unreal.Rotator())
        C.require(actor is not None, "Static actor spawn failed")
        actor.set_actor_label("NavRuntime_" + row["mesh"])
        actor.set_editor_property("tags", [unreal.Name(row["actor_tag"])])
        configure_part(unreal, actor.static_mesh_component, row, meshes[row["mesh"]], materials)
    aircraft_pose = F.pose(p["aircraft_world"])
    aircraft = editor.spawn_actor_from_class(unreal.EditorAssetLibrary.load_blueprint_class(F.BLUEPRINT), aircraft_pose.translation, aircraft_pose.rotation.rotator())
    gangway = editor.spawn_actor_from_class(unreal.SeaplaneGangway, unreal.Vector(*plan["gangway_actor"]["world_location_cm"]), unreal.Rotator())
    C.require(aircraft is not None and gangway is not None, "Journey actor spawn failed")
    aircraft.set_actor_label("NavRuntime_JourneyAircraft")
    gangway.set_actor_label("NavRuntime_Gangway")
    aircraft.set_editor_property("tags", [unreal.Name("navruntime:aircraft")])
    gangway.set_editor_property("tags", [unreal.Name("navruntime:gangway")])
    aircraft.set_editor_property("gangway", gangway)
    gangway.set_editor_property("aircraft", aircraft)
    report["mooring_assignment"] = F.configure_aircraft(aircraft, data, p, traversal)
    native = {c.get_name(): c for c in components(gangway).values()}
    for row in plan["gangway_actor"]["components"]:
        C.require(row["native_component"] in native, "Compiled gangway component missing")
        configure_part(unreal, native[row["native_component"]], row, meshes[row["mesh"]], materials)
    start = current[C.remap(C.START)]
    start.set_actor_transform(F.pose({"location_cm": plan["shore_spawn"]["capsule_center_cm"], "rotation_deg": [0,plan["shore_spawn"]["yaw_deg"],0]}), False, True)
    settings = world(unreal).get_world_settings()
    settings.set_editor_property("default_game_mode", unreal.SeaplaneJourneyGameMode)
    settings.set_editor_property("world_to_meters", 100.)
    tags = [str(t) for t in settings.get_editor_property("tags")]
    settings.set_editor_property("tags", [unreal.Name(t) for t in sorted([*tags, "navscene-authored:" + authored_sha])])


def main(stage=None, run_id=None, previous_run_id=None, fixture_run_id=None):
    import unreal
    stage = stage or os.environ.get("SEAPLANE_NAV_WORLD_STAGE", "")
    run_id = C.safe_id(run_id or os.environ.get("SEAPLANE_NAV_WORLD_RUN_ID", ""))
    previous_run_id = previous_run_id or os.environ.get("SEAPLANE_NAV_WORLD_PREVIOUS_RUN_ID", "")
    fixture_run_id = C.safe_id(fixture_run_id or os.environ.get("SEAPLANE_NAV_WORLD_FIXTURE_RUN_ID", ""))
    C.require(stage in ("COPY", "ASSEMBLE", "AUDIT"), "Explicit fixed COPY, ASSEMBLE or AUDIT required")
    output = Path(os.environ.get("SEAPLANE_NAV_WORLD_EVIDENCE", str(ROOT / "gates/mcp" / run_id / "builder.json"))).resolve()
    C.require(output == (ROOT / "gates/mcp" / run_id / "builder.json").resolve() and not output.exists(), "Fresh fixed MCP builder receipt required")
    report = {"schema": "navigation-scene-recipe-v1", "ok": False, "result": "FAIL", "acceptance_eligible": False,
        "stage": stage, "run_id": run_id, "fixture_audit_run_id": fixture_run_id, "previous_run_id": previous_run_id,
        "destination": C.DEST, "mutation_started": False, "pid": os.getpid(),
        "limits": ["Editor composition/readback only. Source overlaps, foliage, appearance, performance and PSVR2 remain unaccepted.",
            "Actual shore sweeps, boarding, native gangway STOW, fullworld takeoff/return remain required.",
            "Registration is not inferred from Python; native runtime checks own registered body/pose acceptance.",
            "The current island/default map and all input assets are protected; only the fixed candidate map can be saved."]}
    try:
        observed, plan, F, p, blueprint, traversal, data, meshes, materials, bindings = preflight(unreal, fixture_run_id, report)
        level = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
        candidate = C.package_file(ROOT, C.DEST)
        exists = unreal.EditorAssetLibrary.does_asset_exist(C.DEST)
        C.require(exists == candidate.exists(), "Candidate registry/disk state differs")
        report["before_world"] = world(unreal).get_path_name()
        if stage == "COPY":
            C.require(not previous_run_id and not exists and world(unreal).get_outermost().get_path_name() == C.SOURCE, "COPY requires absent candidate and loaded clean source")
            all_actors, editable = actors(unreal)
            C.require(set(all_actors) == set(observed["actors"]) and set(editable) == set(observed["editor_actor_paths"]), "Source inventory changed")
            verify_preserved(unreal, {k: observed[k] for k in ("actors", "components")})
            report["supplemental_preservation"] = C.remap(supplemental(unreal))
            report["copied_world_defaults"] = world_defaults(unreal)
            verify_source_bytes(bindings)
            report["mutation_started"] = True
            C.require(level.new_level_from_template(C.DEST, C.SOURCE), "Fixed exact-copy template operation failed")
            C.require(level.load_level(C.DEST), "Saved clone reload failed")
            copied, copied_editable = actors(unreal)
            C.require(set(copied) == set(C.remap(observed["actors"])) and set(copied_editable) == set(C.remap(observed["editor_actor_paths"])), "Saved clone actor identities differ")
            report["scene"] = verify_preserved(unreal, C.expected_observation(observed))
            C.equal(supplemental(unreal), report["supplemental_preservation"], "Copied postprocess/fog")
            C.equal(world_defaults(unreal), report["copied_world_defaults"], "Copied world defaults")
            report["status"] = "SAVED_EXACT_COPY_VERIFIED"
        else:
            C.require(exists and world(unreal).get_outermost().get_path_name() == C.DEST, "Load existing clean candidate before ASSEMBLE/AUDIT")
            before_map = C.sha(candidate)
            prior, pin = C.previous(ROOT, C.safe_id(previous_run_id), {"COPY"} if stage == "ASSEMBLE" else {"ASSEMBLE", "AUDIT"}, before_map, report["authored_sha256"])
            C.require(previous_run_id != run_id, "Run cannot be its own predecessor")
            if stage == "AUDIT": C.require(os.getpid() != prior["pid"], "Final AUDIT requires a fresh editor process")
            bindings.update(pin)
            report["supplemental_preservation"] = prior["supplemental_preservation"]
            if stage == "ASSEMBLE":
                copied, copied_editable = actors(unreal)
                C.require(set(copied) == set(C.remap(observed["actors"])) and set(copied_editable) == set(C.remap(observed["editor_actor_paths"])), "Copy has partial/unrelated actor changes")
                verify_preserved(unreal, C.expected_observation(observed))
                C.equal(supplemental(unreal), report["supplemental_preservation"], "Pre-mutation postprocess/fog")
                C.equal(world_defaults(unreal), prior["copied_world_defaults"], "Copy world defaults before assembly")
                verify_source_bytes(bindings)
                assemble(unreal, observed, plan, F, p, blueprint, traversal, data, meshes, materials, report["authored_sha256"], report)
                report["before_save"] = verify_assembled(unreal, observed, plan, F, p, data, meshes, materials, traversal, report["authored_sha256"], report["supplemental_preservation"])
                verify_source_bytes(bindings)
                C.require(level.save_current_level(), "Candidate save failed")
            C.require(level.load_level(C.DEST), "Saved candidate reload failed")
            report["scene"] = verify_assembled(unreal, observed, plan, F, p, data, meshes, materials, traversal, report["authored_sha256"], report["supplemental_preservation"])
            if stage == "AUDIT": C.require(C.sha(candidate) == before_map, "Read-only AUDIT changed saved map bytes")
            report["status"] = "SAVED_NAVIGATION_COMPOSITION_VERIFIED_RUNTIME_PENDING"
            report["fresh_process_from_predecessor"] = os.getpid() != prior["pid"]
        clean(unreal)
        verify_source_bytes(bindings)
        report.update(ok=True, result="PASS", map_sha256=C.sha(candidate), after_world=world(unreal).get_path_name(),
                      default_map_changed=False, source_map_sha256=C.sha(C.package_file(ROOT,C.SOURCE)))
    except Exception as error:
        report.update(error=str(error), traceback=traceback.format_exc(), partial_candidate_requires_inspection=report["mutation_started"])
        raise
    finally:
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_bytes(C.encoded(report) + b"\n")
    return report


if __name__ in ("__main__", "__seaplane_mcp_builder__"):
    main()
