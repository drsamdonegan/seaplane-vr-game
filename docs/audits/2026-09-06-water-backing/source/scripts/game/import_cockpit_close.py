"""Fixed Unreal MCP recipe: five new visual meshes + eight new PBR materials only."""
from pathlib import Path
from datetime import datetime, timezone
import importlib.util
import json
import os
import traceback
import unreal

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def module(name, filename):
    spec = importlib.util.spec_from_file_location(name, HERE / filename)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


contract = module("cockpit_close_contract", "cockpit_close_profile.py")
common = module("cockpit_close_common", "import_s21.py")
require = contract.require
MEL = unreal.MaterialEditingLibrary
MODE = os.environ.get("SEAPLANE_COCKPIT_CLOSE_MODE", "PREFLIGHT").upper()
EVIDENCE = Path(os.environ.get("SEAPLANE_COCKPIT_CLOSE_EVIDENCE", ROOT / "gates/cockpit_close.json"))
common.DEST = contract.DEST
common.DEST_DIR = str(ROOT / "unreal/SeaplaneVR/Content" / contract.DEST[6:])


def dirty():
    lib = unreal.EditorLoadingAndSavingUtils
    return [p.get_path_name() for p in list(lib.get_dirty_map_packages()) + list(lib.get_dirty_content_packages())]


def package(name):
    return contract.DEST + "/" + name


def content_files():
    base = ROOT / "unreal/SeaplaneVR/Content/SeaplaneVR"
    paths = []
    for folder in ("Aircraft", "Fixtures", "Maps", "Input/Journey"):
        paths += [p for p in (base / folder).rglob("*") if p.is_file() and p.suffix in (".uasset", ".umap")
                  and not p.is_relative_to(Path(common.DEST_DIR))]
    require(len(list((base / "Aircraft/S21_L1").glob("*.uasset"))) == 32, "expected 32 protected baseline L1 packages")
    return {p.relative_to(ROOT).as_posix(): contract.sha(p) for p in sorted(set(paths))}


def inventory():
    files = {p.relative_to(Path(common.DEST_DIR)).as_posix(): contract.sha(p)
             for p in Path(common.DEST_DIR).rglob("*") if p.is_file()}
    paths = [str(p).split(".", 1)[0] for p in unreal.EditorAssetLibrary.list_assets(contract.DEST, True, False)]
    require(len(paths) == len(set(paths)), "duplicate destination registry identity")
    return files, sorted(paths)


def expected_metadata(profile):
    return {"SeaplaneVR.CockpitCloseSchema": contract.SCHEMA,
            "SeaplaneVR.CockpitCloseAuthoredSha256": contract.identity(profile)}


def material_properties():
    return {"blend_mode": unreal.BlendMode.BLEND_OPAQUE,
            "shading_model": unreal.MaterialShadingModel.MSM_DEFAULT_LIT,
            "two_sided": False, "use_material_attributes": False, "tangent_space_normal": True}


def build_material(material, values):
    for name, value in material_properties().items():
        common.set_property(material, name, value, {})
    for name, cls, value, prop in (
        ("BaseColor", unreal.MaterialExpressionVectorParameter, unreal.LinearColor(*values["color"], 1), unreal.MaterialProperty.MP_BASE_COLOR),
        ("Metallic", unreal.MaterialExpressionScalarParameter, values["metallic"], unreal.MaterialProperty.MP_METALLIC),
        ("Roughness", unreal.MaterialExpressionScalarParameter, values["roughness"], unreal.MaterialProperty.MP_ROUGHNESS)):
        node = MEL.create_material_expression(material, cls, -400, 150 * len(MEL.get_material_expressions(material)))
        require(node is not None, "failed to create material expression " + name)
        common.set_property(node, "parameter_name", unreal.Name(name), {})
        common.set_property(node, "default_value", value, {})
        common.set_property(node, "desc", "CockpitClose_v1:" + name, {})
        require(MEL.connect_material_property(node, "RGB" if name == "BaseColor" else "", prop), "failed material connection " + name)
    errors = MEL.recompile_material(material)
    require(errors is not None and not list(errors), "material compile failed: " + str(errors))
    return verify_material(material, values)


def verify_material(material, values):
    require(isinstance(material, unreal.Material), "expected an owned PBR Material")
    for key, value in material_properties().items():
        require(material.get_editor_property(key) == value, "material property differs: " + key)
    nodes = list(MEL.get_material_expressions(material))
    require(len(nodes) == 3, "expected exactly three owned PBR nodes; no hidden shader graph")
    rows = {}
    for name, expected, prop, cls in (
        ("BaseColor", values["color"] + [1], unreal.MaterialProperty.MP_BASE_COLOR, unreal.MaterialExpressionVectorParameter),
        ("Metallic", [values["metallic"]], unreal.MaterialProperty.MP_METALLIC, unreal.MaterialExpressionScalarParameter),
        ("Roughness", [values["roughness"]], unreal.MaterialProperty.MP_ROUGHNESS, unreal.MaterialExpressionScalarParameter)):
        node = MEL.get_material_property_input_node(material, prop)
        require(node in nodes and isinstance(node, cls) and str(node.get_editor_property("parameter_name")) == name
                and node.get_editor_property("desc") == "CockpitClose_v1:" + name, "wrong PBR node/input: " + name)
        require(not node.get_editor_property("use_custom_primitive_data"), "PBR parameter unexpectedly uses primitive data")
        outputs = list(MEL.get_material_expression_output_names(node))
        require(outputs and MEL.get_material_property_input_node_output_name(material, prop) == outputs[0]
                and (name != "BaseColor" or outputs[0] == "RGB"), "wrong PBR output channel: " + name)
        value = node.get_editor_property("default_value")
        actual = [float(value.r), float(value.g), float(value.b), float(value.a)] if name == "BaseColor" else [float(value)]
        require(len(actual) == len(expected) and max(abs(a-b) for a, b in zip(actual, expected)) < 1e-6, "PBR value differs: " + name)
        rows[name] = actual
    for prop in (unreal.MaterialProperty.MP_NORMAL, unreal.MaterialProperty.MP_WORLD_POSITION_OFFSET,
                 unreal.MaterialProperty.MP_EMISSIVE_COLOR, unreal.MaterialProperty.MP_OPACITY,
                 unreal.MaterialProperty.MP_OPACITY_MASK):
        require(MEL.get_material_property_input_node(material, prop) is None, "unexpected extra material output")
    rows["generated_grain_and_bump"] = "not implemented; source parameters retained in profile"
    # RecompileMaterial may return before asynchronous shader jobs have finished.
    # GetStatistics submits missing jobs and explicitly FinishCompilation in UE5.8
    # MaterialEditingLibrary.cpp:2123-2127. Missing counters cannot prove readiness.
    stats = MEL.get_statistics(material)
    counters = {key: int(stats.get_editor_property(key)) for key in (
        "num_vertex_shader_instructions", "num_pixel_shader_instructions", "num_samplers")}
    require(counters["num_vertex_shader_instructions"] > 0 and counters["num_pixel_shader_instructions"] > 0,
            "completed native shader instruction evidence missing: " + str(counters))
    rows["completed_shader_statistics"] = counters
    return rows


def pipeline(filename):
    source = unreal.InterchangeManager.create_source_data(str(filename))
    require(source is not None, "FBX source data unavailable")
    stack = list(unreal.InterchangeProjectSettingsScript.get_pipeline_stack_from_source_data(False, source) or [])
    override, settings, found = unreal.InterchangePipelineStackOverride(), {}, 0
    for candidate in stack:
        require(isinstance(candidate, unreal.InterchangeGenericAssetsPipeline), "unexpected FBX pipeline class; refuse before import")
        found += 1
        for key, value in {"import_offset_translation": unreal.Vector(0, 0, 0), "import_offset_rotation": unreal.Rotator(0, 0, 0),
                           "import_offset_uniform_scale": 1.0, "scene_name_sub_folder": False,
                           "asset_type_sub_folders": False, "use_source_name_for_asset": False}.items():
            common.set_property(candidate, key, value, settings)
        meshes = candidate.get_editor_property("common_meshes_properties")
        for key, value in {"force_all_mesh_as_type": unreal.InterchangeForceMeshType.IFMT_STATIC_MESH,
            "import_lods": False, "bake_meshes": False, "bake_pivot_meshes": False, "import_sockets": False,
            "keep_sections_separate": False, "recompute_normals": False, "recompute_tangents": True,
            "use_mikk_t_space": False, "use_high_precision_tangent_basis": True, "remove_degenerates": False}.items():
            common.set_property(meshes, key, value, settings)
        mesh = candidate.get_editor_property("mesh_pipeline")
        for key, value in {"import_static_meshes": True,
            "combine_static_meshes_behavior": unreal.InterchangeCombineStaticMeshesBehavior.DO_NOT_COMBINE,
            "collision": False, "import_collision_according_to_mesh_name": False,
            "fallback_collision_type": unreal.InterchangeMeshCollision.NONE, "force_collision_primitive_generation": False,
            "build_nanite": False, "build_reversed_index_buffer": False, "generate_lightmap_u_vs": False}.items():
            common.set_property(mesh, key, value, settings)
        materials = candidate.get_editor_property("material_pipeline")
        common.set_property(materials, "import_materials", False, settings)
        common.set_property(materials.get_editor_property("texture_pipeline"), "import_textures", False, settings)
        override.add_pipeline(candidate)
    require(found == 1, "one generic FBX pipeline required")
    return override, settings


def task_for(filename, override):
    task = unreal.AssetImportTask()
    for key, value in {"filename": str(filename), "destination_path": contract.DEST, "automated": True,
        "replace_existing": False, "replace_existing_settings": False, "save": False, "async_": False, "options": override}.items():
        common.set_property(task, key, value, {})
    return task


def preflight(profile):
    for owner, names in ((MEL, ("create_material_expression", "connect_material_property", "get_material_expressions",
            "get_material_property_input_node", "get_material_property_input_node_output_name", "get_material_expression_output_names", "recompile_material", "get_statistics")),
        (unreal.EditorAssetLibrary, ("save_loaded_asset", "set_metadata_tag", "get_metadata_tag")),
        (unreal.StaticMesh, ("get_num_lods", "get_num_sections", "get_num_triangles", "get_num_tex_coords", "set_material"))):
        for name in names:
            require(callable(getattr(owner, name, None)), "missing reflected API: " + name)
    subsystem = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
    for name in ("get_lod_material_slot", "enable_section_collision", "is_section_collision_enabled", "get_lod_build_settings"):
        require(callable(getattr(subsystem, name, None)), "missing static mesh API: " + name)
    # Exercise reflected material properties/graph/compile on a transient object.
    # PyCore.cpp NewObject defaults to the transient package; no asset is created.
    transient = unreal.new_object(unreal.Material)
    material = build_material(transient, profile["materials"]["PanelPaint"])
    pipelines = {}
    for name in contract.PARTS:
        filename = ROOT / contract.SOURCE_REL / "cycle-3" / profile["parts"][name]["file"]
        override, settings = pipeline(filename)
        task_for(filename, override)  # Exercise every task property before persistent mutation.
        pipelines[name] = settings
    # Read actual existing mesh/BodySetup/section APIs without modifying baseline assets.
    files = sorted((ROOT / "unreal/SeaplaneVR/Content/SeaplaneVR/Aircraft/S21_L1").glob("*.uasset"))
    probe = next((obj for file in files if isinstance(obj := unreal.load_asset("/Game/" + file.relative_to(ROOT / "unreal/SeaplaneVR/Content").with_suffix("").as_posix()), unreal.StaticMesh)), None)
    require(probe is not None and probe.get_num_sections(0) > 0, "baseline read-only mesh API probe unavailable")
    common.mesh_bounds(probe); common.collision_facts(probe); common.material_slots(probe)
    require(subsystem.get_lod_material_slot(probe, 0, 0) >= 0, "native section slot API failed")
    subsystem.get_lod_build_settings(probe, 0)
    require(not dirty(), "preflight dirtied an existing package")
    return {"transient_material_compile": material, "pipelines": pipelines, "native_probe": probe.get_path_name()}


def verify_mesh(mesh, row, subsystem):
    name = row["part"]
    require(isinstance(mesh, unreal.StaticMesh) and mesh.get_path_name() == package(name) + "." + name, "wrong imported model/name")
    build = subsystem.get_lod_build_settings(mesh, 0)
    for key, expected in {"recompute_normals": False, "recompute_tangents": True, "use_mikk_t_space": False,
                          "use_high_precision_tangent_basis": True, "remove_degenerates": False, "generate_lightmap_u_vs": False}.items():
        require(build.get_editor_property(key) == expected, name + " build setting differs: " + key)
    bounds = common.mesh_bounds(mesh)
    collision = common.collision_facts(mesh)
    slots = common.material_slots(mesh)
    names = [r["slot_name"] for r in slots]
    sections = []
    for i in range(mesh.get_num_sections(0)):
        slot = int(subsystem.get_lod_material_slot(mesh, 0, i))
        require(0 <= slot < len(slots), name + " section slot invalid")
        sections.append({"index": i, "slot_name": names[slot], "collision": bool(subsystem.is_section_collision_enabled(mesh, 0, i))})
    summary = {"path": mesh.get_path_name(), "lods": int(mesh.get_num_lods()), "triangles": int(mesh.get_num_triangles(0)),
               "uv_channels": int(mesh.get_num_tex_coords(0)), "nanite": bool(mesh.get_editor_property("nanite_settings").get_editor_property("enabled")),
               "bounds_cm": [bounds["min_cm"], bounds["max_cm"]], "simple_count": collision["simple_count"],
               "complexity": collision["complexity"], "slots": slots, "sections": sections}
    contract.verify_summary(row, summary)
    common.FBX = str(ROOT / contract.SOURCE_REL / "cycle-3" / row["file"])
    require(common.import_sources(mesh) == [os.path.normcase(os.path.abspath(common.FBX))], name + " import provenance differs")
    return {"native_summary": summary, "collision": collision,
            "source_root_origin_cm": row["source_root_origin_cm"], "unreal_root_origin_cm": row["unreal_root_origin_cm"],
            "unreal_hull_origin_cm": row["unreal_hull_origin_cm"], "placement_performed": False,
            "exact_native_corner_normal_topology_and_per_role_triangle_correspondence": "UNVERIFIED"}


def main():
    report = {"schema": contract.SCHEMA, "result": "FAIL", "ok": False, "mode": MODE,
              "editor_pid": os.getpid(), "started_utc": datetime.now(timezone.utc).isoformat(),
              "mutation_started": False, "acceptance_eligible": False, "destination": contract.DEST,
              "limits": ["Derivative asset summaries and PBR graph only; no actor/BP/map/query/anchor changes.",
                         "No live gauges, micro-grain/bump, native corner correspondence, lower LOD, client or stereo proof."]}
    protected = sources = None
    try:
        require(not EVIDENCE.exists(), "fresh no-overwrite receipt required")
        require(MODE in ("PREFLIGHT", "APPLY", "AUDIT"), "invalid mode")
        require(Path(unreal.Paths.project_dir()).resolve() == (ROOT / "unreal/SeaplaneVR").resolve(), "wrong loaded project")
        report["engine_version"] = unreal.SystemLibrary.get_engine_version()
        require(report["engine_version"].startswith("5.8"), "UE5.8 required for this source-backed recipe")
        require(not unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor() and not dirty(), "clean stopped editor required")
        profile = contract.validate()
        sources = dict(profile["source_pins"])
        for file in (Path(__file__), HERE / "cockpit_close_profile.py", HERE / "import_s21.py"):
            sources[file.relative_to(ROOT).as_posix()] = contract.sha(file)
        for file in (ROOT / "unreal/SeaplaneVR/Binaries/Win64").glob("UnrealEditor-SeaplaneVR*.dll"):
            sources[file.relative_to(ROOT).as_posix()] = contract.sha(file)
        protected = content_files()
        files, assets = inventory()
        wanted = set(contract.PARTS) | {"M_Cockpit_" + role for role in contract.ROLES}
        require((not files and not assets) or (set(files) == {n + ".uasset" for n in wanted}
                and set(assets) == {package(n) for n in wanted}), "partial/unexpected destination; retain failure, never overwrite")
        require(MODE != "AUDIT" or files, "AUDIT requires all thirteen saved assets")
        report.update(source_hashes=sources, authored_profile=profile, authored_sha256=contract.identity(profile),
                      protected_before=protected, pre_files=files)
        report["interchange"] = common.enable_interchange_fbx()
        report["api_preflight"] = preflight(profile)
        require(content_files() == protected, "protected input changed during preflight")
        if MODE == "PREFLIGHT":
            report.update(result="PREFLIGHT_ONLY", ok=True)
        else:
            metadata = expected_metadata(profile)
            subsystem = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
            created = not files
            if created:
                require(MODE == "APPLY", "assets absent")
                require(all(contract.sha(ROOT / p) == digest for p,digest in sources.items()), "inputs changed after preflight")
                report["mutation_started"] = True
                for role in contract.ROLES:
                    name = "M_Cockpit_" + role
                    material = unreal.AssetToolsHelpers.get_asset_tools().create_asset(name, contract.DEST, unreal.Material, unreal.MaterialFactoryNew())
                    require(material is not None, "failed new material creation " + role)
                    build_material(material, profile["materials"][role])
                for name in contract.PARTS:
                    row = profile["parts"][name]
                    filename = ROOT / contract.SOURCE_REL / "cycle-3" / row["file"]
                    override, _ = pipeline(filename)
                    task = task_for(filename, override)
                    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
                    unreal.InterchangeManager.get_interchange_manager_scripted().wait_until_all_tasks_done(False)
                    objects = list(task.get_objects())
                    require(len(objects) == 1 and isinstance(objects[0], unreal.StaticMesh), "one actual current-task mesh required")
                    mesh = objects[0]
                    require(mesh.get_path_name() == package(name) + "." + name, "current-task name/path differs")
                    for i, slot in enumerate(common.material_slots(mesh)):
                        require(slot["slot_name"] in row["material_slots"], "unknown material role from import")
                        mesh.set_material(i, unreal.load_asset(package(slot["slot_name"])))
                    for i in range(mesh.get_num_sections(0)):
                        subsystem.enable_section_collision(mesh, False, 0, i)
                    verify_mesh(mesh, row, subsystem)
            report["materials"] = {role: verify_material(unreal.load_asset(package("M_Cockpit_" + role)), values)
                                   for role, values in profile["materials"].items()}
            report["meshes"] = {name: verify_mesh(unreal.load_asset(package(name)), row, subsystem) for name,row in profile["parts"].items()}
            for name in sorted(wanted):
                asset = unreal.load_asset(package(name))
                if created:
                    require(all(contract.sha(ROOT / p) == digest for p,digest in sources.items()), "inputs changed before save")
                    for key, value in metadata.items():
                        unreal.EditorAssetLibrary.set_metadata_tag(asset, key, value)
                    require(unreal.EditorAssetLibrary.save_loaded_asset(asset, False), "explicit asset save failed: " + name)
                require(common.mesh_has_current_metadata(asset, metadata), "existing derivative authored identity differs: " + name)
            after, registry = inventory()
            require(set(after) == {n + ".uasset" for n in wanted} and set(registry) == {package(n) for n in wanted}, "final saved scope differs")
            require(created or after == files, "existing derivative audit changed bytes")
            require(not dirty(), "unsaved/dirty packages remain")
            report.update(result="ASSETS_SAVED_SUMMARY_VERIFIED" if created else "AUDIT_NOOP_SUMMARY_VERIFIED", ok=True, post_files=after,
                          fresh_editor_reopen="required" if created else "caller must attest a distinct editor PID")
    except Exception as exc:
        report.update(result="FAIL", ok=False, error=str(exc), traceback=traceback.format_exc())
    finally:
        try:
            if protected is not None:
                report["protected_after"] = content_files()
                report["protected_unchanged"] = report["protected_after"] == protected
                if not report["protected_unchanged"]:
                    report.update(result="FAIL", ok=False, preservation_error="protected package changed or inventory differs")
            if sources is not None:
                report["source_inputs_unchanged"] = all((ROOT / p).is_file() and contract.sha(ROOT / p) == digest for p,digest in sources.items())
                if not report["source_inputs_unchanged"]:
                    report.update(result="FAIL", ok=False, binding_error="execution/source input changed")
            report["dirty_after"] = dirty()
            report["final_files"], report["final_registry"] = inventory()
        except Exception as exc:
            report.update(result="FAIL", ok=False, final_readback_error=str(exc))
        report["finished_utc"] = datetime.now(timezone.utc).isoformat()
        # Never replace an earlier receipt, including when a caller accidentally reused its path.
        EVIDENCE.parent.mkdir(parents=True, exist_ok=True)
        with EVIDENCE.open("x", encoding="utf-8") as stream:
            json.dump(report, stream, indent=2); stream.write("\n")
        unreal.log(json.dumps({"cockpit_close": report["result"], "evidence": str(EVIDENCE)}))
    return report


if __name__ in ("__main__", "__seaplane_mcp_builder__"):
    main()
