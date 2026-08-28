"""Build the authoritative Unreal runtime geometry package.

The package is independent of camera-comparison T3/T4 variants. It exports base
render sectors, accurate traversal/query collision, smooth aircraft-safety
collision, source foliage meshes, and separate lagoon props into one build-ID
directory.

blender -b blender/Island_Master.blend --python scripts/10_unreal_export.py -- \
    --quality final --build-id island-... --artifact-dir artifacts/island/island-...
"""

from __future__ import annotations

import argparse
import json
import math
import os
import sys
import time
from pathlib import Path

import bpy
import bmesh
import numpy as np
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import blender_common as BC
import rebuild as RB
import sectors as SEC
from params import CAMERAS, SEAPLANE_WINGSPAN, SEED
from runtime_bundle import SCHEMA_VERSION, write_json


ROOT = Path(BC.ROOT)
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--quality", default="final")
ap.add_argument("--build-id", required=True)
ap.add_argument("--artifact-dir", type=Path, required=True)
ap.add_argument("--no-usd", action="store_true")
ap.add_argument("--query-decimate", type=float, default=0.10)
ap.add_argument("--vehicle-decimate", type=float, default=0.015)
A = ap.parse_args(argv)

if not (0.005 <= A.query_decimate <= 1.0):
    raise ValueError("--query-decimate must be in [0.005, 1.0]")
if not (0.001 <= A.vehicle_decimate <= 0.25):
    raise ValueError("--vehicle-decimate must be in [0.001, 0.25]")

ARTIFACT = A.artifact_dir.resolve()
if ARTIFACT.parent.name != "island" or ARTIFACT.name != A.build_id:
    raise RuntimeError(
        "artifact target must be an exact artifacts/island/<build-id> directory; "
        f"received {ARTIFACT}")
ARTIFACT.mkdir(parents=True, exist_ok=True)
for child in ("geometry", "foliage_meshes", "props"):
    (ARTIFACT / child).mkdir(parents=True, exist_ok=True)


def load(name: str) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    path = ROOT / "blender" / "export" / f"{name}_{A.quality}.npz"
    if not path.is_file():
        raise FileNotFoundError(path)
    with np.load(path) as data:
        return data["verts"].copy(), data["faces"].copy(), data["colors"].copy()


def centroids(vertices: np.ndarray, faces: np.ndarray) -> np.ndarray:
    return (vertices[faces[:, 0]] + vertices[faces[:, 1]] + vertices[faces[:, 2]]) / 3.0


def drop_degenerate(vertices: np.ndarray, faces: np.ndarray,
                    colours: np.ndarray, eps: float = 1e-6):
    a = vertices[faces[:, 0]]
    b = vertices[faces[:, 1]]
    c = vertices[faces[:, 2]]
    area = 0.5 * np.linalg.norm(np.cross(b - a, c - a), axis=1)
    keep = area > eps
    if keep.all():
        return vertices, faces, colours, 0
    faces2 = faces[keep]
    used = np.unique(faces2)
    remap = -np.ones(len(vertices), np.int32)
    remap[used] = np.arange(len(used))
    return vertices[used], remap[faces2], colours[used], int((~keep).sum())


def make_object(name: str, vertices: np.ndarray, faces: np.ndarray,
                colours: np.ndarray | None, collection: bpy.types.Collection):
    mesh = RB.fast_mesh(name, vertices, faces)
    ob = bpy.data.objects.new(name, mesh)
    collection.objects.link(ob)
    if colours is not None:
        attribute = mesh.color_attributes.new(
            name="MASKS", type="FLOAT_COLOR", domain="POINT")
        attribute.data.foreach_set(
            "color", np.ascontiguousarray(colours, np.float32).ravel())
    for polygon in mesh.polygons:
        polygon.use_smooth = True
    ob.location = (0.0, 0.0, 0.0)
    ob.rotation_euler = (0.0, 0.0, 0.0)
    ob.scale = (1.0, 1.0, 1.0)
    return ob


def clean_mesh(ob: bpy.types.Object, epsilon: float = 1e-8,
               triangulate: bool = False) -> int:
    """Remove zero-area faces after Blender's final float/mesh conversion."""
    mesh = ob.data
    bm = bmesh.new()
    bm.from_mesh(mesh)
    removed = 0
    if triangulate:
        bmesh.ops.triangulate(bm, faces=list(bm.faces))
    bad_faces = [face for face in bm.faces if face.calc_area() < epsilon]
    if bad_faces:
        removed = len(bad_faces)
        bmesh.ops.delete(bm, geom=bad_faces, context="FACES")
    loose = [vertex for vertex in bm.verts if not vertex.link_faces]
    if loose:
        bmesh.ops.delete(bm, geom=loose, context="VERTS")
    bm.to_mesh(mesh)
    bm.free()
    mesh.update(calc_edges=True)
    return removed


def add_runtime_uvs(ob: bpy.types.Object, angle: float = 66.0,
                    margin: float = 0.006) -> None:
    """Create deterministic world-planar UV0 and non-overlapping lightmap UV1."""
    mesh = ob.data
    while mesh.uv_layers:
        mesh.uv_layers.remove(mesh.uv_layers[0])
    uv0 = mesh.uv_layers.new(name="UV0_WorldPlanar")
    loop_vertices = np.empty(len(mesh.loops), dtype=np.int32)
    mesh.loops.foreach_get("vertex_index", loop_vertices)
    coordinates = np.empty(len(mesh.vertices) * 3, dtype=np.float32)
    mesh.vertices.foreach_get("co", coordinates)
    planar = coordinates.reshape(-1, 3)[loop_vertices, :2] * 0.01
    uv0.data.foreach_set("uv", np.ascontiguousarray(planar, np.float32).ravel())
    uv1 = mesh.uv_layers.new(name="UV1_Lightmap")
    mesh.uv_layers.active = uv1
    mesh.uv_layers.active_index = 1
    bpy.ops.object.select_all(action="DESELECT")
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(
        angle_limit=math.radians(angle), island_margin=margin,
        area_weight=0.0, correct_aspect=True, scale_to_bounds=False)
    bpy.ops.object.mode_set(mode="OBJECT")
    mesh.uv_layers.active_index = 0


def evaluated_mesh_copy(ob: bpy.types.Object, name: str, ratio: float,
                        collection: bpy.types.Collection,
                        smooth_iterations: int = 0,
                        smooth_factor: float = 0.15) -> bpy.types.Object:
    copy = bpy.data.objects.new(name, ob.data.copy())
    collection.objects.link(copy)
    decimate = copy.modifiers.new("RuntimeDecimate", "DECIMATE")
    decimate.ratio = max(0.001, min(1.0, ratio))
    decimate.use_collapse_triangulate = True
    if smooth_iterations:
        smooth = copy.modifiers.new("RuntimeSafetySmooth", "SMOOTH")
        smooth.factor = smooth_factor
        smooth.iterations = smooth_iterations
    depsgraph = bpy.context.evaluated_depsgraph_get()
    evaluated = copy.evaluated_get(depsgraph)
    baked = bpy.data.meshes.new_from_object(evaluated)
    copy.modifiers.clear()
    old = copy.data
    copy.data = baked
    bpy.data.meshes.remove(old)
    copy.location = (0.0, 0.0, 0.0)
    copy.rotation_euler = (0.0, 0.0, 0.0)
    copy.scale = (1.0, 1.0, 1.0)
    clean_mesh(copy)
    return copy


def object_bounds(ob: bpy.types.Object) -> list[list[float]]:
    points = [ob.matrix_world @ Vector(corner) for corner in ob.bound_box]
    return [
        [round(min(point[i] for point in points), 4) for i in range(3)],
        [round(max(point[i] for point in points), 4) for i in range(3)],
    ]


def identity_transform() -> dict[str, list[float]]:
    return {
        "translation_m": [0.0, 0.0, 0.0],
        "rotation_deg": [0.0, 0.0, 0.0],
        "scale": [1.0, 1.0, 1.0],
    }


TRAVERSAL_RESPONSES = {
    "Pawn": "Block", "Visibility": "Block", "Camera": "Ignore",
    "PhysicsBody": "Ignore", "AircraftBody": "Ignore", "VRHand": "Block",
}
AIRCRAFT_RESPONSES = {
    "Pawn": "Ignore", "Visibility": "Ignore", "Camera": "Ignore",
    "PhysicsBody": "Block", "AircraftBody": "Block", "VRHand": "Ignore",
}


def collision_record(ob: bpy.types.Object, layer: str, source: str,
                     geometry_file: str) -> dict:
    is_query = layer == "TraversalQuery"
    return {
        "object": ob.name,
        "source_mesh": source,
        "file": geometry_file,
        "collision_layer": layer,
        "target_unreal_profile": (
            "IslandTraversalQuery" if is_query else "IslandAircraftSafety"),
        "collision_enabled": "QueryOnly" if is_query else "QueryAndPhysics",
        "collision_complexity": "UseComplexAsSimple",
        "triangles": len(ob.data.polygons),
        "bounds_m": object_bounds(ob),
        "transform": identity_transform(),
        "responses": TRAVERSAL_RESPONSES if is_query else AIRCRAFT_RESPONSES,
        "render_in_main_pass": False,
        "casts_shadow": False,
    }


def export_fbx(path: Path, objects: list[bpy.types.Object]) -> None:
    if not objects:
        raise RuntimeError(f"refusing to export an empty FBX: {path}")
    bpy.ops.object.select_all(action="DESELECT")
    for ob in objects:
        ob.hide_set(False)
        ob.hide_viewport = False
        ob.hide_render = False
        ob.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]
    bpy.ops.export_scene.fbx(
        filepath=str(path), use_selection=True, apply_unit_scale=True,
        global_scale=1.0, apply_scale_options="FBX_SCALE_NONE",
        axis_forward="-Z", axis_up="Y", object_types={"MESH"},
        use_mesh_modifiers=True, mesh_smooth_type="FACE",
        colors_type="SRGB", use_tspace=True, bake_space_transform=False,
        path_mode="COPY", embed_textures=False, add_leaf_bones=False)
    if not path.is_file() or path.stat().st_size == 0:
        raise RuntimeError(f"FBX export did not produce a file: {path}")


def duplicate_sources(source_objects: list[bpy.types.Object],
                      collection: bpy.types.Collection,
                      reset_to_origin: bool) -> list[bpy.types.Object]:
    copies: list[bpy.types.Object] = []
    for source in sorted(source_objects, key=lambda item: item.name):
        if source.type != "MESH" or source.name.startswith("NOEXPORT_"):
            continue
        copy = source.copy()
        copy.data = source.data.copy()
        copy.animation_data_clear()
        collection.objects.link(copy)
        if reset_to_origin:
            copy.location = (0.0, 0.0, 0.0)
            copy.rotation_euler = (0.0, 0.0, 0.0)
            copy.scale = (1.0, 1.0, 1.0)
        copy.hide_viewport = False
        copy.hide_render = False
        copy.hide_set(False)
        copies.append(copy)
    return copies


def oriented_box(name: str, centre: tuple[float, float, float],
                 dimensions: tuple[float, float, float], yaw: float,
                 collection: bpy.types.Collection) -> bpy.types.Object:
    hx, hy, hz = (value * 0.5 for value in dimensions)
    local = [
        Vector((x, y, z))
        for z in (-hz, hz) for y in (-hy, hy) for x in (-hx, hx)
    ]
    matrix = Matrix.Translation(Vector(centre)) @ Matrix.Rotation(yaw, 4, "Z")
    vertices = np.asarray([matrix @ value for value in local], dtype=np.float32)
    faces = np.asarray([
        (0, 1, 3), (0, 3, 2), (4, 6, 7), (4, 7, 5),
        (0, 4, 5), (0, 5, 1), (2, 3, 7), (2, 7, 6),
        (0, 2, 6), (0, 6, 4), (1, 5, 7), (1, 7, 3),
    ], dtype=np.int32)
    return make_object(name, vertices, faces, None, collection)


def ensure_source_coverage(source_objects: list[bpy.types.Object]) -> None:
    path = ROOT / "exports" / "foliage" / "manifest.json"
    if not path.is_file():
        raise RuntimeError("foliage placement manifest is missing; run vegetation --export")
    with open(path, encoding="utf-8") as handle:
        placements = json.load(handle)
    names = {ob.name for ob in source_objects}
    missing = [
        placement for placement, record in placements.items()
        if not any(name.startswith(record["source_prefix"]) for name in names)
    ]
    if missing:
        raise RuntimeError("placement sets have no source mesh: " + ", ".join(missing))


def main() -> None:
    start = time.time()
    BC.ensure_collections()
    BC.clear_collection("13_EXPORT")
    BC.clear_collection("12_COLLISION")
    render_collection = BC.coll("13_EXPORT")
    collision_collection = BC.coll("12_COLLISION")

    island_vertices, island_faces, island_colours = load("island")
    seabed_vertices, seabed_faces, seabed_colours = load("seabed")
    island_labels, island_names = SEC.classify_island(
        centroids(island_vertices, island_faces))
    seabed_labels, seabed_names = SEC.classify_seabed(
        centroids(seabed_vertices, seabed_faces))
    parts = {
        **{key: (a, b, island_colours[c]) for key, (a, b, c) in SEC.split(
            island_vertices, island_faces, island_labels, island_names).items()},
        **{key: (a, b, seabed_colours[c]) for key, (a, b, c) in SEC.split(
            seabed_vertices, seabed_faces, seabed_labels, seabed_names).items()},
    }

    rock_material = bpy.data.materials.get("MAT_Limestone_Layered")
    sand_material = bpy.data.materials.get("MAT_Sand_Seabed")
    walkable = {
        "SM_Island_Beach", "SM_Island_Plateau_L", "SM_Island_Plateau_R",
        "SM_Island_Plateau_Rear", "SM_Island_LagoonFloor",
    }
    render_objects: list[bpy.types.Object] = []
    collision_objects: list[bpy.types.Object] = []
    collision_records: list[dict] = []
    render_sectors: dict[str, dict] = {}
    dropped_total = 0
    geometry_relative = "geometry/Island_Sectors.fbx"

    print(f"[runtime export] {len(parts)} render sectors", flush=True)
    for name, (vertices, faces, colours) in sorted(parts.items()):
        vertices, faces, colours, dropped = drop_degenerate(
            vertices, faces, colours)
        dropped_total += dropped
        render = make_object(name, vertices, faces, colours, render_collection)
        dropped_after_conversion = clean_mesh(render)
        dropped_total += dropped_after_conversion
        BC.assign_material(
            render, sand_material if name in SEC.SEABED_SECTORS else rock_material)
        add_runtime_uvs(render)
        render_objects.append(render)

        ratio = A.query_decimate * (2.2 if name in walkable else 1.0)
        query = evaluated_mesh_copy(
            render, f"COLQ_{name}", ratio, collision_collection)
        collision_objects.append(query)
        collision_records.append(collision_record(
            query, "TraversalQuery", name, geometry_relative))
        render_sectors[name] = {
            "file": geometry_relative,
            "vertices": len(render.data.vertices),
            "triangles": len(render.data.polygons),
            "bounds_m": object_bounds(render),
            "transform": identity_transform(),
            "material_slot": (
                "MAT_Sand_Seabed" if name in SEC.SEABED_SECTORS
                else "MAT_Limestone_Layered"),
            "vertex_colours": {
                "R": "geology_blend", "G": "moss_hold",
                "B": "wetness", "A": "sand_accumulation",
            },
            "uv_channels": ["UV0_WorldPlanar", "UV1_Lightmap"],
            "nanite_recommended": name in SEC.NANITE,
            "recommended_lod": (
                "Nanite; preserve silhouette and material boundaries"
                if name in SEC.NANITE else "Conventional LODs; start at 50/20 percent"),
            "traversal_collision": query.name,
            "render_collision": "NoCollision",
        }
        print(f"  {name:32s} {len(render.data.polygons):8d} tris; {query.name} "
              f"{len(query.data.polygons):6d}", flush=True)

    # One continuous safety shell avoids the tiny ledges and sector seams that
    # would otherwise catch floats and wingtips. The large arch opening survives
    # this ratio; the Unreal gate still requires a vehicle sweep test.
    island_source = bpy.data.objects.get("SM_Island_Macro")
    seabed_source = bpy.data.objects.get("SM_Island_Seabed")
    if island_source is None or seabed_source is None:
        raise RuntimeError("base master source meshes are missing")
    vehicle_island = evaluated_mesh_copy(
        island_source, "COLV_IslandMass", A.vehicle_decimate,
        collision_collection, smooth_iterations=2, smooth_factor=0.12)
    vehicle_seabed = evaluated_mesh_copy(
        seabed_source, "COLV_SeabedShelf", max(0.003, A.vehicle_decimate * 0.5),
        collision_collection, smooth_iterations=2, smooth_factor=0.10)
    for safety, source in (
            (vehicle_island, "SM_Island_Macro"),
            (vehicle_seabed, "SM_Island_Seabed")):
        collision_objects.append(safety)
        collision_records.append(collision_record(
            safety, "AircraftSafety", source, geometry_relative))

    geometry_path = ARTIFACT / geometry_relative
    export_fbx(geometry_path, render_objects + collision_objects)
    print("[runtime export] geometry ->", geometry_path, flush=True)

    usd_relative = None
    if not A.no_usd:
        try:
            usd_relative = "geometry/Island_Sectors.usdc"
            bpy.ops.wm.usd_export(
                filepath=str(ARTIFACT / usd_relative), selected_objects_only=True,
                export_materials=False, export_uvmaps=True)
            print("[runtime export] USD ->", ARTIFACT / usd_relative, flush=True)
        except Exception as exc:
            print("[runtime export] optional USD skipped:", str(exc)[:180], flush=True)
            usd_relative = None

    temp = bpy.data.collections.new("__RUNTIME_EXPORT_TEMP")
    bpy.context.scene.collection.children.link(temp)
    foliage_source_collection = bpy.data.collections.get("08_VEGETATION_SOURCE")
    shore_source_collection = bpy.data.collections.get("07_SHORELINE_SOURCE")
    source_objects = list(foliage_source_collection.objects if foliage_source_collection else [])
    source_objects += list(shore_source_collection.objects if shore_source_collection else [])
    ensure_source_coverage(source_objects)
    # Export the actual named prototypes at the origin. Duplicating them while the
    # originals still exist makes Blender suffix every object with `.001`, which
    # breaks the placement source-prefix contract. Restore all scene state after
    # writing the source FBX; only Island_Export.blend is saved later.
    source_state = [
        (ob, ob.location.copy(), ob.rotation_euler.copy(), ob.scale.copy(),
         ob.hide_viewport, ob.hide_render)
        for ob in source_objects
    ]
    for source in source_objects:
        source.location = (0.0, 0.0, 0.0)
        source.rotation_euler = (0.0, 0.0, 0.0)
        source.scale = (1.0, 1.0, 1.0)
    foliage_relative = "foliage_meshes/Foliage_Sources.fbx"
    export_fbx(ARTIFACT / foliage_relative, source_objects)
    for source, location, rotation, scale, hide_viewport, hide_render in source_state:
        source.location = location
        source.rotation_euler = rotation
        source.scale = scale
        source.hide_viewport = hide_viewport
        source.hide_render = hide_render

    prop_collection = bpy.data.collections.get("10_LAGOON_PROPS")
    prop_sources = [
        ob for ob in (prop_collection.objects if prop_collection else [])
        if ob.type == "MESH" and not ob.name.startswith("NOEXPORT_")
    ]
    if not prop_sources:
        raise RuntimeError("lagoon props are missing")
    for prop in prop_sources:
        clean_mesh(prop, triangulate=True)

    prop_collision: list[bpy.types.Object] = []
    for prop in prop_sources:
        if not prop.name.startswith(("SM_Pier_Plank_", "SM_Pier_Post_")):
            continue
        query = prop.copy()
        query.data = prop.data.copy()
        query.name = f"COLQ_{prop.name}"
        query.data.transform(prop.matrix_world)
        query.location = (0.0, 0.0, 0.0)
        query.rotation_euler = (0.0, 0.0, 0.0)
        query.scale = (1.0, 1.0, 1.0)
        temp.objects.link(query)
        prop_collision.append(query)
    pier_start = Vector((5.2, 44.0, 1.34))
    pier_end = Vector((0.0, 33.9, 1.34))
    pier_delta = pier_end - pier_start
    pier_safety = oriented_box(
        "COLV_LagoonPier", tuple((pier_start + pier_end) * 0.5),
        (1.95, pier_delta.length + 0.7, 3.2),
        math.atan2(pier_delta.y, pier_delta.x) - math.pi * 0.5, temp)
    prop_collision.append(pier_safety)
    props_relative = "props/Lagoon_Props.fbx"
    for collision in prop_collision:
        layer = "TraversalQuery" if collision.name.startswith("COLQ_") else "AircraftSafety"
        source = collision.name.removeprefix("COLQ_") if layer == "TraversalQuery" else "SM_LagoonPier"
        collision_records.append(collision_record(
            collision, layer, source, props_relative))
    export_fbx(ARTIFACT / props_relative, prop_sources + prop_collision)

    all_vertices = np.concatenate((island_vertices, seabed_vertices), axis=0)
    prop_counts = {
        "pier_meshes": sum(ob.name.startswith("SM_Pier_") for ob in prop_sources),
        "tent_meshes": sum(ob.name.startswith("SM_BeachTent") for ob in prop_sources),
        "umbrella_meshes": sum(ob.name.startswith("SM_BeachUmbrella") for ob in prop_sources),
    }
    render_triangle_count = sum(record["triangles"] for record in render_sectors.values())
    collision_triangle_count = sum(record["triangles"] for record in collision_records)
    manifest = {
        "schema_version": SCHEMA_VERSION,
        "build_id": A.build_id,
        "git_commit": "populated_during_finalize",
        "dirty_worktree": True,
        "seed": SEED,
        "quality": A.quality,
        "blender_version": bpy.app.version_string,
        "python_version": sys.version.split()[0],
        "numpy_version": np.__version__,
        "units": "metres",
        "unreal_import_uniform_scale": 100.0,
        "up_axis": "Z",
        "island_entrance_direction": "-Y",
        "sea_level_m": 0.0,
        "bounds_m": [
            all_vertices.min(axis=0).round(4).tolist(),
            all_vertices.max(axis=0).round(4).tolist(),
        ],
        "island_bounds_m": [
            island_vertices.min(axis=0).round(4).tolist(),
            island_vertices.max(axis=0).round(4).tolist(),
        ],
        "seabed_bounds_m": [
            seabed_vertices.min(axis=0).round(4).tolist(),
            seabed_vertices.max(axis=0).round(4).tolist(),
        ],
        "render_sector_count": len(render_sectors),
        "render_triangle_count": render_triangle_count,
        "collision_triangle_count": collision_triangle_count,
        "render_sectors": render_sectors,
        "collision": collision_records,
        "foliage_counts": {},
        "shoreline_counts": {},
        "prop_counts": prop_counts,
        "placements": {},
        "foliage_sources": {
            "file": foliage_relative,
            "objects": sorted(ob.name for ob in source_objects),
            "source_mesh_count": len(source_objects),
            "lod_policy": "Generate conventional LODs in Phase 4; preserve source variants",
        },
        "props": {
            "file": props_relative,
            "objects": sorted(ob.name for ob in prop_sources),
            "required_gameplay_groups": ["pier"],
            "optional_decorative_groups": ["tent", "umbrella"],
        },
        "geometry": {
            "fbx": geometry_relative,
            "usd": usd_relative,
            "query_decimate_ratio": A.query_decimate,
            "vehicle_decimate_ratio": A.vehicle_decimate,
            "degenerate_faces_removed": dropped_total,
        },
        "scale_proxies_m": {
            "unit_cube": 1.0,
            "player_height": 1.8,
            "seaplane_wingspan": float(SEAPLANE_WINGSPAN),
        },
        "validation_cameras": {
            key: {
                "location_m": list(value["loc"]),
                "rotation_deg": list(value["rot"]),
                "lens_mm": value["lens"],
                "sensor_width_mm": 36.0,
                "resolution": list(value["res"]),
                "reference": value["ref"],
            }
            for key, value in CAMERAS.items()
        },
        "runtime_exclusions": [
            "Island_T3.blend", "t3_variant_params", "T4 foreground forest",
            "camera visibility overrides", "camera-specific material gains",
            "NOEXPORT scale/aircraft reference proxies", "preview water",
        ],
        "camera_specific_content": False,
        "source_hashes": {},
        "artifact_hashes": {},
        "export_seconds": round(time.time() - start, 2),
    }
    write_json(ARTIFACT / "manifest.partial.json", manifest)
    print("RUNTIME_EXPORT_DONE", A.build_id, len(render_sectors), "sectors",
          render_triangle_count, "render triangles", flush=True)
    BC.save_blend(str(ROOT / "blender" / "Island_Export.blend"))


if __name__ == "__main__":
    main()
