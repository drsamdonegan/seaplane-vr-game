"""Collapse only sub-millimetre edges implicated by raw voxel precision failures."""
from pathlib import Path
import numpy as np,json,bpy,time,os
H=Path(__file__).parent
def run(source='raw',output='clean'):
    assert (source,output) in [('raw','clean'),('finished-raw','finished')]
    assert not bpy.data.is_dirty and not (H/(output+'-exterior.npz')).exists();started=time.monotonic()
    d=np.load(H/(source+'-exterior.npz'));v=d['vertices'];f=d['triangles'];raw_count=len(f);mapping=np.arange(len(v),dtype=np.int32);history=[]
    for iteration in range(5):
        bad=[]
        for coords,limit in [(v,1e-10),(v*np.array([100,-100,100],np.float32),0)]:
            p=coords[f].astype(float);area=.5*np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1);bad.append(np.flatnonzero(area<=limit));del p,area
        ids=np.unique(np.concatenate(bad))
        if not len(ids):break
        triangles=f[ids];edges=triangles[:,[[0,1],[1,2],[2,0]]];length=np.linalg.norm(v[edges[:,:,0]].astype(float)-v[edges[:,:,1]],axis=2);short=edges[np.arange(len(ids)),length.argmin(1)]
        assert length.min(1).max()<=.0005,'Non-numerical triangle needs different treatment'
        replacements=np.arange(len(v),dtype=np.int32);selected=np.unique(np.sort(short,axis=1),axis=0)
        for a,b in selected:
            while replacements[a]!=a:a=replacements[a]
            while replacements[b]!=b:b=replacements[b]
            replacements[max(a,b)]=min(a,b)
        while not np.array_equal(replacements[replacements],replacements):replacements=replacements[replacements]
        new=replacements[f];keep=(new[:,0]!=new[:,1])&(new[:,1]!=new[:,2])&(new[:,2]!=new[:,0]);f=new[keep];mapping=replacements[mapping]
        history.append(dict(iteration=iteration,failed_faces=len(ids),collapsed_edges=len(selected),removed_faces=int((~keep).sum()),maximum_short_edge_m=float(length.min(1).max()),original_failed_faces=ids.tolist(),edges=selected.tolist()))
    else:raise AssertionError('Conditioning did not converge')
    used,inv=np.unique(f,return_inverse=True);faces=inv.reshape(-1,3).astype(np.int32);vertices=v[used];np.savez_compressed(H/(output+'-exterior.npz'),vertices=vertices,triangles=faces,raw_vertex_ids=used,raw_vertex_representatives=mapping)
    result=dict(result='RAW67_CONDITIONED_PENDING_GEOMETRY_RECHECK',pid=os.getpid(),triangles=len(f),removed_triangles=raw_count-len(f),vertices=len(vertices),maximum_vertex_change_m=float(np.linalg.norm(v[mapping].astype(float)-v,axis=1).max()),history=history,source_saved=False,source63_clean=not bpy.data.is_dirty,elapsed=time.monotonic()-started)
    result.update(input_variant=source,output_variant=output)
    (H/('condition-review.json' if output=='clean' else output+'-condition-review.json')).write_text(json.dumps(result,indent=2)+'\n');return result
