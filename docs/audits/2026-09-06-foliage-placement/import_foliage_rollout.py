"""Fixed remaining20 mesh batch and one fresh21 audit, invoked through Unreal MCP."""
from pathlib import Path
import importlib.util
import json
import os
import traceback
import unreal

ROOT = Path(__file__).resolve().parents[2]
RUNS = ROOT / "gates/foliage-rollout"


def load_module(name):
    spec = importlib.util.spec_from_file_location("_foliage_rollout_" + name, Path(__file__).with_name(name + ".py"))
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


c = load_module("foliage_rollout_profile")


def content_hashes():
    content = ROOT / "unreal/SeaplaneVR/Content"
    return {p.relative_to(ROOT).as_posix(): c.sha(p) for p in sorted(content.rglob("*"))
            if p.is_file() and p.suffix in (".uasset", ".umap", ".ubulk", ".uexp")}


def execution_hashes():
    names = ("foliage_rollout_profile", "foliage_rollout_recovery", "import_foliage_rollout", "verify_foliage_rollout", "foliage_pilot_profile",
        "import_foliage_pilot", "verify_foliage_pilot", "verify_navigation_import", "import_s21", "assign_production_cockpit",
        "cockpit_production_plan", "make_navigation_scene", "navigation_scene_contract", "audit_navigation_scene")
    return {**c.native_source_bindings(ROOT), c.MODULE: c.sha(ROOT / c.MODULE),
            **{f"scripts/game/{name}.py": c.sha(ROOT / f"scripts/game/{name}.py") for name in names}}


def destination_files():
    folder = c.package(ROOT, c.NAMES[0]).parent
    return {p.relative_to(folder).as_posix(): c.sha(p) for p in folder.rglob("*") if p.is_file()}


def collect(mesh, lod, run_id, expected):
    row = json.loads(unreal.SeaplaneFoliagePilotAuditLibrary.export_foliage_pilot_mesh_readback(mesh, lod, run_id))
    c.require(row.get("ok") is True, "native foliage collection failed: " + str(row.get("error")))
    row["sha256"], row["material_sha256"] = c.sha(row["file"]), c.sha(row["material_file"])
    for kind in ("file", "material_file"):
        c.native_file(ROOT, row, run_id, kind)
    c.require(row["source_triangles"] == row["render_triangles"] == expected["triangles"], "native triangle count differs")
    for key in ("source_bounds_cm", "render_bounds_cm"):
        c.check_triangle_bounds(row[key], expected)
    slots = [v["imported_slot_name"] for v in row["material_slots"]]
    c.require(len(slots) == len(set(slots)) and set(slots) == set(expected["material_slots"]), "native named slots differ")
    return row


def native_negative_controls(spec, run_id):
    library = unreal.SeaplaneFoliagePilotAuditLibrary
    source = unreal.load_asset(spec["source_mesh"])
    pilot = unreal.load_asset(spec["derivative_mesh_proposed"])
    cases = {"original_lod1": (source, 1, run_id+"-negative"),
             "derivative_lod4": (pilot, 4, run_id+"-negative"),
             "unsafe_run": (source, 0, "../invalid")}
    result = {}
    for label, args in cases.items():
        row = json.loads(library.export_foliage_pilot_mesh_readback(*args))
        c.require(row.get("ok") is False and bool(row.get("error")), "native negative unexpectedly accepted: " + label)
        result[label] = row
    row = json.loads(library.inspect_foliage_hism(None))
    c.require(row.get("ok") is False and bool(row.get("error")), "native null HISM unexpectedly accepted")
    result["missing_hism"] = row
    return result


def one(base, contract, spec, mode, run_id, row):
    """The accepted pilot's ordered import operations, now one exact named row."""
    editor = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
    name = spec["prototype"]
    source = unreal.load_asset(spec["source_mesh"])
    c.require(isinstance(source, unreal.StaticMesh) and source.get_path_name() == spec["source_mesh"]
              and source.get_num_lods() == 1, "wrong original/LOD inventory")
    source_data = source.get_editor_property("asset_import_data")
    row["inherited_pipeline"] = base.pipeline_facts(source_data)
    original_collision = base.common.collision_facts(source)
    row["readbacks"]["original"] = collect(source, 0, run_id + "-original", spec["lods"][0])
    original = row["readbacks"]["original"]
    c.require(not source.get_editor_property("nanite_settings").get_editor_property("enabled"), "original unexpectedly Nanite")
    if mode == "PREFLIGHT":
        return
    target = spec["derivative_mesh_proposed"]
    if mode == "IMPORT":
        c.require(name != c.NAMES[0] and not unreal.EditorAssetLibrary.does_asset_exist(target)
                  and not c.package(ROOT, name).exists(), "never overwrite an existing derivative")
        row["mutation_started"] = True
        mesh = unreal.EditorAssetLibrary.duplicate_asset(spec["source_mesh"], target)
        c.require(isinstance(mesh, unreal.StaticMesh) and mesh.get_path_name() == target, "wrong duplicate result")
        data = mesh.get_editor_property("asset_import_data")
        c.require(data is not source_data and data.get_outermost() == mesh.get_outermost()
                  and mesh.get_editor_property("body_setup") is not source.get_editor_property("body_setup"), "unsafe duplicate subobject ownership")
        clone = collect(mesh, 0, run_id + "-clone", spec["lods"][0])
        base.equal_lod0(original, clone)
        row["readbacks"]["clone_before"] = clone
        pipeline, row["applied_pipeline"] = base.new_pipeline()
        data.set_pipelines([pipeline])
        row["normalized_pipeline"] = base.pipeline_facts(data)
        for lod in spec["lods"][1:]:
            level = lod["lod"]
            c.require(c.sha(ROOT / lod["fbx"]["file"]) == lod["fbx"]["sha256"], "lower FBX changed")
            c.require(editor.import_lod(mesh, level, str(ROOT / lod["fbx"]["file"])) == level
                      and mesh.get_num_lods() == level + 1, "custom LOD import/index failed")
            reduction = editor.get_lod_reduction_settings(mesh, level)
            ratios = {k: float(reduction.get_editor_property(k)) for k in ("percent_triangles", "percent_vertices")}
            c.require(all(abs(v-1) < 1e-6 for v in ratios.values()), "unexpected auto reduction")
            row.setdefault("reduction", {})[str(level)] = ratios
            build = editor.get_lod_build_settings(mesh, level)
            for key, value in {"use_full_precision_u_vs": True, "generate_lightmap_u_vs": False,
                "recompute_normals": False, "recompute_tangents": False}.items():
                build.set_editor_property(key, value)
            editor.set_lod_build_settings(mesh, level, build)
            row["readbacks"]["import_lod" + str(level)] = collect(mesh, level, run_id + "-lod" + str(level), lod)
            kept = collect(mesh, 0, run_id + "-keep" + str(level), spec["lods"][0])
            base.equal_lod0(original, kept)
            row["readbacks"]["lod0_after" + str(level)] = kept
        for index, slot in enumerate(mesh.get_editor_property("static_materials")):
            slot_name = str(slot.get_editor_property("imported_material_slot_name"))
            c.require(slot_name in spec["material_mapping"], "unknown material slot")
            material = unreal.load_asset(spec["material_mapping"][slot_name])
            c.require(material is not None, "missing retained material")
            mesh.set_material(index, material)
        c.require(editor.set_lod_screen_sizes(mesh, contract["screen_sizes"]), "screen-size setter failed")
        for key in ("negative_bounds_extension", "positive_bounds_extension"):
            mesh.set_editor_property(key, unreal.Vector(0, 0, 0))
        bounds = base.common.mesh_bounds(mesh)
        union = spec["all_lod_union_bounds_unreal_cm"]
        negative = [max(0, bounds["min_cm"][i]-union[0][i]) for i in range(3)]
        positive = [max(0, union[1][i]-bounds["max_cm"][i]) for i in range(3)]
        mesh.set_editor_property("negative_bounds_extension", unreal.Vector(*negative))
        mesh.set_editor_property("positive_bounds_extension", unreal.Vector(*positive))
        row["bounds_policy"] = {"base": bounds, "negative": negative, "positive": positive}
        unreal.EditorAssetLibrary.set_metadata_tag(mesh, "SeaplaneVR.FoliagePilot", c.PLAN_SHA)
        c.require(unreal.EditorAssetLibrary.save_loaded_asset(mesh, False), "derivative save failed")
    else:
        mesh = unreal.load_asset(target)
    c.require(isinstance(mesh, unreal.StaticMesh) and mesh.get_path_name() == target and mesh.get_num_lods() == 4,
              "saved derivative identity/LOD differs")
    c.require(unreal.EditorAssetLibrary.get_metadata_tag(mesh, "SeaplaneVR.FoliagePilot") == c.PLAN_SHA, "missing source binding")
    c.require(base.common.collision_facts(mesh) == original_collision, "original collision representation changed")
    row["collision"] = original_collision
    row["final"] = [collect(mesh, lod["lod"], run_id + "-final", lod) for lod in spec["lods"]]
    base.equal_lod0(original, row["final"][0])
    for final in row["final"]:
        if final["lod"]:
            c.require(final["full_precision_uvs"] and not final["recompute_normals"]
                      and not final["recompute_tangents"] and not final["generate_lightmap_uvs"], "lower build settings differ")
        c.require(all(slot["material"] == spec["material_mapping"][slot["imported_slot_name"]]
                      for slot in final["material_slots"]), "saved named material assignment differs")
        bounds, union = final["extended_bounds_cm"], spec["all_lod_union_bounds_unreal_cm"]
        c.require(all(bounds[0][i] <= union[0][i]+.0001 and bounds[1][i] >= union[1][i]-.0001 for i in range(3)), "all-LOD bounds containment failed")
    row["screen_sizes"] = list(editor.get_lod_screen_sizes(mesh))
    c.require(len(row["screen_sizes"]) == 4 and all(abs(a-b) < 1e-6 for a,b in zip(row["screen_sizes"], contract["screen_sizes"])), "saved screen sizes differ")
    c.require(not mesh.get_editor_property("nanite_settings").get_editor_property("enabled"), "unexpected Nanite")
    after = collect(source, 0, run_id + "-original-after", spec["lods"][0])
    row["readbacks"]["original_after"] = after
    base.equal_lod0(original, after)
    c.require(base.pipeline_facts(source_data) == row["inherited_pipeline"], "original stored pipeline changed")
    row["package_sha256"] = c.sha(c.package(ROOT, name))
    row["status"] = "NATIVE_COLLECTED_HOST_PENDING"


def main(mode=None, run_id=None, previous_run_id=None):
    mode = mode or os.environ.get("SEAPLANE_FOLIAGE_ROLLOUT_MODE", "")
    run_id = c.safe_run(run_id or os.environ.get("SEAPLANE_FOLIAGE_ROLLOUT_RUN_ID", ""))
    previous_run_id = previous_run_id or os.environ.get("SEAPLANE_FOLIAGE_ROLLOUT_PREVIOUS_RUN_ID", "")
    c.require(mode in ("PREFLIGHT", "IMPORT", "RECOVER", "AUDIT") and ((mode == "PREFLIGHT") == (not previous_run_id)), "explicit ordered rollout operation required")
    directory = RUNS / run_id
    c.require(not directory.exists(), "preserve earlier or partial run")
    directory.mkdir(parents=True)
    report = {"schema": "foliage-rollout-v1", "run_id": run_id, "mode": mode, "editor_pid": os.getpid(),
              "previous_run_id": previous_run_id, "status": "FAIL", "ok": False, "acceptance_eligible": False, "rows": {}}
    def save_receipt():
        (directory / "receipt.json").write_bytes(c.encoded(report))
    try:
        contract = c.profile(ROOT)
        base = load_module("import_foliage_pilot")
        base.SPEC.loader.exec_module(base.common)
        observe = load_module("assign_production_cockpit")
        nav = load_module("make_navigation_scene")
        report["contract_sha256"] = c.PLAN_SHA
        report["input_hashes"] = {**contract["input_hashes"], **contract["pilot_hashes"]}
        report["source_hashes"] = execution_hashes()
        report["before"] = base.snapshot()
        c.require(report["before"]["world"] == c.WORLD and not report["before"]["dirty"], "clean production editor required")
        report["scene_before"] = observe.observe(unreal, nav)
        report["protected_hashes"] = content_hashes()
        initial = destination_files()
        report["destination_before"] = initial
        c.require(hasattr(unreal, "SeaplaneFoliagePilotAuditLibrary") and hasattr(unreal.SeaplaneFoliagePilotAuditLibrary, "inspect_foliage_hism"), "build/restart rollout collector")
        c.require(unreal.SystemLibrary.get_console_variable_int_value("Interchange.FeatureFlags.Import.FBX") != 0, "enable Interchange before preflight")
        expected_targets = {r["derivative_mesh_proposed"] for r in contract["plan"]["prototypes"]}
        actual_targets = set(unreal.EditorAssetLibrary.list_assets(c.DESTINATION, True, False) or [])
        if mode in ("PREFLIGHT", "IMPORT"):
            c.require(initial == {c.NAMES[0]+".uasset": c.PILOT_SHA} and actual_targets == {contract["plan"]["prototypes"][0]["derivative_mesh_proposed"]}, "fixed batch requires only accepted pilot; preserve any partial batch")
        if mode == "PREFLIGHT":
            report["negative_controls"] = native_negative_controls(contract["plan"]["prototypes"][0],run_id)
        recovery = None
        if mode == "RECOVER":
            recovery_helper = load_module("foliage_rollout_recovery")
            c.require(previous_run_id == recovery_helper.FAILED_RUN, "recovery is fixed to preserved cycle1")
            recovery = recovery_helper.evidence(ROOT, host_required=True)
            failed, saved = recovery["receipt"], recovery["saved"]
            c.require(os.getpid() != failed["editor_pid"], "close failed editor without saving rim04; use fresh clean PID")
            c.require(initial == {name+".uasset": digest for name,digest in saved.items()}
                and actual_targets == {r["derivative_mesh_proposed"] for r in contract["plan"]["prototypes"][:16]},
                "exact16 saved targets required; never overwrite or delete partial assets")
            for key in ("world", "actors", "selected", "dirty"):
                c.require(report["before"][key] == failed["before"][key], "production editor changed since failed operation")
            nav.C.equal(failed["scene_before"], report["scene_before"], "preserved complete production scene")
            c.require(set(report["before"]["registry"]) == set(failed["before"]["registry"]) | actual_targets,
                      "unexpected registry change since preserved cycle1")
            c.require(set(report["protected_hashes"]) == set(failed["protected_hashes"]) | {
                c.package(ROOT,name).relative_to(ROOT).as_posix() for name in saved}, "unexpected Content change since cycle1")
            report.update(previous_receipt_sha256=recovery_helper.FAILED_SHA,
                recovery_bindings=recovery["bindings"], recovery_saved=saved)
        elif previous_run_id:
            path = RUNS / c.safe_run(previous_run_id) / "receipt.json"
            previous = json.loads(path.read_text())
            renewal = mode == "AUDIT" and previous.get("mode") == "AUDIT"
            wanted = "FRESH_NATIVE_COLLECTED_HOST_PENDING" if renewal else ("PREFLIGHT_ONLY" if mode == "IMPORT" else "NATIVE_COLLECTED_HOST_PENDING")
            c.require(previous.get("ok") is True and previous.get("status") == wanted and previous.get("schema") == report["schema"]
                and previous.get("run_id") == previous_run_id and (renewal or previous.get("source_hashes") == report["source_hashes"])
                and previous.get("input_hashes") == report["input_hashes"], "prior stage/source binding differs")
            report["previous_receipt_sha256"] = c.sha(path)
            if renewal:
                # A read-only recollection after another editor build/world stage.
                # Frozen source geometry and all21 saved assets must still match;
                # every native stream is collected and compared again below.
                report["renewal_from_fresh_audit"] = True
                report["prior_source_hashes"] = previous["source_hashes"]
                c.require(previous.get("acceptance_eligible") is False and set(previous["rows"]) == set(c.NAMES), "incomplete prior fresh audit")
                c.require(initial == {name+".uasset": previous["rows"][name]["package_sha256"] for name in c.NAMES}, "renewal cannot replace a saved derivative")
                c.require(all(previous["source_hashes"].get(k) == v for k,v in c.native_source_bindings(ROOT).items()), "renewal collector implementation changed")
            else:
                c.unchanged(ROOT, previous["protected_hashes"])
                c.require(previous["after"] == report["before"], "scene/registry changed since previous stage")
                nav.C.equal(previous["scene_after"], report["scene_before"], "previous full scene")
            if previous.get("mode") == "RECOVER":
                recovery = load_module("foliage_rollout_recovery").evidence(ROOT, host_required=True)
                c.require(previous.get("recovery_bindings") == recovery["bindings"]
                    and previous.get("recovery_saved") == recovery["saved"], "recovery evidence changed")
                report.update(recovery_bindings=recovery["bindings"], recovery_saved=recovery["saved"])
            if mode == "AUDIT":
                host_path = path.with_name("host-verification.json")
                host = json.loads(host_path.read_text())
                c.require(host.get("status") == "HOST_NATIVE_CORRESPONDENCE_PASS" and host.get("schema") == "foliage-rollout-host-v1"
                    and host.get("receipt_sha256") == c.sha(path) and host.get("prototype_count") == 21
                    and host.get("verifier_sha256") == c.sha(ROOT / "scripts/game/verify_foliage_rollout.py")
                    and host.get("acceptance_eligible") is False, "successful all21 host import proof required")
                c.require(os.getpid() != previous["editor_pid"] and initial == previous["destination_after"]
                          and actual_targets == expected_targets, "fresh PID/exact saved derivative set required")
                report["previous_host_sha256"] = c.sha(host_path)
        accepted = dict(recovery["saved"]) if recovery else {c.NAMES[0]: c.PILOT_SHA}
        for index, spec in enumerate(contract["plan"]["prototypes"]):
            name = spec["prototype"]
            row_mode = "AUDIT" if mode == "AUDIT" or (mode == "IMPORT" and index == 0) or (mode == "RECOVER" and index < 16) \
                else ("IMPORT" if mode == "RECOVER" else mode)
            row = {"prototype": name, "mode": row_mode, "native_run_id": run_id + f"-{index:02d}", "readbacks": {}, "status": "INCOMPLETE"}
            report["rows"][name] = row
            one(base, contract, spec, row_mode, row["native_run_id"], row)
            for earlier, digest in accepted.items():
                c.require(c.sha(c.package(ROOT, earlier)) == digest, "earlier accepted derivative changed")
            if mode != "PREFLIGHT":
                accepted[name] = row["package_sha256"]
            else:
                row["status"] = "PREFLIGHT_ONLY"
            save_receipt()
        c.unchanged(ROOT, report["protected_hashes"])
        c.unchanged(ROOT, report["source_hashes"])
        c.unchanged(ROOT, report["input_hashes"])
        if recovery:
            c.unchanged(ROOT, report["recovery_bindings"])
        report["after"] = base.snapshot()
        report["scene_after"] = observe.observe(unreal, nav)
        nav.C.equal(report["scene_before"], report["scene_after"], "existing complete scene/cockpit")
        for key in ("world", "actors", "selected", "dirty"):
            c.require(report["after"][key] == report["before"][key], "editor scene state changed")
        c.require(set(report["after"]["registry"]) == set(report["before"]["registry"]) | (expected_targets if mode in ("IMPORT", "RECOVER") else set()), "unexpected registry delta")
        report["destination_after"] = destination_files()
        expected_files = {name+".uasset": digest for name,digest in accepted.items()} if mode in ("IMPORT", "RECOVER") else initial
        c.require(report["destination_after"] == expected_files, "unexpected derivative files/bytes")
        after_content = content_hashes()
        added_names = c.NAMES[16:] if mode == "RECOVER" else (c.NAMES[1:] if mode == "IMPORT" else ())
        expected_additions = {c.package(ROOT, n).relative_to(ROOT).as_posix() for n in added_names}
        c.require(set(after_content) == set(report["protected_hashes"]) | expected_additions, "unexpected content file delta")
        report.update(ok=True, status="PREFLIGHT_ONLY" if mode == "PREFLIGHT" else
                      ("NATIVE_COLLECTED_HOST_PENDING" if mode in ("IMPORT", "RECOVER") else "FRESH_NATIVE_COLLECTED_HOST_PENDING"))
    except Exception as error:
        report.update(ok=False, status="FAIL", error=str(error), traceback=traceback.format_exc())
        raise
    finally:
        save_receipt()
    return report


if __name__ in ("__main__", "__seaplane_mcp_builder__"):
    main()
