"""Explicit native-local centimetres, original actor transforms retained."""
from pathlib import Path
import bpy,numpy as np,json,hashlib
from mathutils import Vector
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent;SOURCE=H/'HomeEntranceSeabed02.blend'
def main():
 assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==SOURCE.resolve();digest=hashlib.sha256(SOURCE.read_bytes()).hexdigest();report=[];rays={};bpy.context.scene.unit_settings.system='METRIC';bpy.context.scene.unit_settings.scale_length=.01
 keys=['EntranceSeabed'];metadata={r['label'].replace('NavRuntime_SM_NAV_',''):dict(world_transform=r['facts']['world_transform']) for r in json.loads((H/'geometry-inspection.json').read_text())['targets'] if r['label'].startswith('NavRuntime_SM_NAV_')}
 def native(p):return [float(p[0]*100),float(-p[1]*100),float(p[2]*100)]
 for key in keys:
  d=np.load(H/(key+'-geometry.npz'));v=d['vertices'];f=d['triangles'];base=d['base_vertices'];o=bpy.data.objects['HomeEntranceSeabed_02'];changed=np.linalg.norm(v-base,axis=1);ids=np.flatnonzero(changed[f].max(1)>.01);samples=[]
  tree=BVHTree.FromPolygons(v.tolist(),f.tolist(),all_triangles=True)
  for i in ids[np.linspace(0,len(ids)-1,min(96,len(ids))).astype(int)]:
   p=Vector(v[f[i]].mean(0));normal=Vector(np.cross(v[f[i,1]]-v[f[i,0]],v[f[i,2]]-v[f[i,0]])).normalized()
   for sign in [1,-1]:
    start=p+normal*.08*sign;end=p-normal*.08*sign;point,_,_,_=tree.ray_cast(start,(end-start).normalized(),.17)
    if point is None or (point-p).length>.0005:continue
    samples.append(dict(start_cm=native(start),end_cm=native(end),expected_cm=native(p)))
  rays[key]=samples
  for other in bpy.context.selected_objects:other.select_set(False)
  o.hide_set(False);o.hide_viewport=False;o.select_set(True);bpy.context.view_layer.objects.active=o
  tr=metadata[key]['world_transform'];local=v.copy()*100;local[:,1]*=-1;local=(local-np.array(tr[:3]))/np.array(tr[7:]);local[:,1]*=-1;o.data.vertices.foreach_set('co',local.ravel());o.data.update();out=H/(o.name+'.fbx');assert not out.exists()
  assert 'FINISHED' in bpy.ops.export_scene.fbx(filepath=str(out),use_selection=True,object_types={'MESH'},global_scale=1,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',use_mesh_modifiers=False,mesh_smooth_type='FACE',use_tspace=True,add_leaf_bones=False,bake_anim=False,axis_forward='X',axis_up='Z',use_space_transform=False,bake_space_transform=False,path_mode='STRIP',embed_textures=False)
  from io_scene_fbx import parse_fbx
  root,_=parse_fbx.parse(str(out));objects=next(e for e in root.elems if e.id==b'Objects');g=next(e for e in objects.elems if e.id==b'Geometry');fv=np.array(next(e for e in g.elems if e.id==b'Vertices').props[0]).reshape(-1,3);idx=np.array(next(e for e in g.elems if e.id==b'PolygonVertexIndex').props[0]);assert (idx<0).sum()==len(f) and abs(fv-local).max()<.005
  report.append(dict(key=key,file=str(out),sha256=hashlib.sha256(out.read_bytes()).hexdigest(),triangles=len(f),vertices=len(v),bounds_cm=[fv.min(0).tolist(),fv.max(0).tolist()],contacts=len(samples)))
 bpy.ops.wm.open_mainfile(filepath=str(SOURCE),load_ui=False,use_scripts=False);assert not bpy.data.is_dirty and hashlib.sha256(SOURCE.read_bytes()).hexdigest()==digest
 (H/'contact-rays.json').write_text(json.dumps(rays,indent=2));result=dict(result='ENTRANCE_SEABED_CM_EXPORT_VERIFIED',source_sha256=digest,meshes=report);(H/'export.json').write_text(json.dumps(result,indent=2));return result
