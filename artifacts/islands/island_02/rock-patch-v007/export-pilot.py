"""Blender MCP: export only the verified stitched sector for a native pilot."""
from pathlib import Path
import bpy,numpy as np,json,hashlib
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game')
OUT=ROOT/'artifacts/islands/island_02/rock-patch-v007'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def run():
 source=OUT/'DriftwoodCove_RockPatch.blend';manifest=json.loads((OUT/'manifest.json').read_text())
 assert sha(source)==manifest['source_sha256'] and Path(bpy.data.filepath).resolve()==source.resolve() and not bpy.data.is_dirty
 review=json.loads((OUT/'geometry-review.json').read_text());assert review['proper_segment_intersections']==0 and not review['missing_outside_triangles'] and review['zero_area_triangles']==0
 roots=json.loads((OUT/'source-scope-root-review.json').read_text().removesuffix('\\n'));assert not roots['failed_roots'] and roots['root_count']==822
 obj=bpy.data.objects['SM_Island02_Sector_08'];v=np.array([tuple(x.co) for x in obj.data.vertices],np.float32)
 path=OUT/(obj.name+'.fbx');assert not path.exists()
 try:
  bpy.ops.object.select_all(action='DESELECT');obj.select_set(True);bpy.context.view_layer.objects.active=obj
  obj.data.vertices.foreach_set('co',(v*100).ravel());obj.data.update();bpy.context.scene.unit_settings.scale_length=.01
  bpy.ops.export_scene.fbx(filepath=str(path),use_selection=True,object_types={'MESH'},global_scale=1,apply_unit_scale=True,
   apply_scale_options='FBX_SCALE_UNITS',use_mesh_modifiers=False,mesh_smooth_type='FACE',use_tspace=True,add_leaf_bones=False,
   bake_anim=False,axis_forward='X',axis_up='Z',use_space_transform=False,bake_space_transform=False,path_mode='STRIP',embed_textures=False)
 finally:bpy.ops.wm.open_mainfile(filepath=str(source),use_scripts=False,load_ui=False)
 mesh=bpy.data.objects['SM_Island02_Sector_08'].data
 assert np.array_equal(v,np.array([tuple(x.co) for x in mesh.vertices],np.float32)) and sha(source)==manifest['source_sha256']
 expected={'SM_Island02_Sector_08':{'vertices_cm':(v*np.array([100,-100,100],np.float32)).tolist()}}
 (OUT/'native-expectations.json').write_text(json.dumps(expected,separators=(',',':'))+'\n')
 report={'result':'ROCK_PATCH_SINGLE_MESH_EXPORTED','name':'SM_Island02_Sector_08','triangles':len(mesh.polygons),'vertices':len(v),
  'fbx_sha256':sha(path),'source_sha256':sha(source),'expectations_sha256':sha(OUT/'native-expectations.json'),
  'material_slots':[m.name for m in mesh.materials],'author_sha256':sha(Path(__file__)),'source_reopened_exact':True}
 (OUT/'export-manifest.json').write_text(json.dumps(report,indent=2)+'\n');return report
