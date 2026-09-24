"""Independently verify parent mapping, untouched triangles and manifold edge multiplicities."""
from pathlib import Path
import numpy as np,json
H=Path(__file__).parent;a=np.load(H.with_name('shore-foot-v003')/'candidate.npz');b=np.load(H/'candidate.npz');v=a['vertices'];f=a['triangles'];w=b['vertices'];g=b['triangles'];parent=b['parent_faces'];affected=b['affected_faces'];oldselected=a['affected_faces'];u=np.flatnonzero(~affected)
assert np.array_equal(parent[u],np.flatnonzero(~oldselected));assert np.array_equal(w[g[u]],v[f[parent[u]]]) and np.array_equal(b['corner_uv'][u],a['corner_uv'][parent[u]]) and np.array_equal(b['normals'][u],a['normals'][parent[u]]);assert np.array_equal(b['material_indices'],a['material_indices'][parent]);assert np.all(np.bincount(parent,minlength=len(f))>=1)
def adjacency(vertices,faces):
    pairs=np.sort(np.concatenate([faces[:,[0,1]],faces[:,[1,2]],faces[:,[2,0]]]),axis=1);keys=pairs[:,0].astype(np.int64)*len(vertices)+pairs[:,1];unique,counts=np.unique(keys,return_counts=True);return dict(histogram={str(i):int((counts==i).sum()) for i in np.unique(counts)},boundary_pairs=np.stack([unique[counts==1]//len(vertices),unique[counts==1]%len(vertices)],axis=1))
aa=adjacency(v,f);bb=adjacency(w,g);assert np.array_equal(aa.pop('boundary_pairs'),bb.pop('boundary_pairs'));assert all(int(k)<=2 for k in bb['histogram'])
maximum=0.;minimum=float('inf')
for offset in range(0,len(g),160000):
    tri=w[g[offset:offset+160000]].astype(float);cross=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]);length=np.linalg.norm(cross,axis=1);assert (length>0).all();cross/=length[:,None];cn=b['normals'][offset:offset+160000].astype(float);cn/=np.linalg.norm(cn,axis=2)[:,:,None];angle=np.degrees(np.arccos(np.clip((cross[:,None]*cn).sum(2),-1,1)));maximum=max(maximum,float(angle.max()));minimum=min(minimum,float(length.min()/2));assert angle.max()<8.01
record=dict(result='SHORE4_INDEPENDENT_SOURCE_GEOMETRY_PASS',parent_vertices=len(v),vertices=len(w),parent_triangles=len(f),triangles=len(g),untouched_faces=len(u),all_unselected_positions_uv_normals_exact=True,all_material_roles_match_parent=True,original_global_boundary_edges_exact=True,parent_edge_multiplicities=aa,refined_edge_multiplicities=bb,maximum_corner_face_deviation_deg=maximum,minimum_area_m2=minimum,scope='Full mesh boundary/multiplicity and untouched correspondence; not an exhaustive self-intersection or native visual/physical acceptance.')
(H/'geometry-diagnostics.json').write_text(json.dumps(record,indent=2)+'\n');print(json.dumps(record))
