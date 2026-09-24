"""Read-only determinant/adjacency proof of every proposed volume tetrahedron.

This independent construction does not call the field evaluator or mesh authoring
code. It does not qualify a float32 terrain mesh or native collision representation.
"""
from pathlib import Path
import itertools,json,hashlib,numpy as np
H=Path(__file__).parent
d=np.load(H/'volume-grid.npz');grid=d['grid'];lo=d['lo'];step=d['step'];count=np.array(grid.shape)-1
cells=np.stack(np.meshgrid(*(np.arange(n) for n in count),indexing='ij'),axis=-1).reshape(-1,3)
indices=np.arange(grid.size).reshape(grid.shape);tetra=[]
for order in itertools.permutations(range(3)):
    cursor=cells.copy();t=[indices[tuple(cursor.T)]]
    for axis in order:
        cursor=cursor.copy();cursor[:,axis]+=1;t.append(indices[tuple(cursor.T)])
    tet=np.stack(t,axis=1)
    if np.linalg.det(np.eye(3)[list(order)])<0:tet=tet[:,[0,2,1,3]]
    tetra.append(tet)
tetra=np.concatenate(tetra)
nodes=np.stack(np.meshgrid(*(lo[k]+np.arange(grid.shape[k])*step[k] for k in range(3)),indexing='ij'),axis=-1).reshape(-1,3)
new=nodes.copy();new[:,1]+=grid.ravel()
def determinant(v):
    p=v[tetra];return np.linalg.det(p[:,1:]-p[:,:1])
before=determinant(nodes);after=determinant(new);ratio=after/before
assert np.all(before>0) and np.all(after>0)
faces=np.concatenate([tetra[:,[0,2,1]],tetra[:,[0,1,3]],tetra[:,[1,2,3]],tetra[:,[2,0,3]]])
keys=np.sort(faces,axis=1);unique,inv,counts=np.unique(keys,axis=0,return_inverse=True,return_counts=True)
parity=np.where(((faces[:,0]>faces[:,1]).astype(int)+(faces[:,1]>faces[:,2])+(faces[:,0]>faces[:,2]))%2,-1,1)
winding=np.zeros(len(unique),int);np.add.at(winding,inv,parity)
assert np.all((counts==1)|(counts==2)) and np.all(winding[counts==2]==0)
with (H/'volume-grid.npz').open('rb') as f:digest=hashlib.file_digest(f,'sha256').hexdigest()
report=dict(result='ALL_VOLUME65_TETRAHEDRA_POSITIVE_AND_CONFORMING',grid_sha256=digest,tetrahedra=len(tetra),grid_vertices=len(nodes),interior_faces=int((counts==2).sum()),boundary_faces=int((counts==1).sum()),minimum_determinant_ratio=float(ratio.min()),maximum_determinant_ratio=float(ratio.max()),minimum_deformed_tetra_volume_m3=float(after.min()/6),all_shared_faces_oppositely_wound=True,source_geometry_qualified=False,native_accepted=False,scope='Independent all-tetrahedron float64 volume map determinants and internal face incidence/winding. Does not prove quantized surface quality, visual fidelity or native state.')
(H/'independent-volume-review.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
