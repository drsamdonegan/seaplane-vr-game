"""Fixed MCP operation: five existing production instance mesh references only."""
from copy import deepcopy
from pathlib import Path
import importlib.util
import json
import os
import re
import shutil
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PLAN = ROOT / "docs/vr/cockpit_production_plan.json"
SCHEMA = "production-cockpit-instance-v1"


def module(name):
    spec = importlib.util.spec_from_file_location("_cockpit_instance_" + name, HERE / (name + ".py"))
    result = importlib.util.module_from_spec(spec); spec.loader.exec_module(result)
    return result


P = module("cockpit_production_plan")
require = P.require


def safe_id(value):
    require(isinstance(value, str) and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,79}", value), "Explicit safe run ID required")
    return value


def receipt(run_id, digest):
    path = ROOT / "gates/mcp" / safe_id(run_id) / "builder.json"
    require(re.fullmatch(r"[0-9a-f]{64}", digest or "") and P.sha(path) == digest, "Exact receipt hash required")
    value = P.load(path)
    require(value.get("run_id") == run_id, "Receipt run identity differs")
    return value, {str(path): digest}


def check_rotation(record, plan):
    wanted = plan["required_production_pose_binding"]
    require(record.get("schema") == wanted["required_schema"] and record.get("target") == "PRODUCTION"
        and record.get("mode") == "AUDIT" and record.get("ok") is True and record.get("result") == "PASS"
        and record.get("acceptance_eligible") is False and record.get("fresh_process_audit") is True
        and record.get("rotation_contract") == wanted["rotation_contract"] and record.get("map") == plan["map"]
        and record.get("run_id") == wanted["audit_run_id"] and record.get("map_sha256") == wanted["map_sha256"]
        and len(record.get("orientation_readback", {})) == 2, "Exact fresh production rotation audit required")


def check_assignment(record, plan_sha, rotation_sha, map_sha, pid):
    require(record.get("schema") == SCHEMA and record.get("mode") == "APPLY" and record.get("ok") is True
        and record.get("result") == "SAVED_FIVE_REFERENCES_VERIFIED" and record.get("acceptance_eligible") is False
        and record.get("map") == P.MAP and record.get("map_sha256") == map_sha
        and record.get("plan_sha256") == plan_sha and record.get("rotation_audit_sha256") == rotation_sha
        and record.get("pid") != pid and record.get("protected_unchanged") is True,
        "Fresh PID and exact successful five-reference predecessor required")


def content_hashes(target):
    return {str(p): P.sha(p) for p in sorted((ROOT / "unreal/SeaplaneVR/Content").rglob("*"))
            if p.is_file() and p.suffix in (".uasset", ".umap", ".ubulk", ".uexp") and p != target}


def dirty_package_names(unreal):
    """Return strings only: live Package wrappers must not survive LoadLevel."""
    lib = unreal.EditorLoadingAndSavingUtils
    return sorted(p.get_path_name() for p in
        list(lib.get_dirty_map_packages()) + list(lib.get_dirty_content_packages()))


def execution_hashes():
    project = ROOT / "unreal/SeaplaneVR"
    files = list(HERE.glob("*.py")) + [PLAN, project / "SeaplaneVR.uproject"]
    files += [p for folder in (project / "Source", project / "Config") for p in folder.rglob("*") if p.is_file()]
    dlls = list((project / "Binaries/Win64").glob("UnrealEditor-SeaplaneVR*.dll"))
    require(any(p.name == "UnrealEditor-SeaplaneVR.dll" for p in dlls), "Compiled runtime DLL required")
    return {str(p): P.sha(p) for p in sorted(set(files + dlls))}


def invariant(state, allowed_paths):
    """Only these five mesh fields and inherited material arrays may differ."""
    value = deepcopy(state)
    for path in allowed_paths:
        matches = [row["components"][path] for row in value["actors"].values() if path in row["components"]]
        require(len(matches) == 1, "Missing/duplicate preserved component identity: " + path)
        for key in ("mesh", "materials"):
            require(key in matches[0], "Missing observed mesh/material field")
            matches[0][key] = "intentional_five_mesh_assignment"
    return value


def observe(unreal, N):
    all_actors, editable = N.actors(unreal)
    result = {"actors": {}, "world_defaults": N.world_defaults(unreal), "supplemental": N.supplemental(unreal)}
    for path, actor in all_actors.items():
        row = {"label": actor.get_actor_label(), "class": actor.get_class().get_path_name(),
            "tags": sorted(str(v) for v in actor.get_editor_property("tags")), "hidden": bool(actor.get_editor_property("hidden")),
            "editable": path in editable, "transform": N.A.transform(actor.get_actor_transform()), "components": {}}
        for key, component in N.components(actor).items():
            expected = {"instance_settings": {}}
            if isinstance(component, unreal.LightComponent): expected["lighting_settings"] = ["intensity", "light_color"]
            value = N.observe_component(unreal, component, {"hidden": row["hidden"]}, expected)
            if isinstance(component, unreal.StaticMeshComponent):
                value["override_materials"] = [N.A.object_path(m) for m in component.get_editor_property("override_materials")]
            row["components"][key] = value
        result["actors"][path] = row
    return result


def verify_target(unreal, N, F, plan, rotation, new):
    actors, _ = N.actors(unreal)
    matches = [a for a in actors.values() if isinstance(a, unreal.SeaplaneJourneyAircraft)]
    require(len(matches) == 1 and [str(t) for t in matches[0].get_editor_property("tags")] == [plan["actor_tag"]], "One canonical production aircraft required")
    aircraft = matches[0]
    require(aircraft.get_path_name() in rotation["orientation_readback"], "Aircraft identity differs from rotation repair")
    for path, proof in rotation["orientation_readback"].items():
        require(path in actors, "Corrected actor missing")
        current = actors[path].get_actor_transform()
        F.require_pose(current, {"location_cm": F.xyz(current.translation), "rotation_deg": proof["semantic_pitch_yaw_roll_deg"]}, "Corrected actor")
        F.pose_math.verify(proof["actual_quaternion_xyzw"], proof["semantic_pitch_yaw_roll_deg"], proof["native_transformed_basis_columns"])
    p = rotation["fixture_prerequisites"]["derived_profile"]
    data = unreal.load_asset(F.DATA)
    N.C.equal(F.defaults_snapshot(data), rotation["fixture_prerequisites"]["defaults"], "Aircraft defaults")
    core = N.verify_aircraft(unreal, F, p, aircraft, data, unreal.load_asset(p["traversal"]["asset"]))
    root = aircraft.get_editor_property("physics_body")
    parts = {}
    for c in aircraft.get_components_by_class(unreal.StaticMeshComponent):
        tags = [str(t) for t in c.get_editor_property("component_tags") if str(t).startswith("seaplane-part:")]
        if tags:
            require(len(tags) == 1 and tags[0] not in parts and "TRASH_" not in c.get_path_name(), "Ambiguous/stale visual tag")
            parts[tags[0]] = c
    expected_tags = {"seaplane-part:" + n for n in P.load(ROOT / P.L1_PROFILE)["meshes"]}
    require(len(parts) == 28 and set(parts) == expected_tags, "Exact 28 visual components required")
    presenters = list(aircraft.get_components_by_class(unreal.SeaplaneAircraftPresentationComponent))
    require(len(presenters) == 1, "One native presenter required")
    presenter = presenters[0]
    settings = {name: float(presenter.get_editor_property(name)) for name in
        ("stick_height_cm", "stick_travel_cm", "throttle_travel_cm", "visual_idle_fraction", "visual_spool_up_seconds", "visual_spool_down_seconds")}
    settings["stick_base_local_cm"] = F.xyz(presenter.get_editor_property("stick_base_local_cm"))
    for key in ("stick_height_cm", "stick_travel_cm", "throttle_travel_cm"):
        require(settings[key] == plan["presenter"][key], "Native presenter control setting differs: " + key)
    require(P.close(settings["stick_base_local_cm"], [0,0,-22.5]), "Native stick pivot differs")
    rows = {}
    for spec in plan["assignments"]:
        c = parts[spec["component_tag"]]
        require(c.get_owner() == aircraft and c.get_attach_parent() == root, "Existing PhysicsBody parent required")
        F.require_pose(c.get_relative_transform(), {"location_cm": spec["required_existing_relative_cm"], "rotation_deg": [0,0,0]}, spec["part"])
        require(P.close(F.xyz(c.get_relative_transform().translation), spec["required_existing_relative_cm"]), "Part origin differs")
        require(c.get_editor_property("static_mesh").get_path_name().split(".")[0] == spec["new_mesh" if new else "old_mesh"], "Unexpected instance mesh: " + spec["part"])
        body = c.get_editor_property("body_instance")
        require(c.get_collision_enabled() == unreal.CollisionEnabled.NO_COLLISION
            # Native five-part readback after preflight1: Custom with collision
            # disabled. Preserve the existing profile instead of renaming it.
            and str(c.get_collision_profile_name()) == "Custom" and not c.is_simulating_physics()
            and not body.get_editor_property("simulate_physics") and not body.get_editor_property("auto_weld")
            and not c.get_editor_property("generate_overlap_events") and not list(c.get_editor_property("override_materials"))
            and c.get_editor_property("mobility") == unreal.ComponentMobility.MOVABLE
            and c.get_editor_property("visible") and not c.get_editor_property("hidden_in_game"), "Visual nonphysical/visibility contract differs")
        require(callable(getattr(c, "modify", None)) and callable(getattr(c, "set_static_mesh", None)), "Native instance setter/Modify unavailable")
        if new:
            mesh = c.get_editor_property("static_mesh")
            require(c.get_num_materials() == mesh.get_num_sections(0) == spec["required_used_sections"], "Effective material inventory differs")
            for i in range(c.get_num_materials()): require(c.get_material(i) == mesh.get_material(i), "Inherited material differs")
        rows[spec["part"]] = c.get_path_name()
    core.update(presenter=presenter.get_path_name(), presenter_settings=settings,
        native_component_refs={key: N.A.object_path(aircraft.get_editor_property(key)) for key in
            ("physics_body", "traversal_collision", "input_router", "flight_model", "hydrodynamics", "dock_fixture", "gangway_clearance_volume", "gangway")})
    return aircraft, rows, core


def main():
    import unreal
    mode = os.environ.get("SEAPLANE_COCKPIT_INSTANCE_MODE", "")
    run = safe_id(os.environ.get("SEAPLANE_COCKPIT_INSTANCE_RUN_ID", ""))
    rotation_run = safe_id(os.environ.get("SEAPLANE_COCKPIT_INSTANCE_ROTATION_RUN_ID", P.ROTATION_RUN))
    rotation_sha = os.environ.get("SEAPLANE_COCKPIT_INSTANCE_ROTATION_SHA256", P.ROTATION_SHA)
    require(rotation_run == P.ROTATION_RUN and rotation_sha == P.ROTATION_SHA, "Only the pinned production rotation audit is eligible")
    output = ROOT / "gates/mcp" / run / "builder.json"
    require(mode in ("APPLY", "AUDIT") and not output.exists(), "Fixed mode and fresh receipt required")
    report = {"schema": SCHEMA, "mode": mode, "run_id": run, "pid": os.getpid(), "map": P.MAP,
        "ok": False, "result": "FAIL", "acceptance_eligible": False, "mutation_started": False,
        "limits": ["Editor reference/persistence proof only; rendered clearance, control travel, client/PSVR2 and visual quality remain UNVERIFIED.",
                   "Static gauges/switches remain decoration; no new physical clearance review is granted."]}
    protected = bindings = None
    try:
        N, F, I = module("make_navigation_scene"), module("make_journey_client_fixture"), module("import_cockpit_close")
        N.clean(unreal)
        require(Path(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())).resolve() == (ROOT / "unreal/SeaplaneVR").resolve()
            and N.world(unreal).get_outermost().get_path_name() == P.MAP, "Exact clean production world/project required")
        plan = P.make_plan(ROOT)
        N.C.equal(plan, P.load(PLAN), "Frozen five-reference plan")
        report["plan_sha256"] = P.sha(PLAN)
        rotation, bindings = receipt(rotation_run, rotation_sha)
        check_rotation(rotation, plan)
        predecessor, more = receipt(rotation["repair_predecessor_run_id"], P.sha(ROOT / "gates/mcp" / rotation["repair_predecessor_run_id"] / "builder.json"))
        require(predecessor.get("mode") == "REPAIR" and predecessor.get("target") == "PRODUCTION"
            and predecessor.get("ok") is True and predecessor.get("result") == "PASS"
            and predecessor.get("map_sha256") == rotation["map_sha256"] and predecessor.get("pid") != rotation["pid"], "Successful repair predecessor differs")
        bindings.update(more)
        bindings.update(rotation["input_sha256"])
        # Do not silently replace historical input hashes with today's execution
        # hashes when a prerequisite source changed after its fresh native audit.
        N.verify_source_bytes(bindings)
        bindings.update({str(ROOT / p): h for p,h in plan["source_and_saved_asset_pins"].items()})
        bindings.update(execution_hashes())
        map_file = ROOT / "unreal/SeaplaneVR/Content" / (P.MAP[6:] + ".umap")
        before_map = P.sha(map_file)
        report.update(before_map_sha256=before_map, rotation_audit_run_id=rotation_run, rotation_audit_sha256=rotation_sha)
        prior = None
        if mode == "APPLY": require(before_map == rotation["map_sha256"], "Only exact rotation-audited map may be assigned")
        else:
            prior, more = receipt(os.environ.get("SEAPLANE_COCKPIT_INSTANCE_PREVIOUS_RUN_ID", ""), os.environ.get("SEAPLANE_COCKPIT_INSTANCE_PREVIOUS_SHA256", ""))
            check_assignment(prior, P.sha(PLAN), rotation_sha, before_map, os.getpid())
            N.verify_source_bytes(prior["input_sha256"])
            bindings.update(more)
        N.verify_source_bytes(bindings)
        protected = content_hashes(map_file)
        if prior: N.C.equal(protected, prior["protected_before"], "Fresh protected packages")
        profile = I.contract.validate()
        subsystem = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
        report["materials"] = {k: I.verify_material(unreal.load_asset(I.package("M_Cockpit_" + k)), v) for k,v in profile["materials"].items()}
        report["meshes"] = {k: I.verify_mesh(unreal.load_asset(I.package(k)), v, subsystem) for k,v in profile["parts"].items()}
        aircraft, paths, core = verify_target(unreal, N, F, plan, rotation, mode == "AUDIT")
        before = observe(unreal, N)
        stable = invariant(before, paths.values())
        if prior:
            N.C.equal(stable, prior["preserved_state"], "Fresh preserved world")
            N.C.equal(core, prior["preserved_aircraft"], "Fresh native aircraft")
        report.update(input_sha256=bindings, protected_before=protected, preserved_state=stable,
            preserved_aircraft=core, component_paths=paths)
        N.clean(unreal); N.verify_source_bytes(bindings)
        if mode == "APPLY":
            require(P.sha(map_file) == before_map and content_hashes(map_file) == protected, "Saved inputs changed before assignment")
            output.parent.mkdir(parents=True, exist_ok=True)
            backup = output.parent / "before-production.umap"
            with map_file.open("rb") as src, backup.open("xb") as dst: shutil.copyfileobj(src, dst)
            require(P.sha(backup) == before_map, "Exact pre-assignment map backup failed")
            report["before_map_backup"] = {"path": str(backup), "sha256": before_map}
            report["mutation_started"] = True
            for spec in plan["assignments"]:
                current = N.components(aircraft)[paths[spec["part"]]]
                current.modify(True)  # UObject::Modify marks the instance package; no SCS/Blueprint edit.
                require(current.set_static_mesh(unreal.load_asset(spec["new_mesh"])), "Native instance mesh setter failed")
            _, actual_paths, actual_core = verify_target(unreal, N, F, plan, rotation, True)
            N.C.equal(actual_paths, paths, "Existing component identities")
            N.C.equal(actual_core, core, "Native aircraft preservation")
            N.C.equal(invariant(observe(unreal, N), paths.values()), stable, "Only five references may change")
            N.verify_source_bytes(bindings)
            require(set(dirty_package_names(unreal)) == {P.MAP}, "Only target map may be dirty")
            require(unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level(), "Explicit target map save failed")
        # FPyReferenceCollector keeps wrapped UObjects alive. In assignment2 the
        # local dirty-Package list pinned the old map and LoadLevel fatally failed.
        # Release actor/component returns too; all remaining snapshots are POD.
        aircraft = current = _ = None
        require(unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level(P.MAP), "Saved target reload failed")
        _, actual_paths, actual_core = verify_target(unreal, N, F, plan, rotation, True)
        N.C.equal(actual_paths, paths, "Saved component identities")
        N.C.equal(actual_core, core, "Saved native aircraft preservation")
        N.C.equal(invariant(observe(unreal, N), paths.values()), stable, "Saved world preservation")
        N.clean(unreal); N.verify_source_bytes(bindings)
        require(content_hashes(map_file) == protected, "Protected packages changed")
        if mode == "AUDIT": require(P.sha(map_file) == before_map, "Read-only audit changed target bytes")
        report.update(ok=True, result="SAVED_FIVE_REFERENCES_VERIFIED" if mode == "APPLY" else "FRESH_FIVE_REFERENCES_VERIFIED",
            map_sha256=P.sha(map_file), fresh_process_audit=mode == "AUDIT", protected_unchanged=True)
    except Exception as error:
        report.update(error=str(error), traceback=traceback.format_exc(), partial_work_requires_inspection=report["mutation_started"])
    finally:
        try:
            if protected is not None:
                report["protected_unchanged"] = content_hashes(map_file) == protected
                if not report["protected_unchanged"]: report.update(ok=False, result="FAIL")
            if bindings is not None:
                report["source_inputs_unchanged"] = all(Path(p).is_file() and P.sha(p) == h for p,h in bindings.items())
                if not report["source_inputs_unchanged"]: report.update(ok=False, result="FAIL")
        except Exception as error:
            report.update(ok=False, result="FAIL", final_readback_error=str(error))
        output.parent.mkdir(parents=True, exist_ok=True)
        with output.open("x", encoding="utf-8") as stream: json.dump(report, stream, indent=2, allow_nan=False); stream.write("\n")
    return report


if __name__ in ("__main__", "__seaplane_mcp_builder__"):
    main()
