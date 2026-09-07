"""Blender MCP: taper exposed scan boundaries into current EF7 backing, source only."""
from pathlib import Path
import hashlib
import heapq
import json
import os

import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[2]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def array_hash(array):
    return hashlib.sha256(np.ascontiguousarray(array).tobytes()).hexdigest()


def arrays(mesh):
    mesh.calc_loop_triangles()
    xyz = np.empty((len(mesh.vertices), 3), dtype=np.float32)
    mesh.vertices.foreach_get('co', xyz.ravel())
    faces = np.asarray([tuple(t.vertices) for t in mesh.loop_triangles], dtype=np.int32)
    uvs = np.empty((len(mesh.uv_layers.active.data), 2), dtype=np.float32)
    mesh.uv_layers.active.data.foreach_get('uv', uvs.ravel())
    return xyz, faces, uvs


def edge_distances(xyz, faces, cap):
    raw = np.sort(np.concatenate([faces[:, [0, 1]], faces[:, [1, 2]], faces[:, [2, 0]]]), axis=1)
    edges, counts = np.unique(raw, axis=0, return_counts=True)
    assert not np.any(counts > 2), 'Non-manifold scan edge'
    boundary = np.unique(edges[counts == 1])
    graph = [[] for _ in xyz]
    lengths = np.linalg.norm(xyz[edges[:, 0]].astype(float) - xyz[edges[:, 1]], axis=1)
    for (a, b), length in zip(edges, lengths):
        graph[a].append((int(b), float(length)))
        graph[b].append((int(a), float(length)))
    distance = np.full(len(xyz), np.inf)
    distance[boundary] = 0
    queue = [(0., int(i)) for i in boundary]
    heapq.heapify(queue)
    while queue:
        d, i = heapq.heappop(queue)
        if d != distance[i]:
            continue
        for j, length in graph[i]:
            candidate = d + length
            if candidate < cap and candidate < distance[j]:
                distance[j] = candidate
                heapq.heappush(queue, (candidate, j))
    return boundary, distance


def main():
    p = json.loads((ROOT / 'scripts/game/environment_cliff_integration.json').read_text(encoding='utf-8'))
    assert p['status'] == 'SOURCE_PREPARATION_FOR_FINAL_EF3_CYCLE', 'Rejected source taper is retained for diagnosis; do not rerun it unchanged'
    source = ROOT / p['source_blend']
    out = ROOT / p['source_directory']
    assert not out.exists(), 'Preserve previous source candidate'
    assert sha(source) == p['source_sha256']
    assert Path(bpy.data.filepath) == source and not bpy.data.is_dirty, 'Current inspected EF7 source required'
    backing = sorted((o for o in bpy.data.objects if o.name.startswith('SM_NAV_InteriorCliff_') and '_LOD' not in o.name), key=lambda o: o.name)
    scans = sorted((o for o in bpy.data.objects if o.name.startswith('SM_ScannedLagoon_')), key=lambda o: o.name)
    assert len(backing) == 5 and len(scans) == 3
    v, f = [], []
    for obj in backing:
        obj.data.calc_loop_triangles()
        base = len(v)
        v.extend(obj.matrix_world @ vertex.co for vertex in obj.data.vertices)
        f.extend(tuple(base + i for i in t.vertices) for t in obj.data.loop_triangles)
    tree = BVHTree.FromPolygons(v, f, all_triangles=True)
    rows, prepared = [], []
    for obj in scans:
        assert np.array_equal(np.asarray(obj.matrix_world), np.eye(4))
        mesh = obj.data
        assert not mesh.has_custom_normals and all(poly.use_smooth for poly in mesh.polygons)
        xyz, faces, uvs = arrays(mesh)
        boundary, distance = edge_distances(xyz, faces, p['edge_taper_geodesic_m'])
        changed = xyz.copy()
        active = np.flatnonzero(np.isfinite(distance))
        for index in active:
            point = xyz[index].astype(float)
            origin = np.asarray([*p['center_m'], point[2]])
            delta = point - origin
            radius = np.linalg.norm(delta)
            direction = delta / radius
            hit, normal, face, ray_distance = tree.ray_cast(Vector(origin), Vector(direction), 500)
            assert hit is not None, f'Backing miss at {obj.name}:{index}'
            t = distance[index] / p['edge_taper_geodesic_m']
            weight = 1 - t * t * (3 - 2 * t)
            shift = max(0., ray_distance - radius + p['boundary_inset_m']) * weight
            changed[index] = point + direction * shift
        movement = np.linalg.norm(changed.astype(float) - xyz, axis=1)
        assert movement.max() <= p['maximum_source_shift_m']
        assert np.array_equal(changed[:, 2], xyz[:, 2]) and changed[:, 2].min() >= p['minimum_height_m']
        assert np.array_equal(changed[~np.isfinite(distance)], xyz[~np.isfinite(distance)])
        old_tri, new_tri = xyz[faces].astype(float), changed[faces].astype(float)
        def normal(tri):
            return np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
        old_n, new_n = normal(old_tri), normal(new_tri)
        old_area, new_area = np.linalg.norm(old_n, axis=1), np.linalg.norm(new_n, axis=1)
        assert not np.any((new_area < 1e-10) & (old_area >= 1e-10)), 'New degenerate triangle'
        # Radial deformation must retain local orientation relative to the source.
        assert np.all(np.einsum('ij,ij->i', old_n, new_n) > 0), 'Triangle turned over'
        # Conservative source triangle boxes against the documented added-only departure prism.
        native_tri = new_tri * [100, -100, 100]
        low = np.asarray([-1750, -13524.336, 0])
        high = np.asarray([1750, 76975.665, 2000])
        overlaps = np.all(native_tri.max(1) >= low, axis=1) & np.all(native_tri.min(1) <= high, axis=1)
        assert not np.any(overlaps), 'Candidate reaches the departure prism'
        mesh.vertices.foreach_set('co', changed.ravel())
        mesh.update()
        got, got_faces, got_uvs = arrays(mesh)
        assert np.array_equal(got, changed) and np.array_equal(got_faces, faces) and np.array_equal(got_uvs, uvs)
        boundary_gaps = []
        for index in boundary:
            point = changed[index].astype(float)
            origin = np.asarray([*p['center_m'], point[2]])
            delta = point - origin
            radius = np.linalg.norm(delta)
            hit, normal_hit, face, ray_distance = tree.ray_cast(Vector(origin), Vector(delta / radius), 500)
            assert hit is not None
            boundary_gaps.append(ray_distance - radius)
        assert max(boundary_gaps) < -.039, 'Exposed boundary remains'
        row = {'name': obj.name, 'vertices': len(xyz), 'triangles': len(faces), 'boundary_vertices': len(boundary), 'moved_vertices': int(np.count_nonzero(movement)), 'untouched_interior_vertices': int(np.count_nonzero(~np.isfinite(distance))), 'max_shift_m': float(movement.max()), 'boundary_gap_m': [min(boundary_gaps), max(boundary_gaps)], 'bounds_unreal_cm': [(changed * [100, -100, 100]).min(0).tolist(), (changed * [100, -100, 100]).max(0).tolist()], 'vertices_sha256': array_hash(changed), 'triangles_sha256': array_hash(faces), 'uvs_sha256': array_hash(uvs), 'new_degenerate_triangles': 0, 'source_orientation_reversals': 0, 'departure_prism_triangle_box_overlaps': 0}
        rows.append(row)
        prepared.append((obj.name, changed, faces))
    # Validation completes before publishing any authored file.
    out.mkdir(parents=True)
    for obj in list(bpy.data.objects):
        if obj not in scans:
            bpy.data.objects.remove(obj, do_unlink=True)
    for obj in scans:
        obj.data.name = obj.name
    bpy.context.scene.unit_settings.system = 'METRIC'
    bpy.context.scene.unit_settings.scale_length = 1
    blend = out / 'CliffIntegration.blend'
    assert 'FINISHED' in bpy.ops.wm.save_as_mainfile(filepath=str(blend))
    for name, changed, faces in prepared:
        np.savez_compressed(out / (name + '.npz'), verts=changed, faces=faces)
    for obj in scans:
        bpy.ops.object.select_all(action='DESELECT')
        obj.select_set(True)
        bpy.context.view_layer.objects.active = obj
        xyz, faces, uvs = arrays(obj.data)
        obj.data.vertices.foreach_set('co', (xyz * 100).ravel())
        obj.data.update()
        obj.matrix_world = Matrix.Identity(4)
        bpy.context.scene.unit_settings.scale_length = .01
        assert 'FINISHED' in bpy.ops.export_scene.fbx(filepath=str(out / (obj.name + '.fbx')), use_selection=True, object_types={'MESH'}, global_scale=1, apply_unit_scale=True, apply_scale_options='FBX_SCALE_UNITS', use_mesh_modifiers=False, mesh_smooth_type='FACE', use_tspace=True, add_leaf_bones=False, bake_anim=False, axis_forward='X', axis_up='Z', use_space_transform=False, bake_space_transform=False, path_mode='STRIP', embed_textures=False)
        obj.data.vertices.foreach_set('co', xyz.ravel())
        obj.data.update()
    bpy.ops.wm.open_mainfile(filepath=str(blend), use_scripts=False, load_ui=False)
    for row in rows:
        xyz, faces, uvs = arrays(bpy.data.objects[row['name']].data)
        assert array_hash(xyz) == row['vertices_sha256'] and array_hash(faces) == row['triangles_sha256'] and array_hash(uvs) == row['uvs_sha256']
    assert not bpy.data.is_dirty and sha(source) == p['source_sha256']
    report = {'result': 'CLIFF_JOIN_SOURCE_SAVED', 'pid': os.getpid(), 'parameters': p, 'rows': rows, 'source_sha256': sha(source), 'files': {f.name: sha(f) for f in out.iterdir() if f.is_file()}, 'native_imported': False, 'visually_reviewed': False}
    (out / 'manifest.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
    return report
