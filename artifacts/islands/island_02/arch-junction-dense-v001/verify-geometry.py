"""Independent full-array source topology audit; no editor or source mutation."""
from pathlib import Path
import numpy as np,json
H=Path(__file__).parent;d=np.load(H/'constructed-patch02.npz');v=d['vertices'];f=d['faces'];ov=d['original_vertices'];of=d['original_faces'];nf=d['added_faces'];keep=d['unchanged_face_ids'];base=len(v)
assert np.array_equal(v[:len(ov)],ov) and np.array_equal(f[:-len(nf)],of[keep])
def counts(fs):
 edges=np.concatenate([fs[:,[0,1]],fs[:,[1,2]],fs[:,[2,0]]]);keys=edges.min(1).astype(np.int64)*base+edges.max(1);return np.unique(keys,return_counts=True)
oldkeys,oldcount=counts(of);newkeys,newcount=counts(f)
assert np.array_equal(oldkeys[oldcount==1],newkeys[newcount==1])
assert np.array_equal(oldkeys[oldcount>2],newkeys[newcount>2]) and np.array_equal(oldcount[oldcount>2],newcount[newcount>2])
t=v[nf].astype(float);area=np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=1)*.5;assert np.all(area>1e-8)
removed=d['removed_faces'];assert np.all(ov[removed,0]>11.3) and np.all(ov[removed,2]<-.25);assert np.all(t[:,:,0]>11.3) and np.all(t[:,:,2]<-.25)
r=dict(result='DENSE_FULL_MESH_GEOMETRY_VERIFIED',source_revision='02',original_triangles=len(of),triangles=len(f),unchanged_triangles=len(keep),new_triangles=len(nf),original_boundary_edges=int((oldcount==1).sum()),new_boundary_edges=int((newcount==1).sum()),original_nonmanifold_edges=int((oldcount>2).sum()),new_nonmanifold_edges=int((newcount>2).sum()),boundary_and_nonmanifold_edge_sets_exact=True,original_positions_exact=True,outside_oriented_faces_exact=True,all_replaced_and_new_faces_outside_22_6m_corridor_and_below_minus_25cm=True,minimum_new_area_m2=float(area.min()),scope='Full geometry arrays, independent from author assertions. Does not establish engine import, collision, material continuity, playability or performance.')
(H/'geometry-verification.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
