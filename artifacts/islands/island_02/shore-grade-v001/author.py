"""Author the reviewed conforming mesh with parent-interpolated data through MCP."""
from pathlib import Path
import bpy,numpy as np,json,os,runpy,gzip,math
H=Path(__file__).parent;S=runpy.run_path(str(H/'source.py'));array=S['array'];sha=S['sha'];write=S['write'];P=S['P'];BASE=S['BASE']

def protected():
 rows=runpy.run_path(str(H.with_name('reef-shelf-v001')/'source.py'))['protected']();rows.pop('SM_Island02_Continuous69')
 return {k:v for k,v in rows.items() if not k.startswith('Island02_BeachScatter_')}

def run():
 cfg=json.loads((H/'profile-config.json').read_text());target=H/cfg['target_blend']
 assert Path(bpy.data.filepath).resolve()==P.resolve() and not bpy.data.is_dirty and sha(P)==BASE and not target.exists()
 d=np.load(H/'terrain-before.npz');p=np.load(H/'proposal.npz');patch=np.load(H/'grade-patch.npz');review=json.loads((H/'assembly-review.json').read_text());assert sha(H/'proposal.npz')==review['proposal_sha256'] and sha(H/'grade-patch.npz')==review['patch_sha256']
 v=d['vertices'];f=d['faces'];new=p['vertices'];faces=p['faces'];parents=p['parents'];cut=int(p['unchanged_face_count']);bf=patch['barycentric'];pf=patch['parents'];ids=patch['global_vertex_ids'];pn=len(ids)
 o=bpy.data.objects['SM_Island02_Continuous69'];old=o.data;assert np.array_equal(array(old.vertices,'co',3),v)
 contacts=json.loads((H/'stone-contact-proposal.json').read_text());support=json.loads((H/'other-prop-support.json').read_text());assert max(abs(r['delta_z_m']) for r in support)==0
 before=protected();assert len(before)==6054;(H/'protected-source.json.gz').write_bytes(gzip.compress(json.dumps(before).encode(),mtime=0))
 sig=runpy.run_path(str(H.with_name('beach-scatter-v001')/'source.py'))['mesh_sig'];stones=[x for x in bpy.context.scene.objects if x.name.startswith(('Island02_BeachScatter_','Island02_ReefShelf_'))];assert len(stones)==2454
 cache={};stone_before={}
 for obj in stones:
  if obj.data.name not in cache:cache[obj.data.name]=sig(obj.data)
  stone_before[obj.name]=dict(mesh_name=obj.data.name,mesh=cache[obj.data.name],position=list(obj.location),quaternion=list(obj.rotation_quaternion),scale=list(obj.scale))
 write('stone-before.json',stone_before)
 raw=array(old.attributes['custom_normal'].data,'vector',3).reshape(-1,3,3);old_effective=array(old.corner_normals,'vector',3).reshape(-1,3,3)
 normal=np.concatenate([raw[parents[:cut]],np.einsum('fij,fjk->fik',bf,raw[pf]).astype(np.float32)])
 # Angle-weighted geometric normals for the revised sediment; retain original
 # normals on its boundary so unchanged neighbouring terrain shading is preserved.
 pv=patch['vertices'].astype(float);lf=patch['faces'];pts=pv[lf];fn=np.cross(pts[:,1]-pts[:,0],pts[:,2]-pts[:,0]);fn/=np.maximum(np.linalg.norm(fn,axis=1)[:,None],1e-20);acc=np.zeros_like(pv)
 for j in range(3):
  a=pts[:,(j+1)%3]-pts[:,j];b=pts[:,(j+2)%3]-pts[:,j];angle=np.arctan2(np.linalg.norm(np.cross(a,b),axis=1),np.einsum('fi,fi->f',a,b));np.add.at(acc,lf[:,j],fn*angle[:,None])
 acc/=np.maximum(np.linalg.norm(acc,axis=1)[:,None],1e-20);desired=acc[lf];dot=np.clip(np.einsum('fci,fi->fc',desired,fn),-1,1);cap=math.radians(35);tan=desired-fn[:,None,:]*dot[:,:,None];tan/=np.maximum(np.linalg.norm(tan,axis=2)[:,:,None],1e-20);desired=np.where((np.arccos(dot)>cap)[:,:,None],fn[:,None,:]*math.cos(cap)+tan*math.sin(cap),desired)
 changed_faces=np.any(patch['vertices'][lf]!=patch['original_vertices'][lf],axis=(1,2));desired[~changed_faces]=normal[cut:][~changed_faces]
 boundary=np.isin(lf,patch['boundary_vertices']);desired[boundary]=normal[cut:][boundary];normal[cut:]=desired.astype(np.float32)
 uvold=array(old.uv_layers.active.data,'uv',2).reshape(-1,3,2);uv=np.concatenate([uvold[parents[:cut]],np.einsum('fij,fjk->fik',bf,uvold[pf]).astype(np.float32)])
 colorold=array(old.color_attributes['BeachContactMask'].data,'color',4)
 # Shared vertices have the same POINT color irrespective of their parent face.
 interpolated=np.einsum('fij,fjk->fik',bf,colorold[f[pf]]).astype(np.float32);patchcolor=np.zeros((len(pv),4),np.float32);patchcolor[lf.reshape(-1)]=interpolated.reshape(-1,4)
 assert np.max(np.abs(patchcolor[lf]-interpolated))<2e-7
 colors=np.concatenate([colorold,patchcolor[pn:]]);assert np.array_equal(colors[:len(v)],colorold)
 old_edges=array(old.edges,'vertices',2,dtype=np.int32);old_sharp=array(old.attributes['sharp_edge'].data,'value',dtype=np.bool_)
 base=len(new);edge_keys=np.min(old_edges,axis=1).astype(np.int64)*base+np.max(old_edges,axis=1);order=np.argsort(edge_keys);sorted_keys=edge_keys[order]
 # A child edge lying on a parent edge inherits that original edge's sharp flag.
 # Barycentric midpoint coordinates are exact dyadic values, including their zeros.
 child_sharp_keys=[]
 for j in range(3):
  for k in range(3):
   on=(bf[:,j,k]==0)&(bf[:,(j+1)%3,k]==0)
   pe=f[pf[on]][:,[((k+1)%3),((k+2)%3)]];pk=pe.min(1).astype(np.int64)*base+pe.max(1);flag=old_sharp[order[np.searchsorted(sorted_keys,pk)]]
   ce=faces[cut:][on][:,[j,(j+1)%3]][flag];child_sharp_keys.extend((ce.min(1).astype(np.int64)*base+ce.max(1)).tolist())
 mesh=bpy.data.meshes.new(cfg['target_mesh']);mesh.vertices.add(len(new));mesh.vertices.foreach_set('co',new.reshape(-1));mesh.loops.add(len(faces)*3);mesh.loops.foreach_set('vertex_index',faces.reshape(-1));mesh.polygons.add(len(faces));mesh.polygons.foreach_set('loop_start',np.arange(len(faces),dtype=np.int32)*3);mesh.polygons.foreach_set('loop_total',np.full(len(faces),3,np.int32))
 for material in old.materials:mesh.materials.append(material)
 mesh.polygons.foreach_set('material_index',p['materials']);smooth=array(old.polygons,'use_smooth',dtype=np.bool_)[parents];smooth[cut:]=True;mesh.polygons.foreach_set('use_smooth',smooth);mesh.update(calc_edges=True)
 mesh.uv_layers.new(name='UVMap').data.foreach_set('uv',uv.reshape(-1));mesh.color_attributes.new(name='BeachContactMask',type='FLOAT_COLOR',domain='POINT').data.foreach_set('color',colors.reshape(-1));mesh.color_attributes.active_color=mesh.color_attributes['BeachContactMask']
 attr=mesh.attributes.new(name='custom_normal',type='FLOAT_VECTOR',domain='CORNER');attr.data.foreach_set('vector',normal.reshape(-1))
 ne=array(mesh.edges,'vertices',2,dtype=np.int32);keys=np.min(ne,axis=1).astype(np.int64)*base+np.max(ne,axis=1);ix=np.searchsorted(sorted_keys,keys);valid=ix<len(sorted_keys);valid[valid]=sorted_keys[ix[valid]]==keys[valid];sharp=np.zeros(len(ne),bool);sharp[valid]=old_sharp[order[ix[valid]]];sharp[np.isin(keys,child_sharp_keys)]=True;sharp_attr=mesh.attributes.get('sharp_edge') or mesh.attributes.new(name='sharp_edge',type='BOOLEAN',domain='EDGE');sharp_attr.data.foreach_set('value',sharp)
 mesh.update();o.data=mesh
 shifts={r['name']:r['shift_z_m'] for r in contacts};actual_shifts={}
 for obj in stones:
  delta=shifts.get(obj.name,0)
  if abs(delta)>1e-6:obj.location.z+=delta
  actual_shifts[obj.name]=float(obj.location.z-stone_before[obj.name]['position'][2])
 bpy.context.view_layer.update();effective=array(mesh.corner_normals,'vector',3).reshape(-1,3,3);assert np.array_equal(effective[:cut],old_effective[parents[:cut]])
 def check():
  m=bpy.data.objects['SM_Island02_Continuous69'].data
  assert np.array_equal(array(m.vertices,'co',3),new) and np.array_equal(array(m.loops,'vertex_index',dtype=np.int32).reshape(-1,3),faces)
  assert np.array_equal(array(m.polygons,'material_index',dtype=np.int32),p['materials']) and np.array_equal(array(m.uv_layers.active.data,'uv',2).reshape(-1,3,2),uv)
  assert np.array_equal(array(m.color_attributes['BeachContactMask'].data,'color',4),colors) and np.array_equal(array(m.corner_normals,'vector',3).reshape(-1,3,3),effective)
  assert protected()==before
  for name,row in stone_before.items():
   obj=bpy.data.objects[name];assert sig(obj.data)==row['mesh'] and list(obj.location)[:2]==row['position'][:2] and list(obj.rotation_quaternion)==row['quaternion'] and list(obj.scale)==row['scale'];assert obj.location.z-row['position'][2]==actual_shifts[name]
 check();np.savez_compressed(H/'expected-colors.npz',vertex_rgba=colors)
 write('stone-adjustments.json',[dict(name=name,shift_z_m=delta,original_position=stone_before[name]['position'],position=list(bpy.data.objects[name].location)) for name,delta in actual_shifts.items()])
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True,check_existing=False);bpy.ops.wm.open_mainfile(filepath=str(target),use_scripts=False,load_ui=False);check();assert sha(P)==BASE
 result=dict(result='SHORE_GRADE_SOURCE_SAVED_REOPENED',pid=os.getpid(),source=str(target),sha256=sha(target),parent_sha256=BASE,objects=len(bpy.context.scene.objects),vertices=len(new),triangles=len(faces),unchanged_triangles=cut,refined_triangles=len(faces)-cut,protected_objects_exact=len(before),source_boundary_geometry_exact=True,outside_triangle_uv_material_normal_exact=True,existing_vertex_colors_exact=True,new_vertex_colors_parent_interpolated=True,new_corner_uv_parent_interpolated=True,stones=2454,moved_stones=sum(x!=0 for x in actual_shifts.values()),maximum_stone_shift_m=max(abs(x) for x in actual_shifts.values()),stone_meshes_xy_orientation_scale_exact=True,source_cycles=1,native_cycles=0,proposal_sha256=sha(H/'proposal.npz'),adjustments_sha256=sha(H/'stone-adjustments.json'),clean=not bpy.data.is_dirty,native_visual_acceptance=False,whole_goal_accepted=False)
 write('source-manifest.json',result);return result
