"""One fixed MCP water look control: child MIC, one scalar, one scene slot."""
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
MAP = "/Game/SeaplaneVR/Maps/L_IslandJourney_V1"
WORLD = MAP + ".L_IslandJourney_V1"
SOURCE = "/Game/SeaplaneVR/Environment/Materials/MI_Water_Island.MI_Water_Island"
PARENT = "/Game/SeaplaneVR/Environment/Materials/M_Water_Island.M_Water_Island"
DEST = "/Game/SeaplaneVR/Water/Look_V1/MI_Water_Grazing60"
NEW = DEST + ".MI_Water_Grazing60"
TARGET = WORLD + ":PersistentLevel.StaticMeshActor_146.StaticMeshComponent0"
PROBE = "production-water-native-probe-1"
PROBE_SHA = "9703f220ae766ee1350ab0f5e14487b45a72148f7ff7978af3265d46c6692219"
SCHEMA = "water-grazing-control-v1"
EDGE = .60
RESULTS = {"AUTHOR": "WATER_EDGE_MIC_SAVED", "APPLY": "WATER_EDGE_SLOT_SAVED",
           "AUDIT": "WATER_EDGE_SLOT_FRESH_READBACK", "ROLLBACK": "WATER_EDGE_SLOT_RESTORED"}


def module(name):
    spec = importlib.util.spec_from_file_location("_water_control_" + name, HERE / (name + ".py"))
    result = importlib.util.module_from_spec(spec); spec.loader.exec_module(result)
    return result


def require(value, message):
    if not value: raise ValueError(message)


def eligible(probe):
    require(probe.get("schema") == "production-water-visual-probe-v1" and probe.get("ok") is True
        and probe.get("result") == "READ_ONLY_OBSERVATIONS_COLLECTED" and probe.get("status") == "COMPLETE_EXPOSED_FIELDS"
        and probe.get("map") == MAP and probe.get("acceptance_eligible") is False
        and probe.get("observation_errors") == [], "Exact complete native probe required")
    water, graph = probe["materials"][SOURCE], probe["graphs"][PARENT]
    require(water["parent_chain"] == [SOURCE, PARENT], "Unexpected source parent chain")
    settings = graph["settings"]
    require(settings["translucency_lighting_mode"] == "<TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING: 5>"
        and settings["blend_mode"] == "<BlendMode.BLEND_TRANSLUCENT: 2>"
        and settings["output_translucent_velocity"] is False and settings["disable_depth_test"] is False,
        "Surface lighting/depth prerequisite differs")
    values = water["parameters"]["scalar"]
    require(abs(values["OpacityEdge"] - .94) < 1e-6 and abs(values["OpacityFlat"] - .44) < 1e-6,
        "Measured opacity baseline differs")
    nodes = {n["node"]: n for n in graph["nodes"]}
    blend = nodes[graph["outputs"]["MP_OPACITY"]["node"]]
    require(blend["class"] == "MaterialExpressionLinearInterpolate" and blend["input_pin_names"] == ["A", "B", "Alpha"], "Wrong opacity input")
    a, b, f = [nodes[p] for p in blend["input_nodes_in_native_order"]]
    require(a["properties"]["parameter_name"] == "OpacityFlat" and b["properties"]["parameter_name"] == "OpacityEdge"
        and a["properties"]["use_custom_primitive_data"] is False and b["properties"]["use_custom_primitive_data"] is False
        and f["class"] == "MaterialExpressionFresnel" and f["input_nodes_in_native_order"] == [None, None, None]
        and f["properties"]["exponent"] == 4. and abs(f["properties"]["base_reflect_fraction"] - .04) < 1e-6,
        "Measured Fresnel branch differs")
    require(probe["active_provider"]["class"] == "/Script/SeaplaneVR.FlatWaterProvider"
        and probe["active_provider"]["sea_level_cm"] == 0. and probe["mpc"]["world_values"]["WaveAmplitude"] == 0.,
        "Flat physical/visual baseline required")
    return water


def invariant(state):
    result = deepcopy(state)
    matches = [a["components"][TARGET] for a in result["actors"].values() if TARGET in a["components"]]
    require(len(matches) == 1, "One exact source sea component required")
    for field in ("materials", "override_materials"):
        require(len(matches[0][field]) == 1, "Exactly one effective/override sea material required")
        matches[0][field] = ["intentional_one_water_slot"]
    return result


def component(U, N, expected):
    actors, _ = N.actors(U)
    matches = [a for a in actors.values() if a.get_actor_label() == "GEN_Sea"]
    require(len(matches) == 1 and matches[0].get_path_name() == TARGET.rsplit(".", 1)[0]
        and sorted(str(t) for t in matches[0].get_editor_property("tags")) == ["gen:sea"], "Exact GEN_Sea actor identity differs")
    c = N.components(matches[0]).get(TARGET)
    require(isinstance(c, U.StaticMeshComponent) and c.get_owner() == matches[0]
        and c.get_editor_property("static_mesh").get_path_name() == "/Engine/BasicShapes/Plane.Plane"
        and c.get_num_materials() == 1 and c.get_material(0).get_path_name() == expected
        and [m.get_path_name() for m in c.get_editor_property("override_materials")] == [expected], "One exact current sea slot required")
    require(N.A.transform(c.get_world_transform()) == [0., 0., 0., 0., 0., 0., 1., 20000., 20000., 1.], "Sea plane transform differs")
    return c


def live_prerequisites(U, N, W, probe):
    errors, graphs, textures = [], {}, {}
    source = U.load_asset(SOURCE)
    actual = W.material(U, source, errors, set(), graphs, textures)
    require(not errors, "Current water readback incomplete: " + str(errors))
    N.C.equal(actual, probe["materials"][SOURCE], "Unchanged current source MIC")
    N.C.equal(graphs[PARENT], probe["graphs"][PARENT], "Unchanged current surface graph")
    N.C.equal(W.cvars(U, errors), probe["cvars_before"], "Unchanged render CVar baseline")
    world = N.world(U)
    subsystems = [s for s in U.ObjectIterator(U.WaterSurfaceSubsystem) if s.get_outer() == world]
    require(len(subsystems) == 1, "Unique current water subsystem required")
    provider = subsystems[0].get_active_provider_object()
    require(isinstance(provider, U.FlatWaterProvider) and provider.get_editor_property("sea_level_cm") == 0., "Active flat sea level changed")
    collection = U.load_asset(probe["mpc"]["path"])
    values = {}
    for kind in ("scalar", "vector"):
        getter = getattr(U.MaterialLibrary, "get_" + kind + "_parameter_value")
        for p in collection.get_editor_property(kind + "_parameters"):
            name = p.get_editor_property("parameter_name")
            values[str(name)] = W.encode(getter(world, collection, name))
    N.C.equal(values, probe["mpc"]["world_values"], "Unchanged neutral MPC world values")
    require(not errors, "Current CVar readback incomplete")
    return source


def verify_edge(U, mic):
    scalars = list(mic.get_editor_property("scalar_parameter_values"))
    require(len(scalars) == 1 and str(scalars[0].get_editor_property("parameter_info").get_editor_property("name")) == "OpacityEdge"
        and abs(float(scalars[0].get_editor_property("parameter_value")) - EDGE) < 1e-6, "Exactly one authored scalar override required")
    require(abs(float(U.MaterialEditingLibrary.get_material_instance_scalar_parameter_value(mic, "OpacityEdge")) - EDGE) < 1e-6,
        "Resolved edge opacity differs")


def write_edge(U, mic):
    # UE5.8 MaterialEditingLibrary.cpp:1485-1494 applies the scalar and updates
    # the instance but returns its unchanged false bResult. Use readback only.
    U.MaterialEditingLibrary.set_material_instance_scalar_parameter_value(mic, "OpacityEdge", EDGE)
    verify_edge(U, mic)


def verify_mic(U, N, W, probe):
    E = U.MaterialEditingLibrary
    mic = U.load_asset(DEST)
    require(isinstance(mic, U.MaterialInstanceConstant) and mic.get_editor_property("parent").get_path_name() == SOURCE,
        "Owned child MIC must inherit unchanged original source")
    require(U.EditorAssetLibrary.get_metadata_tag(mic, "SeaplaneVR.WaterControl") == SCHEMA, "Owned MIC metadata missing")
    verify_edge(U, mic)
    require(not list(mic.get_editor_property("vector_parameter_values")) and not list(mic.get_editor_property("texture_parameter_values")), "Unexpected vector/texture override")
    expected = deepcopy(probe["materials"][SOURCE]["parameters"]); expected["scalar"]["OpacityEdge"] = EDGE
    errors, graphs, textures = [], {}, {}
    actual = W.material(U, mic, errors, set(), graphs, textures)
    require(not errors, "Owned MIC readback incomplete")
    N.C.equal(actual["parameters"], expected, "Only resolved OpacityEdge changes")
    overrides = actual["instance_properties"][NEW]
    require(all(value is False for key,value in overrides.items() if key.startswith("override_")), "Unexpected base property override")
    require(E.get_material_instance_scalar_parameter_value(mic, "OpacityEdge") < E.get_material_instance_scalar_parameter_value(U.load_asset(SOURCE), "OpacityEdge"), "Control must lower edge opacity")
    return actual


def main():
    import unreal as U
    A, N, W = module("assign_production_cockpit"), module("make_navigation_scene"), module("probe_production_water")
    mode = os.environ.get("SEAPLANE_WATER_GRAZING_MODE", "")
    run = A.safe_id(os.environ.get("SEAPLANE_WATER_GRAZING_RUN_ID", ""))
    output = ROOT / "gates/mcp" / run / "builder.json"
    require(mode in RESULTS and not output.exists(), "Fixed mode and fresh receipt required")
    map_file = ROOT / "unreal/SeaplaneVR/Content" / (MAP[6:] + ".umap")
    material_file = ROOT / "unreal/SeaplaneVR/Content" / (DEST[6:] + ".uasset")
    report = {"schema": SCHEMA, "mode": mode, "run_id": run, "pid": os.getpid(), "map": MAP,
        "ok": False, "result": "FAIL", "acceptance_eligible": False, "mutation_started": False,
        "source_material": SOURCE, "owned_material": NEW, "component": TARGET, "edge_control": EDGE,
        "pixel_comparison_complete": False, "native_scope_pass": None}
    protected = execution = None
    def content(): return {p:h for p,h in A.content_hashes(map_file).items() if Path(p) != material_file}
    try:
        N.clean(U)
        require(Path(U.Paths.convert_relative_path_to_full(U.Paths.project_dir())).resolve() == (ROOT / "unreal/SeaplaneVR").resolve()
            and N.world(U).get_outermost().get_path_name() == MAP, "Correct clean production world required")
        probe, probe_pin = A.receipt(PROBE, PROBE_SHA); eligible(probe)
        # Preserve the authoritative source/texture/MPC bytes, not the old map or
        # entire old build. AUTHOR establishes a new live post-foliage checkpoint.
        N.verify_source_bytes(probe["observed_asset_file_sha256"])
        execution = A.execution_hashes(); execution.update(probe_pin)
        protected, before_map = content(), N.C.sha(map_file)
        report.update(protected_content=protected, current_execution_sha256=execution, probe_sha256=PROBE_SHA,
                      before_map_sha256=before_map)
        source = live_prerequisites(U, N, W, probe)
        previous = None
        if mode != "AUTHOR":
            previous, pins = A.receipt(os.environ.get("SEAPLANE_WATER_GRAZING_PREVIOUS_RUN_ID", ""), os.environ.get("SEAPLANE_WATER_GRAZING_PREVIOUS_SHA256", ""))
            allowed = {"APPLY": ("AUTHOR",), "AUDIT": ("APPLY",), "ROLLBACK": ("APPLY", "AUDIT")}[mode]
            require(previous.get("schema") == SCHEMA and previous.get("mode") in allowed and previous.get("ok") is True
                and previous.get("result") == RESULTS[previous["mode"]] and previous.get("map") == MAP
                and previous.get("map_sha256") == before_map and previous.get("protected_unchanged") is True
                and previous.get("source_inputs_unchanged") is True and previous.get("acceptance_eligible") is False
                and previous.get("probe_sha256") == PROBE_SHA, "Exact successful experiment predecessor required")
            require(mode != "AUDIT" or previous["pid"] != os.getpid(), "AUDIT requires a fresh editor PID")
            require(material_file.is_file() and N.C.sha(material_file) == previous["material_sha256"], "Owned MIC bytes changed")
            execution.update(pins); report["previous_run_id"] = previous["run_id"]
            N.C.equal(protected, previous["protected_content"], "Content frozen since AUTHOR")
            report["material"] = verify_mic(U, N, W, probe)
        else:
            require(not material_file.parent.exists() and not U.EditorAssetLibrary.does_asset_exist(DEST), "New fixed material folder must be absent; inspect partial work")
        expected_before = NEW if mode in ("AUDIT", "ROLLBACK") else SOURCE
        component(U, N, expected_before)
        before = A.observe(U, N); stable = invariant(before)
        if previous: N.C.equal(stable, previous["preserved_world"], "Complete unchanged post-foliage world")
        report.update(preserved_world=stable, before_actor_count=len(before["actors"]),
                      baseline_world=before if mode == "AUTHOR" else previous["baseline_world"])
        N.clean(U); N.verify_source_bytes(execution)
        require(content() == protected and N.C.sha(map_file) == before_map, "Preflight bytes changed")
        if mode == "AUTHOR":
            report["mutation_started"] = True
            mic = U.AssetToolsHelpers.get_asset_tools().create_asset("MI_Water_Grazing60", DEST.rsplit("/",1)[0], U.MaterialInstanceConstant, U.MaterialInstanceConstantFactoryNew())
            require(mic is not None, "Owned MIC creation failed")
            U.MaterialEditingLibrary.set_material_instance_parent(mic, source)
            write_edge(U, mic)
            U.EditorAssetLibrary.set_metadata_tag(mic, "SeaplaneVR.WaterControl", SCHEMA)
            report["material"] = verify_mic(U, N, W, probe)
            stats = U.MaterialEditingLibrary.get_statistics(mic)
            report["shader_statistics"] = {k:int(stats.get_editor_property(k)) for k in ("num_vertex_shader_instructions", "num_pixel_shader_instructions", "num_samplers")}
            require(report["shader_statistics"]["num_pixel_shader_instructions"] > 0 and report["shader_statistics"]["num_vertex_shader_instructions"] > 0, "Completed shader statistics required")
            require(U.EditorAssetLibrary.save_loaded_asset(mic, False), "Owned MIC explicit save failed")
            N.C.equal(A.observe(U,N), before, "AUTHOR changed world")
        elif mode in ("APPLY", "ROLLBACK"):
            output.parent.mkdir(parents=True, exist_ok=True)
            backup = output.parent / "before-water-control.umap"
            with map_file.open("rb") as src, backup.open("xb") as dst: shutil.copyfileobj(src,dst)
            require(N.C.sha(backup) == before_map, "Exact pre-operation map backup failed")
            report["map_backup"] = {"path":str(backup),"sha256":before_map}
            desired = NEW if mode == "APPLY" else SOURCE
            c = component(U,N,expected_before)
            report["mutation_started"] = True; c.modify(True); c.set_material(0,U.load_asset(desired)); c = None
            component(U,N,desired)
            N.C.equal(invariant(A.observe(U,N)), stable, "Only GEN_Sea material slot0 may change")
            require(set(A.dirty_package_names(U)) == {MAP}, "Only the candidate map may be dirty")
            require(U.get_editor_subsystem(U.LevelEditorSubsystem).save_current_level(), "Explicit candidate map save failed")
        if mode != "AUTHOR":
            source = None
            require(U.get_editor_subsystem(U.LevelEditorSubsystem).load_level(MAP), "Saved candidate reload failed")
        desired = SOURCE if mode in ("AUTHOR", "ROLLBACK") else NEW
        component(U,N,desired)
        after = A.observe(U,N)
        N.C.equal(invariant(after), stable, "All actors/components/foliage/light/physics preserved after reload")
        if mode == "ROLLBACK": N.C.equal(after, report["baseline_world"], "Exact original authored world semantics restored")
        report["material"] = verify_mic(U,N,W,probe)
        live_prerequisites(U,N,W,probe)
        if previous: require(N.C.sha(material_file) == previous["material_sha256"], "Owned MIC bytes changed during scene-only/read-only mode")
        require(mode in ("APPLY", "ROLLBACK") or N.C.sha(map_file) == before_map, "Non-scene mode changed map bytes")
        N.clean(U); N.verify_source_bytes(execution)
        require(content() == protected, "Protected Content bytes changed")
        report.update(ok=True, result=RESULTS[mode], map_sha256=N.C.sha(map_file), material_sha256=N.C.sha(material_file),
                      protected_unchanged=True, source_inputs_unchanged=True, fresh_process_audit=mode == "AUDIT",
                      rollback_semantics_verified=mode == "ROLLBACK")
    except Exception as error:
        report.update(error=str(error), traceback=traceback.format_exc(), retained_partial_requires_inspection=report["mutation_started"])
    finally:
        try:
            if protected is not None:
                report["protected_unchanged"] = content() == protected
                if not report["protected_unchanged"]: report.update(ok=False,result="FAIL")
            if execution is not None:
                report["source_inputs_unchanged"] = all(Path(p).is_file() and N.C.sha(p) == h for p,h in execution.items())
                if not report["source_inputs_unchanged"]: report.update(ok=False,result="FAIL")
        except Exception as error: report.update(ok=False,result="FAIL",final_check_error=str(error))
        output.parent.mkdir(parents=True,exist_ok=True)
        with output.open("x",encoding="utf-8") as stream: json.dump(report,stream,indent=2,allow_nan=False);stream.write("\n")
    return report


if __name__ in ("__main__", "__seaplane_mcp_builder__"): main()
