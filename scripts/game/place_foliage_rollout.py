"""Separate fixed21 HISM placement, after all21 native mesh audits; Unreal MCP only."""
from pathlib import Path
from copy import deepcopy
import importlib.util
import json
import os
import shutil
import traceback
import unreal

_spec = importlib.util.spec_from_file_location("_placement_mesh_rollout", Path(__file__).with_name("import_foliage_rollout.py"))
meshes = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(meshes)
c = meshes.c

ROOT = Path(__file__).resolve().parents[2]
RUNS = ROOT / "gates/foliage-placement"
HISM_MUTATOR_METHODS = ("set_editor_property", "set_mobility", "set_static_mesh", "set_collision_profile_name",
    "set_collision_enabled", "set_cast_shadow", "set_visibility", "set_hidden_in_game", "set_render_in_main_pass",
    "set_cull_distances", "set_material", "add_instances", "set_bounds_scale")


def hism_python_bindings():
    """Inspect the loaded Python class, not C++ reflection or a synthetic UObject."""
    return {name: callable(getattr(unreal.HierarchicalInstancedStaticMeshComponent, name, None))
            for name in HISM_MUTATOR_METHODS}


def mesh_checkpoint(run_id):
    path = ROOT / "gates/foliage-rollout" / c.safe_run(run_id) / "receipt.json"
    record = json.loads(path.read_text())
    host_path = path.with_name("host-verification.json")
    host = json.loads(host_path.read_text())
    c.require(record.get("schema") == "foliage-rollout-v1" and record.get("mode") == "AUDIT" and record.get("ok") is True
        and record.get("status") == "FRESH_NATIVE_COLLECTED_HOST_PENDING" and record.get("acceptance_eligible") is False
        and host.get("status") == "HOST_NATIVE_CORRESPONDENCE_PASS" and host.get("schema") == "foliage-rollout-host-v1"
        and host.get("mode") == "AUDIT" and host.get("receipt_sha256") == c.sha(path) and host.get("prototype_count") == 21
        and host.get("acceptance_eligible") is False and set(record["rows"]) == set(c.NAMES), "all21 fresh native/host mesh proof required")
    for name in c.NAMES:
        c.require(c.sha(c.package(ROOT, name)) == record["rows"][name]["package_sha256"], "audited derivative bytes changed")
    c.require(all(record["source_hashes"].get(k) == v for k,v in c.native_source_bindings(ROOT).items()), "wrong collector source for mesh proof")
    c.require(record["source_hashes"].get(c.MODULE) == c.sha(ROOT / c.MODULE)
              and host.get("verifier_sha256") == c.sha(ROOT / "scripts/game/verify_foliage_rollout.py"), "mesh proof DLL/verifier differs")
    return {path.relative_to(ROOT).as_posix(): c.sha(path), host_path.relative_to(ROOT).as_posix(): c.sha(host_path)}


def policy(contract):
    # Canonical runtime tuning must explicitly bind the frozen starting values.
    file = ROOT / "scripts/game/game_tunables.json"
    actual = json.loads(file.read_text())["foliage_runtime_v1"]
    expected = {k: contract["plan"]["runtime_policy_proposed"][k] for k in
        ("screen_sizes", "start_cull_distance_cm", "end_cull_distance_cm", "collision_profile", "cast_shadow", "scale", "instancing_seed")}
    c.require(actual == expected, "canonical foliage_runtime_v1 tuning differs from reviewed frozen policy")
    return actual, {file.relative_to(ROOT).as_posix(): c.sha(file)}


def observed_pose(value):
    p, q, s = value.translation, value.rotation, value.scale3d
    return [float(p.x),float(p.y),float(p.z),float(q.x),float(q.y),float(q.z),float(q.w),float(s.x),float(s.y),float(s.z)]


def classify_primitives(rows):
    """Exactly one runtime HISM; at most one proven inert editor billboard."""
    c.require(len({r["path"] for r in rows}) == len(rows), "duplicate primitive identity")
    hisms = [r for r in rows if r["class"] == "/Script/Engine.HierarchicalInstancedStaticMeshComponent"]
    c.require(len(hisms) == 1 and hisms[0]["is_editor_only"] is False, "exactly one runtime HISM required")
    decorations = [r for r in rows if r is not hisms[0]]
    c.require(len(decorations) <= 1, "unexpected extra primitive inventory")
    wanted = {"is_editor_only": True, "hidden_in_game": True, "visible": True,
        "generate_overlap_events": False, "render_in_main_pass": True, "cast_shadow": False,
        "collision_profile": "NoCollision", "no_collision": True, "simulating_physics": False,
        "body_simulate_physics": False, "auto_weld": False}
    for row in decorations:
        c.require(row["class"] == "/Script/Engine.BillboardComponent"
            and {key:row[key] for key in wanted} == wanted, "extra primitive is not the verified inert editor billboard")
    return {"runtime_hism": hisms[0]["path"], "editor_decorations": decorations,
            "runtime_primitive_count": 1, "editor_decoration_count": len(decorations)}


def primitive_rows(components):
    result = []
    for component in components:
        row = {"path": component.get_path_name(), "class": component.get_class().get_path_name(),
               "is_editor_only": bool(component.get_editor_property("is_editor_only"))}
        if row["class"] != "/Script/Engine.BillboardComponent":
            result.append(row)
            continue  # HISM runtime settings have their separate complete readback.
        body = component.get_editor_property("body_instance")
        row.update({**{key:bool(component.get_editor_property(key)) for key in ("hidden_in_game", "visible",
                "generate_overlap_events", "render_in_main_pass", "cast_shadow")},
            "collision_profile": str(component.get_collision_profile_name()),
            "no_collision": component.get_collision_enabled() == unreal.CollisionEnabled.NO_COLLISION,
            "simulating_physics": bool(component.is_simulating_physics()),
            "body_simulate_physics": bool(body.get_editor_property("simulate_physics")),
            "auto_weld": bool(body.get_editor_property("auto_weld"))})
        result.append(row)
    return result


def actor_primitive_scope(actor):
    return classify_primitives(primitive_rows(list(actor.get_components_by_class(unreal.PrimitiveComponent))))


def blueprint_primitive_scope():
    """Read supported SCS templates; editor-created sprites require spawned readback."""
    blueprint = unreal.load_asset(c.BP)
    c.require(isinstance(blueprint, unreal.Blueprint), "retained HISM Blueprint asset unavailable")
    subsystem = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    library = unreal.SubobjectDataBlueprintFunctionLibrary
    components = {}
    for handle in subsystem.k2_gather_subobject_data_for_blueprint(blueprint):
        obj = library.get_object_for_blueprint(library.get_data(handle), blueprint)
        if isinstance(obj, unreal.PrimitiveComponent):
            components[obj.get_path_name()] = obj
    scope = classify_primitives(primitive_rows(list(components.values())))
    scope["scope"] = "Blueprint templates only; transient editor sprites verified on each spawned actor"
    return scope


def live_hism(actor):
    components = list(actor.get_components_by_class(unreal.HierarchicalInstancedStaticMeshComponent))
    c.require(len(components) == 1 and components[0].get_owner() == actor, "live HISM is not unique/owned")
    return components[0]


def placement_step(actor, stage, steps, previous=None):
    component = live_hism(actor)
    mesh = component.get_editor_property("static_mesh")
    row = {"stage": stage, "actor": actor.get_path_name(), "component": component.get_path_name(),
        "instance_count": int(component.get_instance_count()), "mesh": mesh.get_path_name() if mesh else None,
        **{key:int(component.get_editor_property(key)) for key in
            ("instancing_random_seed", "instance_start_cull_distance", "instance_end_cull_distance")}}
    if previous is not None:
        row["same_python_wrapper_as_write_target"] = component is previous
    steps.append(row)  # Plain facts only; the outer finally preserves these on failure.
    return component


def populate_hism(actor, spec, settings, transforms, steps):
    """Finish reconstruction-sensitive edits first; no property writes after AddInstances."""
    def before(stage):
        component = placement_step(actor, stage+":before", steps)
        c.require(component.get_instance_count() == 0, "configuration requires empty live HISM")
        return component
    def after(stage, previous):
        component = placement_step(actor, stage+":after", steps, previous)
        c.require(component.get_instance_count() == 0, "configuration unexpectedly created live instances")
        return component

    # Struct property views can notify the owning component too. Modify an owned
    # copy, then assign it once and discard every wrapper before the next write.
    component = before("editor:body_instance")
    body = component.get_editor_property("body_instance").copy()
    body.set_editor_property("auto_weld", False)
    body.set_editor_property("simulate_physics", False)
    component.set_editor_property("body_instance", body)
    after("editor:body_instance", component)
    body = component = None
    # BlueprintSetter functions are excluded from Python methods. The overlap
    # property is EditAnywhere; use its notifying editor path before population.
    for key,value in (("generate_overlap_events", False), ("cast_dynamic_shadow", settings["cast_shadow"]),
                      ("instancing_random_seed", settings["instancing_seed"])):
        component = before("editor:"+key)
        component.set_editor_property(key,value)
        after("editor:"+key,component)
        component = None

    # Python exposure is checked on the loaded class before any actor spawn.
    operations = (("mobility", "set_mobility", (unreal.ComponentMobility.MOVABLE,)),
        ("mesh", "set_static_mesh", (unreal.load_asset(spec["derivative_mesh_proposed"]),)),
        ("collision_profile", "set_collision_profile_name", (unreal.Name("NoCollision"),)),
        ("collision_enabled", "set_collision_enabled", (unreal.CollisionEnabled.NO_COLLISION,)),
        ("cast_shadow", "set_cast_shadow", (settings["cast_shadow"],)),
        ("visible", "set_visibility", (True,)), ("hidden_in_game", "set_hidden_in_game", (False,)),
        ("main_pass", "set_render_in_main_pass", (True,)),
        ("cull", "set_cull_distances", (settings["start_cull_distance_cm"],settings["end_cull_distance_cm"])))
    for stage,method,args in operations:
        component = before("public:"+stage)
        getattr(component,method)(*args)
        after("public:"+stage,component)
        component = None
    mesh = live_hism(actor).get_editor_property("static_mesh")
    c.require(mesh is not None and mesh.get_path_name() == spec["derivative_mesh_proposed"], "live prototype missing after configuration")
    for index,slot in enumerate(mesh.get_editor_property("static_materials")):
        name = str(slot.get_editor_property("imported_material_slot_name"))
        c.require(name in spec["material_mapping"], "unexpected HISM material slot")
        component = before("public:material"+str(index))
        component.set_material(index,unreal.load_asset(spec["material_mapping"][name]))
        after("public:material"+str(index),component)
        component = None
    component = before("add_instances")
    c.require(component.get_editor_property("instancing_random_seed") == settings["instancing_seed"]
        and component.get_editor_property("instance_start_cull_distance") == settings["start_cull_distance_cm"]
        and component.get_editor_property("instance_end_cull_distance") == settings["end_cull_distance_cm"], "live seed/cull configuration did not persist")
    component.add_instances(transforms, False, True, False)
    current = placement_step(actor,"add_instances:after",steps,component)
    c.require(current.get_instance_count() == len(transforms), "live HISM silently dropped instances immediately after addition")
    # AddInstances updates the tree, while the cached component Bounds can still
    # describe its former empty state until render submission. Public native
    # SetBoundsScale unconditionally calls UpdateBounds/MarkRenderTransformDirty.
    # Keep the authored factor at exactly one; do not enlarge a failing bound.
    c.require(current.get_editor_property("bounds_scale") == 1.0, "unexpected foliage bounds scale")
    current.set_bounds_scale(1.0)
    c.require(current.get_editor_property("bounds_scale") == 1.0, "bounds refresh changed scale")
    placement_step(actor,"bounds_refreshed:after",steps,current)


def inspect_actor(actor, spec, expected, settings):
    c.require(actor.get_actor_label() == spec["actor_label_proposed"]
        and [str(v) for v in actor.get_editor_property("tags")] == [spec["actor_tag_proposed"]]
        and not actor.get_editor_property("hidden"), "foliage actor identity/visibility differs")
    identity = ["identity", [0.,0.,0.], [0.,0.,0.,1.], [1.,1.,1.]]
    c.verify_pose(observed_pose(actor.get_actor_transform()), identity)
    components = list(actor.get_components_by_class(unreal.HierarchicalInstancedStaticMeshComponent))
    primitive_scope = actor_primitive_scope(actor)
    c.require(len(components) == 1 and components[0].get_path_name() == primitive_scope["runtime_hism"], "runtime HISM identity differs")
    component = components[0]
    c.verify_pose(observed_pose(component.get_world_transform()), identity)
    c.require(component.get_editor_property("static_mesh").get_path_name() == spec["derivative_mesh_proposed"], "wrong HISM prototype")
    count = int(component.get_instance_count())
    c.require(count == len(expected) == spec["instance_count"], "HISM silently dropped or added instances")
    actual = []
    for index, wanted in enumerate(expected):
        pose = observed_pose(component.get_instance_transform(index, True))
        c.verify_pose(pose, wanted)
        actual.append(pose)
    properties = {key: component.get_editor_property(key) for key in
        ("instancing_random_seed", "instance_start_cull_distance", "instance_end_cull_distance", "cast_shadow",
         "cast_dynamic_shadow", "visible", "hidden_in_game", "render_in_main_pass", "generate_overlap_events")}
    c.require(properties == {"instancing_random_seed": settings["instancing_seed"],
        "instance_start_cull_distance": settings["start_cull_distance_cm"], "instance_end_cull_distance": settings["end_cull_distance_cm"],
        "cast_shadow": settings["cast_shadow"], "cast_dynamic_shadow": settings["cast_shadow"],
        "visible": True, "hidden_in_game": False, "render_in_main_pass": True, "generate_overlap_events": False}, "saved HISM runtime settings differ")
    body = component.get_editor_property("body_instance")
    c.require(str(component.get_collision_profile_name()) == "NoCollision"
        and component.get_collision_enabled() == unreal.CollisionEnabled.NO_COLLISION and not component.is_simulating_physics()
        and not body.get_editor_property("auto_weld") and not body.get_editor_property("simulate_physics")
        and component.get_editor_property("mobility") == unreal.ComponentMobility.MOVABLE, "HISM collision/mobility differs")
    c.require(not list(component.get_editor_property("per_instance_sm_custom_data")), "unexpected per-instance custom data")
    slots = list(component.get_editor_property("static_mesh").get_editor_property("static_materials"))
    c.require(component.get_num_materials() == len(slots), "HISM material slot count differs")
    materials = []
    for index, slot in enumerate(slots):
        name = str(slot.get_editor_property("imported_material_slot_name"))
        c.require(name in spec["material_mapping"] and component.get_material(index).get_path_name() == spec["material_mapping"][name], "HISM named material differs")
        materials.append({"slot": name, "material": component.get_material(index).get_path_name()})
    tree = json.loads(unreal.SeaplaneFoliagePilotAuditLibrary.inspect_foliage_hism(component))
    c.require(tree.get("ok") is True and tree.get("component") == component.get_path_name()
        and tree.get("mesh") == spec["derivative_mesh_proposed"] and tree.get("instances") == count,
        "completed native HISM tree proof failed: " + str(tree.get("error")))
    return {"prototype": spec["prototype"], "actor": actor.get_path_name(), "component": component.get_path_name(),
        "instance_count": count, "csv_sha256": spec["csv"]["sha256"], "expected_world_poses_digest": spec["expected_world_poses_digest"],
        "actual_world_poses": actual, "settings": properties, "materials": materials, "native_tree": tree,
        "primitive_scope": primitive_scope}


def preserve(nav, before, after, additions):
    c.require(set(after["actors"]) == set(before["actors"]) | set(additions) and not (set(before["actors"]) & set(additions)), "unexpected scene actor delta")
    nav.C.equal({p: after["actors"][p] for p in before["actors"]}, before["actors"], "all existing actors/cockpit components")
    for field in ("world_defaults", "supplemental"):
        nav.C.equal(after[field], before[field], "preserved " + field)


def compare_reopened_scene(nav, before, after, prior_rows, current_scopes):
    """Only the proven inert editor sprite name may change on Blueprint reload."""
    adjusted = deepcopy(before)
    aliases = {}
    for row in prior_rows:
        old = row["primitive_scope"]
        new = current_scopes[row["actor"]]
        c.require(old["runtime_hism"] == new["runtime_hism"] and old["runtime_primitive_count"] == new["runtime_primitive_count"] == 1,
                  "runtime primitive identity changed on reopen")
        old_decorations, new_decorations = old["editor_decorations"], new["editor_decorations"]
        c.require(len(old_decorations) == len(new_decorations) <= 1, "editor sprite inventory changed")
        if old_decorations:
            prior, current = old_decorations[0], new_decorations[0]
            # Recheck the archived decoration against the same inert policy as live.
            classify_primitives([{"path":old["runtime_hism"], "class":"/Script/Engine.HierarchicalInstancedStaticMeshComponent", "is_editor_only":False}, prior])
            nav.C.equal({k:v for k,v in prior.items() if k != "path"},
                        {k:v for k,v in current.items() if k != "path"}, "unchanged inert editor sprite policy")
            components = adjusted["actors"][row["actor"]]["components"]
            if prior["path"] != current["path"]:
                c.require(current["path"] not in components, "sprite alias collides with a real component")
                components[current["path"]] = components.pop(prior["path"])
                aliases[prior["path"]] = current["path"]
    nav.C.equal(adjusted, after, "complete reopened scene with inert sprite aliases")
    return aliases


def main(mode=None, run_id=None, previous_run_id=None, mesh_audit_run_id=None, scene_audit_run_id=None, scene_audit_sha256=None):
    mode = mode or os.environ.get("SEAPLANE_FOLIAGE_PLACEMENT_MODE", "")
    run_id = c.safe_run(run_id or os.environ.get("SEAPLANE_FOLIAGE_PLACEMENT_RUN_ID", ""))
    previous_run_id = previous_run_id or os.environ.get("SEAPLANE_FOLIAGE_PLACEMENT_PREVIOUS_RUN_ID", "")
    mesh_audit_run_id = c.safe_run(mesh_audit_run_id or os.environ.get("SEAPLANE_FOLIAGE_PLACEMENT_MESH_AUDIT_RUN_ID", ""))
    scene_audit_run_id = c.safe_run(scene_audit_run_id or os.environ.get("SEAPLANE_FOLIAGE_PLACEMENT_SCENE_AUDIT_RUN_ID", ""))
    scene_audit_sha256 = scene_audit_sha256 or os.environ.get("SEAPLANE_FOLIAGE_PLACEMENT_SCENE_AUDIT_SHA256", "")
    c.require(mode in ("PREFLIGHT", "APPLY", "AUDIT") and ((mode == "PREFLIGHT") == (not previous_run_id)), "ordered fixed placement stage required")
    directory = RUNS / run_id
    c.require(not directory.exists(), "preserve prior/partial placement")
    directory.mkdir(parents=True)
    report = {"schema": "foliage-placement-v1", "run_id": run_id, "mode": mode, "editor_pid": os.getpid(),
        "previous_run_id": previous_run_id, "status": "FAIL", "ok": False, "acceptance_eligible": False, "rows": [], "construction_steps": {}}
    map_file = ROOT / "unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap"
    try:
        contract = c.profile(ROOT)
        settings, tuning = policy(contract)
        report["mesh_checkpoint"] = mesh_checkpoint(mesh_audit_run_id)
        report["input_hashes"] = {**contract["input_hashes"], **contract["pilot_hashes"], **report["mesh_checkpoint"], **tuning}
        report["source_hashes"] = {**meshes.execution_hashes(), "scripts/game/place_foliage_rollout.py": c.sha(Path(__file__))}
        nav = meshes.load_module("make_navigation_scene")
        observer = meshes.load_module("assign_production_cockpit")
        nav.clean(unreal)
        actual_project = Path(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())).resolve()
        c.require(actual_project == (ROOT / "unreal/SeaplaneVR").resolve(), "wrong loaded Unreal project")
        c.require(nav.world(unreal).get_path_name() == c.WORLD, "exact production map required")
        report["map_sha256_before"] = c.sha(map_file)
        surface_file = ROOT / "gates/mcp" / scene_audit_run_id / "builder.json"
        c.require(len(scene_audit_sha256) == 64 and c.sha(surface_file) == scene_audit_sha256, "exact fresh surface audit receipt hash required")
        surface_record = json.loads(surface_file.read_text())
        c.validate_surface_checkpoint(surface_record,scene_audit_run_id,None if mode == "AUDIT" else report["map_sha256_before"])
        report["input_hashes"][surface_file.relative_to(ROOT).as_posix()] = scene_audit_sha256
        report["scene_before"] = observer.observe(unreal, nav)
        report["protected_hashes"] = {p:h for p,h in meshes.content_hashes().items() if p != map_file.relative_to(ROOT).as_posix()}
        subsystem = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
        selected_before = sorted(a.get_path_name() for a in subsystem.get_selected_level_actors())
        actors, editable = nav.actors(unreal)
        found = {n: [a for a in actors.values() if "navruntime:foliage:"+n in [str(t) for t in a.get_editor_property("tags")]] for n in c.NAMES}
        tagged = [a for a in actors.values() if any(str(t).startswith("navruntime:foliage:") for t in a.get_editor_property("tags"))]
        c.require(len(tagged) == (21 if mode == "AUDIT" else 0)
            and all(len(v) == (1 if mode == "AUDIT" else 0) for v in found.values()), "unexpected/partial foliage actor scope")
        c.require(len(editable) == (287 if mode == "AUDIT" else 266) and len(actors) == (294 if mode == "AUDIT" else 273), "production stage actor count differs")
        previous = None
        if previous_run_id:
            prior_file = RUNS / c.safe_run(previous_run_id) / "receipt.json"
            previous = json.loads(prior_file.read_text())
            own_source = "scripts/game/place_foliage_rollout.py"
            old_sources = previous.get("source_hashes", {})
            new_sources = report["source_hashes"]
            source_match = old_sources == new_sources
            if mode == "AUDIT" and not source_match:
                c.require(set(old_sources) == set(new_sources) and own_source in old_sources
                    and all(old_sources[k] == v for k,v in new_sources.items() if k != own_source),
                    "only the read-only placement auditor may change before fresh verification")
                report["auditor_source_revision"] = {"path":own_source,"before":old_sources[own_source],"after":new_sources[own_source]}
                source_match = True
            c.require(previous.get("ok") is True and previous.get("schema") == report["schema"]
                and previous.get("status") == ("PREFLIGHT_ONLY" if mode == "APPLY" else "SAVED_PLACEMENT_VERIFIED")
                and source_match and previous.get("input_hashes") == report["input_hashes"]
                and previous.get("map_sha256_after") == report["map_sha256_before"], "prior placement proof/source/map differs")
            c.unchanged(ROOT, previous["protected_hashes"])
            if mode == "AUDIT":
                current_scopes = {a.get_path_name(): actor_primitive_scope(a) for group in found.values() for a in group}
                report["inert_editor_sprite_aliases"] = compare_reopened_scene(nav, previous["scene_after"], report["scene_before"], previous["rows"], current_scopes)
            else:
                nav.C.equal(previous["scene_after"], report["scene_before"], "prior complete saved scene")
            if mode == "AUDIT":
                c.require(os.getpid() != previous["editor_pid"], "placement audit requires fresh process")
            report["previous_receipt_sha256"] = c.sha(prior_file)
        blueprint = unreal.EditorAssetLibrary.load_blueprint_class(c.BP)
        c.require(blueprint is not None, "retained BP_VegHISM unavailable")
        report["blueprint_primitive_scope"] = blueprint_primitive_scope()
        report["hism_python_bindings"] = hism_python_bindings()
        c.require(all(report["hism_python_bindings"].values()), "required HISM Python methods unavailable: "
            + ", ".join(k for k,v in report["hism_python_bindings"].items() if not v))
        if previous:
            nav.C.equal(report["blueprint_primitive_scope"], previous["blueprint_primitive_scope"], "unchanged Blueprint primitive template scope")
        expected_poses = {r["prototype"]: c.poses(ROOT, r) for r in contract["plan"]["prototypes"]}
        for spec in contract["plan"]["prototypes"]:
            c.require(unreal.load_asset(spec["derivative_mesh_proposed"]) is not None, "audited prototype missing")
            for material in set(spec["material_mapping"].values()):
                c.require(unreal.load_asset(material) is not None, "retained foliage material missing")
        if mode == "APPLY":
            shutil.copyfile(map_file, directory / "before.umap")
            c.require(c.sha(directory / "before.umap") == report["map_sha256_before"], "pre-placement map archive differs")
            report["mutation_started"] = True
            for spec in contract["plan"]["prototypes"]:
                actor = subsystem.spawn_actor_from_class(blueprint, unreal.Vector(0,0,0), unreal.Rotator(pitch=0,yaw=0,roll=0))
                c.require(actor is not None and actor.get_class() == blueprint, "HISM spawn/class failed")
                actor_primitive_scope(actor)  # Fail before any instance/mesh/material assignment.
                actor.set_actor_label(spec["actor_label_proposed"])
                actor.set_editor_property("tags", [unreal.Name(spec["actor_tag_proposed"])])
                actor.set_editor_property("hidden", False)
                actor.set_folder_path(unreal.Name("SeaplaneVR/Navigation/Vegetation"))
                transforms = [unreal.Transform(unreal.Vector(*p[1]), unreal.Quat(*p[2]).rotator(), unreal.Vector(1,1,1)) for p in expected_poses[spec["prototype"]]]
                steps = report["construction_steps"][spec["prototype"]] = []
                populate_hism(actor,spec,settings,transforms,steps)
                found[spec["prototype"]] = [actor]
                report["rows"].append(inspect_actor(actor,spec,expected_poses[spec["prototype"]],settings))
                (directory / "receipt.json").write_bytes(c.encoded(report))
            # Reacquire all actual actors' components after the full batch; no
            # earlier successful row may stand in for current live instance data.
            report["rows"] = [inspect_actor(found[s["prototype"]][0],s,expected_poses[s["prototype"]],settings)
                              for s in contract["plan"]["prototypes"]]
        elif mode == "AUDIT":
            for spec in contract["plan"]["prototypes"]:
                report["rows"].append(inspect_actor(found[spec["prototype"]][0],spec,expected_poses[spec["prototype"]],settings))
        report["scene_after"] = observer.observe(unreal,nav)
        additions = [row["actor"] for row in report["rows"]]
        if mode == "AUDIT":
            c.require(additions == [row["actor"] for row in previous["rows"]], "saved HISM identities/order differ")
            nav.C.equal(report["scene_before"], report["scene_after"], "read-only placement audit")
            preserve(nav, previous["scene_before"], report["scene_after"], additions)
        else:
            preserve(nav, report["scene_before"], report["scene_after"], additions)
        c.require(sorted(a.get_path_name() for a in subsystem.get_selected_level_actors()) == selected_before, "editor selection changed")
        if mode == "APPLY":
            c.require(unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level(), "explicit production map save failed")
        nav.clean(unreal)
        c.unchanged(ROOT, report["protected_hashes"])
        c.unchanged(ROOT, report["input_hashes"])
        c.unchanged(ROOT, report["source_hashes"])
        c.require(set(meshes.content_hashes()) == set(report["protected_hashes"]) | {map_file.relative_to(ROOT).as_posix()}, "unexpected saved content inventory")
        report["map_sha256_after"] = c.sha(map_file)
        if mode != "APPLY":
            c.require(report["map_sha256_after"] == report["map_sha256_before"], "read-only stage changed saved map")
        report.update(ok=True,status={"PREFLIGHT":"PREFLIGHT_ONLY","APPLY":"SAVED_PLACEMENT_VERIFIED","AUDIT":"FRESH_PLACEMENT_VERIFIED"}[mode],
            prototype_count=len(report["rows"]),instance_count=sum(r["instance_count"] for r in report["rows"]),
            limits="Saved source placement/tree readback only; gray/coarse appearance, LOD transitions and PSVR2 performance remain unaccepted.")
    except Exception as error:
        report.update(ok=False,status="FAIL",error=str(error),traceback=traceback.format_exc())
        raise
    finally:
        (directory / "receipt.json").write_bytes(c.encoded(report))
    return report


if __name__ in ("__main__", "__seaplane_mcp_builder__"):
    main()
