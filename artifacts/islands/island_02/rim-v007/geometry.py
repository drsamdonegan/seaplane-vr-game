"""Unlinked mesh proof: retain a coplanar original-normal fan around the rim edit."""
from pathlib import Path
import hashlib
import json
import bpy
import bmesh
import numpy as np

ROOT = Path('C:/Users/User/Desktop/seaplane-vr-game')
OUT = ROOT/'artifacts/islands/island_02/rim-v007'
P = json.loads((OUT/'config.json').read_text())


def array(collection, key, width, dtype):
    a = np.empty(len(collection)*width, dtype)
    collection.foreach_get(key, a)
    return a.reshape(-1, width) if width > 1 else a


def smooth(a, b, x):
    t = np.clip((x-a)/(b-a), 0, 1)
    return t*t*(3-2*t)



def relief(x, y):
    sites=P['plates'];sx=np.array([s['x'] for s in sites]);sy=np.array([s['y'] for s in sites]);power=np.array([s['power'] for s in sites])
    heights=np.array([s['height'] for s in sites]);gx=np.array([s['slope_x'] for s in sites]);gy=np.array([s['slope_y'] for s in sites]);widths=np.array([s['joint_width'] for s in sites]);depths=np.array([s['joint_depth'] for s in sites])
    value=np.empty_like(x)
    for start in range(0,len(x),4096):
        stop=min(len(x),start+4096);xx=x[start:stop];yy=y[start:stop]
        wx=xx+.34*np.sin(yy*1.17+xx*.39)+.11*np.sin(xx*2.71-yy*1.86);wy=yy+.29*np.sin(xx*.91-yy*.46)+.09*np.cos(yy*2.33+xx*1.78)
        score=(wx[:,None]-sx)**2+(wy[:,None]-sy)**2-power
        ids=np.argpartition(score,1,axis=1)[:,:2];scores=np.take_along_axis(score,ids,axis=1);ids=np.take_along_axis(ids,np.argsort(scores,axis=1),axis=1);i=ids[:,0];j=ids[:,1]
        first=score[np.arange(len(xx)),i];second=score[np.arange(len(xx)),j]
        margin=(second-first)/(2*np.maximum(np.hypot(sx[i]-sx[j],sy[i]-sy[j]),.1))
        width=(widths[i]+widths[j])*.5;w=.5+.5*smooth(0,width,margin)
        top_i=heights[i]+gx[i]*(xx-sx[i])+gy[i]*(yy-sy[i]);top_j=heights[j]+gx[j]*(xx-sx[j])+gy[j]*(yy-sy[j])
        # Unequal, finite plate contacts: some joints shallow, some deeply weathered.
        joint_gain=np.where((np.minimum(i,j)*31+np.maximum(i,j)*13)%4==0,.22,1.)
        value[start:stop]=w*top_i+(1-w)*top_j-joint_gain*(depths[i]+depths[j])*.5*np.maximum(0,1-margin/width)**2
    path=ROOT/P['grain_source'];assert hashlib.sha256(path.read_bytes()).hexdigest()==P['grain_source_sha256']
    grain=np.load(path);a=grain['fine_radius_m'];scale=P['grain_scale'];width=np.ptp(grain['u_m'])*scale*.5;height=np.ptp(grain['z_m'])*scale*.5
    ix=np.floor(x/width).astype(int);iy=np.floor(y/height).astype(int);samples=np.zeros_like(x);weights=np.zeros_like(x)
    for dx in (0,1):
        for dy in (0,1):
            cx=ix+dx;cy=iy+dy;fx=(x-cx*width)/width;fy=(y-cy*height)/height;w=(1-abs(fx))*(1-abs(fy))
            code=np.mod(cx*15427+cy*31337,65521);px=(fx*np.where(code%2==0,1,-1)+1)*.5;py=(fy*np.where(code%3==0,-1,1)+1)*.5
            xx=np.clip(px*(a.shape[1]-1),0,a.shape[1]-1.00001);yy=np.clip(py*(a.shape[0]-1),0,a.shape[0]-1.00001);ii=xx.astype(int);jj=yy.astype(int);xx-=ii;yy-=jj
            sample=a[jj,ii]*(1-xx)*(1-yy)+a[jj,ii+1]*xx*(1-yy)+a[jj+1,ii]*(1-xx)*yy+a[jj+1,ii+1]*xx*yy
            samples+=w*sample;weights+=w
    return value+samples/np.maximum(weights,1e-8)*scale*P['grain_gain']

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
    grid = v0[:P['grid_columns']*P['grid_rows']].reshape(P['grid_columns'],P['grid_rows'],3).astype(float)
    ci=np.clip(np.floor(c).astype(int),0,P['grid_columns']-2); ri=np.clip(np.floor(r).astype(int),0,P['grid_rows']-2)
    u=np.clip(c-ci,0,1)[:,None]; t=np.clip(r-ri,0,1)[:,None]
    sample=(1-u)*(1-t)*grid[ci,ri]+u*(1-t)*grid[ci+1,ri]+(1-u)*t*grid[ci,ri+1]+u*t*grid[ci+1,ri+1]
    resample=(sample-coords)*(weight*movable)[:,None]
    offset = relief(coords[:, 0], coords[:, 1])
    delta = offset*weight*movable
    adjustment=resample.copy();adjustment[:,2]+=delta
    for v, dv in zip(bm.verts, adjustment):
        v.co=tuple(np.array(v.co)+dv)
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
                bilinear_reprojection_max_m=float(np.linalg.norm(resample,axis=1).max()), changed_vertices=int(np.count_nonzero(np.linalg.norm(adjustment,axis=1)>1e-8)), minimum_delta_m=float(delta.min()), maximum_delta_m=float(delta.max()),
                closed=closed, minimum_area_m2=area, outside_vertices_uv_materials_smoothing_exact=True,
                outside_normal_error=error, normal_limit=0.0002, normals_pass=error < 0.0002,
                uses_custom_normals=m.has_custom_normals, coplanar_collar=True)
