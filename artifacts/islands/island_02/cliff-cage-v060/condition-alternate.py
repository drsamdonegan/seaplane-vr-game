"""Condition only new sub-millimetre split edges with local link-safe collapses.

The original source vertices are retained. Every retained face keeps immediate59
face/corner lineage with at most0.5mm reconstruction error, measured after each
collapse. An adjacency index avoids repeatedly scanning a million unrelated faces.
"""
from pathlib import Path
import bpy,numpy as np,json,runpy,hashlib,os,time
H=Path(__file__).parent;S=H.with_name('cliff-cage-v059')
def write(n,x):(H/n).write_text(json.dumps(x,indent=2)+'\n')
def areas(v,f):
    p=v[f].astype(float);cross=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]);return np.linalg.norm(cross,axis=1)*.5,cross
def run():
    started=time.monotonic();source=S/'DriftwoodCove_CliffCage.blend';q=json.loads((H/'config.json').read_text())
    assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==source.resolve() and hashlib.sha256(source.read_bytes()).hexdigest()==q['source_sha256']
    assert not (H/'fine-alternate-geometry.json').exists()
    d=np.load(H/'fine-union.npz');old=np.load(H/'unfold-union.npz')
    v=d['vertices'];ref=d['reference_vertices'];f=d['triangles'].copy();parents=d['source_faces'].copy();bary=d['source_barycentric'].copy()
    original=old['reference_vertices'][old['triangles']];base=len(old['reference_vertices']);assert np.array_equal(ref[:base],old['reference_vertices'])
    native=v*np.array([100,-100,100],np.float32);alive=np.ones(len(f),bool);adj=[set() for i in range(len(v))]
    for i,t in enumerate(f):
        for j in t:adj[int(j)].add(i)
    history=[];limit=.0005;removed=0
    for round in range(12):
        live=f[alive];e=np.unique(np.sort(np.r_[live[:,[0,1]],live[:,[1,2]],live[:,[2,0]]],axis=1),axis=0)
        length=np.linalg.norm(v[e[:,0]].astype(float)-v[e[:,1]],axis=1)
        ix=np.flatnonzero((length<limit)&((e[:,0]>=base)|(e[:,1]>=base)));ix=ix[np.argsort(length[ix])]
        accepted=[];rejected=[];reserved=set()
        directed=[]
        for j in ix:
            a,b=map(int,e[j]);keep,drop=(b,a) if b<base and a>=base else (a,b)
            directed.append((keep,drop,j))
            if a>=base and b>=base:directed.append((drop,keep,j))
        for keep,drop,j in directed:
            a,b=keep,drop
            if a in reserved or b in reserved or not adj[a] or not adj[b]:continue
            ia,ib=adj[a],adj[b];edge_faces=ia&ib;na=set(f[list(ia)].ravel())-{a};nb=set(f[list(ib)].ravel())-{b}
            if len(edge_faces)!=2 or len(na&nb)!=2:rejected.append([a,b,'link']);continue
            affected=np.array(sorted(ia|ib),np.int32);test=f[affected].copy();test[test==drop]=keep
            survive=(test[:,0]!=test[:,1])&(test[:,1]!=test[:,2])&(test[:,2]!=test[:,0]);ids=affected[survive];retained=test[survive]
            oldarea,oldcross=areas(v,f[ids]);newarea,newcross=areas(v,retained);oldcm,_=areas(native,f[ids]);newcm,_=areas(native,retained)
            bad=((newarea<=1e-10)&(oldarea>1e-10))|((newcm<=0)&(oldcm>0))|(((oldcross*newcross).sum(1)<=0)&(oldarea>1e-10)&(newarea>1e-10))
            recon=np.einsum('fij,fjk->fik',bary[ids].astype(float),original[parents[ids]].astype(float));error=float(abs(ref[retained].astype(float)-recon).max()) if len(ids) else 0
            if bad.any() or error>limit:rejected.append([a,b,'precision-or-lineage']);continue
            for face in affected:
                for vertex in f[face]:adj[int(vertex)].remove(int(face))
            f[affected]=test;alive[affected[~survive]]=False;removed+=int((~survive).sum())
            for face in ids:
                for vertex in f[face]:adj[int(vertex)].add(int(face))
            assert not adj[drop]
            reserved.update(na|nb|{a,b});accepted.append(dict(keep=keep,drop=drop,distance_m=float(length[j]),maximum_parent_reconstruction_error_m=error))
        history.append(dict(round=round,short_edges=len(ix),accepted=accepted,rejected=rejected,triangles=int(alive.sum())))
        write('fine-alternate-progress.json',dict(pid=os.getpid(),stage='conditioning',history=history,elapsed=time.monotonic()-started))
        if not accepted:break
    f=f[alive];parents=parents[alive];bary=bary[alive]
    topo=runpy.run_path(str(H.with_name('cliff-cage-v055')/'grid-study-v2.py'))['topology'](f);assert not topo['not_two'] and not topo['bad_winding']
    used,inv=np.unique(f,return_inverse=True);v=v[used];ref=ref[used];f=inv.reshape(-1,3)
    recon=np.einsum('fij,fjk->fik',bary.astype(float),original[parents].astype(float));error=float(abs(recon-ref[f]).max());assert error<=limit
    np.savez_compressed(H/'fine-alternate-union.npz',vertices=v,reference_vertices=ref,triangles=f,source_faces=parents,source_barycentric=bary)
    records=[];boundaries=[];start=0;closure=runpy.run_path(str(H.with_name('cliff-cage-v053')/'shared-closure.py'))
    for si,name in enumerate(['SM_Island02_Sector_04','SM_Island02_Sector_05']):
        oldmesh=np.load(S/(name+'.npz'));count=len(oldmesh['triangles']);selected=(parents>=start)&(parents<start+count)
        sf=f[selected];u,ii=np.unique(sf,return_inverse=True);sv=v[u];sr=ref[u];sf=ii.reshape(-1,3);ring=closure['ring'](sf)
        ext=closure['masks'](name,oldmesh['before_triangles'])[si][oldmesh['parent_faces']][parents[selected]-start]
        assert np.array_equal(sv[np.unique(sf[ext])],sr[np.unique(sf[ext])])
        boundaries.append({tuple(sorted((sv[a].tobytes(),sv[b].tobytes()))) for a,b in zip(ring,np.roll(ring,-1))})
        ar,_=areas(sv,sf);cm,_=areas(sv*np.array([100,-100,100],np.float32),sf)
        np.savez_compressed(H/('fine-alternate-'+name+'.npz'),vertices=sv,reference_vertices=sr,triangles=sf,source_faces=parents[selected]-start,source_barycentric=bary[selected],shared_boundary_vertex_ids=ring)
        records.append(dict(name=name,vertices=len(sv),triangles=len(sf),minimum_area_m2=float(ar.min()),minimum_cm_area=float(cm.min()),bad_source_faces=np.flatnonzero(ar<=1e-10).tolist(),collapsed_native_faces=np.flatnonzero(cm<=0).tolist(),shared_boundary=len(ring),maximum_delta_xyz_m=np.max(abs(sv-sr),axis=0).tolist()))
        start+=count
    assert boundaries[0]==boundaries[1]
    write('fine-alternate-progress.json',dict(pid=os.getpid(),stage='intersection_screen',history=history,records=records,elapsed=time.monotonic()-started))
    hits,tested=runpy.run_path(str(H.with_name('cliff-cage-v052')/'collision-refine.py'))['screen'](v,f)
    good=not hits and all(not r['bad_source_faces'] and not r['collapsed_native_faces'] for r in records)
    result=dict(result='FINE_ALTERNATE60_GEOMETRY_PASS' if good else 'FINE_ALTERNATE60_GEOMETRY_REJECTED',records=records,history=history,proper_intersections=hits,nonadjacent_pairs_tested=tested,topology=topo,paired_boundary_edges=len(boundaries[0]),maximum_parent_reconstruction_error_m=error,conditioning_distance_limit_m=limit,removed_sliver_faces=removed,source59_clean=not bpy.data.is_dirty,source_saved=False,native_accepted=False,elapsed=time.monotonic()-started,scope='Link-safe endpoint collapses of new edges only, evaluating both endpoints when both vertices are new, bounded0.5mm immediate59 lineage error. No crossing/degeneracy/normal acceptance threshold relaxed. Finite crossing screen excludes shared-vertex neighbours and coplanar containment.')
    write('fine-alternate-geometry.json',result)
    return {k:v for k,v in result.items() if k not in ['records','history','proper_intersections']}|dict(records=[{k:v for k,v in r.items() if k not in ['bad_source_faces','collapsed_native_faces']}|dict(bad_source_faces=len(r['bad_source_faces']),collapsed_native_faces=len(r['collapsed_native_faces'])) for r in records],proper_intersection_count=len(hits))
