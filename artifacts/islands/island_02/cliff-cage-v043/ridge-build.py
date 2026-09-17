"""Refine existing closed sectors, apply coherent strata, and reconstruct their cap."""
from pathlib import Path
import bpy,numpy as np,json,hashlib,runpy
H=Path(__file__).parent;S=H.with_name('cliff-cage-v038')
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(p,x):p.write_text(json.dumps(x,indent=2)+'\n')
def barycentric(points,triangles):
 a=triangles[:,0].astype(float);e=triangles[:,1].astype(float)-a;g=triangles[:,2].astype(float)-a;d=points.astype(float)-a;aa=(e*e).sum(1);bb=(e*g).sum(1);cc=(g*g).sum(1);r=(d*e).sum(1);s=(d*g).sum(1);den=aa*cc-bb*bb
 assert (den>0).all();u=(r*cc-s*bb)/den;w=(s*aa-r*bb)/den;return np.c_[1-u-w,u,w]
def build(write_report=True):
 q=json.loads((H/'config.json').read_text());source=S/q['candidate'];assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==source.resolve() and sha(source)==q['immediate_parent_sha256'];field=runpy.run_path(str(H/'surface-field.py'))['field'];closure=runpy.run_path(str(H/'shared-closure.py'));spec=q['refinement42'];rows=[];paired=[]
 for sector in ('04','05'):
  name='SM_Island02_Sector_'+sector
  with np.load(S/(name+'.npz')) as pack:d={k:pack[k].copy() for k in pack.files}
  ov=d['blender_vertices_m'];of=d['triangles'];original=int(d['original_vertex_count']);inner=np.zeros(original,bool);inner[np.arange(33640).reshape(145,232)[:,3:132].ravel()]=True;parents=np.all(inner[d['before_triangles']],axis=1);caps=closure['masks'](name,d['before_triangles']);parents[caps[0]|caps[1]]=False;wall=parents[d['parent_faces']];ncap=int(d['common_cap_face_count']);wall[-ncap:]=False;cap=(caps[0]|caps[1])[d['parent_faces']];cap[-ncap:]=True;external=caps[0 if sector=='04' else 1];protected=np.unique(d['before_triangles'][external])
  bv,f,pid,rounds=runpy.run_path(str(H/'refine-triangles.py'))['run'](ov,of,wall,cap,spec)
  smooth=np.array([face.use_smooth for face in bpy.data.objects[name].data.polygons])[pid];assert np.array_equal(f[-ncap:],of[-ncap:])
  write(H/(name+'-refinement-diagnostic.json'),dict(method='conforming_midpoint_triangle_refinement',rounds=rounds,original_ids_and_positions_exact=len(ov),new_vertices=len(bv)-len(ov),current_vertices=len(bv),surface_topology_closed_and_oriented=True,cap_faces_exact=True))
  counts=np.bincount(pid,minlength=len(of));refined=counts[pid]>1;assert np.all(counts>=1)
  newids=np.arange(len(ov),len(bv));allids=f.ravel();unique,first=np.unique(allids,return_index=True);first_parent=np.full(len(bv),-1,int);first_parent[unique]=pid[first//3];pf=first_parent[newids];assert (pf>=0).all();bary=barycentric(bv[newids],ov[of[pf]])
  reconstructed=np.einsum('ij,ijk->ik',bary,ov[of[pf]].astype(float));residual=np.linalg.norm(reconstructed-bv[newids],axis=1);assert residual.max()<2e-5,float(residual.max())
  for key in ('before_vertices','stable_chart','parent29_surface_vertices','top_values'):
   if key not in d:continue
   old=d[key];tri=old[of[pf]];addition=np.einsum('ij,ijk->ik',bary,tri) if old.ndim==2 else np.einsum('ij,ij->i',bary,tri);d[key]=np.concatenate([old,addition])
  # Face-local UV interpolation retains original seams. Unrefined faces copy
  # their original corners bit-exactly rather than recomputing a near-one weight.
  uv=np.empty((len(f),3,2),np.float32)
  for j in range(3):
   same=f[:,j,None]==of[pid];found=same.any(1);k=np.argmax(same,axis=1);uv[found,j]=d['uv'][pid[found],k[found]]
   ids=np.flatnonzero(~found);weights=barycentric(bv[f[ids,j]],ov[of[pid[ids]]]);uv[ids,j]=np.einsum('ij,ijk->ik',weights,d['uv'][pid[ids]])
  unref=np.flatnonzero(~refined);assert np.array_equal(f[unref],of[pid[unref]]) and np.array_equal(uv[unref],d['uv'][pid[unref]])
  allowed=np.zeros(len(bv),bool);allowed[np.unique(f[wall[pid]])]=True;allowed[protected]=False;delta=field(q,bv.astype(float),'weathered');delta[~allowed]=0;assert abs(delta).max()<4
  v=bv.astype(float);v[:,0]+=delta;v=v.astype(np.float32);assert np.array_equal(v[protected],ov[protected]) and np.array_equal(v[:,1:],bv[:,1:]);assert np.array_equal(v[bv[:,2]<=3],bv[bv[:,2]<=3])
  d.update(blender_vertices_m=v,triangles=f,uv=uv,roles=d['roles'][pid],parent_faces=d['parent_faces'][pid],refinement42_source_vertex_count=np.array(len(ov)),refinement42_new_vertices=newids,refinement42_vertex_source_faces=pf,refinement42_vertex_source_barycentric=bary,refinement42_face_source_faces=pid,refinement42_faces=np.flatnonzero(refined),refinement42_backing_vertices=bv,refinement42_allowed_vertices=np.flatnonzero(allowed))
  if 'retopology_faces' in d:d['retopology_faces']=np.flatnonzero(np.isin(pid,d['retopology_faces']))
  paired.append({tuple(sorted(v[j].tobytes() for j in t)) for t in f[-ncap:]})
  moved=np.any(v!=bv,axis=1);r=dict(name=name,vertices=len(v),triangles=len(f),closed=True,refinement_added_vertices=len(newids),refinement_added_triangles=len(f)-len(of),refinement_rounds=rounds,maximum_backing_interpolation_residual_m=float(residual.max()),moved_vertices=int(moved.sum()),moved_used_vertices=int(moved[np.unique(f)].sum()),maximum_additional_displacement_m=float(abs(v-bv).max()),external_cap_vertices_exact=len(protected),original_yz_exact38=True,unrefined_faces_uv_exact38=len(unref),all_preexisting_vertices_preserved=True)
  rows.append((d,smooth,r))
 assert paired[0]==paired[1],'Shared cap differs before reconstruction'
 rows,cap=runpy.run_path(str(H/'rebuild-shared-cap.py'))['run'](rows,q)
 for d,s,r in rows:
  v=d['blender_vertices_m'];f=d['triangles'];xyz=v[f].astype(float);cross=np.cross(xyz[:,1]-xyz[:,0],xyz[:,2]-xyz[:,0]);area=np.linalg.norm(cross,axis=1)*.5;cm=(v*np.array([100,-100,100],np.float32)).astype(float);na=np.linalg.norm(np.cross(cm[f[:,1]]-cm[f[:,0]],cm[f[:,2]]-cm[f[:,0]]),axis=1)*.5;assert area.min()>1e-10 and na.min()>0
  edges=np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]);unique,inverse,count=np.unique(np.sort(edges,axis=1),axis=0,return_inverse=True,return_counts=True);winding=np.zeros(len(unique),int);np.add.at(winding,inverse,np.where(edges[:,0]<edges[:,1],1,-1));assert np.all(count==2) and not np.any(winding)
  r.update(minimum_triangle_area_m2=float(area.min()),minimum_native_area_cm2=float(na.min()),nonmanifold_edges=int((count!=2).sum()),bad_winding_edges=int((winding!=0).sum()))
 report=dict(result='CLOSED_COHERENT_STRATA_BUILT',source_parent_sha256=sha(source),records=[r for d,s,r in rows],cap_rebuilt=cap,shared_cap_exact=True,geometry_scope='41 replacement field on inner-wall vertices only; bounded deterministic refinement; exact external caps; actual-perimeter shared cap reconstruction; original vertex Y/Z exact; new provenance interpolated from immediate38 triangles.')
 if write_report:write(H/'build-result.json',report)
 return rows,report
def survey():
 q=json.loads((H/'config.json').read_text());source=S/q['candidate']
 try:rows,r=build(False)
 finally:bpy.ops.wm.open_mainfile(filepath=str(source),use_scripts=False,load_ui=False)
 assert not bpy.data.is_dirty and sha(source)==q['immediate_parent_sha256'];r.update(result='CLOSED_STRATA_PROPOSAL',source_restored_clean=True);write(H/'proposal.json',r);return r
