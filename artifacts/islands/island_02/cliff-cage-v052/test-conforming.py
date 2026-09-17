"""Closed-mesh split invariants for every tetrahedron edge mask and repeat splits."""
from pathlib import Path
import ast, json, runpy
import numpy as np
H=Path(__file__).parent
for name in ['conforming-refine.py','adaptive-study.py']:
    ast.parse((H/name).read_text())
lib=runpy.run_path(str(H/'conforming-refine.py'))
v=np.array([[0,0,0],[1,0,0],[0,1,0],[0,0,1]],np.float32)
f=np.array([[0,2,1],[0,1,3],[0,3,2],[1,2,3]],np.int32)
row=dict(reference=v,faces=f,bary=np.broadcast_to(np.eye(3),(4,3,3)).copy(),weight=np.ones(4),source_faces=np.arange(4),source_cap_start=4,vertex_edges=np.empty((0,2),np.int32))
def verify(r):
    p=r['reference'][r['faces']].astype(float)
    e=np.concatenate([r['faces'][:,[0,1]],r['faces'][:,[1,2]],r['faces'][:,[2,0]]])
    ue,inv,count=np.unique(np.sort(e,axis=1),axis=0,return_inverse=True,return_counts=True)
    wind=np.zeros(len(ue),int);np.add.at(wind,inv,np.where(e[:,0]<e[:,1],1,-1))
    assert np.all(count==2) and not wind.any()
    assert abs(np.einsum('ij,ij->i',p[:,0],np.cross(p[:,1],p[:,2])).sum()/6-1/6)<1e-12
    parent=v[f[r['source_faces']]].astype(float)
    reproduced=np.einsum('fij,fjk->fik',r['bary'],parent)
    assert np.max(abs(p-reproduced))<1e-12
    n=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]);pn=np.cross(parent[:,1]-parent[:,0],parent[:,2]-parent[:,0])
    assert np.all(np.einsum('ij,ij->i',n,pn)>0)
    assert np.all(r['vertex_edges']<np.arange(4,len(r['reference']))[:,None])
e,inv=lib['edge_table'](f)
for mask in range(64):
    mark=(mask & (1<<np.arange(6)))>0
    r=lib['split'](row,e,inv,mark);verify(r)
    ee,ii=lib['edge_table'](r['faces'])
    rr=lib['split'](r,ee,ii,np.ones(len(ee),bool));verify(rr)
    # Shared caps have opposite winding and can have different corner rotations.
    other=dict(row,faces=f[:,[1,0,2]],source_cap_start=0)
    eo,io=lib['edge_table'](other['faces'])
    assert np.array_equal(e,eo)
    ro=lib['split'](other,eo,io,mark)
    tri_key=lambda x:{tuple(sorted(tuple(p) for p in x['reference'][t])) for t in x['faces']}
    assert tri_key(r)==tri_key(ro)
result=dict(result='CONFORMING_SPLIT_INVARIANTS_PASS',edge_masks=64,repeat_masks=64,checks=['closed two-face incidence','consistent winding','oriented volume','positive child orientation','parent barycentric reconstruction','acyclic vertex lineage'])
(H/'conforming-tests.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result))
