"""Prove source47 boundary/outside geometry and attributes remain exact in49."""
from pathlib import Path
import numpy as np,json,hashlib
H=Path(__file__).parent;S=H.with_name('cliff-cage-v047');T=H.with_name('cliff-cage-v048')
def run():
 m=json.loads((H/'manifest.json').read_text());rows=[]
 with (H/'DriftwoodCove_CliffCage.blend').open('rb') as stream:assert hashlib.file_digest(stream,'sha256').hexdigest()==m['source_sha256']
 for row in m['records']:
  name=row['name'];d=np.load(H/(name+'.npz'));old=np.load(S/(name+'.npz'));study=np.load(H/('remesh-'+name+'.npz'));v=d['blender_vertices_m'];f=d['triangles'];ov=old['blender_vertices_m'];of=old['triangles'];src=d['remesh49_unchanged_source_faces'];dst=d['remesh49_unchanged_result_faces'];removed=d['remesh49_removed_source_faces'];new=d['remesh49_new_faces'];parents=d['remesh49_vertex_source_faces'];w=d['remesh49_vertex_source_barycentric'];assert np.array_equal(v,study['vertices']) and np.array_equal(v[:len(ov)],ov)  and np.array_equal(f[dst],of[src]);assert len(np.unique(np.r_[src,removed]))==len(of) and not np.intersect1d(src,removed).size and len(np.unique(np.r_[dst,new]))==len(f)
  expected_faces=study['new_faces'].copy()
  for face,rotation in d['normal49_corner_rotations']:
   assert face in new;expected_faces[face-new[0]]=np.roll(expected_faces[face-new[0]],-int(rotation))
  assert np.array_equal(f[new],expected_faces)
  for key in ['uv','roles','parent_faces']:assert np.array_equal(d[key][dst],old[key][src])
  assert np.array_equal(d['uv'][new],np.stack([-v[f[new],1],v[f[new],2]],axis=2).astype(np.float32))
  errors={}
  for key in ['before_vertices','stable_chart','top_values','parent29_surface_vertices']:
   if key=='parent29_surface_vertices' and key not in old:assert key not in d;continue
   prior=old[key];vals=prior[of[parents]];interp=np.einsum('ij,ijk->ik',w,vals) if prior.ndim==2 else np.einsum('ij,ij->i',w,vals);assert np.array_equal(d[key][:len(ov)],prior) and np.array_equal(d[key][len(ov):],interp);errors[key]=0.0
  def boundary(faces):
   edges,count=np.unique(np.sort(np.r_[faces[:,[0,1]],faces[:,[1,2]],faces[:,[2,0]]],axis=1),axis=0,return_counts=True);assert count.max()==2;return {tuple(x) for x in edges[count==1]}
  assert boundary(f[new])==boundary(of[removed]);xyz=v[f[new]].astype(float);projected=-np.cross(xyz[:,1]-xyz[:,0],xyz[:,2]-xyz[:,0])[:,0];assert projected.min()>0;count=int(d['common_cap_face_count']);assert np.array_equal(f[-count:],of[-count:]);rows.append(dict(name=name,original_vertex_prefix_exact=len(ov),unchanged_faces_exact=len(src),removed_faces=len(removed),new_faces=len(new),boundary_edges_exact=len(boundary(f[new])),reference_interpolation_error=errors,common_caps_exact=count,minimum_new_projected_twice_area_m2=float(projected.min()),maximum_displacement_m=float(np.linalg.norm(v-d['before_vertices'],axis=1).max())))
 assert all(r['maximum_displacement_m']<json.loads((H/'config.json').read_text())['maximum_displacement_m'] for r in rows)
 r=dict(result='LOCAL49_SOURCE_SCOPE_PROVENANCE_PASS',source_sha256=m['source_sha256'],parent_sha256=m['immediate_parent_sha256'],records=rows,scope='All47 vertices and unselected faces/corners exact; actual local disk boundaries/caps exact. New vertices retain barycentric reference provenance. No claim of final native acceptance.');(H/'local-delta-review.json').write_text(json.dumps(r,indent=2)+'\n');return r
