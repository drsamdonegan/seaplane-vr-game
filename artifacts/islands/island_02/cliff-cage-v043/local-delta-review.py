"""Saved candidate42 delta and immediate-parent interpolation provenance."""
from pathlib import Path
import bpy,numpy as np,json,runpy,hashlib
H=Path(__file__).parent;S=H.with_name('cliff-cage-v038')
def run():
 m=json.loads((H/'manifest.json').read_text());q=json.loads((H/'config.json').read_text());assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==Path(m['source']).resolve();assert hashlib.sha256(Path(m['source']).read_bytes()).hexdigest()==m['source_sha256'];field=runpy.run_path(str(H/'surface-field.py'))['field'];rows=[]
 for name in ('SM_Island02_Sector_04','SM_Island02_Sector_05'):
  a=np.load(S/(name+'.npz'));b=np.load(H/(name+'.npz'));v=b['blender_vertices_m'];back=b['refinement42_backing_vertices'];old=len(a['blender_vertices_m']);assert np.array_equal(back[:old],a['blender_vertices_m']);assert np.array_equal(v[:len(back),1:],back[:,1:]);delta=field(q,back.astype(float),'weathered');allow=np.zeros(len(back),bool);allow[b['refinement42_allowed_vertices']]=True;delta[~allow]=0;wanted=back.astype(float);wanted[:,0]+=delta;assert np.array_equal(v[:len(back)],wanted.astype(np.float32))
  ids=b['refinement42_new_vertices'];pf=b['refinement42_vertex_source_faces'];weights=b['refinement42_vertex_source_barycentric'];oldtri=a['triangles'][pf];reconstructed=np.einsum('ij,ijk->ik',weights,a['blender_vertices_m'][oldtri].astype(float));residual=np.linalg.norm(reconstructed-back[ids],axis=1);assert residual.max()<2e-5
  for key in ('before_vertices','stable_chart','parent29_surface_vertices','top_values'):
   if key not in a:assert key not in b;continue
   assert np.array_equal(b[key][:old],a[key]),key
   values=a[key][oldtri];expected=np.einsum('ij,ijk->ik',weights,values) if a[key].ndim==2 else np.einsum('ij,ij->i',weights,values);assert np.array_equal(b[key][ids],expected),key
  pid=b['refinement42_face_source_faces'];n=len(pid)-int(a['common_cap_face_count']);pid=pid[:n];f=b['triangles'][:n];refined=np.zeros(n,bool);refined[b['refinement42_faces']]=True;unchanged=np.flatnonzero(~refined);ordered=f.copy();ordered_uv=b['uv'][:n].copy()
  for face,rotation in b['normal42_corner_rotations']:ordered[face]=np.roll(ordered[face],int(rotation));ordered_uv[face]=np.roll(ordered_uv[face],int(rotation),axis=0)
  assert np.array_equal(ordered[unchanged],a['triangles'][pid[unchanged]]);assert np.array_equal(ordered_uv[unchanged],a['uv'][pid[unchanged]]);assert np.array_equal(b['roles'][:n],a['roles'][pid])
  # Independent cross-product coordinates measure UV continuity on every
  # refined corner, including source UV seams and tiny inherited faces.
  faces=np.flatnonzero(refined);oldpts=a['blender_vertices_m'][a['triangles'][pid[faces]]].astype(float);e=oldpts[:,1]-oldpts[:,0];g=oldpts[:,2]-oldpts[:,0];normal=np.cross(e,g);den=np.einsum('ij,ij->i',normal,normal);offset=back[f[faces]].astype(float)-oldpts[:,None,0];u=np.einsum('ijk,ik->ij',np.cross(offset,g[:,None,:]),normal)/den[:,None];w=np.einsum('ijk,ik->ij',np.cross(e[:,None,:],offset),normal)/den[:,None];uv=a['uv'][pid[faces]];expected=(1-u-w)[:,:,None]*uv[:,None,0]+u[:,:,None]*uv[:,None,1]+w[:,:,None]*uv[:,None,2];error=abs(expected-b['uv'][faces]);assert error.max()<1e-4,float(error.max())
  rows.append(dict(name=name,source38_vertices_preserved=old,new_wall_vertices=len(ids),wall_faces_refined=len(faces),unrefined_exterior_faces_uv_exact=len(unchanged),maximum_backing_residual_m=float(residual.max()),maximum_refined_uv_error=float(error.max()),existing_yz_exact38=True,prescribed_wall_only_field_exact=True,all_existing_reference_attributes_exact38=True))
 r=dict(result='COHERENT_STRATA_DELTA_PROVENANCE_PASS',source_sha256=m['source_sha256'],records=rows,note='Both wall fields and bounded refinement checked against saved38. External caps/shared closure and actual intersections are checked separately; no native or whole-game acceptance implied.');(H/'local-delta-review.json').write_text(json.dumps(r,indent=2)+'\n');return r
