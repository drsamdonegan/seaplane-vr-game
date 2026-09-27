"""Blender MCP export with explicit centimetres and source contact samples."""
from pathlib import Path
import bpy,numpy as np,json,hashlib,runpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent;S=runpy.run_path(str(H/'source.py'));arr=S['arr']
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 proof=json.loads((H/'source-manifest.json').read_text());source=Path(proof['source']);assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==source.resolve() and sha(source)==proof['sha256']
 o=bpy.data.objects['HomeBankOutline01'];m=o.data;v=arr(m.vertices,'co',3);f=arr(m.loops,'vertex_index',dtype=np.int32).reshape(-1,3);d=np.load(H/'proposal03.npz');changed=np.linalg.norm(v-d['previous_vertices'],axis=1)>.001;ids=np.flatnonzero(changed[f].any(1));tree=BVHTree.FromPolygons(v.tolist(),f.tolist(),all_triangles=True);rays=[]
 def native(p):return [float(p[0]*100),float(-9025-p[1]*100),float(p[2]*100)]
 for i in ids[np.linspace(0,len(ids)-1,96).astype(int)]:
  t=v[f[i]];p=Vector(t.mean(0));normal=Vector(np.cross(t[1]-t[0],t[2]-t[0])).normalized()
  if normal.length<.9:continue
  for sign in [1,-1]:
   start=p+normal*.08*sign;end=p-normal*.08*sign;hit,_,_,_=tree.ray_cast(start,(end-start).normalized(),.17)
   if hit is not None and (hit-p).length<.0005:rays.append(dict(start_cm=native(start),end_cm=native(end),expected_cm=native(p)))
 for row in json.loads((H/'dressing-proposal.json').read_text())['rows']:
  p=list(row['new_world_cm']);p[2]-=row['retained_origin_offset_m']*100;start=p.copy();end=p.copy();start[2]+=10;end[2]-=10;rays.append(dict(start_cm=start,end_cm=end,expected_cm=p))
 bpy.context.scene.unit_settings.system='METRIC';bpy.context.scene.unit_settings.scale_length=.01;bpy.ops.object.select_all(action='DESELECT');o.hide_set(False);o.hide_viewport=False;o.select_set(True);bpy.context.view_layer.objects.active=o
 m.vertices.foreach_set('co',(v*np.float32(100)).ravel());m.update();vc=arr(m.vertices,'co',3);mat=arr(m.polygons,'material_index',dtype=np.int32);n=arr(m.corner_normals,'vector',3).reshape(-1,3,3);uv=arr(m.uv_layers[0].data,'uv',2).reshape(-1,3,2);slots=[x.name for x in m.materials]
 np.savez_compressed(H/'native-expectations.npz',vertices_cm=vc*np.array([1,-1,1],np.float32),triangles=f,normals=n*np.array([1,-1,1],np.float32),material_indices=mat,corner_uv=uv)
 path=H/'HomeBankOutline01.fbx';assert not path.exists()
 assert 'FINISHED' in bpy.ops.export_scene.fbx(filepath=str(path),use_selection=True,object_types={'MESH'},global_scale=1,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',use_mesh_modifiers=False,mesh_smooth_type='FACE',use_tspace=True,add_leaf_bones=False,bake_anim=False,axis_forward='X',axis_up='Z',use_space_transform=False,bake_space_transform=False,path_mode='STRIP',embed_textures=False)
 bpy.ops.wm.open_mainfile(filepath=str(source),load_ui=False,use_scripts=False);assert not bpy.data.is_dirty and sha(source)==proof['sha256']
 (H/'contact-rays.json').write_text(json.dumps(rays,indent=2));report=dict(result='SOURCE_CM_EXPORT_SAVED',source=str(source),source_sha256=proof['sha256'],fbx=str(path),fbx_sha256=sha(path),mesh='HomeBankOutline01',triangles=len(f),vertices=len(v),source_slots=slots,expectations_sha256=sha(H/'native-expectations.npz'),contacts=len(rays));(H/'export-manifest.json').write_text(json.dumps(report,indent=2));return report
