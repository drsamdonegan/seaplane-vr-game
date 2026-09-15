"""Blender MCP: export the four reviewed complete-face sections for an unsaved native comparison."""
from pathlib import Path
import bpy,numpy as np,json,hashlib,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game');OUT=ROOT/'artifacts/islands/island_02/rim-v008'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def run():
 source=OUT/'DriftwoodCove_Rim.blend';manifest=json.loads((OUT/'manifest.json').read_text())
 assert sha(source)==manifest['source_sha256'] and Path(bpy.data.filepath).resolve()==source.resolve() and not bpy.data.is_dirty
 review=json.loads((OUT/'geometry-review.json').read_text());assert all(not x['proper_intersections'] and not x['zero_area_triangles'] for x in review['records'])
 roots=json.loads((OUT/'source-scope-root-review.json').read_text().removesuffix('\\n'));assert not roots['failed_roots'] and roots['root_count']==822
 records=[];expected={};rays=[]
 for name in ['SM_Island02_Sector_07', 'SM_Island02_Sector_08']:
  obj=bpy.data.objects[name];v=np.array([tuple(x.co) for x in obj.data.vertices],np.float32);path=OUT/(name+'.fbx');assert not path.exists()
  row={'name':name,'native_name':obj.data.name,'vertices':len(v),'triangles':len(obj.data.polygons),'material_slots':[m.name for m in obj.data.materials]}
  expected[name]={'vertices_cm':(v*np.array([100,-100,100],np.float32)).tolist()}
  try:
   bpy.ops.object.select_all(action='DESELECT');obj.select_set(True);bpy.context.view_layer.objects.active=obj;obj.data.vertices.foreach_set('co',(v*100).ravel());obj.data.update();bpy.context.scene.unit_settings.scale_length=.01
   bpy.ops.export_scene.fbx(filepath=str(path),use_selection=True,object_types={'MESH'},global_scale=1,apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',use_mesh_modifiers=False,mesh_smooth_type='FACE',use_tspace=True,add_leaf_bones=False,bake_anim=False,axis_forward='X',axis_up='Z',use_space_transform=False,bake_space_transform=False,path_mode='STRIP',embed_textures=False)
  finally:bpy.ops.wm.open_mainfile(filepath=str(source),use_scripts=False,load_ui=False)
  assert np.array_equal(v,np.array([tuple(x.co) for x in bpy.data.objects[name].data.vertices],np.float32)) and sha(source)==manifest['source_sha256']
  row['fbx_sha256']=sha(path);records.append(row)
 trees=[(x.name,BVHTree.FromObject(x,bpy.context.evaluated_depsgraph_get())) for x in bpy.data.objects if x.name.startswith('SM_Island02_')]
 for angle in [76,82,88,94,100,106]:
  rad=math.radians(angle)
  for z in [5,14,24,34]:
   a=Vector((55*math.cos(rad),-(161.16+55*math.sin(rad)),z));b=Vector((115*math.cos(rad),-(161.16+115*math.sin(rad)),z));hits=[]
   for name,tree in trees:
    p,n,f,d=tree.ray_cast(a,(b-a).normalized(),60)
    if p is not None:hits.append((d,name,tuple(p),f))
   assert hits;d,name,p,f=min(hits);assert name in [r['name'] for r in records]
   rays.append({'label':str(angle)+'-z'+str(z),'start_m':[a.x,-a.y,a.z],'end_m':[b.x,-b.y,b.z],'hit_m':[p[0],-p[1],p[2]],'mesh':name,'triangle':f})
 # Forty contacts cover unchanged inner faces and the edited high shoulder surfaces.
 for name in ['SM_Island02_Sector_07','SM_Island02_Sector_08']:
  obj=bpy.data.objects[name];tree=next(tree for n,tree in trees if n==name)
  for col in [30,55,80,105]:
   for row in [133,134]:
    v=obj.data.vertices[col*232+row].co;a=Vector((v.x,v.y,110));b=Vector((v.x,v.y,0));p,n,f,d=tree.ray_cast(a,Vector((0,0,-1)),110)
    assert p is not None
    rays.append(dict(label=name+'-rim-'+str(col)+'-'+str(row),start_m=[a.x,-a.y,a.z],end_m=[b.x,-b.y,b.z],hit_m=[p.x,-p.y,p.z],mesh=name,triangle=f))
 (OUT/'source-contact-rays.json').write_text(json.dumps({'source_sha256':sha(source),'rays':rays},indent=2)+chr(10))
 (OUT/'native-expectations.json').write_text(json.dumps(expected,separators=(',',':'))+chr(10))
 report={'result':'RIM_TWO_MESHES_EXPORTED','meshes':records,'source_sha256':sha(source),'expectations_sha256':sha(OUT/'native-expectations.json'),'plants_sha256':sha(OUT/'plant-manifest.json'),'contacts_sha256':sha(OUT/'source-contact-rays.json'),'author_sha256':sha(Path(__file__)),'source_reopened_exact':True}
 (OUT/'export-manifest.json').write_text(json.dumps(report,indent=2)+chr(10));return report
