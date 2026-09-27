from pathlib import Path
import bpy,numpy as np,json,gzip,runpy,os
H=Path(__file__).parent;S=runpy.run_path(str(H/'source.py'));arr=S['arr'];sha=S['sha'];P=S['P'];BASE=S['BASE']
def main():
 assert Path(bpy.data.filepath).resolve()==P.resolve() and not bpy.data.is_dirty and sha(P)==BASE
 target=H/'DriftwoodCove_ShoreNatural01.blend';assert not target.exists()
 protected=runpy.run_path(str(H.with_name('arch-junction-dense-v001')/'author.py'))['protected'];other=protected();assert len(other)==8508
 o=bpy.data.objects['SM_Island02_Continuous69'];m=o.data;v=arr(m.vertices,'co',3);f=arr(m.loops,'vertex_index',dtype=np.int32).reshape(-1,3);oldn=arr(m.corner_normals,'vector',3);mat=arr(m.polygons,'material_index',dtype=np.int32);uv=[arr(x.data,'uv',2) for x in m.uv_layers];col=arr(m.color_attributes['BeachContactMask'].data,'color',4)
 p=np.load(H/'flank-proposal.npz');assert np.array_equal(v[p['global_vertices']],p['original_vertices']) and np.array_equal(f[p['global_faces']],p['global_vertices'][p['faces']])
 ids=p['global_vertices'][p['changed_vertices']];new=v.copy();new[ids]=p['vertices'][p['changed_vertices']];changed=np.zeros(len(v),bool);changed[ids]=True;active=np.any(changed[f],axis=1);normal_ids=np.unique(f[active]);normal_region=np.zeros(len(v),bool);normal_region[normal_ids]=True;normal_faces=np.any(normal_region[f],axis=1)
 assert np.all(np.isin(mat[active],[1,3])) and np.all(new[ids,2]<-.08)
 # Rotate each existing corner normal by the change of the area-weighted support
 # normal, preserving its original local detail and all unrelated cliff normals.
 sums=[]
 for verts in [v,new]:
  tri=verts[f[normal_faces]].astype(float);normal=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]);assert np.all(normal[:,2]>0)
  acc=np.zeros((len(v),3));np.add.at(acc,f[normal_faces].ravel(),np.repeat(normal,3,axis=0));acc/=np.maximum(np.linalg.norm(acc,axis=1)[:,None],1e-20);sums.append(acc)
 loops=np.flatnonzero(normal_region[f.ravel()]);a=sums[0][f.ravel()[loops]];b=sums[1][f.ravel()[loops]];axis=np.cross(a,b);sin=np.linalg.norm(axis,axis=1);cos=np.einsum('ij,ij->i',a,b);axis/=np.maximum(sin[:,None],1e-20);n=oldn[loops];rot=n*cos[:,None]+np.cross(axis,n)*sin[:,None]+axis*np.einsum('ij,ij->i',axis,n)[:,None]*(1-cos[:,None]);rot[sin<1e-12]=n[sin<1e-12];newn=oldn.copy();newn[loops]=rot
 m.vertices.foreach_set('co',new.ravel());m.update();m.normals_split_custom_set(newn.tolist());m.update()
 # Split only invalid smooth-normal fans; keep their positions and exact desired
 # corner normals. Some existing irregular cliff fans cannot encode them intact.
 split_vertices=set();ev=arr(m.edges,'vertices',2,np.int32)
 for attempt in range(4):
  error=np.linalg.norm(arr(m.corner_normals,'vector',3)-newn,axis=1);bad=np.flatnonzero(error>=.001)
  if not len(bad):break
  bad_vertices=np.unique(f.ravel()[bad]);split_vertices.update(bad_vertices.tolist());edge_ids=np.flatnonzero(np.any(np.isin(ev,bad_vertices),axis=1))
  for i in edge_ids:m.edges[int(i)].use_edge_sharp=True
  m.update();m.normals_split_custom_set(newn.tolist());m.update()
 (H/'normal-fan-repair.json').write_text(json.dumps(dict(vertices=sorted(split_vertices),positions=new[sorted(split_vertices)].tolist(),maximum_error=float(error.max())),indent=2))
 def check():
  mm=bpy.data.objects['SM_Island02_Continuous69'].data
  assert np.array_equal(arr(mm.vertices,'co',3),new) and np.array_equal(arr(mm.loops,'vertex_index',dtype=np.int32).reshape(-1,3),f)
  assert np.array_equal(arr(mm.polygons,'material_index',dtype=np.int32),mat) and all(np.array_equal(arr(layer.data,'uv',2),old) for layer,old in zip(mm.uv_layers,uv)) and np.array_equal(arr(mm.color_attributes['BeachContactMask'].data,'color',4),col)
  actual=arr(mm.corner_normals,'vector',3);error=np.linalg.norm(actual-newn,axis=1)
  if error.max()>=.001:
   ii=np.argsort(error)[-20:];(H/'normal-error-details.json').write_text(json.dumps([dict(loop=int(i),face=int(i//3),vertex=int(f.ravel()[i]),position=new[f.ravel()[i]].tolist(),desired=newn[i].tolist(),actual=actual[i].tolist(),old=oldn[i].tolist(),smooth=mm.polygons[int(i//3)].use_smooth,affected=bool(active[i//3])) for i in ii],indent=2))
  assert error.max()<.001,error.max();assert protected()==other
  return float(error.max())
 error=check();np.savez_compressed(H/'geometry-change01.npz',global_vertices=ids,old_positions=v[ids],new_positions=new[ids],normal_loops=loops,desired_normals=newn[loops]);bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True,check_existing=False);bpy.ops.wm.open_mainfile(filepath=str(target),use_scripts=False,load_ui=False);error=check();assert sha(P)==BASE
 r=dict(result='SHORE_FLANK_SOURCE_SAVED_REOPENED',pid=os.getpid(),source=str(target),sha256=sha(target),parent_sha256=BASE,changed_vertices=len(ids),normal_corners=len(loops),normal_max_error=error,split_normal_fan_vertices=len(split_vertices),triangles=len(f),vertices=len(v),source_slots=[x.name for x in bpy.data.objects['SM_Island02_Continuous69'].data.materials],protected_objects=len(other),dry_and_route_exact=True,topology_uvs_colors_materials_exact=True,native_accepted=False)
 (H/'source-manifest.json').write_text(json.dumps(r,indent=2));return r
