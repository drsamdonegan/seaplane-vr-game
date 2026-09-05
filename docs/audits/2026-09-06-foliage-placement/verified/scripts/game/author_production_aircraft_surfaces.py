"""Fixed MCP AUTHOR/APPLY/AUDIT for two materials and ten instance overrides."""
from copy import deepcopy
from pathlib import Path
import importlib.util
import json
import os
import shutil
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RECOVERY_RUN = "cockpit-instance-recovery-1"
RECOVERY_SHA = "9a83cfb8f09ddeb6c04d07bf020b3fffd2ab664018d1d87a052f3fbd1fcbe0bd"
BASE_MAP_SHA = "eb46bbab852fc292587628ba05d1e815b0790acbb77cdfdca7876da8d6cda263"


def module(name):
    spec = importlib.util.spec_from_file_location("_surface_operation_" + name, HERE / (name + ".py"))
    result = importlib.util.module_from_spec(spec); spec.loader.exec_module(result)
    return result


A, H, R = module("assign_production_cockpit"), module("aircraft_surface_materials"), module("recover_production_cockpit")
P, require = A.P, H.require


def material_files():
    folder = ROOT / "unreal/SeaplaneVR/Content" / H.DEST[6:]
    return {str(p): P.sha(p) for p in sorted(folder.rglob("*")) if p.is_file()}


def require_material_files(files):
    expected = {str(ROOT / "unreal/SeaplaneVR/Content" / (H.material_path(role)[6:] + ".uasset")) for role in H.MATERIALS}
    require(set(files) == expected, "Exactly two saved owned material packages required")


def protected_files(target):
    folder = ROOT / "unreal/SeaplaneVR/Content" / H.DEST[6:]
    return {p: h for p,h in A.content_hashes(target).items() if not Path(p).is_relative_to(folder)}


def check_previous(record, mode, map_sha, map_renewal=False):
    previous_mode = "AUTHOR" if mode == "APPLY" else "APPLY"
    previous_result = "MATERIALS_SAVED_SHADER_VERIFIED" if mode == "APPLY" else "SAVED_TEN_OVERRIDES_VERIFIED"
    require(record.get("schema") == H.SCHEMA and record.get("mode") == previous_mode
        and record.get("result") == previous_result and record.get("ok") is True
        and record.get("acceptance_eligible") is False and record.get("map") == H.MAP
        and (record.get("map_sha256") == map_sha or (mode == "AUDIT" and map_renewal)) and record.get("authored_sha256") == H.identity()
        and record.get("protected_unchanged") is True and record.get("source_inputs_unchanged") is True,
        "Exact successful material/assignment predecessor required")


def verified_water_rollback(previous, current_map_sha, native_contract):
    """Bridge only the retained full-semantic rollback; never rewrite old evidence."""
    if previous.get("map_sha256") == current_map_sha:
        return {}
    rollback, pins = A.receipt("water-grazing-rollback-1",
        "b5bdf715e176962d3a79a8b11915c16aea2949778c8e156277773daaff3ee476")
    require(previous.get("map_sha256") == "39b119da5dc841857a152f7e121b3873b39318e12b90f4ca25d44488941a1ff6"
        and rollback.get("schema") == "water-grazing-control-v1" and rollback.get("mode") == "ROLLBACK"
        and rollback.get("result") == "WATER_EDGE_SLOT_RESTORED" and rollback.get("ok") is True
        and rollback.get("map") == H.MAP and rollback.get("map_sha256") == current_map_sha
        and rollback.get("rollback_semantics_verified") is True
        and rollback.get("protected_unchanged") is True and rollback.get("source_inputs_unchanged") is True
        and rollback.get("acceptance_eligible") is False and rollback.get("pid") != os.getpid(),
        "Exact completed water rollback and fresh process required")
    native_contract.C.equal(material_invariant(rollback["baseline_world"], previous["component_paths"].values()),
        previous["preserved_world"], "Rollback restores prior full aircraft-surface world")
    return pins


def material_invariant(state, paths):
    value = deepcopy(state)
    require(len(paths) == len(set(paths)) == 10, "Exact ten component identities required")
    for path in paths:
        matches = [row["components"][path] for row in value["actors"].values() if path in row["components"]]
        require(len(matches) == 1, "Missing/duplicate material target")
        for key in ("materials", "override_materials"):
            require(key in matches[0], "Missing native material observation")
            matches[0][key] = "intentional_ten_slot0_overrides"
    return value


def current_native(unreal, N, recovery, assigned):
    """Revalidate saved assets/defaults/world using CURRENT compiled code.

    Historical DLL/source hashes are retained as history, not silently rebound or
    required to match after build10. Native contracts and old asset bytes remain.
    """
    F = module("make_journey_client_fixture")
    prerequisite = recovery["native_prerequisites"]
    p = prerequisite["fixture_prerequisites"]["derived_profile"]
    navplan = prerequisite["authored_identity"]["plan"]
    observed = N.C.archive(ROOT)[0]["observation"]
    original, _ = module("repair_journey_rotations").archive(ROOT, "PRODUCTION")
    data = unreal.load_asset(F.DATA)
    N.C.equal(F.defaults_snapshot(data), prerequisite["fixture_prerequisites"]["defaults"], "Saved aircraft defaults")
    # Current package bytes were matched to the recovery inventory before loads.
    meshes = {name: unreal.load_asset("/Game/SeaplaneVR/Island/NavRuntime_V1/" + name)
              for name in prerequisite["native_asset_preflight"]}
    materials = {role: unreal.load_asset(path) for role,path in navplan["material_roles"].items()}
    scene = N.verify_assembled(unreal, observed, navplan, F, p, data, meshes, materials,
        unreal.load_asset(p["traversal"]["asset"]), prerequisite["authored_sha256"], original["supplemental_preservation"])
    N.C.equal(R.scene_semantics(scene), R.scene_semantics(recovery["scene"]), "Preserved full production scene")
    rotation = P.load(ROOT / "gates/mcp" / P.ROTATION_RUN / "builder.json")
    actor, _, core = A.verify_target(unreal, N, F, P.make_plan(ROOT), rotation, True)
    N.C.equal(core, recovery["preserved_aircraft"], "Preserved native controls/anchors/presenter")
    selected = H.scope(unreal, actor, ROOT, assigned)
    overrides = {row["part"]: H.material_path(row["role"]) for row in H.plan(ROOT)["assignments"]}
    visuals = {}
    parts = {}
    for component in actor.get_components_by_class(unreal.StaticMeshComponent):
        for tag in component.get_editor_property("component_tags"):
            if str(tag).startswith("seaplane-part:"):
                name = str(tag)[14:]
                require(name not in parts, "Duplicate native part")
                parts[name] = component
    require(set(parts) == set(recovery["visuals"]), "Preserved28-part inventory differs")
    for name, before in recovery["visuals"].items():
        component = parts[name]
        require(component.get_path_name() == before["instance"] and component.get_attach_parent().get_path_name() == before["parent"], "Part identity/parent differs")
        expected = deepcopy(before["native_readback"])
        if assigned and name in overrides:
            path = overrides[name] + "." + overrides[name].rsplit("/",1)[1]
            expected.update(materials=[path], override_materials=[path])
        actual = R.visual_facts(N, component)
        N.C.equal(actual, expected, "Preserved native part " + name)
        visuals[name] = actual
    return actor, {name: c.get_path_name() for name,c in selected.items()}, core, scene, visuals


def main():
    import unreal
    mode = os.environ.get("SEAPLANE_AIRCRAFT_SURFACES_MODE", "")
    run = A.safe_id(os.environ.get("SEAPLANE_AIRCRAFT_SURFACES_RUN_ID", ""))
    output = ROOT / "gates/mcp" / run / "builder.json"
    require(mode in ("AUTHOR", "APPLY", "AUDIT") and not output.exists(), "Fixed mode/fresh receipt required")
    report = {"schema": H.SCHEMA, "mode": mode, "run_id": run, "pid": os.getpid(), "map": H.MAP,
        "authored_sha256": H.identity(), "ok": False, "result": "FAIL", "acceptance_eligible": False,
        "mutation_started": False, "limits": ["Material graph and instance persistence proof only; actual pixels/client/PSVR2 remain required.",
            "Historical recovery execution fingerprints stay historical; this run freezes current source/DLL separately."]}
    protected = execution = assets_before = None
    try:
        N = module("make_navigation_scene")
        N.clean(unreal)
        require(Path(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())).resolve() == (ROOT / "unreal/SeaplaneVR").resolve()
            and N.world(unreal).get_outermost().get_path_name() == H.MAP, "Exact clean production project/world required")
        map_file = ROOT / "unreal/SeaplaneVR/Content" / (H.MAP[6:] + ".umap")
        before_map = P.sha(map_file)
        recovery, recovery_pin = A.receipt(RECOVERY_RUN, RECOVERY_SHA)
        require(recovery["schema"] == R.SCHEMA and recovery["ok"] is True
            and recovery["result"] == "RETAINED_CANDIDATE_NATIVE_CONTRACTS_VERIFIED"
            and recovery["map_sha256"] == BASE_MAP_SHA and recovery["acceptance_eligible"] is False
            and recovery["protected_unchanged"] is True, "Exact recovered cockpit required")
        historical_assets = recovery["protected_before"]
        N.verify_source_bytes(historical_assets)  # Original Content bytes; no old source/DLL equality.
        protected = protected_files(map_file)
        execution = A.execution_hashes(); execution.update(recovery_pin)
        execution[str(ROOT / H.PROFILE)] = H.PROFILE_SHA
        report.update(recovery_receipt_sha256=RECOVERY_SHA, historical_execution_sha256=recovery["input_sha256"],
            current_execution_sha256=execution, protected_before=protected, before_map_sha256=before_map, plan=H.plan(ROOT))
        previous = None
        assets_before = material_files()
        if mode == "AUTHOR":
            require(before_map == BASE_MAP_SHA and not assets_before, "AUTHOR requires exact recovered map/empty owned destination")
        else:
            previous, more = A.receipt(os.environ.get("SEAPLANE_AIRCRAFT_SURFACES_PREVIOUS_RUN_ID", ""),
                os.environ.get("SEAPLANE_AIRCRAFT_SURFACES_PREVIOUS_SHA256", ""))
            renewal = verified_water_rollback(previous, before_map, N) if mode == "AUDIT" else {}
            check_previous(previous, mode, before_map, bool(renewal))
            if renewal:
                execution.update(renewal)
                report["map_renewal_from_verified_water_rollback"] = renewal
            require(mode != "AUDIT" or previous["pid"] != os.getpid(), "AUDIT requires a different editor PID")
            require_material_files(assets_before)
            N.C.equal(assets_before, previous["material_files"], "Exact predecessor material bytes")
            execution.update(more)
            report["predecessor_run_id"] = previous["run_id"]
            report["materials"] = H.verify_materials(unreal)
        actor, paths, core, scene, visuals = current_native(unreal, N, recovery, mode == "AUDIT")
        state = A.observe(unreal, N)
        stable = material_invariant(state, paths.values())
        if mode == "AUDIT": N.C.equal(stable, previous["preserved_world"], "Fresh preserved world")
        report.update(component_paths=paths, native_aircraft=core, native_scene=scene, before_visuals=visuals, preserved_world=stable)
        N.clean(unreal); N.verify_source_bytes(execution)
        require(protected_files(map_file) == protected and P.sha(map_file) == before_map, "Input bytes changed before operation")
        if mode == "AUTHOR":
            report["mutation_started"] = True
            report["materials"] = H.create_materials(unreal)
            N.C.equal(A.observe(unreal, N), state, "AUTHOR must not change world")
        elif mode == "APPLY":
            require(before_map == BASE_MAP_SHA, "APPLY only targets retained recovered cockpit")
            output.parent.mkdir(parents=True, exist_ok=True)
            backup = output.parent / "before-surfaces.umap"
            with map_file.open("rb") as src, backup.open("xb") as dst: shutil.copyfileobj(src, dst)
            require(P.sha(backup) == before_map, "Exact map backup failed")
            report["before_map_backup"] = {"path": str(backup), "sha256": before_map}
            report["mutation_started"] = True
            report["assignments"] = H.apply_overrides(unreal, actor, ROOT)
            _, after_paths, _, _, _ = current_native(unreal, N, recovery, True)
            N.C.equal(after_paths, paths, "Same ten native components")
            N.C.equal(material_invariant(A.observe(unreal, N), paths.values()), stable, "Only ten slot0 material overrides may change")
            N.verify_source_bytes(execution)
            require(set(A.dirty_package_names(unreal)) == {H.MAP}, "Only target map may be dirty")
            require(unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level(), "Explicit world save failed")
        if mode != "AUTHOR":
            actor = _ = None  # No Package/actor/component containers survive old-world cleanup.
            require(unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level(H.MAP), "Saved map reload failed")
            _, after_paths, after_core, after_scene, after_visuals = current_native(unreal, N, recovery, True)
            N.C.equal(after_paths, paths, "Saved native component identities")
            N.C.equal(after_core, core, "Saved controls/physics/anchors")
            N.C.equal(material_invariant(A.observe(unreal, N), paths.values()), stable, "Saved world preservation")
            report.update(after_visuals=after_visuals, native_scene=after_scene)
        files = material_files(); require_material_files(files)
        report["materials"] = H.verify_materials(unreal)
        if mode != "AUTHOR": N.C.equal(files, assets_before, "Owned material bytes unchanged")
        N.clean(unreal); N.verify_source_bytes(execution)
        require(protected_files(map_file) == protected, "Original packages changed")
        if mode != "APPLY": require(P.sha(map_file) == before_map, "Read-only world stage changed map bytes")
        report.update(ok=True, result={"AUTHOR":"MATERIALS_SAVED_SHADER_VERIFIED","APPLY":"SAVED_TEN_OVERRIDES_VERIFIED", "AUDIT":"FRESH_TEN_OVERRIDES_VERIFIED"}[mode],
            material_files=files, map_sha256=P.sha(map_file), protected_unchanged=True, fresh_process_audit=mode == "AUDIT")
    except Exception as error:
        report.update(error=str(error), traceback=traceback.format_exc(), partial_work_requires_inspection=report["mutation_started"])
    finally:
        try:
            if protected is not None:
                report["protected_unchanged"] = protected_files(map_file) == protected
                if not report["protected_unchanged"]: report.update(ok=False, result="FAIL")
            if execution is not None:
                report["source_inputs_unchanged"] = all(Path(p).is_file() and P.sha(p) == h for p,h in execution.items())
                if not report["source_inputs_unchanged"]: report.update(ok=False, result="FAIL")
            report["final_material_files"] = material_files()
        except Exception as error: report.update(ok=False, result="FAIL", final_readback_error=str(error))
        output.parent.mkdir(parents=True, exist_ok=True)
        with output.open("x", encoding="utf-8") as stream: json.dump(report, stream, indent=2, allow_nan=False); stream.write("\n")
    return report


if __name__ in ("__main__", "__seaplane_mcp_builder__"): main()
