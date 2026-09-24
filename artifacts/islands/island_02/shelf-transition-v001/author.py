"""Apply the reviewed bounded proposal through official Blender MCP only."""
from pathlib import Path
import bpy,numpy as np,json,hashlib,os,runpy,gzip,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent;S=runpy.run_path(str(H/'source.py'));array=S['array'];sha=S['sha'];write=S['write'];P=S['P'];BASE=S['BASE'];TARGET=H/'DriftwoodCove_ShelfFairing01.blend'
def protected():
 helper=runpy.run_path(str(H.with_name('reef-shelf-v001')/'source.py'))['protected'];rows=helper();rows.pop('SM_Island02_Continuous69');return rows
def run():
 assert Path(bpy.data.filepath).resolve()==P.resolve() and not bpy.data.is_dirty and sha(P)==BASE and not TARGET.exists()
 review=json.loads((H/'proposal-review.json').read_text());assert sha(H/'proposal.npz')==review['proposal_sha256']
 d=np.load(H/'terrain-before.npz');p=np.load(H/'proposal.npz');v=d['vertices'];f=d['faces'];mat=d['materials'];new=p['vertices'];affected=p['affected_faces'];o=bpy.data.objects['SM_Island02_Continuous69'];old=o.data
 assert np.array_equal(array(old.vertices,'co',3),v) and np.array_equal(array(old.loops,'vertex_index',dtype=np.int32).reshape(-1,3),f)
 before=protected();assert len(before)==7909;(H/'protected-source.json.gz').write_bytes(gzip.compress(json.dumps(before).encode(),mtime=0))
 mesh_sig=runpy.run_path(str(H.with_name('beach-scatter-v001')/'source.py'))['mesh_sig'];reefs=[obj for obj in bpy.context.scene.objects if obj.name.startswith('Island02_ReefShelf_')];assert len(reefs)==599
 reef_before={obj.name:dict(mesh=mesh_sig(obj.data),matrix=[list(r) for r in obj.matrix_world],position=list(obj.location),quaternion=list(obj.rotation_quaternion),scale=list(obj.scale)) for obj in reefs};write('reef-before.json',reef_before)
 raw=array(old.attributes['custom_normal'].data,'vector',3);original=array(old.corner_normals,'vector',3);uvs={x.name:array(x.data,'uv',2) for x in old.uv_layers};colors={x.name:array(x.data,'color',4) for x in old.color_attributes}
 beach=np.isin(mat,[1,3]);adjacent=np.unique(f[affected]);chosen=beach&np.any(np.isin(f,adjacent),axis=1)
 faces=f[beach];pts=new[faces].astype(float);fn=np.cross(pts[:,1]-pts[:,0],pts[:,2]-pts[:,0]);fn/=np.maximum(np.linalg.norm(fn,axis=1)[:,None],1e-20);acc=np.zeros_like(v,dtype=float)
 for c in range(3):
  a=pts[:,(c+1)%3]-pts[:,c];b=pts[:,(c+2)%3]-pts[:,c];angle=np.arctan2(np.linalg.norm(np.cross(a,b),axis=1),np.einsum('ij,ij->i',a,b));np.add.at(acc,faces[:,c],fn*angle[:,None])
 acc/=np.maximum(np.linalg.norm(acc,axis=1)[:,None],1e-20);pp=new[f[chosen]].astype(float);face=np.cross(pp[:,1]-pp[:,0],pp[:,2]-pp[:,0]);face/=np.maximum(np.linalg.norm(face,axis=1)[:,None],1e-20)
 desired=acc[f[chosen]];dot=np.clip(np.einsum('fci,fi->fc',desired,face),-1,1);cap=math.radians(35);tangent=desired-face[:,None,:]*dot[:,:,None];tangent/=np.maximum(np.linalg.norm(tangent,axis=2)[:,:,None],1e-20);desired=np.where((np.arccos(dot)>cap)[:,:,None],face[:,None,:]*math.cos(cap)+tangent*math.sin(cap),desired)
 nr=raw.reshape(-1,3,3).copy();nr[chosen]=desired.astype(np.float32)
 # Compute each stone's allowed vertical offset before mutating anything.
 bvh=BVHTree.FromObject(o,bpy.context.evaluated_depsgraph_get());newtree=BVHTree.FromPolygons(new.tolist(),f.tolist(),all_triangles=True);adjustments=[];placements=json.loads((H.with_name('reef-clusters-v001')/'placements.json').read_text())
 for row in placements['rows']:
  obj=bpy.data.objects[row['name']];points=[obj.matrix_world@vert.co for vert in obj.data.vertices];oldrel=[];newrel=[];delta=[]
  for point in points:
   a,an,ai,ad=bvh.ray_cast(Vector((point.x,point.y,.05)),Vector((0,0,-1)),8);b,bn,bi,bd=newtree.ray_cast(Vector((point.x,point.y,.05)),Vector((0,0,-1)),8);assert a is not None and b is not None
   oldrel.append(point.z-a.z);newrel.append(point.z-b.z);delta.append(b.z-a.z)
  shift=0.
  if max(abs(x) for x in delta)>1e-5:
   # Preserve the original top exposure, and require actual mesh penetration.
   shift=max(oldrel)-max(newrel)
   assert min(newrel)+shift<-.012 and max(newrel)+shift<.34 and max(p.z for p in points)+shift<-.35
   assert abs(shift)<.4
  row['position_m'][2]+=shift;row['signed_surface_range_m']=[min(newrel)+shift,max(newrel)+shift];row['highest_vertex_m']=max(p.z for p in points)+shift
  co,n,i,dist=newtree.ray_cast(Vector((obj.location.x,obj.location.y,.05)),Vector((0,0,-1)),8);row['terrain_face']=i;row['terrain_material']=int(mat[i]);row['contact_height_m']=float(co.z)
  adjustments.append(dict(name=obj.name,shift_z_m=shift,maximum_surface_change_m=max(abs(x) for x in delta),signed_surface_range_m=row['signed_surface_range_m'],highest_vertex_m=row['highest_vertex_m']))
 assert protected()==before
 mesh=old.copy();mesh.name='SM_Island02_ShelfFairing01';o.data=mesh;mesh.vertices.foreach_set('co',new.reshape(-1));mesh.attributes['custom_normal'].data.foreach_set('vector',nr.reshape(-1));mesh.update()
 for row in adjustments:
  if row['shift_z_m']:bpy.data.objects[row['name']].location.z+=row['shift_z_m']
 bpy.context.view_layer.update();actual=array(mesh.corner_normals,'vector',3);fixed=np.repeat(~chosen,3);assert np.array_equal(actual[fixed],original[fixed])
 def check():
  m=bpy.data.objects['SM_Island02_Continuous69'].data
  assert np.array_equal(array(m.vertices,'co',3),new) and np.array_equal(array(m.loops,'vertex_index',dtype=np.int32).reshape(-1,3),f) and np.array_equal(array(m.polygons,'material_index',dtype=np.int32),mat) and np.array_equal(array(m.corner_normals,'vector',3),actual)
  assert all(np.array_equal(array(x.data,'uv',2),uvs[x.name]) for x in m.uv_layers) and all(np.array_equal(array(x.data,'color',4),colors[x.name]) for x in m.color_attributes)
  assert protected()==before
  for row in adjustments:
   obj=bpy.data.objects[row['name']];prev=reef_before[row['name']];assert mesh_sig(obj.data)==prev['mesh'] and list(obj.location)[:2]==prev['position'][:2] and list(obj.rotation_quaternion)==prev['quaternion'] and list(obj.scale)==prev['scale'];assert abs(obj.location.z-prev['position'][2]-row['shift_z_m'])<1e-6
 check();np.savez_compressed(H/'normal-proposal.npz',changed_faces=np.flatnonzero(chosen),corner_normals=actual,raw_custom_normals=array(mesh.attributes['custom_normal'].data,'vector',3));write('reef-adjustments.json',adjustments);write('placements.json',placements)
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(TARGET),compress=True,check_existing=False);bpy.ops.wm.open_mainfile(filepath=str(TARGET),use_scripts=False,load_ui=False);check()
 report=dict(result='SHELF_FAIRING_SOURCE_SAVED_REOPENED',pid=os.getpid(),source=str(TARGET),sha256=sha(TARGET),parent_sha256=BASE,objects=len(bpy.context.scene.objects),changed_vertices=len(p['changed_vertices']),changed_faces=len(affected),normal_faces=int(chosen.sum()),protected_objects_exact=len(before),all_xy_topology_materials_uv_colors_exact=True,unaffected_corner_normals_exact=True,stones=599,moved_stones=sum(r['shift_z_m']!=0 for r in adjustments),maximum_stone_shift_m=max(abs(r['shift_z_m']) for r in adjustments),stone_meshes_xy_orientation_scale_exact=True,all_172512_stone_vertices_contact_checked=True,highest_stone_vertex_m=max(r['highest_vertex_m'] for r in adjustments),maximum_stone_exposure_m=max(r['signed_surface_range_m'][1] for r in adjustments),proposal_sha256=sha(H/'proposal.npz'),placements_sha256=sha(H/'placements.json'),clean=not bpy.data.is_dirty,native_visual_acceptance=False,whole_goal_accepted=False);write('source-manifest.json',report);return report
