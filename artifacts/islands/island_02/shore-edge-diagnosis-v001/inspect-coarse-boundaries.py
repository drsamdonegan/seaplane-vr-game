"""Distinguish coarse-study cleanup boundaries from production geometry evidence."""
from pathlib import Path
import numpy as np,json
H=Path(__file__).parent;Q=H.with_name('arch-corner-study-v001')
a=np.load(Q/'prototype-arrays.npz');b=np.load(Q/'prototype02-arrays.npz')
assert np.array_equal(a['before'],b['before']);assert np.array_equal(a['faces'][b['keep_faces']],b['faces'])
def boundary(f):
 e=np.sort(np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),axis=1);e,c=np.unique(e,axis=0,return_counts=True)
 return {tuple(map(int,x)) for x in e[c==1]},int((c>2).sum())
x,n0=boundary(a['faces']);y,n1=boundary(b['faces']);new=y-x
f=a['faces'][~b['keep_faces']];removed_edges={tuple(map(int,sorted(e))) for t in f for e in [(t[0],t[1]),(t[1],t[2]),(t[2],t[0])]}
t=a['before'][f];areas=np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=1)/2
r=dict(result='COARSE_BOUNDARY_PROVENANCE_INSPECTED',removed_faces=np.flatnonzero(~b['keep_faces']).tolist(),new_boundary_edges=[list(e) for e in sorted(new)],new_boundary_count=len(new),original_boundary_count=len(x),later_boundary_count=len(y),new_edges_all_from_removed_faces=new<=removed_edges,removed_face_areas_m2=areas.tolist(),new_boundary_edge_midpoints_m=[a['before'][list(e)].mean(0).tolist() for e in sorted(new)],original_nonmanifold_edges=n0,later_nonmanifold_edges=n1,scope='Five removed degenerate/near-degenerate coarse triangles account for these additional boundary edges. They are not evidence of equivalent holes in current full-resolution production terrain. Do not carry the coarse topology defect claim into production without a source check.',retained_host_failure='First in-memory serialization attempt failed because edge IDs were numpy.int32; no source or output artifact changed. This script converts IDs to native int.')
assert new<=removed_edges;(H/'coarse-boundary-provenance.json').write_text(json.dumps(r,indent=2)+'\n')
print(json.dumps({k:r[k] for k in ['new_boundary_count','new_edges_all_from_removed_faces','removed_face_areas_m2']}))
