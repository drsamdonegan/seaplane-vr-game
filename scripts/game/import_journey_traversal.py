"""Fixed MCP import of one pinned owner + 26 named UCX; no map or L1 edits."""
from pathlib import Path
import hashlib
import importlib.util
import json
import os
import re
import traceback
import unreal

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def module(name, filename):
    spec = importlib.util.spec_from_file_location(name, HERE / filename)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


contract = module("journey_traversal_contract", "journey_boarding_profile.py")
common = module("journey_traversal_common", "import_s21.py")
common.DEST = contract.DESTINATION
common.DEST_DIR = str(ROOT / "unreal/SeaplaneVR/Content" / contract.DESTINATION[6:])
MODE = os.environ.get("SEAPLANE_JOURNEY_TRAVERSAL_MODE", "APPLY").upper()
EVIDENCE = Path(os.environ.get("SEAPLANE_JOURNEY_TRAVERSAL_EVIDENCE", ROOT / "gates/journey_traversal.json"))
require = contract.require


def pipeline(file):
    source = unreal.InterchangeManager.create_source_data(str(file))
    require(source is not None, "FBX source unavailable")
    stack = list(unreal.InterchangeProjectSettingsScript.get_pipeline_stack_from_source_data(False, source) or [])
    override, settings, found = unreal.InterchangePipelineStackOverride(), {}, False
    for candidate in stack:
        if not isinstance(candidate, unreal.InterchangeGenericAssetsPipeline):
            override.add_pipeline(candidate)
            continue
        found = True
        for key, value in {"import_offset_translation": unreal.Vector(0, 0, 0),
            "import_offset_rotation": unreal.Rotator(0, 0, 0), "import_offset_uniform_scale": 1.0,
            "scene_name_sub_folder": False, "asset_type_sub_folders": False, "use_source_name_for_asset": False}.items():
            common.set_property(candidate, key, value, settings)
        meshes = candidate.get_editor_property("common_meshes_properties")
        for key, value in {"force_all_mesh_as_type": unreal.InterchangeForceMeshType.IFMT_STATIC_MESH,
            "import_lods": False, "bake_meshes": False, "bake_pivot_meshes": True, "import_sockets": False,
            "keep_sections_separate": False, "recompute_normals": False, "recompute_tangents": False,
            "remove_degenerates": True}.items():
            common.set_property(meshes, key, value, settings)
        mesh = candidate.get_editor_property("mesh_pipeline")
        for key, value in {"import_static_meshes": True,
            "combine_static_meshes_behavior": unreal.InterchangeCombineStaticMeshesBehavior.DO_NOT_COMBINE,
            "collision": True, "import_collision_according_to_mesh_name": True, "one_convex_hull_per_ucx": True,
            "fallback_collision_type": unreal.InterchangeMeshCollision.NONE, "force_collision_primitive_generation": False,
            "build_nanite": False, "build_reversed_index_buffer": False, "generate_lightmap_u_vs": False}.items():
            common.set_property(mesh, key, value, settings)
        materials = candidate.get_editor_property("material_pipeline")
        common.set_property(materials, "import_materials", False, settings)
        common.set_property(materials.get_editor_property("texture_pipeline"), "import_textures", False, settings)
        override.add_pipeline(candidate)
    require(found, "generic FBX pipeline unavailable")
    return override, settings


def matched_vertices(actual, expected, tolerance=0.005):
    if len(actual) != len(expected):
        return False
    remaining = list(expected)
    for point in actual:
        found = [i for i, target in enumerate(remaining) if all(abs(a-b) <= tolerance for a,b in zip(point, target))]
        if len(found) != 1:
            return False
        remaining.pop(found[0])
    return not remaining


def verify(mesh, expected, metadata=None):
    require(isinstance(mesh, unreal.StaticMesh) and mesh.get_path_name() == contract.ASSET + "." + contract.NAME,
            "wrong imported owner")
    require(mesh.get_num_lods() == 1 and mesh.get_num_triangles(0) == expected["owner"]["triangle_count"], "owner LOD/triangle mismatch")
    require(not mesh.get_editor_property("nanite_settings").get_editor_property("enabled"), "Nanite must remain disabled")
    bounds = common.mesh_bounds(mesh)
    for row, target in zip((bounds["min_cm"], bounds["max_cm"]), expected["owner"]["bounds_cm"]):
        require(max(abs(a-b) for a,b in zip(row,target)) <= 0.05, "owner bounds/units/physics pivot differ")
    collision = common.collision_facts(mesh)
    require(collision["convex_count"] == collision["simple_count"] == 26, "expected 26 separate simple convex solids")
    require("USE_SIMPLE_AS_COMPLEX" in collision["complexity"].upper(), "traversal must use simple query hulls")
    aggregate = mesh.get_editor_property("body_setup").get_editor_property("agg_geom")
    remaining, rows = list(expected["ucx"]), []
    for index, element in enumerate(aggregate.get_editor_property("convex_elems")):
        serialized = str(element.export_text())
        block = re.search(r"VertexData=\((.*?)\),IndexData=", serialized)
        require(block is not None, "UCX vertex readback absent")
        vertices = [[float(v) for v in row] for row in re.findall(
            r"\(X=([-+0-9.eE]+),Y=([-+0-9.eE]+),Z=([-+0-9.eE]+)\)", block.group(1))]
        matches = [i for i, row in enumerate(remaining) if matched_vertices(vertices, row["vertices_cm"])]
        require(len(matches) == 1, "native convex %d has no unique exact source counterpart" % index)
        target = remaining.pop(matches[0])
        rows.append({"element_index": index, "source_ucx": target["name"], "vertices_cm": vertices,
                     "serialized": serialized, "tolerance_cm": 0.005})
    require(not remaining, "named source convex pieces missing")
    require(common.import_sources(mesh) == [os.path.normcase(os.path.abspath(common.FBX))], "wrong import source")
    slots = common.material_slots(mesh)
    require(len(slots) <= 1 and all(row["material"] is None or row["material"].startswith("/Engine/") for row in slots),
            "unexpected traversal material references")
    if metadata is not None:
        require(common.mesh_has_current_metadata(mesh, metadata), "traversal source metadata differs")
    return {"bounds": bounds, "triangles": int(mesh.get_num_triangles(0)), "collision": collision,
            "matched_ucx": rows, "materials": slots, "component_collision_channels": "not authored by import"}


def dirty():
    lib = unreal.EditorLoadingAndSavingUtils
    return [p.get_path_name() for p in list(lib.get_dirty_map_packages()) + list(lib.get_dirty_content_packages())]


def main():
    report = {"schema": "journey-traversal-import-v1", "result": "FAIL", "ok": False,
              "mode": MODE, "acceptance_eligible": False, "destination": contract.ASSET, "mutation_started": False,
              "limits": ["Native owner/convex readback only; fresh-editor AUDIT and component/world collision checks remain required.",
                         "Source nominal seated clearance excludes standing/full upper adjustment; runtime rejection is mandatory.",
                         "No level, Blueprint, simulated flight body, controls, boarding or visual gate is promoted."]}
    try:
        require(MODE in ("APPLY", "AUDIT"), "mode must be APPLY or AUDIT")
        require(Path(unreal.Paths.project_dir()).resolve() == (ROOT / "unreal/SeaplaneVR").resolve(), "wrong loaded project")
        require(not unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor() and not dirty(), "clean stopped editor required")
        runtime, expected, pins = contract.validate()
        common.FBX = str(contract.SOURCE / runtime["traversal_fbx"]["path"])
        paths = [Path(__file__), HERE / "journey_boarding_profile.py", HERE / "import_s21.py", contract.EXPECTATIONS]
        source_hashes = {str(p.relative_to(ROOT)): contract.sha(p) for p in paths}
        source_hashes.update({str((contract.SOURCE / p).relative_to(ROOT)): digest for p,digest in pins.items()})
        originals = ROOT / "unreal/SeaplaneVR/Content/SeaplaneVR/Aircraft/S21_L1"
        protected_paths = list(originals.glob("*.uasset"))
        require(len(protected_paths) == 32, "expected exact original 32 L1 packages")
        for relative in ("Aircraft/Journey/BP_S21_Journey.uasset", "Aircraft/Journey/SM_S21_JourneyHull.uasset", "Maps/L_Island.umap"):
            target = ROOT / "unreal/SeaplaneVR/Content/SeaplaneVR" / relative
            if target.is_file():
                protected_paths.append(target)
        protected = {str(p.relative_to(ROOT)): contract.sha(p) for p in protected_paths}
        before = common.file_inventory()
        meshes, inventory = common.asset_inventory()
        require((not before and not inventory) or (set(meshes) == {contract.NAME} and len(inventory) == len(before) == 1),
                "unexpected or partial traversal destination")
        metadata = {"SeaplaneVR.JourneyTraversalSchema": "journey-traversal-import-v1",
                    "SeaplaneVR.JourneyTraversalRuntimeProfileSha256": contract.RUNTIME_SHA,
                    "SeaplaneVR.JourneyTraversalSourceFbxSha256": runtime["traversal_fbx"]["sha256"],
                    "SeaplaneVR.JourneyTraversalInputsSha256": hashlib.sha256(json.dumps(source_hashes, sort_keys=True).encode()).hexdigest()}
        report.update(source_hashes=source_hashes, protected_before=protected, pre_files=before)
        created = not inventory
        if created:
            require(MODE == "APPLY", "traversal absent in AUDIT mode")
            report["mutation_started"] = True
            report["feature"] = common.enable_interchange_fbx()
            override, settings = pipeline(common.FBX)
            report["pipeline"] = settings
            task = unreal.AssetImportTask()
            for key,value in {"filename": common.FBX, "destination_path": contract.DESTINATION,
                "automated": True, "replace_existing": False, "replace_existing_settings": False,
                "save": False, "async_": False, "options": override}.items():
                task.set_editor_property(key,value)
            unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
            unreal.InterchangeManager.get_interchange_manager_scripted().wait_until_all_tasks_done(False)
            objects = list(task.get_objects())
            require(len(objects) == 1 and isinstance(objects[0], unreal.StaticMesh), "current import did not return exactly one native owner")
            mesh = objects[0]
            report["current_task_objects"] = [obj.get_path_name() for obj in objects]
            mesh.get_editor_property("body_setup").set_editor_property("collision_trace_flag", unreal.CollisionTraceFlag.CTF_USE_SIMPLE_AS_COMPLEX)
            report["before_metadata_readback"] = verify(mesh, expected)
            require(source_hashes == {p: contract.sha(ROOT / p) for p in source_hashes}, "source changed before save")
            for key,value in metadata.items():
                unreal.EditorAssetLibrary.set_metadata_tag(mesh,key,value)
            require(unreal.EditorAssetLibrary.save_loaded_asset(mesh, False), "traversal explicit save failed")
        else:
            mesh = meshes[contract.NAME]
        report["verification"] = verify(mesh, expected, metadata)
        after_meshes, after_inventory = common.asset_inventory()
        require(set(after_meshes) == {contract.NAME} and len(after_inventory) == 1, "unexpected imported helpers/materials")
        after = common.file_inventory()
        require(len(after) == 1 and (created or after == before), "missing saved owner or nonstable AUDIT")
        contract.validate()
        require(source_hashes == {p: contract.sha(ROOT / p) for p in source_hashes}, "source changed during operation")
        require(protected == {p: contract.sha(ROOT / p) for p in protected}, "original L1/visual/socket/map bytes changed")
        require(not dirty(), "unexpected dirty packages remain")
        report.update(result="PASS", ok=True, idempotent_noop=not created, protected_after=protected,
                      package_sha256=after[0]["sha256"], post_files=after)
    except Exception as error:
        report.update(error=str(error), traceback=traceback.format_exc())
        raise
    finally:
        report["post_files"] = common.file_inventory()
        report["dirty_packages_after"] = dirty()
        EVIDENCE.parent.mkdir(parents=True,exist_ok=True)
        EVIDENCE.write_text(json.dumps(report,indent=2,sort_keys=True,allow_nan=False)+"\n",encoding="utf-8")


if __name__ in ("__main__", "__seaplane_mcp_builder__"):
    main()
