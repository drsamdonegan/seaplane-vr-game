"""Import and verify the scripted Pass-0 S.21 with UE 5.8 Interchange.

The FBX contains one object per visual part plus UCX helpers and marker empties. Interchange
must keep the visual meshes separate and must not bake their object transforms into vertices:
the actor assembles them from the sidecar's pivots, and hinged parts rotate about those pivots.

This transaction is fail-closed. A clean destination is imported once; a destination carrying
the current source/import metadata is audited without saving. A changed source or importer is
reimported with the same explicit pipeline. The PowerShell harness runs a second editor process
and requires that pass to be a byte-stable no-op.
"""
from __future__ import annotations

import datetime
import hashlib
import json
import math
import os
import re
import traceback

import unreal


SCHEMA_VERSION = 1
IMPORT_SCHEMA = "P0.G1-interchange-v1"
DEST = "/Game/SeaplaneVR/Aircraft/S21"

SCRIPT_PATH = os.path.abspath(__file__)
GAME_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
PROJECT_DIR = os.path.join(GAME_ROOT, "unreal", "SeaplaneVR")
DEST_DIR = os.path.join(PROJECT_DIR, "Content", "SeaplaneVR", "Aircraft", "S21")
FBX = os.path.join(GAME_ROOT, "exports", "aircraft", "S21_L0.fbx")
REPORT = os.path.join(GAME_ROOT, "exports", "aircraft", "S21_L0.json")
PARAMS = os.path.join(GAME_ROOT, "scripts", "aircraft", "s21_params.json")
BUILDER = os.path.join(GAME_ROOT, "scripts", "aircraft", "build_s21.py")
EVIDENCE_PATH = os.path.abspath(os.environ.get(
    "SEAPLANE_AIRCRAFT_IMPORT_EVIDENCE",
    os.path.join(GAME_ROOT, "gates", "aircraft_import.json")))

HELPER_PREFIXES = ("SOCKET_", "PROBE_", "UCX_")
COLLISION_OWNERS = {
    "Hull": "UCX_Hull",
    "Wing": "UCX_Wing",
    "FloatL": "UCX_FloatL",
    "FloatR": "UCX_FloatR",
    "Nacelle": "UCX_Nacelle",
}
RED_PRIMARY_PARTS = {
    "Hull", "Wing", "AileronL", "AileronR", "Fin", "Stabiliser", "Elevator", "Rudder",
}
METADATA_TAGS = {
    "SeaplaneVR.ImportSchema": IMPORT_SCHEMA,
    "SeaplaneVR.SourceFbxSha256": None,
    "SeaplaneVR.SourceReportSha256": None,
    "SeaplaneVR.SourceParamsSha256": None,
    "SeaplaneVR.BuilderSha256": None,
}

# Local-space consequences of the current deterministic primitive source, in Unreal cm.
# Control-surface X bounds are intentionally asymmetric: x=0 is the physical hinge.
EXPECTED_LOCAL_BOUNDS = {
    "Hull": {"min": [-410.0, -60.0, -70.0], "max": [410.0, 60.0, 70.0]},
    "Wing": {"min": [-85.0, -525.0, -8.0], "max": [85.0, 525.0, 8.0]},
    "FloatL": {"min": [-80.0, -22.5, -20.0], "max": [80.0, 22.5, 20.0]},
    "FloatR": {"min": [-80.0, -22.5, -20.0], "max": [80.0, 22.5, 20.0]},
    "Nacelle": {"min": [-80.0, -32.0, -32.0], "max": [80.0, 32.0, 32.0]},
    "PropHub": {"min": [-12.5, -8.0, -8.0], "max": [12.5, 8.0, 8.0]},
    "PropDisc": {"min": [-1.0, -120.0, -120.0], "max": [1.0, 120.0, 120.0]},
    "AileronL": {"min": [-42.5, -91.875, -5.6], "max": [0.0, 91.875, 5.6]},
    "AileronR": {"min": [-42.5, -91.875, -5.6], "max": [0.0, 91.875, 5.6]},
    "Elevator": {"min": [-36.0, -152.0, -3.0], "max": [0.0, 152.0, 3.0]},
    "Rudder": {"min": [-44.0, -3.0, -58.5], "max": [0.0, 3.0, 58.5]},
}


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def sha256_file(path: str) -> str | None:
    if not os.path.isfile(path):
        return None
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def write_json(path: str, payload: dict) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    temporary = path + ".tmp"
    with open(temporary, "w", encoding="utf-8", newline="\n") as handle:
        json.dump(payload, handle, indent=2, sort_keys=True)
        handle.write("\n")
    os.replace(temporary, path)


def read_json(path: str) -> dict:
    with open(path, "r", encoding="utf-8") as handle:
        return json.load(handle)


def nearly(left: float, right: float, tolerance: float) -> bool:
    return abs(float(left) - float(right)) <= tolerance


def vector3(value) -> list[float]:
    return [float(value.x), float(value.y), float(value.z)]


def object_path(asset) -> str | None:
    return str(asset.get_path_name()) if asset is not None else None


def file_inventory() -> list[dict]:
    rows = []
    if not os.path.isdir(DEST_DIR):
        return rows
    for root, _dirs, files in os.walk(DEST_DIR):
        for name in sorted(files):
            if not name.lower().endswith(".uasset"):
                continue
            path = os.path.join(root, name)
            rows.append({
                "relative": os.path.relpath(path, DEST_DIR).replace(os.sep, "/"),
                "sha256": sha256_file(path),
                "size": os.path.getsize(path),
            })
    return sorted(rows, key=lambda row: row["relative"].lower())


def asset_inventory() -> tuple[dict[str, object], list[dict]]:
    meshes = {}
    assets = []
    if not unreal.EditorAssetLibrary.does_directory_exist(DEST):
        return meshes, assets
    for path in sorted(unreal.EditorAssetLibrary.list_assets(
            DEST, recursive=True, include_folder=False)):
        asset = unreal.EditorAssetLibrary.load_asset(path)
        require(asset is not None, "destination registry entry could not load: %s" % path)
        row = {
            "name": str(asset.get_name()),
            "path": object_path(asset),
            "class": str(asset.get_class().get_name()),
        }
        assets.append(row)
        if isinstance(asset, unreal.StaticMesh):
            name = str(asset.get_name())
            require(name not in meshes, "duplicate static-mesh name in destination: %s" % name)
            meshes[name] = asset
    return meshes, assets


def metadata_values() -> dict[str, str]:
    values = dict(METADATA_TAGS)
    values["SeaplaneVR.SourceFbxSha256"] = sha256_file(FBX)
    values["SeaplaneVR.SourceReportSha256"] = sha256_file(REPORT)
    values["SeaplaneVR.SourceParamsSha256"] = sha256_file(PARAMS)
    values["SeaplaneVR.BuilderSha256"] = sha256_file(BUILDER)
    return values


def mesh_has_current_metadata(mesh, expected: dict[str, str]) -> bool:
    for tag, value in expected.items():
        actual = str(unreal.EditorAssetLibrary.get_metadata_tag(mesh, tag) or "")
        if actual != value:
            return False
    return True


def stamp_mesh_metadata(meshes: dict[str, object], expected: dict[str, str]) -> None:
    for name in sorted(meshes):
        mesh = meshes[name]
        for tag, value in expected.items():
            unreal.EditorAssetLibrary.set_metadata_tag(mesh, tag, value)
        require(bool(unreal.EditorAssetLibrary.save_loaded_asset(mesh, False)),
                "failed to persist import metadata on %s" % name)


def set_property(obj, name: str, value, applied: dict) -> None:
    try:
        obj.set_editor_property(name, value)
        actual = obj.get_editor_property(name)
        applied[name] = str(actual)
    except Exception as exc:
        applied[name] = "FAILED: " + str(exc)[:240]
        raise RuntimeError("required Interchange property %s failed: %s" % (name, exc))


def get_fbx_pipeline() -> tuple[object, dict]:
    source_data = unreal.InterchangeManager.create_source_data(FBX)
    require(source_data is not None, "Interchange could not create source data")
    pipelines = list(
        unreal.InterchangeProjectSettingsScript.get_pipeline_stack_from_source_data(
            False, source_data) or [])
    require(pipelines, "Interchange returned no FBX pipeline stack")
    applied = {}
    found_generic = False
    for pipeline in pipelines:
        if not isinstance(pipeline, unreal.InterchangeGenericAssetsPipeline):
            continue
        found_generic = True
        set_property(pipeline, "import_offset_translation", unreal.Vector(0.0, 0.0, 0.0), applied)
        set_property(pipeline, "import_offset_rotation", unreal.Rotator(0.0, 0.0, 0.0), applied)
        set_property(pipeline, "import_offset_uniform_scale", 1.0, applied)
        set_property(pipeline, "scene_name_sub_folder", False, applied)
        set_property(pipeline, "asset_type_sub_folders", False, applied)
        set_property(pipeline, "use_source_name_for_asset", False, applied)

        common = pipeline.get_editor_property("common_meshes_properties")
        set_property(common, "force_all_mesh_as_type",
                     unreal.InterchangeForceMeshType.IFMT_STATIC_MESH, applied)
        set_property(common, "import_lods", False, applied)
        set_property(common, "bake_meshes", False, applied)
        # With scene transforms unbaked, this applies the DCC pivot transform to vertices so
        # each StaticMesh asset's origin is the authored object pivot (the hinge for controls).
        set_property(common, "bake_pivot_meshes", True, applied)
        set_property(common, "import_sockets", False, applied)
        set_property(common, "keep_sections_separate", False, applied)
        set_property(common, "vertex_color_import_option",
                     unreal.InterchangeVertexColorImportOption.IVCIO_REPLACE, applied)
        set_property(common, "recompute_normals", False, applied)
        set_property(common, "recompute_tangents", False, applied)
        set_property(common, "remove_degenerates", True, applied)

        mesh_pipeline = pipeline.get_editor_property("mesh_pipeline")
        set_property(mesh_pipeline, "import_static_meshes", True, applied)
        set_property(mesh_pipeline, "combine_static_meshes_behavior",
                     unreal.InterchangeCombineStaticMeshesBehavior.DO_NOT_COMBINE, applied)
        set_property(mesh_pipeline, "collision", True, applied)
        set_property(mesh_pipeline, "import_collision_according_to_mesh_name", True, applied)
        set_property(mesh_pipeline, "one_convex_hull_per_ucx", True, applied)
        set_property(mesh_pipeline, "fallback_collision_type",
                     unreal.InterchangeMeshCollision.NONE, applied)
        set_property(mesh_pipeline, "force_collision_primitive_generation", False, applied)
        set_property(mesh_pipeline, "build_nanite", False, applied)
        set_property(mesh_pipeline, "build_reversed_index_buffer", False, applied)
        set_property(mesh_pipeline, "generate_lightmap_u_vs", False, applied)

        material_pipeline = pipeline.get_editor_property("material_pipeline")
        set_property(material_pipeline, "import_materials", True, applied)
        texture_pipeline = material_pipeline.get_editor_property("texture_pipeline")
        set_property(texture_pipeline, "import_textures", False, applied)
    require(found_generic, "FBX stack has no InterchangeGenericAssetsPipeline")
    override = unreal.InterchangePipelineStackOverride()
    for pipeline in pipelines:
        override.add_pipeline(pipeline)
    return override, applied


def enable_interchange_fbx() -> dict:
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    unreal.SystemLibrary.execute_console_command(world, "Interchange.FeatureFlags.Import.FBX 1")
    value = int(unreal.SystemLibrary.get_console_variable_int_value(
        "Interchange.FeatureFlags.Import.FBX"))
    require(value != 0, "Interchange.FeatureFlags.Import.FBX is disabled")
    return {"cvar": "Interchange.FeatureFlags.Import.FBX", "requested": 1, "value": value}


def import_fbx(override) -> list[str]:
    if not unreal.EditorAssetLibrary.does_directory_exist(DEST):
        require(bool(unreal.EditorAssetLibrary.make_directory(DEST)),
                "could not create destination package directory")
    task = unreal.AssetImportTask()
    task.set_editor_property("filename", FBX)
    task.set_editor_property("destination_path", DEST)
    task.set_editor_property("automated", True)
    task.set_editor_property("replace_existing", True)
    task.set_editor_property("replace_existing_settings", True)
    task.set_editor_property("save", True)
    task.set_editor_property("async_", False)
    task.set_editor_property("options", override)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    try:
        unreal.InterchangeManager.get_interchange_manager_scripted().wait_until_all_tasks_done(False)
    except Exception:
        pass
    return sorted(str(path) for path in (
        task.get_editor_property("imported_object_paths") or []))


def prove_import_replacement(expected_names: list[str], before_files: list[dict],
                             after_files: list[dict], imported_paths: list[str]) -> dict:
    """Require per-mesh evidence before provenance metadata can be advanced.

    Interchange's task result is diagnostic only. Every expected persisted mesh package must be
    new or byte-changed before provenance advances, so a wholly or partially stale destination
    cannot be stamped with current source hashes.
    """
    before = {row["relative"].lower(): row["sha256"] for row in before_files}
    after = {row["relative"].lower(): row["sha256"] for row in after_files}
    reported = set()
    for raw_path in imported_paths:
        package_path = str(raw_path).replace("\\", "/").split(".", 1)[0]
        if package_path.startswith(DEST + "/"):
            reported.add(package_path.rsplit("/", 1)[-1])
    rows = {}
    for name in expected_names:
        relative = (name + ".uasset").lower()
        require(relative in after, "import produced no persisted package for %s" % name)
        package_changed = relative not in before or before[relative] != after[relative]
        task_reported = name in reported
        require(package_changed,
                "Interchange did not prove replacement of %s; refusing to stamp provenance" %
                name)
        rows[name] = {
            "package_changed": package_changed,
            "task_reported": task_reported,
        }
    return {
        "expected_mesh_count": len(expected_names),
        "task_reported_names": sorted(reported),
        "meshes": rows,
    }


def mesh_bounds(mesh) -> dict:
    box = mesh.get_bounding_box()
    minimum = vector3(box.min)
    maximum = vector3(box.max)
    return {
        "min_cm": minimum,
        "max_cm": maximum,
        "size_cm": [maximum[i] - minimum[i] for i in range(3)],
        "centre_cm": [(minimum[i] + maximum[i]) * 0.5 for i in range(3)],
    }


def material_slots(mesh) -> list[dict]:
    rows = []
    for slot in list(mesh.get_editor_property("static_materials") or []):
        interface = slot.get_editor_property("material_interface")
        rows.append({
            "slot_name": str(slot.get_editor_property("material_slot_name")),
            "material": object_path(interface),
        })
    return rows


def import_sources(mesh) -> list[str]:
    data = mesh.get_editor_property("asset_import_data")
    require(data is not None, "%s has no AssetImportData" % mesh.get_name())
    return sorted(os.path.normcase(os.path.abspath(str(path)))
                  for path in (data.extract_filenames() or []))


def collision_facts(mesh) -> dict:
    """Read serialized collision directly; editor subsystems are absent in commandlets."""
    body_setup = mesh.get_editor_property("body_setup")
    require(body_setup is not None, "%s has no BodySetup" % mesh.get_name())
    aggregate = body_setup.get_editor_property("agg_geom")
    shape_counts = {
        "sphere": len(list(aggregate.get_editor_property("sphere_elems") or [])),
        "box": len(list(aggregate.get_editor_property("box_elems") or [])),
        "capsule": len(list(aggregate.get_editor_property("sphyl_elems") or [])),
        "tapered_capsule": len(list(
            aggregate.get_editor_property("tapered_capsule_elems") or [])),
        "level_set": len(list(
            aggregate.get_editor_property("level_set_elems") or [])),
        "skinned_level_set": len(list(
            aggregate.get_editor_property("skinned_level_set_elems") or [])),
        "ml_level_set": len(list(
            aggregate.get_editor_property("ml_level_set_elems") or [])),
        "skinned_triangle_mesh": len(list(
            aggregate.get_editor_property("skinned_triangle_mesh_elems") or [])),
    }
    convex_elements = list(aggregate.get_editor_property("convex_elems") or [])
    convex_bounds = []
    for element in convex_elements:
        # UE 5.8 commandlets expose the convex array but not KConvexElem.ElemBox as a
        # reflected Python property. Struct.export_text() is the commandlet-safe serialized
        # readback and includes the authoritative cooked ElemBox.
        serialized = str(element.export_text())
        match = re.search(
            r"ElemBox=\(Min=\(X=([-+0-9.eE]+),Y=([-+0-9.eE]+),Z=([-+0-9.eE]+)\),"
            r"Max=\(X=([-+0-9.eE]+),Y=([-+0-9.eE]+),Z=([-+0-9.eE]+)\),"
            r"IsValid=True\)",
            serialized)
        require(match is not None,
                "%s convex ElemBox is absent or invalid in serialized BodySetup" %
                mesh.get_name())
        values = [float(value) for value in match.groups()]
        minimum = values[:3]
        maximum = values[3:]
        require(all(math.isfinite(value) for value in values),
                "%s convex ElemBox contains a non-finite coordinate" % mesh.get_name())
        require(all(minimum[axis] <= maximum[axis] for axis in range(3)),
                "%s convex ElemBox is inverted" % mesh.get_name())

        vertex_block = re.search(r"VertexData=\((.*?)\),IndexData=", serialized)
        require(vertex_block is not None,
                "%s convex VertexData is absent from serialized BodySetup" % mesh.get_name())
        vertex_rows = [
            [float(value) for value in row]
            for row in re.findall(
                r"\(X=([-+0-9.eE]+),Y=([-+0-9.eE]+),Z=([-+0-9.eE]+)\)",
                vertex_block.group(1))
        ]
        require(len(vertex_rows) >= 4 and
                all(math.isfinite(value) for row in vertex_rows for value in row),
                "%s convex VertexData is incomplete or non-finite" % mesh.get_name())
        vertex_minimum = [min(row[axis] for row in vertex_rows) for axis in range(3)]
        vertex_maximum = [max(row[axis] for row in vertex_rows) for axis in range(3)]
        require(all(nearly(minimum[axis], vertex_minimum[axis], 0.001) and
                    nearly(maximum[axis], vertex_maximum[axis], 0.001)
                    for axis in range(3)),
                "%s serialized ElemBox disagrees with VertexData" % mesh.get_name())

        transform_match = re.search(
            r"Transform=\(Rotation=\(X=([-+0-9.eE]+),Y=([-+0-9.eE]+),"
            r"Z=([-+0-9.eE]+),W=([-+0-9.eE]+)\),"
            r"Translation=\(X=([-+0-9.eE]+),Y=([-+0-9.eE]+),Z=([-+0-9.eE]+)\),"
            r"Scale3D=\(X=([-+0-9.eE]+),Y=([-+0-9.eE]+),Z=([-+0-9.eE]+)\)\)",
            serialized)
        require(transform_match is not None,
                "%s convex Transform is absent from serialized BodySetup" % mesh.get_name())
        transform = [float(value) for value in transform_match.groups()]
        require(all(math.isfinite(value) for value in transform),
                "%s convex Transform contains a non-finite value" % mesh.get_name())
        require(all(nearly(transform[index], target, 0.000001)
                    for index, target in enumerate(
                        [0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 1.0, 1.0, 1.0])),
                "%s convex collision has a non-identity element Transform" % mesh.get_name())
        convex_bounds.append({
            "min_cm": minimum,
            "max_cm": maximum,
            "size_cm": [maximum[i] - minimum[i] for i in range(3)],
            "centre_cm": [(minimum[i] + maximum[i]) * 0.5 for i in range(3)],
        })
    simple_count = sum(shape_counts.values()) + len(convex_elements)
    return {
        "simple_count": simple_count,
        "convex_count": len(convex_elements),
        "non_convex_shape_counts": shape_counts,
        "convex_bounds": convex_bounds,
        "complexity": str(body_setup.get_editor_property("collision_trace_flag")),
    }


def validate_local_bound(name: str, actual: dict, expected: dict) -> None:
    for key, row_name in (("min", "min_cm"), ("max", "max_cm")):
        for axis in range(3):
            target = float(expected[key][axis])
            tolerance = 0.5
            require(nearly(actual[row_name][axis], target, tolerance),
                    "%s %s axis %d is %.4f cm, expected %.4f +/- %.4f" %
                    (name, key, axis, actual[row_name][axis], target, tolerance))


def source_to_unreal_cm(source_xyz: list[float]) -> list[float]:
    # Blender source is +X forward, +Y left, +Z up. Unreal is +X forward, +Y right, +Z up.
    return [float(source_xyz[0]) * 100.0,
            -float(source_xyz[1]) * 100.0,
            float(source_xyz[2]) * 100.0]


def verify_assets(meshes: dict[str, object], assets: list[dict], report: dict,
                  expected_metadata: dict[str, str]) -> dict:
    expected_names = sorted(name for name in report["objects"]
                            if not name.startswith(HELPER_PREFIXES))
    actual_names = sorted(meshes)
    require(actual_names == expected_names,
            "static-mesh inventory mismatch; missing=%s extra=%s" %
            (sorted(set(expected_names) - set(actual_names)),
             sorted(set(actual_names) - set(expected_names))))
    require(len(actual_names) == 28,
            "expected exactly 28 render meshes, got %d" % len(actual_names))
    require(not [row for row in assets if row["name"].startswith(HELPER_PREFIXES)],
            "SOCKET_/PROBE_/UCX_ helpers escaped as assets")
    material_assets = sorted(
        row["name"] for row in assets if row["class"] in ("Material", "MaterialInstanceConstant"))
    expected_material_assets = ["M_S21_Glass", "M_S21_Metal", "M_S21_Paint", "M_S21_Wood"]
    require(material_assets == expected_material_assets,
            "material inventory mismatch: %s != %s" %
            (material_assets, expected_material_assets))
    allowed_classes = {"StaticMesh", "Material", "MaterialInstanceConstant"}
    require(all(row["class"] in allowed_classes for row in assets),
            "destination contains an unexpected asset class")

    required_markers = sorted(name for name in report["required"]
                              if name.startswith(("SOCKET_", "PROBE_")))
    require(not report.get("missing"), "source report has missing required objects")
    require(all(name in report["origins_m"] for name in required_markers),
            "source report is missing a required marker origin")

    rows = {}
    for name in actual_names:
        mesh = meshes[name]
        bounds = mesh_bounds(mesh)
        collision = collision_facts(mesh)
        slots = material_slots(mesh)
        nanite = mesh.get_editor_property("nanite_settings")
        sources = import_sources(mesh)
        row = {
            "path": object_path(mesh),
            "bounds": bounds,
            "lod_count": int(mesh.get_num_lods()),
            "section_count_lod0": int(mesh.get_num_sections(0)),
            "collision": collision,
            "nanite_enabled": bool(nanite.get_editor_property("enabled")),
            "materials": slots,
            "import_sources": sources,
            "metadata_current": mesh_has_current_metadata(mesh, expected_metadata),
        }
        require(row["path"].split(".", 1)[0].rsplit("/", 1)[0] == DEST,
                "%s imported into a nested or wrong package directory" % name)
        require(row["lod_count"] == 1, "%s must have one Pass-0 LOD" % name)
        require(row["section_count_lod0"] == 1,
                "%s must have exactly one material section" % name)
        require(not row["nanite_enabled"], "%s unexpectedly has Nanite enabled" % name)
        require(sources == [os.path.normcase(os.path.abspath(FBX))],
                "%s import source is not exactly the approved FBX: %s" % (name, sources))
        expected_collision = 1 if name in COLLISION_OWNERS else 0
        require(collision["simple_count"] == expected_collision,
                "%s simple collision count is %d, expected %d" %
                (name, collision["simple_count"], expected_collision))
        require(collision["convex_count"] == expected_collision,
                "%s convex collision count is %d, expected %d" %
                (name, collision["convex_count"], expected_collision))
        require("USE_COMPLEX_AS_SIMPLE" not in collision["complexity"].upper(),
                "%s uses complex-as-simple collision" % name)
        if expected_collision:
            collision_bound = collision["convex_bounds"][0]
            for axis in range(3):
                require(nearly(collision_bound["size_cm"][axis],
                               bounds["size_cm"][axis], 0.5),
                        "%s collision size axis %d does not match render bounds" %
                        (name, axis))
                require(nearly(collision_bound["centre_cm"][axis], 0.0, 0.5),
                        "%s collision axis %d is not centred on the local pivot" %
                        (name, axis))
        rows[name] = row

    for name, expected in EXPECTED_LOCAL_BOUNDS.items():
        validate_local_bound(name, rows[name]["bounds"], expected)

    for name in RED_PRIMARY_PARTS:
        tokens = []
        for slot in rows[name]["materials"]:
            tokens.extend([slot["slot_name"], slot["material"] or ""])
        require(any("M_S21_Paint" in token for token in tokens),
                "%s is not assigned the red M_S21_Paint material" % name)

    origins_unreal_cm = {
        name: source_to_unreal_cm(value)
        for name, value in sorted(report["origins_m"].items())
    }
    sentinels = {
        "FloatL": [10.0, -440.0, -35.0],
        "FloatR": [10.0, 440.0, -35.0],
        "AileronL": [-32.5, -433.13, 135.0],
        "AileronR": [-32.5, 433.13, 135.0],
        "PropHub": [-95.0, 0.0, 210.0],
        "Elevator": [-364.0, 0.0, 90.0],
        "Rudder": [-371.0, 0.0, 150.0],
        "Throttle": [120.0, 45.0, 55.0],
        "SOCKET_Throttle": [120.0, 45.0, 55.0],
    }
    for name, expected in sentinels.items():
        actual = origins_unreal_cm[name]
        require(all(nearly(actual[i], expected[i], 0.05) for i in range(3)),
                "handedness/origin sentinel failed for %s: %s != %s" %
                (name, actual, expected))

    assembled_min = [math.inf, math.inf, math.inf]
    assembled_max = [-math.inf, -math.inf, -math.inf]
    for name, row in rows.items():
        origin = origins_unreal_cm[name]
        for axis in range(3):
            assembled_min[axis] = min(
                assembled_min[axis], origin[axis] + row["bounds"]["min_cm"][axis])
            assembled_max[axis] = max(
                assembled_max[axis], origin[axis] + row["bounds"]["max_cm"][axis])
    expected_min = [float(report["bounds_m"]["x"][0]) * 100.0,
                    -float(report["bounds_m"]["y"][1]) * 100.0,
                    float(report["bounds_m"]["z"][0]) * 100.0]
    expected_max = [float(report["bounds_m"]["x"][1]) * 100.0,
                    -float(report["bounds_m"]["y"][0]) * 100.0,
                    float(report["bounds_m"]["z"][1]) * 100.0]
    for axis in range(3):
        tolerance = 1.0
        require(nearly(assembled_min[axis], expected_min[axis], tolerance),
                "assembled min axis %d mismatch: %.3f != %.3f" %
                (axis, assembled_min[axis], expected_min[axis]))
        require(nearly(assembled_max[axis], expected_max[axis], tolerance),
                "assembled max axis %d mismatch: %.3f != %.3f" %
                (axis, assembled_max[axis], expected_max[axis]))

    wing_span = rows["Wing"]["bounds"]["size_cm"][1]
    span_expected = float(report["span_m"]) * 100.0
    require(nearly(wing_span, span_expected, span_expected * 0.01),
            "wing span is %.3f cm, expected %.3f +/-1%%" % (wing_span, span_expected))
    assembled_size = [assembled_max[i] - assembled_min[i] for i in range(3)]
    require(all(rows[name]["metadata_current"] for name in rows),
            "one or more meshes lack current persisted provenance metadata")

    return {
        "static_mesh_count": len(rows),
        "static_mesh_names": actual_names,
        "required_markers": required_markers,
        "collision_owners": COLLISION_OWNERS,
        "red_primary_parts": sorted(RED_PRIMARY_PARTS),
        "origins_source_m": report["origins_m"],
        "origins_unreal_cm": origins_unreal_cm,
        "handedness": "source (x,+left,z) -> Unreal (x,-y,z)",
        "assembled_bounds_cm": {
            "min": assembled_min,
            "max": assembled_max,
            "size": assembled_size,
            "expected_min": expected_min,
            "expected_max": expected_max,
        },
        "wing_span_cm": wing_span,
        "wing_span_expected_cm": span_expected,
        "meshes": rows,
        "checks": {
            "exact_28_mesh_names": True,
            "helpers_not_assets": True,
            "exact_four_material_assets": True,
            "required_markers_in_sidecar": True,
            "one_lod_one_section": True,
            "nanite_disabled": True,
            "named_ucx_collision_exact": True,
            "complex_as_simple_rejected": True,
            "exact_import_source": True,
            "key_local_bounds_exact": True,
            "hinge_pivots_at_local_x_zero": True,
            "prop_axis_local_x": True,
            "handedness_sentinels": True,
            "assembled_bounds_within_1pct": True,
            "wing_span_within_1pct": True,
            "red_primary_materials": True,
            "provenance_metadata_current": True,
        },
    }


def main() -> None:
    started = datetime.datetime.now(datetime.timezone.utc).isoformat()
    source_hashes = {
        "fbx": sha256_file(FBX),
        "report": sha256_file(REPORT),
        "params": sha256_file(PARAMS),
        "builder": sha256_file(BUILDER),
        "importer": sha256_file(SCRIPT_PATH),
    }
    evidence = {
        "schema_version": SCHEMA_VERSION,
        "started_utc": started,
        "script": SCRIPT_PATH,
        "script_sha256": source_hashes["importer"],
        "engine_version": str(unreal.SystemLibrary.get_engine_version()),
        "destination": DEST,
        "source_hashes": source_hashes,
        "pre_files": file_inventory(),
        "ok": False,
        "result": "FAIL",
    }
    try:
        require(all(source_hashes.values()), "one or more aircraft source files are missing")
        report = read_json(REPORT)
        params = read_json(PARAMS)
        require(report.get("missing") == [], "source report is not complete")
        require(nearly(float(report["span_m"]), float(params["span_m"]), 0.001),
                "report/params span mismatch")
        require(nearly(float(report["length_m"]), 8.25, 0.001),
                "source report assembled length is not the approved 8.25 m")

        feature_flag = enable_interchange_fbx()
        override, pipeline = get_fbx_pipeline()
        expected_metadata = metadata_values()
        meshes_before, _assets_before = asset_inventory()
        expected_names = sorted(name for name in report["objects"]
                                if not name.startswith(HELPER_PREFIXES))
        current = (sorted(meshes_before) == expected_names and
                   all(mesh_has_current_metadata(mesh, expected_metadata)
                       for mesh in meshes_before.values()))
        imported_object_paths = []
        replacement_proof = {"required": False, "reason": "current metadata"}
        if current:
            action = "noop"
        else:
            action = "imported" if not meshes_before else "reimported"
            files_before_import = file_inventory()
            imported_object_paths = import_fbx(override)

        meshes, assets = asset_inventory()
        require(meshes, "Interchange produced no destination static meshes")
        if action != "noop":
            replacement_proof = prove_import_replacement(
                expected_names, files_before_import, file_inventory(), imported_object_paths)
            replacement_proof["required"] = True
            stamp_mesh_metadata(meshes, expected_metadata)
            meshes, assets = asset_inventory()
        verification = verify_assets(meshes, assets, report, expected_metadata)
        post_files = file_inventory()
        require(post_files, "destination has no persisted UAssets")

        evidence.update({
            "action": action,
            "idempotent_noop": action == "noop",
            "feature_flag": feature_flag,
            "pipeline": pipeline,
            "imported_object_paths_diagnostic": imported_object_paths,
            "replacement_proof": replacement_proof,
            "registry_assets": assets,
            "verification": verification,
            "post_files": post_files,
            "ok": True,
            "result": "PASS",
        })
        write_json(EVIDENCE_PATH, evidence)
        print("S21_IMPORT_PASS action=%s meshes=%d span_cm=%.3f evidence=%s" %
              (action, verification["static_mesh_count"],
               verification["wing_span_cm"], EVIDENCE_PATH))
    except Exception as error:
        evidence.update({
            "error": str(error),
            "traceback": traceback.format_exc(),
            "post_files": file_inventory(),
        })
        write_json(EVIDENCE_PATH, evidence)
        print("S21_IMPORT_FAIL %s evidence=%s" % (error, EVIDENCE_PATH))
        raise


if __name__ in ("__main__", "__seaplane_mcp_builder__"):
    main()
