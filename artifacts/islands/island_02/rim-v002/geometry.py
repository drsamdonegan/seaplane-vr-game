"""Unlinked mesh proof: retain a coplanar original-normal fan around the rim edit."""
from pathlib import Path
import hashlib
import json
import bpy
import bmesh
import numpy as np

ROOT = Path('C:/Users/User/Desktop/seaplane-vr-game')
OUT = ROOT/'artifacts/islands/island_02/rim-v002'
P = json.loads((OUT/'config.json').read_text())


def array(collection, key, width, dtype):
    a = np.empty(len(collection)*width, dtype)
    collection.foreach_get(key, a)
    return a.reshape(-1, width) if width > 1 else a


def smooth(a, b, x):
    t = np.clip((x-a)/(b-a), 0, 1)
    return t*t*(3-2*t)


def modify(m, cuts):
    assert not m.has_custom_normals
    v0 = array(m.vertices, 'co', 3, np.float32)
    f0 = array(m.loops, 'vertex_index', 1, np.int32).reshape(-1, 3)
    n0 = array(m.corner_normals, 'vector', 3, np.float32).reshape(-1, 3, 3)
    uv0 = {u.name: array(u.data, 'uv', 2, np.float32).reshape(-1, 3, 2) for u in m.uv_layers}
    mats0 = array(m.polygons, 'material_index', 1, np.int32)
    smooth0 = array(m.polygons, 'use_smooth', 1, np.bool_)
    col = f0//P['grid_rows']
    row = f0%P['grid_rows']
    selected = ((f0.max(1) < P['grid_columns']*P['grid_rows'])
                & (col.min(1) >= P['first_column']) & (col.max(1) <= P['last_column'])
                & (row.min(1) >= P['first_row']) & (row.max(1) <= P['last_row'])
                & (col.max(1)-col.min(1) == 1))
    chosen = set(np.flatnonzero(selected).tolist())
    outside_ids = np.unique(f0[~selected])
    outside_set = set(outside_ids.tolist())
    bm = bmesh.new()
    bm.from_mesh(m)
    bm.verts.ensure_lookup_table()
    bm.faces.ensure_lookup_table()
    cl = bm.verts.layers.float.new('rim_c')
    rl = bm.verts.layers.float.new('rim_r')
    fl = bm.faces.layers.int.new('rim_origin')
    for v in bm.verts:
        v[cl] = v.index//P['grid_rows'] if v.index < 33640 else -1
        v[rl] = v.index%P['grid_rows'] if v.index < 33640 else -1
    for f in bm.faces:
        f[fl] = f.index
    edges = [e for e in bm.edges if len(e.link_faces) == 2
             and all(f.index in chosen for f in e.link_faces) and e.calc_length() > P['edge_minimum_m']]
    edge_count = len(edges)
    bmesh.ops.subdivide_edges(bm, edges=edges, cuts=cuts, use_grid_fill=True)
    bm.verts.index_update()
    coords = np.array([tuple(v.co) for v in bm.verts])
    assert np.array_equal(coords[:len(v0)].astype(np.float32), v0)
    c = np.array([v[cl] for v in bm.verts])
    r = np.array([v[rl] for v in bm.verts])
    active = {v for f in bm.faces if f[fl] in chosen for v in f.verts}
    # Every face touching an original protected vertex keeps its exact plane.
    frozen = {v for f in bm.faces if any(x.index in outside_set for x in f.verts) for v in f.verts}
    movable = np.array([v in active and v not in frozen for v in bm.verts])
    weight = (smooth(P['first_column'], P['first_column']+P['column_feather'], c)
              * (1-smooth(P['last_column']-P['column_feather'], P['last_column'], c))
              * smooth(P['first_row'], P['first_row']+P['row_feather'], r)
              * (1-smooth(P['last_row']-P['row_feather'], P['last_row'], r)))
    tilt = (coords[:, :2]-P['bedding_origin_blender_m']) @ np.array(P['bedding_tilt'])
    height = coords[:, 2]-tilt
    levels = np.array(P['bedding_levels_m'])
    idx = np.clip(np.searchsorted(levels, height, side='right')-1, 0, len(levels)-2)
    lo = levels[idx]
    width = levels[idx+1]-lo
    fraction = np.clip((height-lo)/width, 0, 1)
    terraces = lo+width*np.interp(fraction, P['profile_fraction'], P['profile_height'])
    offset = P['bedding_gain']*(terraces-height)
    for fault in P['fractures']:
        distance = abs(coords[:, 0]-fault['x_m']+fault['lean']*(coords[:, 1]-P['bedding_origin_blender_m'][1]))
        offset -= fault['depth_m']*np.maximum(0, 1-distance/fault['width_m'])
    delta = offset*weight*movable
    for v, dz in zip(bm.verts, delta):
        if dz:
            v.co.z += float(dz)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) != 3])
    bm.normal_update()
    origins = np.array([f[fl] for f in bm.faces], np.int32)
    closed = all(e.is_manifold and e.is_contiguous for e in bm.edges)
    area = min(f.calc_area() for f in bm.faces)
    assert closed and area > 1e-10
    bm.verts.layers.float.remove(cl)
    bm.verts.layers.float.remove(rl)
    bm.faces.layers.int.remove(fl)
    bm.to_mesh(m)
    bm.free()
    m.update()
    f = array(m.loops, 'vertex_index', 1, np.int32).reshape(-1, 3)
    outside = ~np.isin(origins, list(chosen))
    expected = f0[origins[outside]]
    assert int(outside.sum()) == len(f0)-len(chosen)
    assert np.array_equal(np.sort(f[outside], axis=1), np.sort(expected, axis=1))
    permutation = np.argmax(f[outside, None, :] == expected[:, :, None], axis=2)
    order = np.arange(len(m.loops)).reshape(-1, 3)
    order[outside] = np.take_along_axis(order[outside], permutation, axis=1)
    order = order.ravel()
    edges = array(m.loops, 'edge_index', 1, np.int32)
    uv = {u.name: array(u.data, 'uv', 2, np.float32) for u in m.uv_layers}
    m.loops.foreach_set('vertex_index', f.ravel()[order])
    m.loops.foreach_set('edge_index', edges[order])
    for layer in m.uv_layers:
        layer.data.foreach_set('uv', uv[layer.name][order].ravel())
    m.update()
    v = array(m.vertices, 'co', 3, np.float32)
    n = array(m.corner_normals, 'vector', 3, np.float32).reshape(-1, 3, 3)
    assert np.array_equal(v[outside_ids], v0[outside_ids])
    for layer in m.uv_layers:
        actual = array(layer.data, 'uv', 2, np.float32).reshape(-1, 3, 2)
        assert np.array_equal(actual[outside], uv0[layer.name][origins[outside]])
    assert np.array_equal(array(m.polygons, 'material_index', 1, np.int32)[outside], mats0[origins[outside]])
    assert np.array_equal(array(m.polygons, 'use_smooth', 1, np.bool_)[outside], smooth0[origins[outside]])
    error = float(np.max(np.abs(n[outside]-n0[origins[outside]])))
    return dict(cuts=cuts, triangles=len(m.polygons), original_triangles=len(f0), split_edges=edge_count,
                changed_vertices=int(np.count_nonzero(delta)), minimum_delta_m=float(delta.min()),
                closed=closed, minimum_area_m2=area, outside_vertices_uv_materials_smoothing_exact=True,
                outside_normal_error=error, normal_limit=0.0002, normals_pass=error < 0.0002,
                uses_custom_normals=m.has_custom_normals, coplanar_collar=True)

