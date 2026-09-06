"""Deterministically assemble L_Island from the accepted Blender runtime bundle.

GAME-RUNBOOK P0.B2.  The script is intentionally phaseable because Unreal 5.8 can silently
drop HISM batches when their old actors are destroyed and replacements are spawned in the same
editor process.  ``rebuild_world.ps1`` therefore runs ``cleanup`` and ``build`` in separate
commandlets for each logical rebuild.

Environment:
    SEAPLANE_WORLD_PHASE       preflight | cleanup | build (default: build)
    SEAPLANE_ISLAND_BUNDLE     absolute bundle directory (optional)
    SEAPLANE_WORLD_EVIDENCE    output JSON path (optional; phase-specific default)

Only actors carrying a tag beginning ``gen:`` are ever deleted.  Older untagged world actors
are retained, then made persistently non-rendering and non-colliding when they match the narrow
legacy allow-list below.  Geometry/props are FBX world-space meshes and spawn at identity.
Foliage CSV positions use (Blender X, Y, Z) metres and are reflected to Unreal as
(100*X, -100*Y, 100*Z) centimetres exactly once.
"""
from __future__ import annotations

import csv
import hashlib
import importlib.util
import json
import math
import os
import traceback
from collections import Counter, defaultdict

import unreal


SCHEMA_VERSION = 1
MAP = "/Game/SeaplaneVR/Maps/L_Island"
GENERATED_ROOT = "/Game/Generated/Island"
SECTORS_ROOT = GENERATED_ROOT + "/Sectors"
PROPS_ROOT = GENERATED_ROOT + "/Props"
FOLIAGE_ROOT = GENERATED_ROOT + "/Foliage"
BP_VEG = "/Game/SeaplaneVR/Environment/Blueprints/BP_VegHISM"
ENV_MATERIALS = "/Game/SeaplaneVR/Environment/Materials"
PLANE = "/Engine/BasicShapes/Plane.Plane"
DEFAULT_BUILD_ID = "island-6a94452fb58f8072"
M_TO_CM = 100.0
# The pinned FBXs already express metre meshes in centimetres: UnitScaleFactor=1,
# model LclScaling=100 from Blender FBX_SCALE_NONE. Interchange bakes that transform.
# This additional offset is identity; applying M_TO_CM here converts them twice.
FBX_IMPORT_OFFSET_SCALE = 1.0

PROJECT_DIR = os.path.abspath(
    unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()))
GAME_ROOT = os.path.abspath(os.path.join(PROJECT_DIR, "..", ".."))
IMPORT_RESOLVER_PATH = os.path.join(GAME_ROOT, "scripts", "game", "import_result_resolution.py")
FOLIAGE_SLOT_RESOLVER_PATH = os.path.join(GAME_ROOT, "scripts", "game", "foliage_material_slots.py")
# Keep completed/failed import observations if a later stage raises. Never put UObjects here.
IMPORT_RUNS: list[dict] = []
DEFAULT_BUNDLE = os.path.join(GAME_ROOT, "artifacts", "island", DEFAULT_BUILD_ID)
BUNDLE = os.path.abspath(os.environ.get("SEAPLANE_ISLAND_BUNDLE", DEFAULT_BUNDLE))
PHASE = os.environ.get("SEAPLANE_WORLD_PHASE", "build").strip().lower()
DEFAULT_EVIDENCE = {
    "preflight": os.path.join(GAME_ROOT, "gates", "world_build_preflight.json"),
    "cleanup": os.path.join(GAME_ROOT, "gates", "world_build_cleanup.json"),
    "build": os.path.join(GAME_ROOT, "gates", "world_build.json"),
    "repair_collision": os.path.join(GAME_ROOT, "gates", "world_collision_repair.json"),
}
EVIDENCE = os.path.abspath(
    os.environ.get("SEAPLANE_WORLD_EVIDENCE", DEFAULT_EVIDENCE.get(PHASE, DEFAULT_EVIDENCE["build"])))

EXPECTED_TAG_COUNTS = {
    "gen:sector": 22,
    "gen:prop": 26,
    "gen:colq": 44,
    "gen:colv": 3,
    "gen:veg": 41,
    "gen:sea": 2,
}

LEGACY_EXACT_LABELS = {
    "A_Island_T3_Reference_UV",
    "T3_Reference_Island",
    "T3_Reference_Seabed",
    "A_Island_Ocean",
    "A_Island_DeepPlane",
    "A_T3_SurfBand",
}
LEGACY_LABEL_PREFIXES = (
    "A_Island_Sectors_SM_Island_",
    "Veg_Cliff_",
    "Veg_Plateau_",
    "Canopy_Fill_",
    "VegHISM_",
    "ZZZ_HISM_Probe",
    "ZZZPROBE_",
)
LEGACY_ASSET_ROOTS = (
    "/Game/Generated/UnityIsland/",
    "/Game/Generated/Island/Geometry/",
)
LEGACY_MESH_PREFIXES = (
    "Island_Sectors_",
    "Lagoon_Props_",
    "Foliage_Sources_",
    "SM_Island_T3",
    "SM_T3_PebbleBeach_Crescent",
    "SM_T3_LagoonJetty",
)


def sha256_file(path: str) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def write_json(path: str, payload: dict) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    temp = path + ".tmp"
    with open(temp, "w", encoding="utf-8", newline="\n") as handle:
        json.dump(payload, handle, indent=2, sort_keys=True)
        handle.write("\n")
    os.replace(temp, path)


def fail(message: str) -> None:
    raise RuntimeError(message)


def load_manifest() -> tuple[dict, dict]:
    manifest_path = os.path.join(BUNDLE, "manifest.json")
    sums_path = os.path.join(BUNDLE, "SHA256SUMS")
    if not os.path.isfile(manifest_path):
        fail("bundle manifest missing: " + manifest_path)
    if not os.path.isfile(sums_path):
        fail("bundle SHA256SUMS missing: " + sums_path)
    with open(manifest_path, encoding="utf-8") as handle:
        manifest = json.load(handle)
    if manifest.get("schema_version") != 1:
        fail("unsupported bundle schema: %r" % manifest.get("schema_version"))
    if manifest.get("build_id") != DEFAULT_BUILD_ID:
        fail("P0.B2 is pinned to %s, got %r" % (DEFAULT_BUILD_ID, manifest.get("build_id")))
    if manifest.get("units") != "metres" or float(manifest.get("unreal_import_uniform_scale", 0)) != M_TO_CM:
        fail("bundle unit contract is not metres -> 100 cm")

    mismatches = []
    checked = []
    for relative, expected in sorted(manifest.get("artifact_hashes", {}).items()):
        source = os.path.abspath(os.path.join(BUNDLE, relative.replace("/", os.sep)))
        if not source.startswith(BUNDLE + os.sep):
            fail("bundle hash path escaped root: " + relative)
        actual = sha256_file(source) if os.path.isfile(source) else None
        checked.append(relative)
        if actual != expected:
            mismatches.append({"path": relative, "expected": expected, "actual": actual})
    if mismatches:
        fail("bundle artifact hash mismatch: " + json.dumps(mismatches[:5], sort_keys=True))

    facts = {
        "build_id": manifest["build_id"],
        "manifest_sha256": sha256_file(manifest_path),
        "sha256sums_sha256": sha256_file(sums_path),
        "verified_artifact_hash_count": len(checked),
        "bounds_m": manifest["bounds_m"],
        "island_bounds_m": manifest["island_bounds_m"],
        "sea_level_m": manifest["sea_level_m"],
    }
    return manifest, facts


def ensure_level_loaded():
    level = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    if unreal.EditorAssetLibrary.does_asset_exist(MAP):
        if level.load_level(MAP) is False:
            fail("could not load " + MAP)
    else:
        if level.new_level(MAP) is False:
            fail("could not create " + MAP)
    return level


def editor_actors() -> list:
    return list(unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors())


def actor_tags(actor) -> list[str]:
    try:
        return sorted(str(tag) for tag in actor.get_editor_property("tags"))
    except Exception:
        try:
            return sorted(str(tag) for tag in actor.tags)
        except Exception:
            return []


def generated_tags(actor) -> list[str]:
    return [tag for tag in actor_tags(actor) if tag.startswith("gen:")]


def static_mesh_components(actor) -> list:
    try:
        return list(actor.get_components_by_class(unreal.StaticMeshComponent))
    except Exception:
        return []


def component_mesh_path(component) -> str | None:
    try:
        mesh = component.get_editor_property("static_mesh")
        return mesh.get_path_name() if mesh else None
    except Exception:
        try:
            mesh = component.get_static_mesh()
            return mesh.get_path_name() if mesh else None
        except Exception:
            return None


def mesh_asset_name(path: str | None) -> str:
    if not path:
        return ""
    return path.rsplit("/", 1)[-1].split(".", 1)[0]


def legacy_reason(actor) -> str | None:
    """Return a narrow, auditable reason for retiring an untagged old world actor."""
    if generated_tags(actor):
        return None
    label = actor.get_actor_label()
    if label in LEGACY_EXACT_LABELS:
        return "legacy_exact_label"
    if label.startswith(LEGACY_LABEL_PREFIXES):
        return "legacy_label_prefix"
    if "SurfFoam" in label:
        return "legacy_surface_foam"

    for component in static_mesh_components(actor):
        path = component_mesh_path(component) or ""
        name = mesh_asset_name(path)
        # Sky belongs to P0.C1.  B2 must not remove or retire it.
        if "Sky" in name or "/Sky" in path:
            continue
        if path.startswith(LEGACY_ASSET_ROOTS):
            return "legacy_generated_asset_root"
        if name.startswith(LEGACY_MESH_PREFIXES):
            return "legacy_mesh_prefix"
        if any(token in name for token in ("TropicalTree", "Pine")):
            return "legacy_foliage_mesh"
    return None


def enum_tail(value) -> str:
    # UE 5.8 formats enum text as '<CollisionEnabled.QUERY_ONLY: 1>'. Compare
    # typed values so punctuation cannot reject a correctly saved collision mode.
    for name in ("NO_COLLISION", "QUERY_ONLY", "QUERY_AND_PHYSICS"):
        if value == getattr(unreal.CollisionEnabled, name):
            return name
    return "UNRECOGNIZED:" + str(value)


def q(value: float, digits: int = 6) -> float:
    rounded = round(float(value), digits)
    return 0.0 if rounded == -0.0 else rounded


def transform_record(actor) -> dict:
    location = actor.get_actor_location()
    rotation = actor.get_actor_rotation()
    scale = actor.get_actor_scale3d()
    return {
        "translation_cm": [q(location.x), q(location.y), q(location.z)],
        "rotation_deg_rpy": [q(rotation.roll), q(rotation.pitch), q(rotation.yaw)],
        "scale3d": [q(scale.x), q(scale.y), q(scale.z)],
    }


def material_paths(component) -> list[str | None]:
    paths = []
    try:
        count = int(component.get_num_materials())
    except Exception:
        count = 0
    for index in range(count):
        try:
            material = component.get_material(index)
            paths.append(material.get_path_name() if material else None)
        except Exception:
            paths.append(None)
    return paths


def actor_record(actor) -> dict:
    tags = generated_tags(actor)
    components = static_mesh_components(actor)
    primary = components[0] if components else None
    count = None
    if primary and isinstance(primary, unreal.InstancedStaticMeshComponent):
        try:
            count = int(primary.get_instance_count())
        except Exception:
            count = None
    record = {
        "id": "%s:%s" % (tags[0] if tags else "untagged", actor.get_actor_label()),
        "tag": tags[0] if tags else None,
        "label": actor.get_actor_label(),
        "class": actor.get_class().get_path_name(),
        "transform": transform_record(actor),
        "mesh": component_mesh_path(primary) if primary else None,
        "materials": material_paths(primary) if primary else [],
        "component_count": len(components),
    }
    if primary:
        for prop, key in (("visible", "visible"),
                          ("render_in_main_pass", "render_in_main_pass"),
                          ("cast_shadow", "cast_shadow")):
            try:
                record[key] = bool(primary.get_editor_property(prop))
            except Exception:
                record[key] = None
        try:
            record["collision_enabled"] = enum_tail(primary.get_collision_enabled())
        except Exception:
            record["collision_enabled"] = None
    if count is not None:
        record["instance_count"] = count
    return record


def inventory(include_all: bool = False) -> dict:
    all_actors = editor_actors()
    generated = sorted((actor_record(a) for a in all_actors if generated_tags(a)), key=lambda x: x["id"])
    legacy = []
    for actor in all_actors:
        reason = legacy_reason(actor)
        if reason:
            row = actor_record(actor)
            row["reason"] = reason
            legacy.append(row)
    payload = {
        "actor_count": len(all_actors),
        "generated": generated,
        "legacy_candidates": sorted(legacy, key=lambda x: (x["label"], x.get("mesh") or "")),
    }
    if include_all:
        payload["actors"] = sorted((actor_record(a) for a in all_actors), key=lambda x: x["id"])
    return payload


def set_component_property(component, name: str, value, required: bool, errors: list[str]) -> None:
    try:
        component.set_editor_property(name, value)
    except Exception as exc:
        message = "%s.%s: %s" % (component.get_path_name(), name, str(exc)[:220])
        if required:
            errors.append(message)
        else:
            unreal.log_warning("WORLD_BUILD optional property " + message)


def retire_legacy_actor(actor) -> tuple[dict, list[str]]:
    reason = legacy_reason(actor)
    errors: list[str] = []
    if reason is None:
        fail("refused to retire actor outside the legacy allow-list: " + actor.get_actor_label())
    try:
        actor.set_actor_hidden_in_game(True)
    except Exception as exc:
        errors.append("%s actor hidden: %s" % (actor.get_actor_label(), exc))
    try:
        actor.set_is_temporarily_hidden_in_editor(True)
    except Exception as exc:
        unreal.log_warning("WORLD_BUILD optional editor hide %s: %s" % (actor.get_actor_label(), exc))
    components = static_mesh_components(actor)
    if not components:
        errors.append("%s has no static mesh components" % actor.get_actor_label())
    for component in components:
        try:
            component.set_visibility(False, True)
        except Exception as exc:
            errors.append("%s visibility: %s" % (component.get_path_name(), exc))
        try:
            component.set_hidden_in_game(True, True)
        except Exception as exc:
            errors.append("%s hidden_in_game: %s" % (component.get_path_name(), exc))
        try:
            component.set_collision_profile_name(unreal.Name("NoCollision"))
            component.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
        except Exception as exc:
            errors.append("%s collision: %s" % (component.get_path_name(), exc))
        set_component_property(component, "visible", False, True, errors)
        set_component_property(component, "hidden_in_game", True, True, errors)
        set_component_property(component, "render_in_main_pass", False, True, errors)
        set_component_property(component, "cast_shadow", False, True, errors)
        set_component_property(component, "visible_in_ray_tracing", False, False, errors)
        set_component_property(component, "render_in_depth_pass", False, False, errors)
        set_component_property(component, "receives_decals", False, False, errors)
    row = actor_record(actor)
    row["reason"] = reason
    row["action"] = "hidden_and_collision_disabled"
    return row, errors


def verify_retired(rows: list[dict]) -> list[str]:
    expected = Counter((row["label"], row.get("mesh")) for row in rows)
    observed: Counter = Counter()
    errors = []
    for actor in editor_actors():
        reason = legacy_reason(actor)
        if not reason:
            continue
        for component in static_mesh_components(actor):
            path = component_mesh_path(component)
            key = (actor.get_actor_label(), path)
            if key not in expected:
                continue
            observed[key] += 1
            try:
                if bool(component.get_editor_property("visible")):
                    errors.append("retired component remained visible: %s %s" % key)
            except Exception as exc:
                errors.append("could not read retired visibility %s: %s" % (key, exc))
            try:
                if bool(component.get_editor_property("render_in_main_pass")):
                    errors.append("retired component remained in main pass: %s %s" % key)
            except Exception as exc:
                errors.append("could not read retired render flag %s: %s" % (key, exc))
            try:
                if component.get_collision_enabled() != unreal.CollisionEnabled.NO_COLLISION:
                    errors.append("retired component retained collision: %s %s" % key)
            except Exception as exc:
                errors.append("could not read retired collision %s: %s" % (key, exc))
    missing = expected - observed
    if missing:
        errors.append("retired components not found after reopen: %s" % sorted(missing.elements())[:10])
    return errors


def save_three_and_reopen(level) -> dict:
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    calls = []
    methods = (
        ("save_current_level", lambda: level.save_current_level()),
        ("save_map", lambda: unreal.EditorLoadingAndSavingUtils.save_map(world, MAP)),
        ("save_dirty_packages", lambda: unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)),
    )
    for name, callback in methods:
        try:
            returned = callback()
            okay = returned is not False
            calls.append({"method": name, "returned": None if returned is None else bool(returned), "ok": okay})
        except Exception as exc:
            calls.append({"method": name, "returned": None, "ok": False, "error": str(exc)[:300]})
    if not all(row["ok"] for row in calls):
        fail("one or more required save calls failed: " + json.dumps(calls, sort_keys=True))
    if level.load_level(MAP) is False:
        fail("map did not reopen after save: " + MAP)
    return {"calls": calls, "reopened": True}


def cleanup(manifest: dict, bundle_facts: dict) -> dict:
    del manifest
    level = ensure_level_loaded()
    subsystem = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    before = inventory()
    deleted = []
    for actor in list(editor_actors()):
        tags = generated_tags(actor)
        if tags:
            deleted.append({"label": actor.get_actor_label(), "tags": tags})
            if not subsystem.destroy_actor(actor):
                fail("could not destroy generated actor: " + deleted[-1]["label"])

    retired = []
    errors = []
    for actor in list(editor_actors()):
        if legacy_reason(actor):
            row, actor_errors = retire_legacy_actor(actor)
            retired.append(row)
            errors.extend(actor_errors)
    if errors:
        fail("legacy retirement failed: " + json.dumps(errors[:12]))

    save = save_three_and_reopen(level)
    remaining_generated = [a.get_actor_label() for a in editor_actors() if generated_tags(a)]
    if remaining_generated:
        fail("generated actors survived cleanup/reopen: " + json.dumps(remaining_generated[:20]))
    errors = verify_retired(retired)
    if errors:
        fail("legacy retirement did not persist: " + json.dumps(errors[:12]))
    after = inventory()
    return {
        "schema_version": SCHEMA_VERSION,
        "phase": "cleanup",
        "result": "PASS",
        "ok": True,
        "bundle": bundle_facts,
        "map": {"package": MAP, "world_to_metres": 100.0},
        "deleted_generated": sorted(deleted, key=lambda x: x["label"]),
        "retired_untagged": sorted(retired, key=lambda x: (x["label"], x.get("mesh") or "")),
        "before": {"actor_count": before["actor_count"], "generated_count": len(before["generated"])},
        "after": {"actor_count": after["actor_count"], "generated_count": len(after["generated"])},
        "save": save,
    }


def setp(obj, name: str, value, applied: dict, required: bool = True) -> None:
    try:
        obj.set_editor_property(name, value)
        applied[name] = "ok"
    except Exception as exc:
        applied[name] = "FAILED: " + str(exc)[:220]
        if required:
            fail("required Interchange property %s failed: %s" % (name, exc))


def get_fbx_pipeline(source_file: str) -> tuple[object, dict]:
    source_data = unreal.InterchangeManager.create_source_data(source_file)
    if source_data is None:
        fail("Interchange could not create source data for " + source_file)
    pipelines = list(
        unreal.InterchangeProjectSettingsScript.get_pipeline_stack_from_source_data(False, source_data))
    if not pipelines:
        fail("Interchange returned no pipeline stack for " + source_file)
    applied: dict = {}
    found_generic = False
    for pipeline in pipelines:
        if not isinstance(pipeline, unreal.InterchangeGenericAssetsPipeline):
            continue
        found_generic = True
        setp(pipeline, "import_offset_uniform_scale", FBX_IMPORT_OFFSET_SCALE, applied)
        setp(pipeline, "scene_name_sub_folder", False, applied)
        setp(pipeline, "asset_type_sub_folders", False, applied)
        setp(pipeline, "use_source_name_for_asset", False, applied, required=False)

        common = pipeline.get_editor_property("common_meshes_properties")
        setp(common, "force_all_mesh_as_type", unreal.InterchangeForceMeshType.IFMT_STATIC_MESH, applied)
        setp(common, "bake_meshes", True, applied)
        setp(common, "vertex_color_import_option",
             unreal.InterchangeVertexColorImportOption.IVCIO_REPLACE, applied)
        setp(common, "recompute_normals", False, applied)
        setp(common, "recompute_tangents", False, applied)
        setp(common, "remove_degenerates", True, applied)

        mesh_pipeline = pipeline.get_editor_property("mesh_pipeline")
        setp(mesh_pipeline, "import_static_meshes", True, applied)
        setp(mesh_pipeline, "combine_static_meshes_behavior",
             unreal.InterchangeCombineStaticMeshesBehavior.DO_NOT_COMBINE, applied)
        setp(mesh_pipeline, "collision", False, applied)
        setp(mesh_pipeline, "build_nanite", False, applied)
        setp(mesh_pipeline, "build_reversed_index_buffer", False, applied)
        setp(mesh_pipeline, "generate_lightmap_u_vs", True, applied)
        setp(mesh_pipeline, "src_lightmap_index", 0, applied)
        setp(mesh_pipeline, "dst_lightmap_index", 1, applied)

        material_pipeline = pipeline.get_editor_property("material_pipeline")
        setp(material_pipeline, "import_materials", False, applied)
        texture_pipeline = material_pipeline.get_editor_property("texture_pipeline")
        setp(texture_pipeline, "import_textures", False, applied)
    if not found_generic:
        fail("FBX stack has no InterchangeGenericAssetsPipeline: " + source_file)
    override = unreal.InterchangePipelineStackOverride()
    for pipeline in pipelines:
        override.add_pipeline(pipeline)
    return override, applied


def set_interchange_feature_flag() -> dict:
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    unreal.SystemLibrary.execute_console_command(world, "Interchange.FeatureFlags.Import.FBX 1")
    value = None
    try:
        value = int(unreal.SystemLibrary.get_console_variable_int_value(
            "Interchange.FeatureFlags.Import.FBX"))
    except Exception:
        pass
    if value == 0:
        fail("Interchange.FeatureFlags.Import.FBX is disabled")
    return {"cvar": "Interchange.FeatureFlags.Import.FBX", "value": value, "requested": 1}


def import_fbx(relative: str, destination: str, source_stem: str,
               expected_names: list[str]) -> tuple[dict, dict]:
    source = os.path.abspath(os.path.join(BUNDLE, relative.replace("/", os.sep)))
    if not source.startswith(BUNDLE + os.sep) or not os.path.isfile(source):
        fail("invalid FBX source: " + source)
    # Load this checkout's helper explicitly: UE's isolated interpreter need not put the
    # script directory on sys.path, and a persistent editor may cache an older module.
    spec = importlib.util.spec_from_file_location("seaplane_world_import_resolution", IMPORT_RESOLVER_PATH)
    resolver = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(resolver)
    if not unreal.EditorAssetLibrary.does_directory_exist(destination):
        unreal.EditorAssetLibrary.make_directory(destination)
    override, applied = get_fbx_pipeline(source)
    task = unreal.AssetImportTask()
    task.set_editor_property("filename", source)
    task.set_editor_property("destination_path", destination)
    task.set_editor_property("automated", True)
    task.set_editor_property("replace_existing", True)
    task.set_editor_property("save", True)
    # Python reserves ``async``; UE's bAsync property is exported as ``async_``.
    task.set_editor_property("async_", False)
    task.set_editor_property("options", override)
    facts = {
        "source": relative,
        "source_sha256": sha256_file(source),
        "destination": destination,
        "pipeline": applied,
        "resolver_sha256": sha256_file(IMPORT_RESOLVER_PATH),
        "import_offset_uniform_scale": FBX_IMPORT_OFFSET_SCALE,
        "unit_contract": "pinned FBX centimetres via baked model scale; CSV/manifest metres convert separately",
    }
    IMPORT_RUNS.append(facts)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    try:
        unreal.InterchangeManager.get_interchange_manager_scripted().wait_until_all_tasks_done(False)
    except Exception:
        # AssetImportTask async=False is the primary synchronization.  This call is absent on
        # some Python wrappers, so its absence is diagnostic rather than a failed import.
        pass
    try:
        facts["imported_object_paths"] = sorted(
            str(path) for path in (task.get_editor_property("imported_object_paths") or []))
    except Exception as exc:
        facts["imported_object_paths_error"] = type(exc).__name__ + ": " + str(exc)
    facts["imported_object_paths_role"] = "diagnostic_only"
    try:
        resolved, resolution = resolver.resolve_import_task(
            task, destination, source_stem, expected_names, unreal.StaticMesh)
    except resolver.ImportResultResolutionError as exc:
        facts["resolution"] = exc.facts
        raise
    facts["resolution"] = resolution
    return facts, resolved


def configure_mesh_asset(path: str, mesh, complex_as_simple: bool = True) -> dict:
    changed = {}
    try:
        nanite = mesh.get_editor_property("nanite_settings")
        nanite.set_editor_property("enabled", False)
        mesh.set_editor_property("nanite_settings", nanite)
        changed["nanite"] = False
    except Exception as exc:
        fail("could not disable Nanite on %s: %s" % (path, exc))
    if complex_as_simple:
        body = mesh.get_editor_property("body_setup")
        if body is None:
            fail("mesh has no BodySetup: " + path)
        body.set_editor_property(
            "collision_trace_flag", unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
        changed["collision_trace_flag"] = "CTF_USE_COMPLEX_AS_SIMPLE"
    package_path = path.split(".", 1)[0]
    if unreal.EditorAssetLibrary.save_asset(package_path, only_if_is_dirty=False) is False:
        fail("could not save imported mesh asset: " + package_path)
    return changed


def material(name: str):
    path = ENV_MATERIALS + "/" + name
    asset = unreal.EditorAssetLibrary.load_asset(path)
    if asset is None:
        fail("required runtime material missing: " + path)
    return asset


def assign_materials(component, materials: list) -> list[str]:
    slots = int(component.get_num_materials())
    if slots <= 0:
        fail("component has zero material slots after mesh assignment: " + component.get_path_name())
    for index in range(slots):
        component.set_material(index, materials[min(index, len(materials) - 1)])
    return [m.get_path_name() for m in materials]


def set_actor_tag(actor, tag: str, label: str, folder: str) -> None:
    actor.set_actor_label(label)
    actor.set_folder_path(folder)
    actor.set_editor_property("tags", [unreal.Name(tag)])


def set_render_component(component, casts_shadow: bool = True) -> None:
    component.set_visibility(True, True)
    component.set_hidden_in_game(False, True)
    component.set_collision_profile_name(unreal.Name("NoCollision"))
    component.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    errors: list[str] = []
    set_component_property(component, "visible", True, True, errors)
    set_component_property(component, "hidden_in_game", False, True, errors)
    set_component_property(component, "render_in_main_pass", True, True, errors)
    set_component_property(component, "cast_shadow", casts_shadow, True, errors)
    if errors:
        fail("render component configuration failed: " + json.dumps(errors))


def set_collision_component(component, profile: str, enabled) -> None:
    component.set_visibility(False, True)
    component.set_hidden_in_game(True, True)
    component.set_collision_profile_name(unreal.Name(profile))
    component.set_collision_enabled(enabled)
    errors: list[str] = []
    set_component_property(component, "visible", False, True, errors)
    set_component_property(component, "hidden_in_game", True, True, errors)
    set_component_property(component, "render_in_main_pass", False, True, errors)
    set_component_property(component, "cast_shadow", False, True, errors)
    set_component_property(component, "visible_in_ray_tracing", False, False, errors)
    set_component_property(component, "render_in_depth_pass", False, False, errors)
    set_component_property(component, "receives_decals", False, False, errors)
    if errors:
        fail("collision component configuration failed: " + json.dumps(errors))


def spawn_mesh_actor(mesh, tag: str, label: str, folder: str, materials: list | None,
                     collision_profile: str | None = None, collision_enabled=None,
                     casts_shadow: bool = True):
    subsystem = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    actor = subsystem.spawn_actor_from_object(mesh, unreal.Vector(0, 0, 0), unreal.Rotator(0, 0, 0))
    if actor is None:
        fail("failed to spawn " + label)
    actor.set_actor_location(unreal.Vector(0, 0, 0), False, False)
    actor.set_actor_rotation(unreal.Rotator(0, 0, 0), False)
    actor.set_actor_scale3d(unreal.Vector(1, 1, 1))
    set_actor_tag(actor, tag, label, folder)
    components = static_mesh_components(actor)
    if len(components) != 1:
        fail("%s has %d StaticMeshComponents, expected one" % (label, len(components)))
    component = components[0]
    try:
        component.set_mobility(unreal.ComponentMobility.STATIC)
    except Exception:
        pass
    if collision_profile:
        actor.set_actor_hidden_in_game(True)
        set_collision_component(component, collision_profile, collision_enabled)
    else:
        actor.set_actor_hidden_in_game(False)
        set_render_component(component, casts_shadow)
        if materials:
            assign_materials(component, materials)
    return actor


def mesh_bounds_cm(mesh) -> tuple[list[float], list[float]]:
    bounds = mesh.get_bounds()
    origin = bounds.origin
    extent = bounds.box_extent
    return ([origin.x - extent.x, origin.y - extent.y, origin.z - extent.z],
            [origin.x + extent.x, origin.y + extent.y, origin.z + extent.z])


def union_bounds_cm(meshes: list) -> list[list[float]]:
    mins = [float("inf")] * 3
    maxs = [float("-inf")] * 3
    for mesh in meshes:
        low, high = mesh_bounds_cm(mesh)
        for axis in range(3):
            mins[axis] = min(mins[axis], low[axis])
            maxs[axis] = max(maxs[axis], high[axis])
    return [[q(value, 3) for value in mins], [q(value, 3) for value in maxs]]


def expected_unreal_bounds_cm(source_bounds_m: list) -> list[list[float]]:
    low, high = source_bounds_m
    return [
        [low[0] * M_TO_CM, -high[1] * M_TO_CM, low[2] * M_TO_CM],
        [high[0] * M_TO_CM, -low[1] * M_TO_CM, high[2] * M_TO_CM],
    ]


def check_bounds(actual: list[list[float]], expected: list[list[float]], tolerance_cm: float = 25.0) -> dict:
    errors = [abs(actual[side][axis] - expected[side][axis])
              for side in range(2) for axis in range(3)]
    maximum = max(errors)
    if maximum > tolerance_cm:
        fail("imported sector bounds prove wrong scale/basis: actual=%s expected=%s max_error_cm=%.3f" %
             (actual, expected, maximum))
    return {
        "actual_cm": actual,
        "expected_cm": [[q(value, 3) for value in side] for side in expected],
        "max_abs_error_cm": q(maximum, 3),
        "tolerance_cm": tolerance_cm,
        "ok": True,
    }


def reflected_quaternion(yaw_deg: float, tilt_deg: float, tilt_dir_deg: float) -> tuple[float, float, float, float]:
    """Return Ru=C*Rb*C for C=diag(1,-1,1), canonicalized as Unreal XYZW.

    Blender creates q_b = q_yaw(Z) * q_tilt(axis=(sin(dir), -cos(dir), 0)).  Under an
    improper Y reflection a rotation quaternion maps (x,y,z,w) -> (-x,+y,-z,+w).
    """
    yaw = math.radians(yaw_deg)
    tilt = math.radians(tilt_deg)
    direction = math.radians(tilt_dir_deg)
    sh = math.sin(tilt * 0.5)
    tilt_q = (math.sin(direction) * sh, -math.cos(direction) * sh, 0.0, math.cos(tilt * 0.5))
    yaw_q = (0.0, 0.0, math.sin(yaw * 0.5), math.cos(yaw * 0.5))

    ax, ay, az, aw = yaw_q
    bx, by, bz, bw = tilt_q
    blender = (
        aw * bx + ax * bw + ay * bz - az * by,
        aw * by - ax * bz + ay * bw + az * bx,
        aw * bz + ax * by - ay * bx + az * bw,
        aw * bw - ax * bx - ay * by - az * bz,
    )
    converted = (-blender[0], blender[1], -blender[2], blender[3])
    length = math.sqrt(sum(value * value for value in converted)) or 1.0
    converted = tuple(value / length for value in converted)
    if converted[3] < 0.0:
        converted = tuple(-value for value in converted)
    return converted


def deterministic_variant(build_id: str, placement: str, row_index: int, count: int) -> int:
    key = "%s/%s/%d" % (build_id, placement, row_index)
    raw = hashlib.sha256(key.encode("utf-8")).digest()
    return int.from_bytes(raw[:8], byteorder="big", signed=False) % count


def instance_transform(position_cm, quat, scale):
    # UE 5.8's NativeMakeFunc constructor takes FRotator, despite FTransform storing FQuat.
    # KismetMathLibrary.h: Quat_Rotator is exposed as Quat.rotator().
    return unreal.Transform(unreal.Vector(*position_cm), unreal.Quat(*quat).rotator(),
                            unreal.Vector(scale, scale, scale))


def transform_signature(position_cm: tuple[float, float, float], quat: tuple[float, float, float, float],
                        scale: float) -> str:
    values = position_cm + quat + (scale,)
    return ",".join("%.8f" % value for value in values)


def build_foliage(manifest: dict, resolved: dict[str, tuple[str, object]]) -> tuple[list[dict], int]:
    blueprint_class = unreal.EditorAssetLibrary.load_blueprint_class(BP_VEG)
    if blueprint_class is None:
        fail("BP_VegHISM class missing: " + BP_VEG)
    # Residency is part of the contract: first-use unloaded meshes have silently accepted and
    # discarded add_instances in this project.
    for expected, (path, mesh) in sorted(resolved.items()):
        if mesh is None:
            fail("foliage prototype did not preload: " + expected)
        unreal.EditorAssetLibrary.load_asset(path)

    slot_spec = importlib.util.spec_from_file_location("seaplane_foliage_source_slots", FOLIAGE_SLOT_RESOLVER_PATH)
    slot_resolver = importlib.util.module_from_spec(slot_spec)
    slot_spec.loader.exec_module(slot_resolver)
    material_plans = {}
    material_assets = {}
    for name, (_, mesh) in sorted(resolved.items()):
        material_plans[name] = slot_resolver.mesh_slot_plan(name, mesh)
        for row in material_plans[name]:
            material_assets[row["target"]] = unreal.EditorAssetLibrary.load_asset(row["target"])
            if material_assets[row["target"]] is None:
                fail("source-slot target material is missing: " + row["target"])
    by_prefix: dict[str, list[str]] = {}
    source_names = sorted(resolved)
    for placement, record in sorted(manifest["placements"].items()):
        names = [name for name in source_names if name.startswith(record["source_prefix"])]
        if not names:
            fail("placement has no source variants: " + placement)
        by_prefix[placement] = names

    planned: dict[tuple[str, str], list[tuple[object, str]]] = defaultdict(list)
    total_rows = 0
    for placement, record in sorted(manifest["placements"].items()):
        csv_path = os.path.abspath(os.path.join(BUNDLE, record["csv"].replace("/", os.sep)))
        variants = by_prefix[placement]
        rows = []
        with open(csv_path, encoding="utf-8", newline="") as handle:
            reader = csv.DictReader(handle)
            if reader.fieldnames != ["x", "y", "z", "yaw_deg", "tilt_deg", "tilt_dir_deg", "scale"]:
                fail("unexpected foliage CSV schema in " + record["csv"])
            for row_index, row in enumerate(reader):
                values = {key: float(value) for key, value in row.items()}
                if not all(math.isfinite(value) for value in values.values()):
                    fail("non-finite foliage row %s:%d" % (placement, row_index + 2))
                position = (values["x"] * M_TO_CM, -values["y"] * M_TO_CM, values["z"] * M_TO_CM)
                quat = reflected_quaternion(values["yaw_deg"], values["tilt_deg"], values["tilt_dir_deg"])
                variant = variants[deterministic_variant(manifest["build_id"], placement, row_index, len(variants))]
                transform = instance_transform(position, quat, values["scale"])
                signature = transform_signature(position, quat, values["scale"])
                planned[(placement, variant)].append((transform, signature))
                rows.append(row)
        if len(rows) != int(record["count"]):
            fail("foliage count mismatch for %s: CSV=%d manifest=%s" %
                 (placement, len(rows), record["count"]))
        total_rows += len(rows)

    subsystem = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    batches = []
    pending = []
    for placement, variants in sorted(by_prefix.items()):
        for variant in variants:
            rows = planned[(placement, variant)]
            path, mesh = resolved[variant]
            actor = subsystem.spawn_actor_from_class(blueprint_class, unreal.Vector(0, 0, 0))
            if actor is None:
                fail("could not spawn HISM actor for %s/%s" % (placement, variant))
            label = "GEN_Veg_%s_%s" % (placement, variant)
            set_actor_tag(actor, "gen:veg", label, "Generated/Island/Vegetation")
            components = list(actor.get_components_by_class(unreal.HierarchicalInstancedStaticMeshComponent))
            if len(components) != 1:
                fail("%s has %d HISM components, expected one" % (label, len(components)))
            component = components[0]
            component.set_static_mesh(mesh)
            slots = int(component.get_num_materials())
            for _ in range(4):
                if slots > 0:
                    break
                component.set_static_mesh(mesh)
                slots = int(component.get_num_materials())
            if slots <= 0:
                fail("preloaded HISM still has zero material slots: " + path)
            material_plan = material_plans[variant]
            if int(component.get_num_materials()) != len(material_plan):
                fail("foliage source/material slot count differs: " + variant)
            for item in material_plan:
                component.set_material(item["index"], material_assets[item["target"]])
            transforms = [entry[0] for entry in rows]
            try:
                component.add_instances(transforms, False, True, False)
            except Exception as batch_exc:
                unreal.log_warning("WORLD_BUILD HISM batch fallback %s: %s" % (label, batch_exc))
                for transform in transforms:
                    component.add_instance(transform, True)
            observed = int(component.get_instance_count())
            if observed != len(transforms):
                fail("HISM silently dropped instances for %s: asked=%d got=%d" %
                     (label, len(transforms), observed))
            casts = placement in {"broadleaf_a", "broadleaf_b", "broadleaf_rim", "small_tree"}
            pending.append((component, casts))
            digest = hashlib.sha256()
            for _, signature in rows:
                digest.update(signature.encode("ascii"))
                digest.update(b"\n")
            batches.append({
                "id": "veg:%s:%s" % (placement, variant),
                "placement": placement,
                "variant": variant,
                "mesh": path,
                "csv": manifest["placements"][placement]["csv"],
                "csv_sha256": manifest["placements"][placement]["sha256"],
                "instance_count": observed,
                "canonical_transforms_sha256": digest.hexdigest(),
                "cast_shadow": casts,
            })

    # Blueprint inherited component properties MUST be assigned after add_instances.
    for component, casts in pending:
        component.set_editor_property("cast_shadow", casts)
        try:
            component.set_editor_property("cast_dynamic_shadow", casts)
        except Exception:
            pass
        component.set_collision_profile_name(unreal.Name("NoCollision"))
        component.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    if len(batches) != len(resolved):
        fail("expected one HISM batch per source prototype: %d != %d" % (len(batches), len(resolved)))
    if total_rows != sum(int(record["count"]) for record in manifest["placements"].values()):
        fail("foliage placement total mismatch")
    return sorted(batches, key=lambda x: x["id"]), total_rows


def spawn_sea() -> list:
    plane = unreal.EditorAssetLibrary.load_asset(PLANE)
    if plane is None:
        fail("engine plane missing: " + PLANE)
    water = material("MI_Water_Island")
    deep = material("MI_DeepOcean")
    result = []
    for label, z_cm, mat in (
        ("GEN_Sea", 0.0, water),
        ("GEN_DeepOcean", -4500.0, deep),
    ):
        actor = spawn_mesh_actor(
            plane, "gen:sea", label, "Generated/Island/Sea", [mat], casts_shadow=False)
        actor.set_actor_location(unreal.Vector(0.0, 0.0, z_cm), False, False)
        # /Engine/BasicShapes/Plane is one metre square (100 uu); scale 20,000 -> 20 km.
        actor.set_actor_scale3d(unreal.Vector(20000.0, 20000.0, 1.0))
        result.append(label)
    return result


def verify_generated(manifest: dict, batches: list[dict]) -> tuple[dict, list[dict]]:
    generated = [actor_record(actor) for actor in editor_actors() if generated_tags(actor)]
    generated.sort(key=lambda row: row["id"])
    counts = Counter(row["tag"] for row in generated)
    observed_counts = {key: counts.get(key, 0) for key in sorted(EXPECTED_TAG_COUNTS)}
    if observed_counts != {key: EXPECTED_TAG_COUNTS[key] for key in sorted(EXPECTED_TAG_COUNTS)}:
        fail("generated actor tag counts differ: expected=%s observed=%s" %
             (EXPECTED_TAG_COUNTS, observed_counts))
    if len(generated) != sum(EXPECTED_TAG_COUNTS.values()):
        fail("generated actor total is not 138")
    labels = [row["label"] for row in generated]
    if len(labels) != len(set(labels)):
        fail("generated actor labels are not unique")
    observed_instances = sum(int(row.get("instance_count", 0)) for row in generated if row["tag"] == "gen:veg")
    expected_instances = sum(int(record["count"]) for record in manifest["placements"].values())
    if observed_instances != expected_instances:
        fail("persisted HISM total mismatch: expected=%d observed=%d" %
             (expected_instances, observed_instances))
    if any(int(row.get("instance_count", 0)) <= 0 for row in generated if row["tag"] == "gen:veg"):
        fail("one or more persisted HISM actors are empty")

    for row in generated:
        if row["tag"] in {"gen:sector", "gen:prop", "gen:sea", "gen:veg"}:
            if row.get("collision_enabled") != "NO_COLLISION":
                fail("render/generated actor retained collision: %s %s" %
                     (row["label"], row.get("collision_enabled")))
        elif row["tag"] == "gen:colq":
            if row.get("collision_enabled") != "QUERY_ONLY":
                fail("COLQ does not reopen QueryOnly: %s %s" %
                     (row["label"], row.get("collision_enabled")))
            if row.get("visible") or row.get("render_in_main_pass"):
                fail("COLQ reopened visible: " + row["label"])
        elif row["tag"] == "gen:colv":
            if row.get("collision_enabled") != "QUERY_AND_PHYSICS":
                fail("COLV does not reopen QueryAndPhysics: %s %s" %
                     (row["label"], row.get("collision_enabled")))
            if row.get("visible") or row.get("render_in_main_pass"):
                fail("COLV reopened visible: " + row["label"])
    return {
        "expected": {
            "counts_by_tag": {key: EXPECTED_TAG_COUNTS[key] for key in sorted(EXPECTED_TAG_COUNTS)},
            "generated_actor_count": 138,
            "foliage_instance_count": expected_instances,
        },
        "observed": {
            "counts_by_tag": observed_counts,
            "generated_actor_count": len(generated),
            "foliage_instance_count": observed_instances,
            "hism_batch_count": len(batches),
        },
    }, generated


def build(manifest: dict, bundle_facts: dict) -> dict:
    level = ensure_level_loaded()
    existing_generated = [a.get_actor_label() for a in editor_actors() if generated_tags(a)]
    if existing_generated:
        fail("build phase requires a fresh process after cleanup; gen actors remain: " +
             json.dumps(existing_generated[:20]))
    interchange = set_interchange_feature_flag()
    for root in (SECTORS_ROOT, PROPS_ROOT, FOLIAGE_ROOT):
        if not unreal.EditorAssetLibrary.does_directory_exist(root):
            unreal.EditorAssetLibrary.make_directory(root)

    render_names = sorted(manifest["render_sectors"])
    geometry_collision_names = sorted(
        row["object"] for row in manifest["collision"]
        if row["file"] == "geometry/Island_Sectors.fbx")
    prop_names = sorted(manifest["props"]["objects"])
    prop_collision_names = sorted(
        row["object"] for row in manifest["collision"]
        if row["file"] == manifest["props"]["file"])
    foliage_names = sorted(manifest["foliage_sources"]["objects"])
    sector_import, sectors = import_fbx(
        "geometry/Island_Sectors.fbx", SECTORS_ROOT, "Island_Sectors",
        render_names + geometry_collision_names)
    prop_import, props = import_fbx(
        manifest["props"]["file"], PROPS_ROOT, "Lagoon_Props", prop_names + prop_collision_names)
    foliage_import, foliage = import_fbx(
        manifest["foliage_sources"]["file"], FOLIAGE_ROOT, "Foliage_Sources", foliage_names)
    imports = [sector_import, prop_import, foliage_import]

    configured_assets = []
    for mapping in (sectors, props, foliage):
        for name, (path, mesh) in sorted(mapping.items()):
            configured_assets.append({"name": name, "path": path, **configure_mesh_asset(path, mesh)})

    actual_bounds = union_bounds_cm([sectors[name][1] for name in render_names])
    bounds = check_bounds(actual_bounds, expected_unreal_bounds_cm(manifest["bounds_m"]))
    rock = material("MI_Rock_Island")
    sand = material("MI_Sand_Island")
    bark = material("MI_Bark_Island")

    for name in render_names:
        slot = manifest["render_sectors"][name]["material_slot"]
        mat = rock if slot == "MAT_Limestone_Layered" else sand if slot == "MAT_Sand_Seabed" else None
        if mat is None:
            fail("unmapped sector material role %s on %s" % (slot, name))
        spawn_mesh_actor(
            sectors[name][1], "gen:sector", "GEN_Sector_" + name,
            "Generated/Island/Sectors", [mat])

    for name in prop_names:
        if name.startswith("SM_Pier"):
            mats = [bark]
        elif name.startswith(("SM_BeachTent", "SM_BeachUmbrella")):
            mats = [sand]
        else:
            mats = [rock]
        spawn_mesh_actor(
            props[name][1], "gen:prop", "GEN_Prop_" + name,
            "Generated/Island/Props", mats)

    collision_records = {row["object"]: row for row in manifest["collision"]}
    if len(collision_records) != len(manifest["collision"]):
        fail("collision manifest contains duplicate object names")
    for name in sorted(collision_records):
        record = collision_records[name]
        if name.startswith("COLQ_") and record["collision_layer"] == "TraversalQuery":
            tag = "gen:colq"
            profile = "IslandTraversalQuery"
            enabled = unreal.CollisionEnabled.QUERY_ONLY
        elif name.startswith("COLV_") and record["collision_layer"] == "AircraftSafety":
            tag = "gen:colv"
            profile = "IslandAircraftSafety"
            enabled = unreal.CollisionEnabled.QUERY_AND_PHYSICS
        else:
            fail("collision object does not have exactly one approved role: " + name)
        mapping = sectors if record["file"] == "geometry/Island_Sectors.fbx" else props
        if name not in mapping:
            fail("collision asset missing after import: " + name)
        spawn_mesh_actor(
            mapping[name][1], tag, "GEN_Collision_" + name,
            "Generated/Island/Collision", None, profile, enabled, casts_shadow=False)

    batches, foliage_total = build_foliage(manifest, foliage)
    sea = spawn_sea()
    save = save_three_and_reopen(level)
    verification, actors = verify_generated(manifest, batches)

    map_file = os.path.join(PROJECT_DIR, "Content", "SeaplaneVR", "Maps", "L_Island.umap")
    retired = []
    for actor in editor_actors():
        reason = legacy_reason(actor)
        if reason:
            row = actor_record(actor)
            row["reason"] = reason
            row["action"] = "hidden_and_collision_disabled"
            retired.append(row)
    return {
        "schema_version": SCHEMA_VERSION,
        "phase": "build",
        "result": "PASS",
        "ok": True,
        "bundle": bundle_facts,
        "coordinate_conversion": {
            "source": "blender_z_up_metres",
            "target": "unreal_z_up_centimetres",
            "basis": [[1, 0, 0], [0, -1, 0], [0, 0, 1]],
            "position_scale": M_TO_CM,
            "fbx_import_offset_scale": FBX_IMPORT_OFFSET_SCALE,
            "fbx_unit_conversion": "embedded model scale already converts metres to centimetres",
            "rotation_method": "Ru=C*Rb*C",
            "quaternion_precision": 8,
        },
        "map": {
            "package": MAP,
            "world_to_metres": 100.0,
            "file": map_file,
            "sha256": sha256_file(map_file),
        },
        "interchange": interchange,
        "imports": {
            "runs": imports,
            "sectors_root": SECTORS_ROOT,
            "props_root": PROPS_ROOT,
            "foliage_root": FOLIAGE_ROOT,
            "render_sector_count": len(render_names),
            "collision_count": len(collision_records),
            "prop_render_count": len(prop_names),
            "foliage_source_count": len(foliage_names),
            "configured_assets": configured_assets,
            "render_sector_bounds": bounds,
        },
        "foliage_policy": {
            "variant_assignment": "sha256-v1",
            "key": "build_id/placement/csv_row_index",
            "source_gap": "CSV does not encode Blender v_variant; exact authored variant is unrecoverable",
            "transform_order": "csv_row_order",
            "component_properties_after_add_instances": True,
            "instance_count": foliage_total,
        },
        "counts_by_tag": verification["observed"]["counts_by_tag"],
        "actors": actors,
        "hism_batches": batches,
        "retired_untagged": sorted(retired, key=lambda x: (x["label"], x.get("mesh") or "")),
        "sea": {"labels": sea, "side_length_m": 20000.0, "surface_z_m": 0.0, "deep_z_m": -45.0},
        "save": save,
        "verification": verification,
    }


def preflight(manifest: dict, bundle_facts: dict) -> dict:
    ensure_level_loaded()
    interchange = set_interchange_feature_flag()
    import_task = unreal.AssetImportTask()
    import_task.set_editor_property("async_", False)
    import_task_contract = {
        "python_property": "async_",
        "blocking": not bool(import_task.get_editor_property("async_")),
    }
    if not import_task_contract["blocking"]:
        fail("AssetImportTask async_ null test did not remain false")
    transform_checks = []
    for yaw, tilt, direction in ((0.0, 0.0, 0.0), (127.0, 13.0, 41.0)):
        expected_quat = reflected_quaternion(yaw, tilt, direction)
        transform = instance_transform((125.0, -340.0, 75.0), expected_quat, 1.25)
        rotation = transform.get_editor_property("rotation")
        translation = transform.get_editor_property("translation")
        scale = transform.get_editor_property("scale3d")
        actual_quat = [rotation.x, rotation.y, rotation.z, rotation.w]
        agreement = abs(sum(a * b for a, b in zip(actual_quat, expected_quat))) / math.sqrt(
            sum(a * a for a in actual_quat) * sum(b * b for b in expected_quat))
        if agreement < 1.0 - 1e-10 or [translation.x, translation.y, translation.z] != [125.0, -340.0, 75.0] or [scale.x, scale.y, scale.z] != [1.25] * 3:
            fail("foliage Transform constructor did not preserve translation/rotation/scale")
        transform_checks.append({"yaw_tilt_direction": [yaw, tilt, direction],
                                 "quaternion_agreement": agreement, "scale": 1.25})
    pipeline_checks = []
    for relative in (
        "geometry/Island_Sectors.fbx",
        manifest["props"]["file"],
        manifest["foliage_sources"]["file"],
    ):
        source = os.path.abspath(os.path.join(BUNDLE, relative.replace("/", os.sep)))
        _, applied = get_fbx_pipeline(source)
        pipeline_checks.append({"source": relative, "pipeline": applied})
    required_assets = {
        "veg_blueprint": unreal.EditorAssetLibrary.load_blueprint_class(BP_VEG) is not None,
        "engine_plane": unreal.EditorAssetLibrary.load_asset(PLANE) is not None,
        "rock_material": unreal.EditorAssetLibrary.load_asset(ENV_MATERIALS + "/MI_Rock_Island") is not None,
        "sand_material": unreal.EditorAssetLibrary.load_asset(ENV_MATERIALS + "/MI_Sand_Island") is not None,
        "water_material": unreal.EditorAssetLibrary.load_asset(ENV_MATERIALS + "/MI_Water_Island") is not None,
        "deep_material": unreal.EditorAssetLibrary.load_asset(ENV_MATERIALS + "/MI_DeepOcean") is not None,
    }
    if not all(required_assets.values()):
        fail("preflight required assets missing: " + json.dumps(required_assets, sort_keys=True))
    # A saved third-cycle scene can be inspected without reimporting or respawning.
    # Keep this separate from build success and the still-required repeat-build proof.
    saved_world_verification = None
    saved_world_actors = []
    generated = [actor_record(actor) for actor in editor_actors() if generated_tags(actor)]
    if len(generated) == sum(EXPECTED_TAG_COUNTS.values()):
        saved_world_verification, saved_world_actors = verify_generated(
            manifest, [row for row in generated if row["tag"] == "gen:veg"])
    return {
        "schema_version": SCHEMA_VERSION,
        "phase": "preflight",
        "result": "PASS",
        "ok": True,
        "bundle": bundle_facts,
        "map": {"package": MAP, "world_to_metres": 100.0},
        "interchange": interchange,
        "asset_import_task_contract": import_task_contract,
        "foliage_transform_contract": transform_checks,
        "saved_world_verification": saved_world_verification,
        "saved_world_actors": saved_world_actors,
        "pipeline_checks": pipeline_checks,
        "required_assets": required_assets,
        "inventory": inventory(include_all=True),
        "expected": {
            "counts_by_tag": EXPECTED_TAG_COUNTS,
            "foliage_instance_count": sum(int(row["count"]) for row in manifest["placements"].values()),
        },
    }


def repair_render_collision(manifest: dict, bundle_facts: dict) -> dict:
    """Repair only the 91 saved generated render components; never import or spawn."""
    level = ensure_level_loaded()
    before = {row["id"]: row for row in inventory(include_all=True)["actors"]}
    selected = []
    render_tags = {"gen:sector", "gen:prop", "gen:veg", "gen:sea"}
    for actor in editor_actors():
        tags = generated_tags(actor)
        if not (set(tags) & render_tags):
            continue
        components = static_mesh_components(actor)
        if len(tags) != 1 or len(components) != 1:
            fail("unexpected saved render actor shape: " + actor.get_actor_label())
        selected.append((actor, components[0], tags[0]))
    counts = Counter(tag for _, _, tag in selected)
    if dict(counts) != {tag: EXPECTED_TAG_COUNTS[tag] for tag in render_tags}:
        fail("saved render collision repair scope is not the expected 91 actors")
    changed = []
    for actor, component, tag in selected:
        changed.append({"id": actor_record(actor)["id"], "tag": tag,
                        "before_profile": str(component.get_collision_profile_name()),
                        "before_mode": enum_tail(component.get_collision_enabled())})
        component.set_collision_profile_name(unreal.Name("NoCollision"))
        component.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    save = save_three_and_reopen(level)
    after = {row["id"]: row for row in inventory(include_all=True)["actors"]}
    changed_ids = {row["id"] for row in changed}
    for identifier in before:
        old, new = dict(before[identifier]), dict(after.get(identifier, {}))
        if identifier in changed_ids:
            old.pop("collision_enabled", None)
            new.pop("collision_enabled", None)
        if old != new:
            fail("collision repair changed another recorded property: " + identifier)
    if set(before) != set(after):
        fail("collision repair changed the actor inventory")
    for actor in editor_actors():
        row = actor_record(actor)
        if row["id"] in changed_ids:
            component = static_mesh_components(actor)[0]
            if str(component.get_collision_profile_name()) != "NoCollision":
                fail("NoCollision profile did not persist: " + row["id"])
    verification, generated = verify_generated(manifest, [row for row in after.values() if row.get("tag") == "gen:veg"])
    map_file = os.path.join(PROJECT_DIR, "Content", "SeaplaneVR", "Maps", "L_Island.umap")
    return {"schema_version": SCHEMA_VERSION, "phase": "repair_collision", "ok": True,
            "result": "PASS", "bundle": bundle_facts, "changed": changed, "save": save,
            "verification": verification, "actors": generated,
            "map": {"package": MAP, "sha256": sha256_file(map_file)},
            "build_repeat_acceptance": "UNVERIFIED; this was a bounded saved-scene repair, not a rebuild"}


def main() -> dict:
    if PHASE not in {"preflight", "cleanup", "build", "repair_collision"}:
        fail("unsupported SEAPLANE_WORLD_PHASE: " + PHASE)
    manifest, bundle_facts = load_manifest()
    if PHASE == "preflight":
        return preflight(manifest, bundle_facts)
    if PHASE == "cleanup":
        return cleanup(manifest, bundle_facts)
    if PHASE == "repair_collision":
        return repair_render_collision(manifest, bundle_facts)
    return build(manifest, bundle_facts)


try:
    RESULT = main()
except Exception as exc:
    RESULT = {
        "schema_version": SCHEMA_VERSION,
        "phase": PHASE,
        "result": "FAIL",
        "ok": False,
        "bundle_path": BUNDLE,
        "error": str(exc),
        "traceback": traceback.format_exc(),
        "imports": {"runs": IMPORT_RUNS},
    }
    write_json(EVIDENCE, RESULT)
    unreal.log_error("WORLD_BUILD_FAILED " + json.dumps(
        {"phase": PHASE, "error": str(exc)}, sort_keys=True))
    raise
else:
    write_json(EVIDENCE, RESULT)
    unreal.log("WORLD_BUILD_PASS " + json.dumps({
        "phase": PHASE,
        "evidence": EVIDENCE,
        "build_id": RESULT["bundle"]["build_id"],
    }, sort_keys=True))
