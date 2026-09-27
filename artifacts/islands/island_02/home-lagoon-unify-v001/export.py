"""Blender MCP: save explicit-centimetre assets and focused static contact samples."""
from pathlib import Path
import bpy,numpy as np,json,hashlib
from mathutils import Vector
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent;SOURCE=H/'HomeLagoonUnited.blend'
def main(keys=None):
 assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==SOURCE.resolve();sha=hashlib.sha256(SOURCE.read_bytes()).hexdigest();keys=keys or json.loads((H/'config.json').read_text())['keys'];report=[];rays={}
 if len(keys)==1:
  report=[r for r in json.loads((H/'export.json').read_text())['meshes'] if r['key'] not in keys];rays=json.loads((H/'contact-rays.json').read_text())
 def native(p):return [float(p[0]*100),float(-9025-p[1]*100),float(p[2]*100)]
 bpy.context.scene.unit_settings.system='METRIC';bpy.context.scene.unit_settings.scale_length=.01
 for key in keys:
  o=bpy.data.objects['HomeUnited_'+key+'_01'];d=np.load(H/(key+'-geometry.npz'));v=d['vertices'];f=d['triangles'];base=d['base_vertices'];changed=(abs(d['delta_m'][f]).max(1)>.01);idx=np.flatnonzero(changed);ids=idx[np.linspace(0,len(idx)-1,96).astype(int)];samples=[]
  tree=BVHTree.FromPolygons(v.tolist(),f.tolist(),all_triangles=True)
  for i in ids:
   p=Vector(v[f[i]].mean(0));normal=Vector(np.cross(v[f[i,1]]-v[f[i,0]],v[f[i,2]]-v[f[i,0]])).normalized()
   if normal.length<.9:continue
   for sign in [1,-1]:
    start=p+normal*.08*sign;end=p-normal*.08*sign;point,_,_,_=tree.ray_cast(start,(end-start).normalized(),.17)
    if point is None or (point-p).length>.0005:continue
    samples.append(dict(start_cm=native(start),end_cm=native(end),expected_cm=native(p)))
  rays[key]=samples
  for other in bpy.context.selected_objects:other.select_set(False)
  o.hide_set(False);o.hide_viewport=False;o.select_set(True);bpy.context.view_layer.objects.active=o;o.data.vertices.foreach_set('co',(np.array([p.co[:] for p in o.data.vertices])*100).ravel());o.data.update();out=H/(o.name+'.fbx');assert not out.exists()
  assert 'FINISHED' in bpy.ops.export_scene.fbx(filepath=str(out),use_selection=True,object_types={'MESH'},global_scale=1,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',use_mesh_modifiers=False,mesh_smooth_type='FACE',use_tspace=True,add_leaf_bones=False,bake_anim=False,axis_forward='X',axis_up='Z',use_space_transform=False,bake_space_transform=False,path_mode='STRIP',embed_textures=False)
  from io_scene_fbx import parse_fbx
  root,_=parse_fbx.parse(str(out));objects=next(e for e in root.elems if e.id==b'Objects');g=next(e for e in objects.elems if e.id==b'Geometry');fv=np.array(next(e for e in g.elems if e.id==b'Vertices').props[0]).reshape(-1,3);idx=np.array(next(e for e in g.elems if e.id==b'PolygonVertexIndex').props[0]);assert (idx<0).sum()==len(f) and abs(fv-v*100).max()<.003
  report.append(dict(key=key,file=str(out),sha256=hashlib.sha256(out.read_bytes()).hexdigest(),triangles=len(f),vertices=len(v),bounds_cm=[fv.min(0).tolist(),fv.max(0).tolist()],contacts=len(samples)))
 bpy.ops.wm.open_mainfile(filepath=str(SOURCE),load_ui=False,use_scripts=False);assert not bpy.data.is_dirty and hashlib.sha256(SOURCE.read_bytes()).hexdigest()==sha
 (H/'contact-rays.json').write_text(json.dumps(rays,indent=2));result=dict(result='SIX_RAW_CM_EXPORTS_VERIFIED',source_sha256=sha,meshes=report);(H/'export.json').write_text(json.dumps(result,indent=2));return result
def backing():
 old=H/'HomeUnited_Backing_01.fbx';backup=H/'HomeUnited_Backing_01-before-alignment.fbx';assert old.exists() and not backup.exists();old.rename(backup);return main(['Backing'])
def precision():
 old=H/'HomeUnited_East01_01.fbx';backup=H/'HomeUnited_East01_01-before-precision.fbx';assert old.exists() and not backup.exists();old.rename(backup);return main(['East01'])
