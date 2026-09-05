"""Bounded native-MCP asset import/readback; never changes a level or material.

Root's reviewed MCP builder invokes main(names, run_id), up to8 explicit asset names.
Host verify_navigation_import.py completes corner correspondence after this receipt.
"""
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


def module(name, file):
    spec = importlib.util.spec_from_file_location(name, HERE / file)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


contract = module("navigation_contract", "navigation_import_profile.py")
common = module("navigation_fbx_common", "import_s21.py")
PROFILE = HERE / "navigation_profiles/island_nav_runtime_v1.json"
RECOVERY = HERE / "navigation_profiles/nav_first_2_recovery.json"
BUNDLE = ROOT / "artifacts/navigation" / contract.PROFILE_ID
DEST_DIR = ROOT / "unreal/SeaplaneVR/Content/SeaplaneVR/Island/NavRuntime_V1"
common.DEST = contract.DESTINATION
common.DEST_DIR = str(DEST_DIR)


def inventory():
    paths = unreal.EditorAssetLibrary.list_assets(contract.DESTINATION, True, False) or []
    result = {}
    for path in paths:
        asset = unreal.load_asset(path)
        contract.require(isinstance(asset, unreal.StaticMesh), "unexpected asset class in navigation destination")
        name = asset.get_name()
        contract.require(name not in result, "duplicate destination identity")
        result[name] = asset
    return result


def pipeline(file):
    common.FBX = str(file)
    source = unreal.InterchangeManager.create_source_data(str(file))
    contract.require(source is not None, "FBX source data unavailable")
    stack = list(unreal.InterchangeProjectSettingsScript.get_pipeline_stack_from_source_data(False, source) or [])
    override, settings, found = unreal.InterchangePipelineStackOverride(), {}, False
    for candidate in stack:
        if not isinstance(candidate, unreal.InterchangeGenericAssetsPipeline):
            override.add_pipeline(candidate)
            continue
        found = True
        for name, value in {"import_offset_translation": unreal.Vector(0, 0, 0),
            "import_offset_rotation": unreal.Rotator(0, 0, 0), "import_offset_uniform_scale": 1.0,
            "scene_name_sub_folder": False, "asset_type_sub_folders": False, "use_source_name_for_asset": False}.items():
            common.set_property(candidate, name, value, settings)
        meshes = candidate.get_editor_property("common_meshes_properties")
        for name, value in {"force_all_mesh_as_type": unreal.InterchangeForceMeshType.IFMT_STATIC_MESH,
            # Vertices already carry the reviewed source placement; the FBX
            # scene-axis conversion must not add its instance -90 degree yaw.
            "import_lods": False, "bake_meshes": False, "bake_pivot_meshes": True, "import_sockets": False,
            "use_full_precision_u_vs": True, "keep_sections_separate": False,
            "vertex_color_import_option": unreal.InterchangeVertexColorImportOption.IVCIO_REPLACE,
            "recompute_normals": False, "recompute_tangents": False, "remove_degenerates": True}.items():
            common.set_property(meshes, name, value, settings)
        mesh = candidate.get_editor_property("mesh_pipeline")
        for name, value in {"import_static_meshes": True,
            "combine_static_meshes_behavior": unreal.InterchangeCombineStaticMeshesBehavior.DO_NOT_COMBINE,
            "collision": False, "import_collision_according_to_mesh_name": False,
            "fallback_collision_type": unreal.InterchangeMeshCollision.NONE, "force_collision_primitive_generation": False,
            "build_nanite": False, "build_reversed_index_buffer": False, "generate_lightmap_u_vs": False}.items():
            common.set_property(mesh, name, value, settings)
        material = candidate.get_editor_property("material_pipeline")
        common.set_property(material, "import_materials", False, settings)
        common.set_property(material.get_editor_property("texture_pipeline"), "import_textures", False, settings)
        override.add_pipeline(candidate)
    contract.require(found, "no generic FBX pipeline found")
    return override, settings


def facts(mesh, target, run_id):
    require = contract.require
    editor = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
    require(mesh.get_num_lods() == len(target["lods"]), mesh.get_name() + " wrong LOD count")
    require(not mesh.get_editor_property("nanite_settings").get_editor_property("enabled"), "Nanite unexpectedly enabled")
    require(common.collision_facts(mesh)["simple_count"] == 0, "automatic/simple collision must remain absent")
    slots = [str(s.get_editor_property("material_slot_name")) for s in mesh.get_editor_property("static_materials")]
    if target["role"] == "render":
        require(slots == target["material_slots"], "render material slot names changed")
        require(mesh.get_editor_property("light_map_coordinate_index") == 1, "authored UV1 lightmap channel changed")
    else:
        # Interchange may supply its default null slot for material-free colliders.
        require(not slots or len(slots) == 1, "unexpected collider material slots")
        require("USE_COMPLEX_AS_SIMPLE" in common.collision_facts(mesh)["complexity"].upper(), "COLQ/COLV complex surface missing")
    screens = list(editor.get_lod_screen_sizes(mesh))
    require(len(screens) == len(target["lods"]) and all(abs(a - b["screen_size"]) < 1e-5
            for a, b in zip(screens, target["lods"])), "explicit LOD screen sizes differ")
    readbacks = []
    for lod in target["lods"]:
        require(mesh.get_num_triangles(lod["level"]) == lod["triangles"], "LOD triangle count changed")
        result = json.loads(unreal.SeaplaneNavigationAuditLibrary.export_navigation_mesh_readback(mesh, lod["level"], run_id))
        require(result["ok"], "native readback failed: " + str(result.get("error")))
        require(result["source_triangles"] == result["render_triangles"] == lod["triangles"], "native triangle counts differ")
        for key in ("source_bounds_cm", "render_bounds_cm"):
            require(max(abs(a - b) for r, q in zip(result[key], lod["bounds_unreal_cm"]) for a, b in zip(r, q)) <= 0.02,
                    "actual " + key + " differs from source axes/units/pivot")
        result["sha256"] = contract.sha(result["file"])
        readbacks.append(result)
    return {"readbacks": readbacks, "material_slots": slots, "lod_screen_sizes": screens,
            "collision": common.collision_facts(mesh), "component_collision_channels": "NOT_AUTHORED"}


def recover_first_partial(mesh, before, target, run_id, metadata):
    """One pinned failed import only; preserve its archive and refuse other state."""
    require = contract.require
    plan = contract.load(RECOVERY)
    name = plan["asset_name"]
    require(mesh.get_name() == name and set(before) == {name}, "recovery requires the sole pinned partial asset")
    files = common.file_inventory()
    package = DEST_DIR / (name + ".uasset")
    require(len(files) == 1 and files[0]["relative"] == name + ".uasset"
            and contract.sha(package) == plan["package_sha256"], "partial destination/package differs from recovery pin")
    require(all(not unreal.EditorAssetLibrary.get_metadata_tag(mesh, key) for key in metadata), "partial already carries navigation provenance")
    require(mesh.get_num_lods() == 4 and [mesh.get_num_triangles(i) for i in range(4)] == plan["lod_triangles"], "partial LOD inventory differs")
    require(plan["profile_sha256"] == contract.sha(PROFILE)
            and target["lods"][0]["sha256"] == plan["source_fbx_sha256"], "recovery profile/source changed")
    archive_files = [(ROOT / path, digest) for path, digest in plan["archive_sha256"].items()]
    require(all(path.is_relative_to(ROOT) and contract.sha(path) == digest for path, digest in archive_files), "required failure archive is missing or changed")
    old = contract.load(ROOT / plan["failed_builder"])
    require(old["status"] == "FAIL" and old["assets"] == {} and old["pre_files"] == []
            and old["run_id"] == "nav-first-2" and old["profile_sha256"] == plan["profile_sha256"]
            and old["error"] == "actual source_bounds_cm differs from source axes/units/pivot", "wrong failed-import evidence")
    observed = json.loads(unreal.SeaplaneNavigationAuditLibrary.export_navigation_mesh_readback(mesh, 0, run_id + "-recovery"))
    require(observed["ok"] and observed["mesh"] == contract.DESTINATION + "/" + name + "." + name
            and observed["source_triangles"] == observed["render_triangles"] == plan["lod_triangles"][0]
            and contract.sha(observed["file"]) == plan["bad_native_binary_sha256"], "partial live geometry differs from pinned failed readback")
    for key in ("source_bounds_cm", "render_bounds_cm"):
        require(observed[key] == plan["bad_bounds_cm"], "partial does not have the recorded rotation")
    asset_path = contract.DESTINATION + "/" + name
    referencers = list(unreal.EditorAssetLibrary.find_package_referencers_for_asset(asset_path, True))
    require(not referencers, "partial package has external referencers; preserve it")
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    for actor in unreal.GameplayStatics.get_all_actors_of_class(world, unreal.Actor):
        for component in actor.get_components_by_class(unreal.StaticMeshComponent):
            require(component.get_editor_property("static_mesh") != mesh, "partial is referenced by a live world component")
    # The only deletion is this exact backed-up failed package. Readback occurs
    # first, archive and package hashes are checked again immediately before it.
    require(contract.sha(package) == plan["package_sha256"]
            and all(contract.sha(path) == digest for path, digest in archive_files), "recovery inputs changed before deletion")
    require(unreal.EditorAssetLibrary.delete_asset(asset_path), "checked partial deletion failed")
    require(not package.exists() and not inventory(), "partial deletion did not leave the sole destination empty")
    return {"action": "deleted_exact_archived_failed_partial_before_corrected_import",
            "plan_sha256": contract.sha(RECOVERY), "package_before_sha256": plan["package_sha256"],
            "native_before": observed, "native_before_sha256": plan["bad_native_binary_sha256"],
            "package_referencers": referencers, "archive_preserved": True}


def main(names=None, run_id=None):
    require = contract.require
    if names is None:
        names = json.loads(os.environ.get("SEAPLANE_NAV_IMPORT_ASSETS_JSON", "[]"))
    run_id = run_id or os.environ.get("SEAPLANE_NAV_IMPORT_RUN_ID", "")
    require(re.fullmatch(r"[A-Za-z0-9_-]{1,80}", run_id) is not None, "new explicit safe navigation import run ID required")
    require(isinstance(names, list) and 1 <= len(names) <= 8 and len(names) == len(set(names)), "explicit1..8 unique asset names required")
    evidence_path = Path(os.environ.get("SEAPLANE_NAV_IMPORT_EVIDENCE",
        str(ROOT / "gates" / ("navigation_import_" + run_id + ".json")))).resolve()
    require(evidence_path.is_relative_to((ROOT / "gates").resolve()), "navigation receipt escaped fixed gates root")
    require(not evidence_path.exists(), "preserve prior import receipt")
    evidence = {"status": "FAIL", "acceptance_eligible": False, "destination": contract.DESTINATION,
                "run_id": run_id, "requested_assets": names, "assets": {}}
    try:
        require(hasattr(unreal, "SeaplaneNavigationAuditLibrary"), "build/restart native navigation audit helper before import")
        profile = contract.validate(BUNDLE, contract.load(PROFILE))
        require(all(n in profile["assets"] for n in names), "requested mesh outside frozen profile")
        sources = [Path(__file__), HERE / "navigation_import_profile.py", HERE / "import_s21.py", PROFILE, RECOVERY,
            ROOT / "unreal/SeaplaneVR/Source/SeaplaneVRTests/Private/Audit/SeaplaneNavigationAuditLibrary.cpp",
            ROOT / "unreal/SeaplaneVR/Source/SeaplaneVRTests/Public/Audit/SeaplaneNavigationAuditLibrary.h"]
        sources.extend(ROOT / path for path in contract.load(RECOVERY)["archive_sha256"])
        source_hashes = {str(p.relative_to(ROOT)): contract.sha(p) for p in sources}
        evidence.update(profile_file=str(PROFILE), profile_sha256=contract.sha(PROFILE), source_hashes=source_hashes,
                        engine_version=str(unreal.SystemLibrary.get_engine_version()), pre_files=common.file_inventory())
        before = inventory()
        require(set(before) <= set(profile["assets"]), "unrelated navigation destination state")
        metadata = {"SeaplaneVR.NavigationProfile": contract.sha(PROFILE),
                    "SeaplaneVR.SourceBundle": profile["bundle_profile_sha256"],
                    "SeaplaneVR.ImportStage": "NATIVE_READBACK_COLLECTED_HOST_VERIFICATION_PENDING"}
        for name in names:
            target = profile["assets"][name]
            mesh = before.get(name)
            if mesh is not None and not common.mesh_has_current_metadata(mesh, metadata):
                require(name == contract.load(RECOVERY)["asset_name"], "unbound package outside the one reviewed recovery")
                evidence["recovery"] = recover_first_partial(mesh, before, target, run_id, metadata)
                before = {}
                mesh = None
            created = mesh is None
            if created:
                require(not (DEST_DIR / (name + ".uasset")).exists(), "unregistered saved package already exists")
                common.enable_interchange_fbx()
                override, settings = pipeline(BUNDLE / target["lods"][0]["file"])
                imported_paths = common.import_fbx(override)
                current = inventory()
                require(set(current) == set(before) | {name}, "import created unexpected asset identities")
                require(name in current and imported_paths, "import produced no native asset evidence")
                mesh = current[name]
                editor = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
                for lod in target["lods"][1:]:
                    require(editor.import_lod(mesh, lod["level"], str(BUNDLE / lod["file"])) == lod["level"], "explicit LOD import failed")
                for lod in target["lods"]:
                    build = editor.get_lod_build_settings(mesh, lod["level"])
                    for key, value in {"use_full_precision_u_vs": True, "generate_lightmap_u_vs": False,
                        "recompute_normals": False, "recompute_tangents": False}.items():
                        build.set_editor_property(key, value)
                    editor.set_lod_build_settings(mesh, lod["level"], build)
                require(editor.set_lod_screen_sizes(mesh, [v["screen_size"] for v in target["lods"]]), "could not set explicit LOD thresholds")
                if target["role"] == "render":
                    mesh.set_editor_property("light_map_coordinate_index", 1)
                else:
                    mesh.get_editor_property("body_setup").set_editor_property("collision_trace_flag", unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
                require(unreal.EditorAssetLibrary.save_loaded_asset(mesh, False), "explicit navigation mesh save failed")
                before = current
            else:
                require(common.mesh_has_current_metadata(mesh, metadata), "unbound/partial navigation package requires review before reuse")
                settings = {"action": "audit_current_package_without_mutation"}
            row = facts(mesh, target, run_id)
            # Bind source again immediately before stamping import provenance. This
            # stage deliberately does not claim host UV/mask correspondence PASS.
            require(all(contract.sha(p) == source_hashes[str(p.relative_to(ROOT))] for p in sources), "import source changed during operation")
            for lod in target["lods"]:
                for key in ("file", "arrays", "normals", "fbx_normals"):
                    if lod.get(key):
                        require(contract.sha(BUNDLE / lod[key]) == profile["source_pins"][lod[key]],
                                "selected geometry/attribute source changed before stamping")
            if created:
                for key, value in metadata.items():
                    unreal.EditorAssetLibrary.set_metadata_tag(mesh, key, value)
                require(unreal.EditorAssetLibrary.save_loaded_asset(mesh, False), "navigation provenance save failed")
            package = DEST_DIR / (name + ".uasset")
            row.update(package_file=str(package), package_sha256=contract.sha(package), pipeline=settings, created=created)
            evidence["assets"][name] = row
        evidence["post_files"] = common.file_inventory()
        old = {v["relative"]: v["sha256"] for v in evidence["pre_files"]}
        new = {v["relative"]: v["sha256"] for v in evidence["post_files"]}
        for path, value in old.items():
            require(Path(path).stem in names or new.get(path) == value, "unrequested navigation package changed")
        contract.validate(BUNDLE, profile)
        evidence["status"] = "SCOPED_NATIVE_READBACK_COLLECTED_HOST_VERIFICATION_PENDING"
    except Exception as error:
        evidence.update(error=str(error), traceback=traceback.format_exc())
        raise
    finally:
        evidence_path.parent.mkdir(parents=True, exist_ok=True)
        evidence_path.write_bytes(contract.encoded(evidence))
    return evidence


if __name__ in ("__main__", "__seaplane_mcp_builder__"):
    main()
