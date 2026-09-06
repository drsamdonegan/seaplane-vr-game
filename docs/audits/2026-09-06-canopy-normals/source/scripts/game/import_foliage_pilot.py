"""Fixed MCP-invoked first foliage prototype; no scene placement or original edits.

Root registers fixed PREFLIGHT/IMPORT/AUDIT wrappers before using this recipe.
Native correspondence remains pending until the separate host verifier completes.
"""
from pathlib import Path
import importlib.util
import json
import os
import traceback
import unreal

CONTRACT_SPEC = importlib.util.spec_from_file_location("foliage_pilot_contract", Path(__file__).with_name("foliage_pilot_profile.py"))
c = importlib.util.module_from_spec(CONTRACT_SPEC)
CONTRACT_SPEC.loader.exec_module(c)

ROOT = Path(__file__).resolve().parents[2]
PROJECT = ROOT / "unreal/SeaplaneVR"
RUNS = ROOT / "gates/foliage-pilot"
PACKAGE = PROJECT / "Content/SeaplaneVR/Island/FoliageRuntime_V1" / (c.NAME + ".uasset")
SPEC = importlib.util.spec_from_file_location("foliage_common", Path(__file__).with_name("import_s21.py"))
common = importlib.util.module_from_spec(SPEC)


def snapshot():
    c.require(unreal.is_editor(), "interactive editor required")
    actual = Path(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())).resolve()
    c.require(actual == PROJECT.resolve(), "wrong loaded project")
    editor = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
    c.require(editor.get_game_world() is None, "stop PIE before pilot")
    world = editor.get_editor_world()
    c.require(world is not None, "no editor world")
    dirty = list(unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()) + list(unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages())
    actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    return {"world": world.get_path_name(), "actors": sorted(a.get_path_name() for a in actors.get_all_level_actors()),
            "selected": sorted(a.get_path_name() for a in actors.get_selected_level_actors()),
            "dirty": sorted({p.get_path_name() for p in dirty}),
            "registry": sorted(unreal.EditorAssetLibrary.list_assets("/Game", True, False) or [])}


def pipeline_facts(data):
    c.require(isinstance(data, unreal.InterchangeAssetImportData), "expected Interchange import data; no conversion fallback")
    rows = []
    for pipeline in data.get_pipelines():
        c.require(isinstance(pipeline, unreal.InterchangeGenericAssetsPipeline), "unreviewed stored pipeline class")
        meshes = pipeline.get_editor_property("common_meshes_properties")
        mesh = pipeline.get_editor_property("mesh_pipeline")
        material = pipeline.get_editor_property("material_pipeline")
        rows.append({"class": pipeline.get_class().get_path_name(),
            "translation": str(pipeline.get_editor_property("import_offset_translation")),
            "rotation": str(pipeline.get_editor_property("import_offset_rotation")),
            "scale": float(pipeline.get_editor_property("import_offset_uniform_scale")),
            "mesh_common": {k: str(meshes.get_editor_property(k)) for k in
                ("bake_meshes", "bake_pivot_meshes", "recompute_normals", "recompute_tangents", "import_lods", "keep_sections_separate")},
            "mesh": {k: str(mesh.get_editor_property(k)) for k in ("collision", "generate_lightmap_u_vs", "build_nanite")},
            "materials": bool(material.get_editor_property("import_materials")),
            "textures": bool(material.get_editor_property("texture_pipeline").get_editor_property("import_textures"))})
    c.require(len(rows) == 1, "one reviewed stored generic pipeline required")
    return rows


def new_pipeline():
    pipeline = unreal.new_object(unreal.InterchangeGenericAssetsPipeline)
    c.require(pipeline.get_outermost().get_path_name() == "/Engine/Transient", "new pipeline is not transient")
    applied = {}
    for key, value in {"import_offset_translation": unreal.Vector(0, 0, 0), "import_offset_rotation": unreal.Rotator(0, 0, 0),
                       "import_offset_uniform_scale": 1.0, "use_source_name_for_asset": False,
                       "scene_name_sub_folder": False, "asset_type_sub_folders": False}.items():
        common.set_property(pipeline, key, value, applied)
    meshes = pipeline.get_editor_property("common_meshes_properties")
    for key, value in {"force_all_mesh_as_type": unreal.InterchangeForceMeshType.IFMT_STATIC_MESH,
        "bake_meshes": False, "bake_pivot_meshes": True, "import_lods": False, "import_sockets": False,
        "keep_sections_separate": False, "use_full_precision_u_vs": True, "recompute_normals": False,
        "recompute_tangents": False, "remove_degenerates": True,
        "vertex_color_import_option": unreal.InterchangeVertexColorImportOption.IVCIO_REPLACE}.items():
        common.set_property(meshes, key, value, applied)
    mesh = pipeline.get_editor_property("mesh_pipeline")
    for key, value in {"import_static_meshes": True, "import_skeletal_meshes": False,
        "combine_static_meshes_behavior": unreal.InterchangeCombineStaticMeshesBehavior.DO_NOT_COMBINE,
        "collision": False, "import_collision_according_to_mesh_name": False,
        "fallback_collision_type": unreal.InterchangeMeshCollision.NONE, "force_collision_primitive_generation": False,
        "generate_lightmap_u_vs": False, "build_nanite": False, "build_reversed_index_buffer": False}.items():
        common.set_property(mesh, key, value, applied)
    material = pipeline.get_editor_property("material_pipeline")
    common.set_property(material, "import_materials", False, applied)
    common.set_property(material.get_editor_property("texture_pipeline"), "import_textures", False, applied)
    return pipeline, applied


def collect(mesh, lod, run_id, expected):
    row = json.loads(unreal.SeaplaneFoliagePilotAuditLibrary.export_foliage_pilot_mesh_readback(mesh, lod, run_id))
    c.require(row.get("ok") is True, "native collection failed: " + str(row.get("error")))
    row["sha256"], row["material_sha256"] = c.sha(row["file"]), c.sha(row["material_file"])
    c.native_file(ROOT, row, run_id)
    c.native_file(ROOT, row, run_id, "material_file")
    c.require(row["source_triangles"] == row["render_triangles"] == expected["triangles"], "native triangle count mismatch")
    for key in ("source_bounds_cm", "render_bounds_cm"):
        c.require(max(abs(x-y) for a,b in zip(row[key], expected["bounds_unreal_cm"]) for x,y in zip(a,b)) <= .02,
                  "wrong native " + key + ": units/axes/import placement")
    slots = [s["imported_slot_name"] for s in row["material_slots"]]
    c.require(len(slots) == len(set(slots)) and set(slots) == set(expected["material_slots"]), "native slot identity mismatch")
    return row


def equal_lod0(first, other):
    c.require(first["sha256"] == other["sha256"] and first["material_sha256"] == other["material_sha256"], "LOD0 native geometry/material membership changed")
    c.require([(v["imported_slot_name"], v["slot_name"]) for v in first["material_slots"]]
              == [(v["imported_slot_name"], v["slot_name"]) for v in other["material_slots"]], "LOD0 slot order changed")
    c.require(first["render_sections"] == other["render_sections"], "LOD0 section ranges/collision changed")


def protected_extra(contract, world):
    result = {}
    package = world.split(".")[0]
    map_file = PROJECT / "Content" / (package.removeprefix("/Game/") + ".umap")
    c.require(package.startswith("/Game/") and map_file.is_file(), "saved current map required")
    result[map_file.relative_to(ROOT).as_posix()] = c.sha(map_file)
    for material_path in sorted(set(contract["row"]["material_mapping"].values())):
        material = unreal.load_asset(material_path)
        c.require(material is not None, "required material unavailable")
        seen = set()
        while isinstance(material, unreal.MaterialInstance):
            c.require(material.get_path_name() not in seen, "cyclic material parent chain")
            seen.add(material.get_path_name())
            material = material.get_editor_property("parent")
            c.require(material is not None, "material parent missing")
            parent_package = material.get_path_name().split(".")[0]
            c.require(parent_package.startswith("/Game/"), "unreviewed engine parent in foliage chain")
            file = PROJECT / "Content" / (parent_package.removeprefix("/Game/") + ".uasset")
            result[file.relative_to(ROOT).as_posix()] = c.sha(file)
    return result


def main(mode=None, run_id=None, previous_run_id=None):
    mode = mode or os.environ.get("SEAPLANE_FOLIAGE_PILOT_MODE", "")
    run_id = c.safe_run(run_id or os.environ.get("SEAPLANE_FOLIAGE_PILOT_RUN_ID", ""))
    previous_run_id = previous_run_id or os.environ.get("SEAPLANE_FOLIAGE_PILOT_PREVIOUS_RUN_ID", "")
    c.require(mode in ("PREFLIGHT", "IMPORT", "AUDIT"), "explicit fixed pilot operation required")
    c.require((mode == "PREFLIGHT") == (not previous_run_id), "IMPORT/AUDIT require the prior fixed receipt")
    directory = RUNS / run_id
    c.require(not directory.exists(), "preserve previous run; choose a new ID")
    directory.mkdir(parents=True)
    report = {"schema": "foliage-single-pilot-v1", "mode": mode, "run_id": run_id, "previous_run_id": previous_run_id,
              "status": "FAIL", "acceptance_eligible": False, "editor_pid": os.getpid(), "mutation_started": False, "readbacks": {}}
    try:
        contract = c.profile(ROOT)
        # Defer helper loading until fixed source/protected input checks pass.
        # The A preparation checkout intentionally retains an older helper baseline.
        SPEC.loader.exec_module(common)
        report["contract_sha256"] = c.sha(ROOT / c.PLAN)
        report["input_hashes"] = contract["input_hashes"]
        native_sources = c.native_source_bindings(ROOT)
        scripts = [Path(__file__), Path(c.__file__), Path(common.__file__), ROOT / c.NATIVE,
                   ROOT / c.MODULE]
        report["source_hashes"] = {**native_sources, **{p.relative_to(ROOT).as_posix(): c.sha(p) for p in scripts}}
        report["native_module"] = {"logical_file": c.MODULE, "resolved_file": str((ROOT / c.MODULE).resolve()),
                                   "sha256": c.sha(ROOT / c.MODULE)}
        report["before"] = snapshot()
        c.require(not report["before"]["dirty"], "clean editor required before pilot")
        report["protected_hashes"] = {**contract["protected_hashes"], **protected_extra(contract, report["before"]["world"])}
        c.require(hasattr(unreal, "SeaplaneFoliagePilotAuditLibrary"), "build and restart dedicated native collector")
        c.require(unreal.SystemLibrary.get_console_variable_int_value("Interchange.FeatureFlags.Import.FBX") != 0, "Interchange FBX must be enabled before preflight")
        editor = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
        source = unreal.load_asset(c.SOURCE)
        c.require(isinstance(source, unreal.StaticMesh) and source.get_path_name() == c.SOURCE and source.get_num_lods() == 1, "original mesh identity/LOD mismatch")
        c.require(not source.get_editor_property("nanite_settings").get_editor_property("enabled"), "pilot requires non-Nanite original")
        source_data = source.get_editor_property("asset_import_data")
        report["inherited_pipeline"] = pipeline_facts(source_data)
        collision = common.collision_facts(source)
        source0 = collect(source, 0, run_id + "-original", contract["row"]["lods"][0])
        report["readbacks"]["original"] = source0
        destination_assets = unreal.EditorAssetLibrary.list_assets(c.DESTINATION, True, False) or []
        report["destination_files_before"] = {p.relative_to(PACKAGE.parent).as_posix(): c.sha(p)
            for p in PACKAGE.parent.rglob("*") if p.is_file()} if PACKAGE.parent.exists() else {}
        if previous_run_id:
            c.safe_run(previous_run_id)
            previous_path = RUNS / previous_run_id / "receipt.json"
            previous = json.loads(previous_path.read_text())
            c.require(previous["schema"] == report["schema"] and previous["run_id"] == previous_run_id
                      and previous["contract_sha256"] == report["contract_sha256"] and previous["source_hashes"] == report["source_hashes"], "prior receipt identity/source mismatch")
            report["previous_receipt_sha256"] = c.sha(previous_path)
            c.require(previous["status"] == ("PREFLIGHT_ONLY" if mode == "IMPORT" else "NATIVE_COLLECTED_HOST_PENDING"), "wrong prior stage")
        if mode == "PREFLIGHT":
            c.require(not destination_assets and not report["destination_files_before"], "pilot requires absent derivative; preserve any partial")
            pipeline, report["proposed_pipeline"] = new_pipeline()
            report["status"] = "PREFLIGHT_ONLY"
        else:
            if mode == "IMPORT":
                c.require(not destination_assets and not report["destination_files_before"], "pilot destination already exists; no replacement or cleanup")
                report["mutation_started"] = True
                mesh = unreal.EditorAssetLibrary.duplicate_asset(c.SOURCE, c.TARGET)
                c.require(isinstance(mesh, unreal.StaticMesh) and mesh.get_path_name() == c.TARGET, "duplicate returned wrong object")
                data = mesh.get_editor_property("asset_import_data")
                c.require(data is not source_data and data.get_outermost() == mesh.get_outermost(), "duplicate import data ownership is unsafe")
                c.require(mesh.get_editor_property("body_setup") is not source.get_editor_property("body_setup"), "duplicate shares original BodySetup")
                clone0 = collect(mesh, 0, run_id + "-clone", contract["row"]["lods"][0])
                equal_lod0(source0, clone0)
                report["readbacks"]["clone_before"] = clone0
                pipeline, report["applied_pipeline"] = new_pipeline()
                data.set_pipelines([pipeline])
                report["normalized_pipeline"] = pipeline_facts(data)
                for level in contract["row"]["lods"][1:]:
                    c.require_inputs_unchanged(ROOT, contract)
                    c.require(editor.import_lod(mesh, level["lod"], str(ROOT / level["fbx"]["file"])) == level["lod"], "custom LOD import failed")
                    c.require(mesh.get_num_lods() == level["lod"] + 1, "custom import did not append exactly one LOD")
                    reduction = editor.get_lod_reduction_settings(mesh, level["lod"])
                    ratios = {key: float(reduction.get_editor_property(key)) for key in ("percent_triangles", "percent_vertices")}
                    c.require(all(abs(value - 1) < 1e-6 for value in ratios.values()), "custom LOD unexpectedly has auto reduction")
                    report.setdefault("lower_reduction", {})[str(level["lod"])] = ratios
                    build = editor.get_lod_build_settings(mesh, level["lod"])
                    for key, value in {"use_full_precision_u_vs": True, "generate_lightmap_u_vs": False,
                                       "recompute_normals": False, "recompute_tangents": False}.items():
                        build.set_editor_property(key, value)
                    editor.set_lod_build_settings(mesh, level["lod"], build)
                    row = collect(mesh, level["lod"], run_id + "-lod" + str(level["lod"]), level)
                    c.require(not row["recompute_normals"] and not row["recompute_tangents"] and not row["generate_lightmap_uvs"], "lower LOD build settings differ")
                    report["readbacks"]["import_lod" + str(level["lod"])] = row
                    unchanged = collect(mesh, 0, run_id + "-keep" + str(level["lod"]), contract["row"]["lods"][0])
                    equal_lod0(source0, unchanged)
                    report["readbacks"]["lod0_after" + str(level["lod"])] = unchanged
                for i, slot in enumerate(mesh.get_editor_property("static_materials")):
                    name = str(slot.get_editor_property("imported_material_slot_name"))
                    c.require(name in contract["row"]["material_mapping"], "unknown imported slot")
                    mesh.set_material(i, unreal.load_asset(contract["row"]["material_mapping"][name]))
                c.require(editor.set_lod_screen_sizes(mesh, contract["screen_sizes"]), "could not set pilot screen sizes")
                # Reflected property updates invoke StaticMesh's editor bounds callback.
                mesh.set_editor_property("negative_bounds_extension", unreal.Vector(0, 0, 0))
                mesh.set_editor_property("positive_bounds_extension", unreal.Vector(0, 0, 0))
                base = common.mesh_bounds(mesh)
                union = contract["row"]["all_lod_union_bounds_unreal_cm"]
                negative = [max(0, base["min_cm"][i] - union[0][i]) for i in range(3)]
                positive = [max(0, union[1][i] - base["max_cm"][i]) for i in range(3)]
                mesh.set_editor_property("negative_bounds_extension", unreal.Vector(*negative))
                mesh.set_editor_property("positive_bounds_extension", unreal.Vector(*positive))
                report["bounds_policy"] = {"base": base, "negative": negative, "positive": positive}
                unreal.EditorAssetLibrary.set_metadata_tag(mesh, "SeaplaneVR.FoliagePilot", report["contract_sha256"])
                c.require(unreal.EditorAssetLibrary.save_loaded_asset(mesh, False), "explicit derivative save failed")
            else:
                c.require(set(destination_assets) == {c.TARGET} and set(report["destination_files_before"]) == {PACKAGE.name}
                          and PACKAGE.is_file() and c.sha(PACKAGE) == previous["package_sha256"], "saved derivative differs from import receipt")
                c.require(os.getpid() != previous["editor_pid"], "AUDIT requires a fresh editor process")
                mesh = unreal.load_asset(c.TARGET)
            c.require(isinstance(mesh, unreal.StaticMesh) and mesh.get_path_name() == c.TARGET and mesh.get_num_lods() == 4, "derivative scope/LOD mismatch")
            c.require(unreal.EditorAssetLibrary.get_metadata_tag(mesh, "SeaplaneVR.FoliagePilot") == report["contract_sha256"], "missing derivative source metadata")
            c.require(common.collision_facts(mesh) == collision, "clone changed original collision representation")
            final = [collect(mesh, i, run_id + "-final", level) for i, level in enumerate(contract["row"]["lods"])]
            report["final"] = final
            equal_lod0(source0, final[0])
            for row in final:
                if row["lod"] > 0:
                    c.require(not row["recompute_normals"] and not row["recompute_tangents"] and not row["generate_lightmap_uvs"]
                              and row["full_precision_uvs"], "saved lower LOD build settings differ")
                for slot in row["material_slots"]:
                    c.require(slot["material"] == contract["row"]["material_mapping"][slot["imported_slot_name"]], "derivative material defaults differ")
                bounds, union = row["extended_bounds_cm"], contract["row"]["all_lod_union_bounds_unreal_cm"]
                c.require(all(bounds[0][i] <= union[0][i] + .0001 and bounds[1][i] >= union[1][i] - .0001 for i in range(3)), "extended bounds do not contain all LODs")
            c.require(not mesh.get_editor_property("nanite_settings").get_editor_property("enabled"), "unexpected Nanite")
            report["screen_sizes"] = list(editor.get_lod_screen_sizes(mesh))
            c.require(len(report["screen_sizes"]) == 4 and all(abs(a-b) < 1e-6 for a,b in zip(report["screen_sizes"], contract["screen_sizes"])), "screen size readback differs")
            report["collision"] = collision
            report["package_sha256"] = c.sha(PACKAGE)
            report["status"] = "NATIVE_COLLECTED_HOST_PENDING" if mode == "IMPORT" else "FRESH_NATIVE_COLLECTED_HOST_PENDING"
        original_after = collect(source, 0, run_id + "-original-after", contract["row"]["lods"][0])
        report["readbacks"]["original_after"] = original_after
        equal_lod0(source0, original_after)
        c.require(pipeline_facts(source_data) == report["inherited_pipeline"], "original pipeline changed")
        c.require_inputs_unchanged(ROOT, contract)
        for file, digest in {**report["source_hashes"], **report["protected_hashes"]}.items():
            c.require(c.sha(ROOT / file) == digest, "protected source/package changed during pilot")
        report["after"] = snapshot()
        expected_registry = set(report["before"]["registry"]) | ({c.TARGET} if mode == "IMPORT" else set())
        c.require(set(report["after"]["registry"]) == expected_registry, "unexpected persistent asset registry delta")
        c.require(all(report["after"][key] == report["before"][key] for key in ("world", "actors", "selected"))
                  and report["after"]["dirty"] == [], "pilot changed scene/editor state or left dirty packages")
        report["ok"] = True
    except Exception as error:
        report.update(status="FAIL", ok=False, error=str(error), traceback=traceback.format_exc())
        raise
    finally:
        report["destination_files_after"] = {p.relative_to(PACKAGE.parent).as_posix(): c.sha(p)
            for p in PACKAGE.parent.rglob("*") if p.is_file()} if PACKAGE.parent.exists() else {}
        if report["status"] != "FAIL" and mode != "PREFLIGHT" and set(report["destination_files_after"]) != {PACKAGE.name}:
            report.update(status="FAIL", ok=False, error="unexpected saved destination files")
        (directory / "receipt.json").write_bytes(c.encoded(report))
    c.require(report["status"] != "FAIL", report.get("error", "pilot failed"))
    return report


if __name__ in ("__main__", "__seaplane_mcp_builder__"):
    main()
