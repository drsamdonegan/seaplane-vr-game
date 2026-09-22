"""Apply the reviewed shore profile, preserve attributes, and reanchor stones."""
from pathlib import Path
import bpy,numpy as np,json,os,runpy,gzip,math
H=Path(__file__).parent;S=runpy.run_path(str(H/'source.py'));array=S['array'];sha=S['sha'];write=S['write'];P=S['P'];BASE=S['BASE'];TARGET=H/'DriftwoodCove_BeachApron01.blend'
def protected():
 rows=runpy.run_path(str(H.with_name('reef-shelf-v001')/'source.py'))['protected']();rows.pop('SM_Island02_Continuous69')
 return {k:v for k,v in rows.items() if not k.startswith('Island02_BeachScatter_')}
def run():
 assert Path(bpy.data.filepath).resolve()==P.resolve() and not bpy.data.is_dirty and sha(P)==BASE and not TARGET.exists()
 review=json.loads((H/'proposal-review.json').read_text());assert review['result']=='SHALLOW_APRON_PROPOSAL' and sha(H/'proposal.npz')==review['proposal_sha256']
 contacts=json.loads((H/'stone-contact-proposal.json').read_text());support=json.loads((H/'other-prop-support.json').read_text())
 assert all(r['new_support_z_m']-r['old_position'][2]>.02 for r in support if r['name'].startswith('Island02_Dressing_'))
 assert all(abs(r['delta_z_m'])<1e-6 for r in support if not r['name'].startswith('Island02_Dressing_'))
 d=np.load(H/'terrain-before.npz');p=np.load(H/'proposal.npz');v=d['vertices'];f=d['faces'];mat=d['materials'];new=p['vertices'];affected=p['affected_faces'];o=bpy.data.objects['SM_Island02_Continuous69'];old=o.data
 assert np.array_equal(array(old.vertices,'co',3),v) and np.array_equal(array(old.loops,'vertex_index',dtype=np.int32).reshape(-1,3),f)
 before=protected();assert len(before)==6054;(H/'protected-source.json.gz').write_bytes(gzip.compress(json.dumps(before).encode(),mtime=0))
 sig=runpy.run_path(str(H.with_name('beach-scatter-v001')/'source.py'))['mesh_sig'];stones=[x for x in bpy.context.scene.objects if x.name.startswith(('Island02_BeachScatter_','Island02_ReefShelf_'))];assert len(stones)==2454
 cache={};stone_before={}
 for obj in stones:
  if obj.data.name not in cache:cache[obj.data.name]=sig(obj.data)
  stone_before[obj.name]=dict(mesh_name=obj.data.name,mesh=cache[obj.data.name],matrix=[list(r) for r in obj.matrix_world],position=list(obj.location),quaternion=list(obj.rotation_quaternion),scale=list(obj.scale))
 write('stone-before.json',stone_before)
 raw=array(old.attributes['custom_normal'].data,'vector',3);original=array(old.corner_normals,'vector',3);uvs={x.name:array(x.data,'uv',2) for x in old.uv_layers};colors={x.name:array(x.data,'color',4) for x in old.color_attributes}
 beach=np.isin(mat,[1,3]);adjacent=np.unique(f[affected]);chosen=beach&np.any(np.isin(f,adjacent),axis=1)
 faces=f[beach];pts=new[faces].astype(float);fn=np.cross(pts[:,1]-pts[:,0],pts[:,2]-pts[:,0]);fn/=np.maximum(np.linalg.norm(fn,axis=1)[:,None],1e-20);acc=np.zeros_like(v,dtype=float)
 for c in range(3):
  a=pts[:,(c+1)%3]-pts[:,c];b=pts[:,(c+2)%3]-pts[:,c];angle=np.arctan2(np.linalg.norm(np.cross(a,b),axis=1),np.einsum('ij,ij->i',a,b));np.add.at(acc,faces[:,c],fn*angle[:,None])
 acc/=np.maximum(np.linalg.norm(acc,axis=1)[:,None],1e-20);pp=new[f[chosen]].astype(float);face=np.cross(pp[:,1]-pp[:,0],pp[:,2]-pp[:,0]);face/=np.maximum(np.linalg.norm(face,axis=1)[:,None],1e-20)
 desired=acc[f[chosen]];dot=np.clip(np.einsum('fci,fi->fc',desired,face),-1,1);cap=math.radians(35);tangent=desired-face[:,None,:]*dot[:,:,None];tangent/=np.maximum(np.linalg.norm(tangent,axis=2)[:,:,None],1e-20);desired=np.where((np.arccos(dot)>cap)[:,:,None],face[:,None,:]*math.cos(cap)+tangent*math.sin(cap),desired)
 nr=raw.reshape(-1,3,3).copy();nr[chosen]=desired.astype(np.float32)
 assert protected()==before
 mesh=old.copy();mesh.name='SM_Island02_BeachApron01';o.data=mesh;mesh.vertices.foreach_set('co',new.reshape(-1));mesh.attributes['custom_normal'].data.foreach_set('vector',nr.reshape(-1));mesh.update()
 shifts={r['name']:r['shift_z_m'] for r in contacts};actual_shifts={}
 for obj in stones:
  delta=shifts.get(obj.name,0)
  if abs(delta)>1e-6:obj.location.z+=delta
  actual_shifts[obj.name]=float(obj.location.z-stone_before[obj.name]['position'][2])
 bpy.context.view_layer.update();actual=array(mesh.corner_normals,'vector',3);fixed=np.repeat(~chosen,3);assert np.array_equal(actual[fixed],original[fixed])
 def check():
  m=bpy.data.objects['SM_Island02_Continuous69'].data
  assert np.array_equal(array(m.vertices,'co',3),new) and np.array_equal(array(m.loops,'vertex_index',dtype=np.int32).reshape(-1,3),f) and np.array_equal(array(m.polygons,'material_index',dtype=np.int32),mat) and np.array_equal(array(m.corner_normals,'vector',3),actual)
  assert all(np.array_equal(array(x.data,'uv',2),uvs[x.name]) for x in m.uv_layers) and all(np.array_equal(array(x.data,'color',4),colors[x.name]) for x in m.color_attributes)
  assert protected()==before
  for name,row in stone_before.items():
   obj=bpy.data.objects[name];assert sig(obj.data)==row['mesh'] and list(obj.location)[:2]==row['position'][:2] and list(obj.rotation_quaternion)==row['quaternion'] and list(obj.scale)==row['scale'];assert obj.location.z-row['position'][2]==actual_shifts[name]
 check();np.savez_compressed(H/'normal-proposal.npz',changed_faces=np.flatnonzero(chosen),corner_normals=actual,raw_custom_normals=array(mesh.attributes['custom_normal'].data,'vector',3))
 write('stone-adjustments.json',[dict(name=name,shift_z_m=delta,original_position=stone_before[name]['position'],position=list(bpy.data.objects[name].location)) for name,delta in actual_shifts.items()])
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(TARGET),compress=True,check_existing=False);bpy.ops.wm.open_mainfile(filepath=str(TARGET),use_scripts=False,load_ui=False);check()
 r=dict(result='BEACH_APRON_SOURCE_SAVED_REOPENED',pid=os.getpid(),source=str(TARGET),sha256=sha(TARGET),parent_sha256=BASE,objects=len(bpy.context.scene.objects),changed_vertices=len(p['changed_vertices']),changed_faces=len(affected),normal_faces=int(chosen.sum()),protected_objects_exact=len(before),all_xy_topology_materials_uv_colors_exact=True,unaffected_corner_normals_exact=True,stones=2454,moved_stones=sum(x!=0 for x in actual_shifts.values()),maximum_stone_shift_m=max(abs(x) for x in actual_shifts.values()),stone_meshes_xy_orientation_scale_exact=True,source_cycles=1,native_cycles=0,proposal_sha256=sha(H/'proposal.npz'),adjustments_sha256=sha(H/'stone-adjustments.json'),grass_prototypes_and_placements_unchanged=True,minimum_measured_grass_root_burial_m=min((r['new_support_z_m']-r['old_position'][2] for r in support if r['name'].startswith('Island02_Dressing_')),default=None),clean=not bpy.data.is_dirty,native_visual_acceptance=False,whole_goal_accepted=False)
 write('source-manifest.json',r);return r
