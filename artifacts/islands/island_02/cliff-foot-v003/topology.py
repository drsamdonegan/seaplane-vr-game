"""Unlinked mesh proof: retain a coplanar original-normal fan around the rim edit."""
from pathlib import Path
import hashlib
import json
import bpy
import bmesh
import numpy as np
import runpy

ROOT = Path('C:/Users/User/Desktop/seaplane-vr-game')
OUT = ROOT/'artifacts/islands/island_02/cliff-foot-v003'
P = json.loads((OUT/'config.json').read_text())['topology']


def array(collection, key, width, dtype):
    a = np.empty(len(collection)*width, dtype)
    collection.foreach_get(key, a)
    return a.reshape(-1, width) if width > 1 else a


def smooth(a, b, x):
    t = np.clip((x-a)/(b-a), 0, 1)
    return t*t*(3-2*t)



def guides(v):
    grid=v[:33640].reshape(145,232,3).astype(float)
    theta=np.unwrap(np.arctan2(-grid[:,132,1]-161.16,grid[:,132,0]))
    angles=np.arctan2(-v[:,1]-161.16,v[:,0]);angles+=2*np.pi*np.round((np.mean(theta)-angles)/(2*np.pi))
    c=np.interp(angles,theta,np.arange(145))
    ci=np.clip(np.floor(c).astype(int),0,143);u=c-ci
    heights=(1-u[:,None])*grid[ci,120:142,2]+u[:,None]*grid[ci+1,120:142,2]
    r=np.full(len(v),-1.)
    # Added hero-wall vertices keep height along the upper inner cliff; use its
    # monotone upper height guide, then restore exact indices for original grid.
    for row in range(120,132):
        lo=heights[:,row-120];hi=heights[:,row+1-120]
        inside=(v[:,2]>=lo-1e-6)&(v[:,2]<=hi+1e-6)&(hi>lo)
        r[inside]=row+np.clip((v[inside,2]-lo[inside])/(hi[inside]-lo[inside]),0,1)
    c[:33640]=np.repeat(np.arange(145),232);r[:33640]=np.tile(np.arange(232),145)
    return c,r


def shoulder_adjustment(coords,c,r,grid,sample):
    result=np.zeros_like(coords);ground=(r>=132)&(r<=135)
    ci=np.clip(np.floor(c).astype(int),0,143);u=c-ci
    for band in range(3):
        q=np.clip(r-132-band,0,1);mask=ground&(r>=132+band)&(r<=133+band)
        low=(1-u)*grid[ci,132+band,2]+u*grid[ci+1,132+band,2]
        high=(1-u)*grid[ci,133+band,2]+u*grid[ci+1,133+band,2]
        centre=np.interp(coords[:,0],P['control_x_m'],P['scarp_centres'][band])
        half=P['scarp_width']*.5
        strength=np.interp(coords[:,0],P['control_x_m'],P['scarp_strength_controls'])
        step=(1-strength)*q+strength*smooth(centre-half,centre+half,q)
        result[mask,2]=(low+(high-low)*step-sample[:,2])[mask]
    radial=coords[:,:2]-np.array([0.,-161.16]);radial/=np.maximum(np.linalg.norm(radial,axis=1)[:,None],1e-8)
    inner=-P['inner_lip_projection_m']*smooth(126,132,r)*(1-smooth(132,133,r))
    outer=P['outer_lip_projection_m']*smooth(134,135,r)*(1-smooth(135,141,r))
    result[:,:2]=radial*(inner+outer)[:,None]
    field_path=ROOT/P['weathering_source'];assert hashlib.sha256(field_path.read_bytes()).hexdigest()==P['weathering_source_sha256']
    field=runpy.run_path(str(field_path));field_p=field['P']
    field_p['plates']=[dict(s,joint_width=max(.48,s['joint_width']*1.4)) for s in field_p['plates']]
    weather=field['relief'](coords[:,0],coords[:,1])*P['weathering_gain']
    to_top=smooth(130,132,r);to_outer=1-smooth(135,138,r)
    result[:,2]+=weather*to_top*to_outer
    result[:,:2]+=radial*(weather*((1-to_top)*smooth(126,129,r)+smooth(135,138,r)*(1-smooth(138,141,r)))*.6)[:,None]
    return result


def modify(m, cuts):
    assert not m.has_custom_normals
    v0 = array(m.vertices, 'co', 3, np.float32)
    f0 = array(m.loops, 'vertex_index', 1, np.int32).reshape(-1, 3)
    n0 = array(m.corner_normals, 'vector', 3, np.float32).reshape(-1, 3, 3)
    uv0 = {u.name: array(u.data, 'uv', 2, np.float32).reshape(-1, 3, 2) for u in m.uv_layers}
    mats0 = array(m.polygons, 'material_index', 1, np.int32)
    smooth0 = array(m.polygons, 'use_smooth', 1, np.bool_)
    vc,vr=guides(v0)
    col=vc[f0];row=vr[f0]
    selected=((col.min(1)>=P['first_column'])&(col.max(1)<=P['last_column'])
              &(row.min(1)>=P['first_row'])&(row.max(1)<=P['last_row']))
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
        v[cl] = vc[v.index]
        v[rl] = vr[v.index]
    for f in bm.faces:
        f[fl] = f.index
    edges = [e for e in bm.edges if len(e.link_faces) == 2
             and all(f.index in chosen for f in e.link_faces)
             and not any(v.index in outside_set for f in e.link_faces for v in f.verts) and e.calc_length() > P['edge_minimum_m']
             and all(P['first_row'] <= v[rl] <= P['last_row'] for v in e.verts)]
    long_edges=[e for e in edges if e.calc_length()>P['long_edge_minimum_m']]
    bmesh.ops.subdivide_edges(bm,edges=long_edges,cuts=P['long_edge_cuts'],use_grid_fill=True)
    edges=[e for e in bm.edges if len(e.link_faces)==2 and all(f[fl] in chosen for f in e.link_faces)
           and not any(v.index in outside_set for f in e.link_faces for v in f.verts)
           and e.calc_length()>P['edge_minimum_m'] and min(v.co.z for v in e.verts)>1.8]
    edge_count = len(edges)
    bmesh.ops.subdivide_edges(bm, edges=edges, cuts=cuts, use_grid_fill=True)
    # Establish triangles on the original coplanar faces before deformation.
    # Triangulating the subsequently warped polygons can reverse internal edge winding.
    bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)!=3])
    assert all(e.is_manifold and e.is_contiguous for e in bm.edges)
    bm.verts.index_update()
    subdivision_closed=all(e.is_manifold and e.is_contiguous for e in bm.edges)
    subdivision_bad_edges=sum(not(e.is_manifold and e.is_contiguous) for e in bm.edges)
    subdivision_area=min(f.calc_area() for f in bm.faces)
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
    resample=(sample-coords)*(weight*movable*((r>=132)&(r<=135)))[:,None]
    form=shoulder_adjustment(coords,c,r,grid,sample)
    adjustment=resample+form*(weight*movable)[:,None]
    delta=adjustment[:,2]
    for v, dv in zip(bm.verts, adjustment):
        v.co=tuple(np.array(v.co)+dv)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) != 3])
    bm.normal_update()
    origins = np.array([f[fl] for f in bm.faces], np.int32)
    closed = all(e.is_manifold and e.is_contiguous for e in bm.edges)
    area = min(f.calc_area() for f in bm.faces)
    if not(closed and area>1e-10):
        bad=[f for f in bm.faces if f.calc_area()<=1e-10]
        diagnostic=dict(result='LOCAL_FOOT_TOPOLOGY_FAILURE',closed=closed,minimum_area=area,subdivision_closed=subdivision_closed,subdivision_bad_edges=subdivision_bad_edges,subdivision_minimum_area=subdivision_area,bad_edges=sum(not(e.is_manifold and e.is_contiguous) for e in bm.edges),zero_area_faces=len(bad),examples=[dict(origin=f[fl],vertices=[dict(index=v.index,co=list(v.co),c=v[cl],r=v[rl]) for v in f.verts]) for f in bad[:20]])
        (OUT/'topology-failure.json').write_text(json.dumps(diagnostic,indent=2)+'\n')
        bm.free()
        raise AssertionError(diagnostic)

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
    return dict(selected_original_triangles=len(chosen), expanded_rows=[P['first_row'],P['last_row']], radial_adjustment_max_m=float(np.linalg.norm(adjustment[:,:2],axis=1).max()), cuts=cuts, triangles=len(m.polygons), original_triangles=len(f0), split_edges=edge_count,
                bilinear_reprojection_max_m=float(np.linalg.norm(resample,axis=1).max()), changed_vertices=int(np.count_nonzero(np.linalg.norm(adjustment,axis=1)>1e-8)), minimum_delta_m=float(delta.min()), maximum_delta_m=float(delta.max()),
                closed=closed, minimum_area_m2=area, outside_vertices_uv_materials_smoothing_exact=True,
                outside_normal_error=error, normal_limit=0.0002, normals_pass=error < 0.0002,
                uses_custom_normals=m.has_custom_normals, coplanar_collar=True)
