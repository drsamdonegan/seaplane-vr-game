"""Read-only fresh-editor audit of the exact saved assignment2 crash candidate.

The predecessor remains failed/RUNNING with no builder receipt. This operation
does not create an APPLY success and never changes or reloads the current level.
"""
from pathlib import Path
from copy import deepcopy
import json
import os
import traceback
import importlib.util

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ARCHIVE = "docs/audits/2026-09-05-cockpit-close-visual/assignment-crash-2"
MANIFEST_SHA = "37facb49e0d8853d254272a827d2c9de94cd10aac9e3db71029b22b699bdce0b"
CANDIDATE_SHA = "eb46bbab852fc292587628ba05d1e815b0790acbb77cdfdca7876da8d6cda263"
SCHEMA = "production-cockpit-crash-recovery-v1"


def module(name):
    spec = importlib.util.spec_from_file_location("_cockpit_recovery_" + name, HERE / (name + ".py"))
    value = importlib.util.module_from_spec(spec); spec.loader.exec_module(value)
    return value


A = module("assign_production_cockpit")
P, require = A.P, A.require


def archive(root, pid):
    folder = Path(root) / ARCHIVE
    manifest = folder / "manifest.json"
    require(P.sha(manifest) == MANIFEST_SHA, "Exact crash archive required")
    value = P.load(manifest)
    require(value["status"] == "FAIL_CRASH_DURING_RELOAD_AFTER_MAP_SAVE" and value["wrapper_status"] == "RUNNING"
        and value["builder_receipt_missing"] is True and value["actual_assignment_mutations"] == 1
        and value["acceptance_eligible"] is False and value["pid"] == 34840 and pid != value["pid"]
        and value["saved_map_sha256"] == CANDIDATE_SHA and len(value["payloads"]) == 8, "Wrong crash checkpoint/fresh PID")
    pins, payloads = {str(manifest): MANIFEST_SHA}, {}
    for row in value["payloads"]:
        path = (folder / row["archive"]).resolve()
        require(path.is_relative_to(folder.resolve()) and row["source"] not in payloads
            and path.stat().st_size == row["bytes"] and P.sha(path) == row["sha256"], "Crash archive payload changed")
        pins[str(path)] = row["sha256"]; payloads[row["source"]] = path
    wrapper = P.load(payloads["gates/mcp/cockpit-instance-assign-2/receipt.json"])
    require(wrapper["status"] == "RUNNING" and wrapper["operation"] == "assign_production_cockpit"
        and wrapper["pid"] == 34840 and wrapper["run_id"] == "cockpit-instance-assign-2"
        and wrapper["acceptance_eligible"] is False, "Failed invocation identity differs")
    require(not (Path(root) / "gates/mcp/cockpit-instance-assign-2/builder.json").exists(), "Do not replace missing failed builder proof with invented success")
    require(P.sha(payloads["gates/mcp/cockpit-instance-assign-2/before-production.umap"]) == P.ROTATION_MAP_SHA
        and P.sha(payloads["unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap"]) == CANDIDATE_SHA,
        "Exact before/saved candidate bytes differ")
    log = payloads["gates/cockpit-instance-editor-1.log"].read_text(encoding="utf-8-sig", errors="replace")
    require("FPyReferenceCollector::AddReferencedObjects( Package " + P.MAP in log and "World Memory Leaks" in log,
        "Actual package-reference crash evidence absent")
    require(P.sha(payloads["scripts/game/assign_production_cockpit.py"]) == wrapper["source_hashes"]["scripts\\game\\assign_production_cockpit.py"]
        and P.sha(payloads["docs/vr/cockpit_production_plan.json"]) == P.sha(Path(root) / "docs/vr/cockpit_production_plan.json"),
        "Archived source/plan binding differs")
    return value, pins


def visual_facts(N, component):
    # SCS templates may have no Actor owner. Read component properties directly;
    # the world observer deliberately requires an owner and is not valid here.
    body = component.get_editor_property("body_instance")
    return {"class": component.get_class().get_path_name(),
        "tags": sorted(str(v) for v in component.get_editor_property("component_tags")),
        "relative_transform": N.A.transform(component.get_relative_transform()),
        "attach_socket": str(component.get_attach_socket_name()),
        "mobility": str(component.get_editor_property("mobility")),
        **{key: bool(component.get_editor_property(key)) for key in
            ("visible", "hidden_in_game", "render_in_main_pass", "cast_shadow", "generate_overlap_events")},
        "simulating_physics": bool(component.is_simulating_physics()),
        "simulate_physics": bool(body.get_editor_property("simulate_physics")),
        "auto_weld": bool(body.get_editor_property("auto_weld")),
        "collision_enabled": str(component.get_collision_enabled()),
        "collision_profile": str(component.get_collision_profile_name()),
        "collision_object_type": str(component.get_collision_object_type()),
        "collision_responses": body.get_editor_property("collision_responses").export_text(),
        "mesh": N.A.object_path(component.get_editor_property("static_mesh")),
        "materials": [N.A.object_path(component.get_material(i)) for i in range(component.get_num_materials())],
        "override_materials": [N.A.object_path(m) for m in component.get_editor_property("override_materials")]}


def verify_all_visuals(unreal, N, F, actor, plan):
    """Compare all 28 saved instances with the protected native BP templates.

Only the five new meshes and their inherited material lists may differ. Full
navigation/world/default/anchor contracts are checked separately below.
"""
    V = module("make_journey_aircraft_visual")
    bp = unreal.load_asset(F.BLUEPRINT)
    templates = V.tagged_components(unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem), bp)
    parts = {}
    for component in actor.get_components_by_class(unreal.StaticMeshComponent):
        for tag in component.get_editor_property("component_tags"):
            if str(tag).startswith("seaplane-part:"):
                name = str(tag).split(":", 1)[1]
                require(name not in parts, "Duplicate current visual part")
                parts[name] = component
    require(len(parts) == len(templates) == 28 and parts.keys() == templates.keys(), "Full 28-part template inventory differs")
    overrides = {row["part"]: row["new_mesh"] for row in plan["assignments"]}
    library = unreal.SubobjectDataBlueprintFunctionLibrary
    roots = actor.get_editor_property("physics_body")
    rows = {}
    for name, (_, data, template) in templates.items():
        expected_parent = library.get_object_for_blueprint(library.get_data(library.get_parent_handle(data)), bp)
        parent_parts = [n for n, (_, _, t) in templates.items() if t == expected_parent]
        require(len(parent_parts) == 1 or expected_parent.get_name() == "PhysicsBody", "Unexpected template parent")
        parent = parts[parent_parts[0]] if parent_parts else roots
        component = parts[name]
        require(component.get_attach_parent() == parent, "Current visual parent differs: " + name)
        expected, actual = visual_facts(N, template), visual_facts(N, component)
        if name in overrides:
            mesh = unreal.load_asset(overrides[name])
            expected["mesh"] = mesh.get_path_name()
            expected["materials"] = [N.A.object_path(mesh.get_material(i)) for i in range(mesh.get_num_sections(0))]
        N.C.equal(actual, expected, "Native protected template/instance " + name)
        rows[name] = {"instance": component.get_path_name(), "template": template.get_path_name(),
            "parent": parent.get_path_name(), "native_readback": actual}
    return rows


def scene_semantics(scene):
    value = deepcopy(scene)
    digest = value["preserved"].pop("observable_state_sha256")
    require(isinstance(digest, str) and len(digest) == 64 and all(c in "0123456789abcdef" for c in digest), "Native observation hash missing")
    # verify_preserved already compares every decoded actor/component field with
    # C.equal's source-reviewed Color-address normalization. Its diagnostic hash
    # is over raw reprs and therefore contains process-specific allocation text.
    return value


def main():
    import unreal
    run = A.safe_id(os.environ.get("SEAPLANE_COCKPIT_RECOVERY_RUN_ID", ""))
    output = ROOT / "gates/mcp" / run / "builder.json"
    require(not output.exists(), "Fresh fixed recovery receipt required")
    report = {"schema": SCHEMA, "mode": "RECOVERY_AUDIT", "run_id": run, "pid": os.getpid(), "map": P.MAP,
        "ok": False, "result": "FAIL", "mutation_started": False, "acceptance_eligible": False,
        "predecessor_status": "FAIL_CRASH_DURING_RELOAD_AFTER_MAP_SAVE", "predecessor_success": False,
        "limits": ["New read-only native audit; the crashed APPLY remains failed and its final builder proof remains absent.",
            "The crashed run's unpersisted full before/after snapshot is unavailable; compare current full scene contracts and all28 protected BP templates instead.",
            "No rendered clearance, moving controls, client/PSVR2 or visual-quality acceptance."]}
    protected = pins = None
    try:
        N, I = module("make_navigation_scene"), module("import_cockpit_close")
        N.clean(unreal)
        require(Path(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())).resolve() == (ROOT / "unreal/SeaplaneVR").resolve()
            and N.world(unreal).get_outermost().get_path_name() == P.MAP, "Exact fresh loaded production candidate required")
        failed, pins = archive(ROOT, os.getpid())
        map_file = ROOT / "unreal/SeaplaneVR/Content" / (P.MAP[6:] + ".umap")
        require(P.sha(map_file) == CANDIDATE_SHA, "Only exact retained saved crash candidate is eligible")
        protected = A.content_hashes(map_file)
        plan = P.make_plan(ROOT); N.C.equal(plan, P.load(A.PLAN), "Fixed assignment plan")
        rotation, more = A.receipt(P.ROTATION_RUN, P.ROTATION_SHA); pins.update(more)
        A.check_rotation(rotation, plan)
        pins.update(rotation["input_sha256"]); N.verify_source_bytes(pins)
        pins.update(A.execution_hashes())
        R = module("repair_journey_rotations")
        original, more = R.archive(ROOT, "PRODUCTION"); pins.update(more)
        native = {}
        observed, navplan, F, p, _, traversal, data, meshes, materials, more = N.preflight(unreal, "p1j-corrected-fixture-fresh-audit-1", native)
        N.verify_source_bytes(pins)
        pins.update(more)
        require(native["authored_sha256"] == rotation["authored_sha256"], "Preserved production authored identity differs")
        scene = N.verify_assembled(unreal, observed, navplan, F, p, data, meshes, materials, traversal,
            rotation["authored_sha256"], original["supplemental_preservation"])
        N.C.equal(scene_semantics(scene), scene_semantics(rotation["scene"]), "Full production scene/defaults/navigation/anchors")
        report["historical_observation_sha256"] = rotation["scene"]["preserved"]["observable_state_sha256"]
        report["observation_hash_scope"] = "Raw diagnostic hash contains process-specific Color reprs; full decoded native state is independently compared by verify_preserved."
        profile = I.contract.validate()
        subsystem = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
        report["materials"] = {k: I.verify_material(unreal.load_asset(I.package("M_Cockpit_" + k)), v) for k,v in profile["materials"].items()}
        report["meshes"] = {k: I.verify_mesh(unreal.load_asset(I.package(k)), v, subsystem) for k,v in profile["parts"].items()}
        actor, paths, core = A.verify_target(unreal, N, F, plan, rotation, True)
        report["visuals"] = verify_all_visuals(unreal, N, F, actor, plan)
        report.update(scene=scene, native_prerequisites=native, component_paths=paths, preserved_aircraft=core,
            protected_before=protected, input_sha256=pins, plan_sha256=P.sha(A.PLAN), crash_manifest_sha256=MANIFEST_SHA)
        N.clean(unreal); N.verify_source_bytes(pins)
        require(P.sha(map_file) == CANDIDATE_SHA and A.content_hashes(map_file) == protected, "Read-only recovery changed saved bytes")
        report.update(ok=True, result="RETAINED_CANDIDATE_NATIVE_CONTRACTS_VERIFIED", map_sha256=CANDIDATE_SHA,
            fresh_process_audit=True, protected_unchanged=True, level_reload_performed=False)
    except Exception as error:
        report.update(error=str(error), traceback=traceback.format_exc())
    finally:
        try:
            if protected is not None:
                report["protected_unchanged"] = A.content_hashes(map_file) == protected and P.sha(map_file) == CANDIDATE_SHA
                if not report["protected_unchanged"]: report.update(ok=False, result="FAIL")
            if pins is not None:
                report["source_inputs_unchanged"] = all(Path(p).is_file() and P.sha(p) == h for p,h in pins.items())
                if not report["source_inputs_unchanged"]: report.update(ok=False, result="FAIL")
        except Exception as error: report.update(ok=False, result="FAIL", final_readback_error=str(error))
        output.parent.mkdir(parents=True, exist_ok=True)
        with output.open("x", encoding="utf-8") as stream: json.dump(report, stream, indent=2, allow_nan=False); stream.write("\n")
    return report


if __name__ in ("__main__", "__seaplane_mcp_builder__"): main()
