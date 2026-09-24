"""Study lower-cliff tangential fairing before extending the layered field.

Runs through Blender MCP. A closed welded pair is processed together; the saved
parent is never overwritten. All three coordinate changes are reported explicitly.
"""
from pathlib import Path
import bpy, numpy as np, json, runpy, hashlib, os, time

H=Path(__file__).parent;S=H.with_name('cliff-cage-v059');SOURCE=S/'DriftwoodCove_CliffCage.blend'
def write(n,x):(H/n).write_text(json.dumps(x,indent=2)+'\n')
def ramp(t):
    t=np.clip(t,0,1);return t*t*(3-2*t)
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def run(prefix='unfold',iterations=160):
    started=time.monotonic();assert Path(bpy.data.filepath).resolve()==SOURCE.resolve() and not bpy.data.is_dirty
    assert sha(SOURCE)=='eb6f0024130da0eb5326f9ad65365e8770a1aabdc308fd5462b406bf40b81965'
    assert not (H/(prefix+'-geometry.json')).exists()
    names=['SM_Island02_Sector_04','SM_Island02_Sector_05'];points=[];parent_points=[];faces=[];counts=[];external=[];offset=0
    closure=runpy.run_path(str(H.with_name('cliff-cage-v053')/'shared-closure.py'))
    for si,name in enumerate(names):
        d=np.load(S/(name+'.npz'));u,inv=np.unique(d['triangles'],return_inverse=True)
        points.append(d['blender_vertices_m'][u]);parent_points.append(d['broad59_reference_vertices'][u])
        faces.append(inv.reshape(-1,3)+offset);offset+=len(u);counts.append(len(d['triangles']))
        external.append(closure['masks'](name,d['before_triangles'])[si][d['parent_faces']])
    reference,first,inv=np.unique(np.concatenate(points),axis=0,return_index=True,return_inverse=True)
    parent=np.concatenate(parent_points)[first]
    assert np.array_equal(parent[inv],np.concatenate(parent_points))
    f=inv[np.concatenate(faces)].astype(np.int32);v=reference.astype(float);ext=np.concatenate(external);cap=np.unique(f[ext])
    y=-v[:,1];z=v[:,2]
    support=ramp((y-167)/5)*ramp((217-y)/5)*ramp((z-.85)/2.15)*ramp((18-z)/5)
    support[v[:,0]>=65]=0
    capfront=v[cap][v[cap,0]<65];ed=np.full(len(v),np.inf)
    for p in np.unique(capfront[:,1:],axis=0):ed=np.minimum(ed,np.hypot(v[:,1]-p[0],z-p[1]))
    support*=ramp(ed/3);support[cap]=0
    roots=json.loads((H.with_name('canopy-v026')/'manifest.json').read_text())['placements'];rd=np.full(len(v),np.inf)
    for row in roots:
        ry=row['location_m'][1];rz=row['ground_z_m']
        if 161<=ry<=223 and -5<=rz<=24:rd=np.minimum(rd,np.hypot(y-ry,z-rz))
    support*=ramp((rd-2.5)/3.5)
    # Preserve the vertices of inherited precision slivers during fairing.
    xyz=v[f];a=np.linalg.norm(np.cross(xyz[:,1]-xyz[:,0],xyz[:,2]-xyz[:,0]),axis=1)*.5
    sliver_ids=np.unique(f[a<1e-7]);support[sliver_ids]=0
    edges=np.unique(np.sort(np.r_[f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]],axis=1),axis=0)
    ids=np.flatnonzero(support>0);edges=edges[(support[edges]>0).any(1)]
    dst=np.r_[edges[:,0],edges[:,1]];src=np.r_[edges[:,1],edges[:,0]]
    degree=np.bincount(dst,minlength=len(v));history=[]
    for iteration in range(iterations):
        average=np.c_[np.bincount(dst,weights=v[src,1],minlength=len(v)),np.bincount(dst,weights=v[src,2],minlength=len(v))]/np.maximum(degree[:,None],1)
        delta=(average[ids]-v[ids,1:])*.5*support[ids,None]
        v[ids,1:]+=delta
        displacement=v[ids,1:]-reference[ids,1:];length=np.linalg.norm(displacement,axis=1)
        v[ids,1:]=reference[ids,1:]+displacement*np.minimum(1,.35/np.maximum(length,1e-12))[:,None]
        if iteration%40==0 or iteration==iterations-1:
            history.append(dict(iteration=iteration+1,maximum_step_m=float(np.linalg.norm(delta,axis=1).max()),maximum_yz_delta_m=float(length.max())))
            write(prefix+'-progress.json',dict(pid=os.getpid(),stage='tangential_fairing',history=history,elapsed=time.monotonic()-started))
    # Evaluate the successful58 layered target from its immediate57 coordinates,
    # now using the relaxed Y/Z. This avoids applying compression twice to59.
    field=runpy.run_path(str(H.with_name('cliff-cage-v058')/'layered-field.py'))['evaluator']()
    target_ref=parent.copy();target_ref[:,1:]=v[:,1:].astype(np.float32);target=field(target_ref)
    lower_weight=ramp((reference[:,2]-.85)/2.15)*ramp((18-reference[:,2])/5)
    lower_weight[support<=0]=0
    v[:,0]=reference[:,0]+lower_weight*(target[:,0]-reference[:,0])
    v=v.astype(np.float32)
    assert np.array_equal(v[cap],reference[cap]) and np.array_equal(v[reference[:,2]<=.85],reference[reference[:,2]<=.85])
    assert np.array_equal(v[support<=0],reference[support<=0])
    np.savez_compressed(H/(prefix+'-union.npz'),vertices=v,reference_vertices=reference,triangles=f,source_faces=np.arange(len(f),dtype=np.int32),source_barycentric=np.broadcast_to(np.eye(3,dtype=np.float32),(len(f),3,3)),support=support)
    records=[];boundaries=[];start=0
    for name,count in zip(names,counts):
        sf=f[start:start+count];u,ii=np.unique(sf,return_inverse=True);sv=v[u];sr=reference[u];sf=ii.reshape(-1,3);ring=closure['ring'](sf)
        boundaries.append({tuple(sorted((sv[a].tobytes(),sv[b].tobytes()))) for a,b in zip(ring,np.roll(ring,-1))})
        areas=[]
        for coords in [sv,sv*np.array([100,-100,100],np.float32)]:
            p=coords[sf].astype(float);areas.append(np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1)*.5)
        np.savez_compressed(H/(prefix+'-'+name+'.npz'),vertices=sv,reference_vertices=sr,triangles=sf,source_faces=np.arange(count,dtype=np.int32),source_barycentric=np.broadcast_to(np.eye(3,dtype=np.float32),(count,3,3)),shared_boundary_vertex_ids=ring)
        records.append(dict(name=name,vertices=len(sv),triangles=count,minimum_area_m2=float(areas[0].min()),minimum_cm_area=float(areas[1].min()),bad_source_faces=np.flatnonzero(areas[0]<=1e-10).tolist(),collapsed_native_faces=np.flatnonzero(areas[1]<=0).tolist(),shared_boundary=len(ring),maximum_delta_xyz_m=np.max(abs(sv-sr),axis=0).tolist(),changed_vertices=int(np.any(sv!=sr,axis=1).sum())))
        start+=count
    assert boundaries[0]==boundaries[1]
    topo=runpy.run_path(str(H.with_name('cliff-cage-v055')/'grid-study-v2.py'))['topology'](f)
    assert not topo['not_two'] and not topo['bad_winding']
    write(prefix+'-progress.json',dict(pid=os.getpid(),stage='intersection_screen',records=records,history=history,elapsed=time.monotonic()-started))
    hits,tested=runpy.run_path(str(H.with_name('cliff-cage-v052')/'collision-refine.py'))['screen'](v,f)
    good=not hits and all(not r['bad_source_faces'] and not r['collapsed_native_faces'] for r in records)
    result=dict(result='UNFOLD60_GEOMETRY_PASS' if good else 'UNFOLD60_GEOMETRY_REJECTED',source_sha256=sha(SOURCE),records=records,history=history,proper_intersections=hits,nonadjacent_pairs_tested=tested,topology=topo,paired_boundary_edges=len(boundaries[0]),frozen_precision_sliver_vertices=len(sliver_ids),source59_clean=not bpy.data.is_dirty,external_cap_vertices_unchanged=True,source_saved=False,native_accepted=False,elapsed=time.monotonic()-started,scope='Same closed paired topology. Tangential YZ fairing bounded0.35m before layered lower X field; all3 coordinate changes explicit. Preserve below0.85m/external caps/root neighborhoods. Finite proper-crossing screen excludes shared-vertex neighbors/coplanar containment; actual root and visual checks still required.')
    write(prefix+'-geometry.json',result)
    return {k:v for k,v in result.items() if k not in ['history','proper_intersections']}|dict(proper_intersection_count=len(hits))
