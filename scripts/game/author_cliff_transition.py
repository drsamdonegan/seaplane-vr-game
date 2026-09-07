"""Blender MCP: extend open scan boundaries behind the current backing without moving scans."""
from pathlib import Path
import hashlib
import json
import os

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[2]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def digest(array):
    return hashlib.sha256(np.ascontiguousarray(array).tobytes()).hexdigest()


def arrays(mesh):
    assert all(len(p.vertices) == 3 for p in mesh.polygons)
    xyz = np.empty((len(mesh.vertices), 3), dtype=np.float32)
    mesh.vertices.foreach_get('co', xyz.ravel())
    faces = np.asarray([tuple(p.vertices) for p in mesh.polygons], dtype=np.int32)
    uv = np.empty((len(mesh.loops), 2), dtype=np.float32)
    mesh.uv_layers.active.data.foreach_get('uv', uv.ravel())
    normals = np.asarray([tuple(n.vector) for n in mesh.corner_normals], dtype=np.float32)
    return xyz, faces, uv, normals


def main():
    p = json.loads((ROOT / 'scripts/game/environment_cliff_transition.json').read_text(encoding='utf-8'))
    assert p['status'] == 'SOURCE_PREPARATION_FOR_FINAL_EF3_CYCLE'
    source, out = ROOT / p['source_blend'], ROOT / p['source_directory']
    assert not out.exists() and sha(source) == p['source_sha256']
    assert Path(bpy.data.filepath) == source and not bpy.data.is_dirty
    backing = sorted((o for o in bpy.data.objects if o.name.startswith('SM_NAV_InteriorCliff_') and '_LOD' not in o.name), key=lambda o: o.name)
    scans = sorted((o for o in bpy.data.objects if o.name.startswith('SM_ScannedLagoon_')), key=lambda o: o.name)
    assert len(backing) == 5 and len(scans) == 3
    vertices, polygons = [], []
    for obj in backing:
        obj.data.calc_loop_triangles()
        base = len(vertices)
        vertices.extend(obj.matrix_world @ v.co for v in obj.data.vertices)
        polygons.extend(tuple(base + i for i in t.vertices) for t in obj.data.loop_triangles)
    bvh = BVHTree.FromPolygons(vertices, polygons, all_triangles=True)
    prepared, rows = [], []
    for obj in scans:
        assert np.array_equal(np.asarray(obj.matrix_world), np.eye(4))
        mesh = obj.data
        xyz, faces, uv, normals = arrays(mesh)
        assert len(mesh.materials) == 1 and all(poly.material_index == 0 for poly in mesh.polygons)
        directed = np.concatenate([faces[:, [0, 1]], faces[:, [1, 2]], faces[:, [2, 0]]])
        canonical, inverse, counts = np.unique(np.sort(directed, axis=1), axis=0, return_inverse=True, return_counts=True)
        assert not np.any(counts > 2)
        selected = np.flatnonzero(counts[inverse] == 1)
        boundary = np.unique(directed[selected])
        target, target_index, extensions = {}, {}, {}
        new_xyz = xyz.tolist()
        for index in boundary:
            point = xyz[index].astype(float)
            origin = np.asarray([*p['center_m'], point[2]])
            delta = point - origin
            distance = float(np.linalg.norm(delta))
            direction = delta / distance
            hit, normal, face, ray_distance = bvh.ray_cast(Vector(origin), Vector(direction), 500)
            assert hit is not None
            length = max(0., ray_distance - distance + p['boundary_inset_m'])
            assert length <= p['maximum_extension_m']
            extensions[int(index)] = length
            target[int(index)] = (point + direction * length).astype(np.float32)
            if length > 0:
                target_index[int(index)] = len(new_xyz)
                new_xyz.append(target[int(index)].tolist())
            else:
                target_index[int(index)] = int(index)
        added_faces, added_uv = [], []
        for edge_index in selected:
            a, b = map(int, directed[edge_index])
            ai, bi = target_index[a], target_index[b]
            if ai == a and bi == b:
                continue
            polygon_index = int(edge_index % len(faces))
            corner_a = int(np.flatnonzero(faces[polygon_index] == a)[0])
            corner_b = int(np.flatnonzero(faces[polygon_index] == b)[0])
            corner_c = 3 - corner_a - corner_b
            c = int(faces[polygon_index, corner_c])
            uva, uvb, uvc = uv.reshape(-1, 3, 2)[polygon_index, [corner_a, corner_b, corner_c]].astype(float)
            tangent = xyz[b].astype(float) - xyz[a]
            length = np.linalg.norm(tangent)
            tangent /= length
            c_delta = xyz[c].astype(float) - xyz[a]
            c_along = np.dot(c_delta, tangent)
            c_height = np.linalg.norm(c_delta - tangent * c_along)
            assert c_height > 1e-9
            across_uv = uvc - (uva + (uvb - uva) * c_along / length)
            def unfolded_uv(index):
                delta = target[index].astype(float) - xyz[a]
                along = np.dot(delta, tangent)
                height = np.linalg.norm(delta - tangent * along)
                return uva + (uvb - uva) * along / length - across_uv * height / c_height
            uvt_a, uvt_b = unfolded_uv(a), unfolded_uv(b)
            # Opposite winding along the original open edge closes the surface.
            if ai != a:
                added_faces.append((b, a, ai))
                added_uv.extend((uvb, uva, uvt_a))
            if bi != b:
                added_faces.append((b, ai, bi))
                added_uv.extend((uvb, uvt_a if ai != a else uva, uvt_b))
        got_xyz = np.asarray(new_xyz, dtype=np.float32)
        extra = np.asarray(added_faces, dtype=np.int32)
        assert len(extra) <= len(faces) * p['maximum_additional_triangle_fraction']
        tri = got_xyz[extra].astype(float)
        n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
        areas = np.linalg.norm(n, axis=1)
        assert np.all(areas > 1e-10), 'New degenerate transition face'
        n /= areas[:, None]
        got_faces = np.concatenate([faces, extra])
        got_uv = np.concatenate([uv, np.asarray(added_uv, dtype=np.float32)])
        got_normals = np.concatenate([normals, np.repeat(n, 3, axis=0).astype(np.float32)])
        native = tri * [100, -100, 100]
        low, high = np.asarray([-1750, -13524.336, 0]), np.asarray([1750, 76975.665, 2000])
        assert not np.any(np.all(native.max(1) >= low, axis=1) & np.all(native.min(1) <= high, axis=1))
        assert got_xyz[:, 2].min() >= p['minimum_height_m'] and np.isfinite(got_uv).all()
        # All original arrays are literal prefixes, before any Blender reconstruction.
        assert np.array_equal(got_xyz[:len(xyz)], xyz) and np.array_equal(got_faces[:len(faces)], faces)
        rebuilt = bpy.data.meshes.new(obj.name + '_Transition')
        rebuilt.from_pydata(got_xyz.tolist(), [], got_faces.tolist())
        rebuilt.materials.append(mesh.materials[0])
        layer = rebuilt.uv_layers.new(name=mesh.uv_layers.active.name)
        layer.data.foreach_set('uv', got_uv.ravel())
        for i, poly in enumerate(rebuilt.polygons):
            poly.use_smooth = mesh.polygons[i].use_smooth if i < len(faces) else False
        attr = rebuilt.attributes.new('custom_normal', 'FLOAT_VECTOR', 'CORNER')
        attr.data.foreach_set('vector', got_normals.ravel())
        rebuilt.update()
        read_xyz, read_faces, read_uv, read_normals = arrays(rebuilt)
        assert np.array_equal(read_xyz, got_xyz) and np.array_equal(read_faces, got_faces) and np.array_equal(read_uv, got_uv)
        assert np.max(np.abs(read_normals - got_normals)) < 2e-6
        assert np.array_equal(read_normals[:len(normals)], normals), 'Original scan shading changed'
        row = {'name': obj.name, 'original_vertices': len(xyz), 'vertices': len(got_xyz), 'original_triangles': len(faces), 'triangles': len(got_faces), 'added_triangles': len(extra), 'boundary_vertices': len(boundary), 'extended_vertices': len(new_xyz) - len(xyz), 'max_extension_m': max(extensions.values()), 'original_geometry_uv_normals_exact': True, 'min_added_triangle_area_m2': float(areas.min() * .5), 'new_degenerates': 0, 'departure_prism_triangle_box_overlaps': 0, 'bounds_unreal_cm': [(got_xyz * [100, -100, 100]).min(0).tolist(), (got_xyz * [100, -100, 100]).max(0).tolist()], 'vertices_sha256': digest(read_xyz), 'triangles_sha256': digest(read_faces), 'uvs_sha256': digest(read_uv), 'normals_sha256': digest(read_normals)}
        prepared.append((obj, rebuilt))
        rows.append(row)
    # Publish a separate source only after every section passes.
    out.mkdir(parents=True)
    for obj in list(bpy.data.objects):
        if obj not in scans:
            bpy.data.objects.remove(obj, do_unlink=True)
    for obj, mesh in prepared:
        old_mesh = obj.data
        obj.data = mesh
        if old_mesh.users == 0:
            bpy.data.meshes.remove(old_mesh)
        mesh.name = obj.name
    bpy.context.scene.unit_settings.system = 'METRIC'
    bpy.context.scene.unit_settings.scale_length = 1
    blend = out / 'CliffTransition.blend'
    assert 'FINISHED' in bpy.ops.wm.save_as_mainfile(filepath=str(blend))
    for obj in scans:
        xyz, faces, uv, normals = arrays(obj.data)
        np.savez_compressed(out / (obj.name + '.npz'), verts=xyz, faces=faces)
        bpy.ops.object.select_all(action='DESELECT')
        obj.select_set(True)
        bpy.context.view_layer.objects.active = obj
        obj.data.vertices.foreach_set('co', (xyz * 100).ravel())
        obj.data.update()
        bpy.context.scene.unit_settings.scale_length = .01
        assert 'FINISHED' in bpy.ops.export_scene.fbx(filepath=str(out / (obj.name + '.fbx')), use_selection=True, object_types={'MESH'}, global_scale=1, apply_unit_scale=True, apply_scale_options='FBX_SCALE_UNITS', use_mesh_modifiers=False, mesh_smooth_type='FACE', use_tspace=True, add_leaf_bones=False, bake_anim=False, axis_forward='X', axis_up='Z', use_space_transform=False, bake_space_transform=False, path_mode='STRIP', embed_textures=False)
        obj.data.vertices.foreach_set('co', xyz.ravel())
        obj.data.update()
    bpy.ops.wm.open_mainfile(filepath=str(blend), use_scripts=False, load_ui=False)
    for row in rows:
        xyz, faces, uv, normals = arrays(bpy.data.objects[row['name']].data)
        for key, value in [('vertices', xyz), ('triangles', faces), ('uvs', uv), ('normals', normals)]:
            assert digest(value) == row[key + '_sha256']
    assert not bpy.data.is_dirty and sha(source) == p['source_sha256']
    report = {'result': 'CLIFF_TRANSITION_SOURCE_SAVED', 'pid': os.getpid(), 'parameters': p, 'rows': rows, 'files': {f.name: sha(f) for f in out.iterdir() if f.is_file()}, 'native_imported': False, 'visually_reviewed': False}
    (out / 'manifest.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
    return report
