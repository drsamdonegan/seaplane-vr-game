"""Versioned Blender source for home root contact; crowns stay in original assets."""
from pathlib import Path
import bpy,os,json,gzip,hashlib,runpy
import numpy as np
from mathutils import Matrix,Quaternion
H=Path(__file__).parent
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def raw(p):return json.loads(gzip.decompress(p.read_bytes()))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def array(seq,attr,width,dtype=np.float32):
 a=np.empty(len(seq)*width,dtype);seq.foreach_get(attr,a);return a.reshape(-1,width) if width>1 else a
def make_mesh(name,sections,ground=False):
 v=[];f=[];uv=[];norm=[]
 for s in sections:
  p=np.asarray(s['vertices_world_cm'] if ground else s['vertices'])/100;p[:,1]*=-1;t=np.asarray(s['triangles']).reshape(-1,3)[:,[0,2,1]];f.extend((t+len(v)).tolist());v.extend(p.tolist())
  if not ground:
   n=np.asarray(s['normals']);n[:,1]*=-1;norm.extend(n.tolist());q=np.asarray(s['uvs']);q[:,1]=1-q[:,1];uv.extend(q.tolist())
 m=bpy.data.meshes.new(name);m.from_pydata(v,[],f);m.update()
 if not ground:
  loops=array(m.loops,'vertex_index',1,np.int32);layer=m.uv_layers.new(name='UVMap');layer.data.foreach_set('uv',np.asarray(uv,np.float32)[loops].ravel());m.polygons.foreach_set('use_smooth',np.ones(len(m.polygons),bool));m.normals_split_custom_set(np.asarray(norm)[loops].tolist())
 return m
def main():
 C=read(H/'config.json');assert os.getpid()==C['owner_pid'];assert not bpy.data.filepath and not bpy.data.is_dirty;assert {o.name for o in bpy.data.objects}=={'Camera','Cube','Light'}
 P=read(H/'fit-proposal.json');D=read(H/'fit-inputs.json');target=H/C['source'];assert not target.exists()
 for o in list(bpy.data.objects):bpy.data.objects.remove(o,do_unlink=True)
 group,sid,did=runpy.run_path(str(H.with_name('root-contact-v001')/'author-source.py'))['group']();group.name='HomeRootContact02'
 meshes={};ground=[]
 for row in D['roots']:
  assert sha(H/row['file'])==row['sha256'];d=raw(H/row['file']);m=make_mesh('OriginalRoot_%02d'%row['group'],d['lods'][0]['sections']);meshes[row['group']]=m
 for row in D['terrain']:
  d=raw(H/row['file']);m=make_mesh(row['label'],d['sections'],True);o=bpy.data.objects.new(row['label'],m);bpy.context.scene.collection.objects.link(o);o['native_component']=row['component'];ground.append(o.name)
 objects=[];S=np.diag([1,-1,1]);changed=[]
 for row in P['rows']:
  gi=row['group'];i=row['instance'];item=D['groups'][gi]['instances'][i];o=bpy.data.objects.new('HomeRoot_%02d_%04d'%(gi,i),meshes[gi]);bpy.context.scene.collection.objects.link(o);q=item['rotation'];rotation=np.asarray(Quaternion((q[3],q[0],q[1],q[2])).to_matrix());mat=np.eye(4);mat[:3,:3]=S@rotation@np.diag(item['scale'])@S;mat[:3,3]=S@np.asarray(row.get('position_cm',item['position']))/100;o.matrix_world=Matrix(mat.tolist());o['native_component']=D['groups'][gi]['component'];o['native_instance']=i;o['root_parameters']=json.dumps(row,sort_keys=True)
  if not row['reason'] and (row['depth_local_cm'] or row['width_delta']):
   mod=o.modifiers.new('Home terrain root contact','NODES');mod.node_group=group;mod.show_viewport=False;mod.show_render=True;getattr(mod.properties.inputs,sid).value=1+row['width_delta'];getattr(mod.properties.inputs,did).value=row['depth_local_cm']/100;changed.append(o.name)
  objects.append(o.name)
 F=runpy.run_path(str(H.with_name('root-contact-v001')/'smooth-fit.py'));checks=[]
 requested={(0,223),(0,111),(19,1),(18,1),(12,0),(7,142),(5,89)}
 for gi,i in sorted(requested):
  row=next(r for r in P['rows'] if r['group']==gi and r['instance']==i)
  if row['reason']:continue
  o=bpy.data.objects['HomeRoot_%02d_%04d'%(gi,i)];m=o.data;v=array(m.vertices,'co',3);loops=array(m.loops,'vertex_index',1,np.int32);n=array(m.corner_normals,'vector',3);expected=F['deform'](v,1+row['width_delta'],row['depth_local_cm']/100);expected_n=F['normals'](v,loops,n,1+row['width_delta'],row['depth_local_cm']/100);mod=o.modifiers[0];mod.show_viewport=True;bpy.context.view_layer.update();ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get());actual=ev.to_mesh()
  try:
   a=array(actual.vertices,'co',3);an=array(actual.corner_normals,'vector',3);pe=float(np.max(np.abs(a-expected)));ne=float(np.max(np.linalg.norm(an-expected_n,axis=1)));assert pe<2e-5 and ne<3e-4,(gi,i,pe,ne);assert np.array_equal(a[v[:,2]>=.65],v[v[:,2]>=.65]);checks.append(dict(group=gi,instance=i,position_error_m=pe,normal_vector_error=ne,upper_geometry_exact=True))
  finally:ev.to_mesh_clear();mod.show_viewport=False
 scene=bpy.context.scene;scene['scope']='Root-contact source only. Original native crown geometry, all LODs, yaw and scale are retained. Ninety-six unsupported roots move to nearby real terrain; runtime reads source-backed positions and root controls.';scene['native_input_sha256']=sha(H/'fit-inputs.json');scene['fit_proposal_sha256']=sha(H/'fit-proposal.json');scene['root_modifier_policy']='Enable an isolated modifier to inspect; all are enabled for render.'
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True,check_existing=False);digest=sha(target);bpy.ops.wm.open_mainfile(filepath=str(target),load_ui=False,use_scripts=False)
 assert len([o for o in bpy.data.objects if o.name.startswith('HomeRoot_')])==len(P['rows']);assert len([o for o in bpy.data.objects if o.name in changed and len(o.modifiers)==1 and o.modifiers[0].show_render and not o.modifiers[0].show_viewport])==P['changed'];assert scene is not None
 result=dict(result='HOME_ROOT_SOURCE_SAVED_REOPENED',source=str(target),sha256=digest,changed=P['changed'],unresolved=len(P['unresolved']),root_objects=len(objects),support_objects=len(ground),checks=checks,fit_sha256=sha(H/'fit-proposal.json'),native_inputs_sha256=sha(H/'fit-inputs.json'),runtime_saved=False,reanchored=len(P['h214']['reanchored']),maximum_translation_cm=max(r['translation_length_cm'] for r in P['h214']['reanchored']),material_bounds_cm=P['h214']['material_bounds_cm'])
 (H/'source-manifest.json').write_text(json.dumps(result,indent=2));return result
