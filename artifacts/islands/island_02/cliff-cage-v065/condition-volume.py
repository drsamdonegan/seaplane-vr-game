"""Collapse only new subdivision slivers within a0.5mm lineage budget.

Original vertices are never removed. No original cap/surface region is classified
or deleted. Full topology/precision/crossing/root checks must run on the result.
"""
from pathlib import Path
import bpy,numpy as np,json,time,os
H=Path(__file__).parent
def write(n,d):(H/n).write_text(json.dumps(d,indent=2)+'\n')
def areas(v,f):
    p=v[f].astype(float);return .5*np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1)
def run():
    assert not bpy.data.is_dirty and not (H/'conditioned-union.npz').exists()
    started=time.monotonic();d=np.load(H/'conformed-union.npz');v=d['vertices'];ref=d['reference_vertices'];f=d['triangles'].copy();parents=d['source_faces'];bary=d['source_barycentric'];original_count=len(np.load(H/'original-union.npz')['vertices']);mapping=np.arange(len(v),dtype=np.int32);history=[];limit=.0005
    def root(i):
        while mapping[i]!=i:
            mapping[i]=mapping[mapping[i]];i=int(mapping[i])
        return i
    original_f=f.copy();retained=np.arange(len(f),dtype=np.int32)
    for iteration in range(6):
        coords=v.astype(np.float32);cm=coords*np.array([100,-100,100],np.float32);a=areas(coords,f);b=areas(cm,f);bad=(a<=1e-10)|(b<=0)
        record=dict(iteration=iteration,triangles=len(f),source_precision_failures=int((a<=1e-10).sum()),native_collapses=int((b<=0).sum()),collapsed_edges=0,removed_sliver_faces=0)
        if not bad.any():history.append(record);break
        tri=f[bad];edges=np.stack([tri[:,[0,1]],tri[:,[1,2]],tri[:,[2,0]]],axis=1);length=np.linalg.norm(ref[edges[:,:,0]]-ref[edges[:,:,1]],axis=2);pick=np.argmin(length,axis=1);pairs=np.unique(np.sort(edges[np.arange(len(tri)),pick],axis=1),axis=0)
        for aa,bb in pairs:
            a0=root(int(aa));b0=root(int(bb));keep=min(a0,b0);drop=max(a0,b0)
            if keep==drop or drop<original_count:continue
            if np.linalg.norm(ref[keep]-ref[drop])>limit or np.linalg.norm(v[keep]-v[drop])>limit:continue
            mapping[drop]=keep;record['collapsed_edges']+=1
        for _ in range(16):
            revised=mapping[mapping]
            if np.array_equal(revised,mapping):break
            mapping=revised
        else:raise AssertionError('Collapse chain failed to resolve')
        assert np.array_equal(mapping[:original_count],np.arange(original_count))
        assert np.linalg.norm(ref[mapping]-ref,axis=1).max()<=limit
        assert np.linalg.norm(v[mapping]-v,axis=1).max()<=limit
        f=mapping[f];keep=(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,2]!=f[:,0]);record['removed_sliver_faces']=int((~keep).sum());f=f[keep];retained=retained[keep];history.append(record)
        write('condition-progress.json',dict(pid=os.getpid(),history=history,elapsed=time.monotonic()-started))
        if not record['collapsed_edges']:break
    p=parents[retained];bc=bary[retained];source=np.load(H/'original-union.npz');ov=source['vertices'];of=source['triangles'];error=0.
    for start in range(0,len(f),100000):
        sl=slice(start,start+100000);reconstructed=np.einsum('fij,fjk->fik',bc[sl],ov[of[p[sl]]]);error=max(error,float(abs(reconstructed-ref[f[sl]]).max()))
    assert error<=limit
    np.savez_compressed(H/'conditioned-union.npz',reference_vertices=ref,vertices=v,triangles=f,source_faces=p,source_barycentric=bc)
    write('conditioning-map.json',dict(original_vertices=original_count,mapping_changes=np.c_[np.flatnonzero(mapping!=np.arange(len(mapping))),mapping[mapping!=np.arange(len(mapping))]].tolist(),removed_source_output_faces=np.setdiff1d(np.arange(len(original_f)),retained).tolist()))
    result=dict(result='VOLUME65_CONDITIONED_PENDING_CHECK',pid=os.getpid(),triangles=len(f),original_vertices_preserved=True,maximum_parent_reconstruction_error_m=error,conditioning_distance_limit_m=limit,history=history,source_saved=False,native_accepted=False,source63_clean=not bpy.data.is_dirty,elapsed=time.monotonic()-started)
    write('condition-review.json',result);return result
