"""Remove sub-millimetre precision slivers with link-safe endpoint collapses.

Only numerical study data is changed. Every endpoint movement and lineage error is
bounded and reported. Finite crossings, winding and source/native areas remain gates.
"""
from pathlib import Path
import bpy,numpy as np,json,runpy,hashlib,os,time
H=Path(__file__).parent;S=H.with_name('cliff-cage-v053')
def write(name,x):(H/name).write_text(json.dumps(x,indent=2)+'\n')
def areas(v,f):
    p=v[f].astype(float);cross=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]);return np.linalg.norm(cross,axis=1)*.5,cross

def run():
    started=time.monotonic();q=json.loads((H/'config.json').read_text());source=S/'DriftwoodCove_CliffCage.blend';assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==source.resolve() and hashlib.sha256(source.read_bytes()).hexdigest()==q['source_sha256'];assert not (H/'front-conditioned-geometry.json').exists()
    d=np.load(H/'front-union.npz');v=d['vertices'];ref=d['reference_vertices'];f=d['triangles'].copy();parents=d['source_faces'].copy();bary=d['source_barycentric'].copy();original=d['original_vertices'][d['original_triangles']];history=[];limit=.0005;native=v*np.array([100,-100,100],np.float32)
    original_keys={p.astype(np.float32).tobytes() for p in d['original_vertices']};original_vertex=np.array([p.tobytes() in original_keys for p in ref]);lib=runpy.run_path(str(H/'grid-study-v2.py'));removed=0
    for round in range(6):
        e=np.unique(np.sort(np.r_[f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]],axis=1),axis=0);length=np.linalg.norm(v[e[:,0]].astype(float)-v[e[:,1]],axis=1);fresh=(e[:,0]>=len(d['original_vertices']))|(e[:,1]>=len(d['original_vertices']));ix=np.flatnonzero((length<limit)&fresh);ix=ix[np.argsort(length[ix])];accepted=[];rejected=[];reserved=set()
        for j in ix:
            a,b=map(int,e[j]);keep,drop=(b,a) if original_vertex[b] and not original_vertex[a] else (a,b)
            if a in reserved or b in reserved:continue
            ia=np.flatnonzero(np.any(f==a,axis=1));ib=np.flatnonzero(np.any(f==b,axis=1));edge_faces=np.intersect1d(ia,ib);na=set(f[ia].ravel())-{a};nb=set(f[ib].ravel())-{b}
            if len(edge_faces)!=2 or len(na&nb)!=2:rejected.append([a,b,'link']);continue
            affected=np.union1d(ia,ib);test=f[affected].copy();test[test==drop]=keep;survive=(test[:,0]!=test[:,1])&(test[:,1]!=test[:,2])&(test[:,2]!=test[:,0]);ids=affected[survive];test=test[survive]
            oldarea,oldcross=areas(v,f[ids]);newarea,newcross=areas(v,test);oldcm,_=areas(native,f[ids]);newcm,_=areas(native,test)
            bad=((newarea<=1e-10)&(oldarea>1e-10))|((newcm<=0)&(oldcm>0))|(((oldcross*newcross).sum(axis=1)<=0)&(oldarea>1e-10)&(newarea>1e-10))
            rr=ref[test].astype(float);recon=np.einsum('fij,fjk->fik',bary[ids].astype(float),original[parents[ids]]);error=float(abs(rr-recon).max()) if len(rr) else 0
            if bad.any() or error>limit:rejected.append([a,b,'precision-or-lineage']);continue
            f[f==drop]=keep;valid=(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,2]!=f[:,0]);removed+=int((~valid).sum());f=f[valid];parents=parents[valid];bary=bary[valid];reserved.update(na|nb|{a,b});accepted.append(dict(keep=keep,drop=drop,distance_m=float(length[j]),maximum_parent_reconstruction_error_m=error))
        history.append(dict(round=round,short_edges=len(ix),accepted=accepted,rejected=rejected,triangles=len(f)));write('front-conditioned-progress.json',dict(pid=os.getpid(),history=history,elapsed=time.monotonic()-started))
        if not accepted:break
    topo=lib['topology'](f);assert topo['not_two']==0 and topo['bad_winding']==0,topo
    used,inv=np.unique(f,return_inverse=True);v=v[used];ref=ref[used];f=inv.reshape(-1,3);recon=np.einsum('fij,fjk->fik',bary.astype(float),original[parents]);error=float(abs(recon-ref[f]).max());assert error<=limit,error
    np.savez_compressed(H/'front-conditioned-union.npz',vertices=v,reference_vertices=ref,triangles=f,source_faces=parents,source_barycentric=bary)
    records=[];boundary=[];start=0
    for name in ['SM_Island02_Sector_04','SM_Island02_Sector_05']:
        count=len(np.load(S/(name+'.npz'))['triangles']);selected=(parents>=start)&(parents<start+count);sf=f[selected];u,inv=np.unique(sf,return_inverse=True);sv=v[u];sr=ref[u];sf=inv.reshape(-1,3);ring=runpy.run_path(str(S/'shared-closure.py'))['ring'](sf);boundary.append({tuple(sorted((sv[a].tobytes(),sv[b].tobytes()))) for a,b in zip(ring,np.roll(ring,-1))});ar,_=areas(sv,sf);cm,_=areas(sv*np.array([100,-100,100],np.float32),sf)
        np.savez_compressed(H/('front-conditioned-'+name+'.npz'),vertices=sv,reference_vertices=sr,triangles=sf,source_faces=parents[selected]-start,source_barycentric=bary[selected],shared_boundary_vertex_ids=ring)
        records.append(dict(name=name,vertices=len(sv),triangles=len(sf),minimum_area_m2=float(ar.min()),minimum_cm_area=float(cm.min()),bad_source_faces=np.flatnonzero(ar<=1e-10).tolist(),collapsed_native_faces=np.flatnonzero(cm<=0).tolist(),shared_boundary=len(ring)));start+=count
    assert boundary[0]==boundary[1];write('front-conditioned-progress.json',dict(pid=os.getpid(),stage='intersection-screen',history=history,records=records))
    hits,tested=runpy.run_path(str(H.with_name('cliff-cage-v052')/'collision-refine.py'))['screen'](v,f);good=not hits and all(not r['bad_source_faces'] and not r['collapsed_native_faces'] for r in records)
    result=dict(result='CONDITIONED55_GEOMETRY_PASS' if good else 'CONDITIONED55_GEOMETRY_REJECTED',records=records,proper_intersections=hits,nonadjacent_pairs_tested=tested,topology=topo,paired_boundary_edges=len(boundary[0]),source53_clean=not bpy.data.is_dirty,maximum_parent_reconstruction_error_m=error,conditioning_distance_limit_m=limit,removed_sliver_faces=removed,history=history,native_accepted=False,source_saved=False,elapsed=time.monotonic()-started,scope='Link-safe endpoint collapses remove sub-millimetre split slivers; retained source UV/material barycentric lineage has reported bounded geometric reconstruction error. No finite crossing or degeneracy gate is relaxed.')
    write('front-conditioned-geometry.json',result);return {k:v for k,v in result.items() if k not in ['history','proper_intersections']}|dict(proper_intersection_count=len(hits))
