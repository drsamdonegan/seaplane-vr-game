"""Bring the full Blender scene to the visually reviewed native art scale."""
from pathlib import Path
import bpy,json,runpy,copy,os,hashlib
H=Path('C:/Users/User/Desktop/seaplane-vr-game/artifacts/islands/island_02/ground-dressing-v001')
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def run():
 manifest=json.loads((H/'source-manifest.json').read_text());target=Path(manifest['source']);assert sha(target)==manifest['sha256'];bpy.ops.wm.open_mainfile(filepath=str(target),use_scripts=False,load_ui=False)
 protected=json.loads((H/'protected-source.json').read_text());sig=runpy.run_path(str(H.with_name('massing-v035')/'author-qualified-source.py'))['signature']
 def verify_original():
  cache={}
  for name,want in protected.items():
   o=bpy.data.objects[name];key=o.data.as_pointer()
   if key not in cache:cache[key]=sig(o)
   row=copy.deepcopy(cache[key]);row['matrix']=[list(r) for r in o.matrix_world];assert json.loads(json.dumps(row))==want,name
  proposal=json.loads((H.with_name('root-contact-v001')/'proposal.json').read_text());g=bpy.data.node_groups['Island02_SmoothRootContact'];sockets={x.name:x.identifier for x in g.interface.items_tree if x.item_type=='SOCKET' and x.in_out=='INPUT'}
  for row in proposal['rows']:
   o=bpy.data.objects[row['name']]
   if row['trials']:
    m=o.modifiers[0];assert len(o.modifiers)==1 and m.node_group==g and m.show_render and not m.show_viewport
    assert abs(getattr(m.properties.inputs,sockets['Root Width']).value-row['shrink'])<1e-7 and abs(getattr(m.properties.inputs,sockets['Root Depth']).value-row['depth_local_m'])<1e-7
   else:assert not o.modifiers
  return len(cache)
 meshes=verify_original();rows=json.loads((H/'placements-retained.json').read_text())['rows']
 for row in rows:
  o=bpy.data.objects[row['name']];assert max(abs(a-b) for a,b in zip([o.location.x,-o.location.y,o.location.z],row['position_m']))<1e-6;o.scale=row['scale']
 bpy.context.view_layer.update();assert len(bpy.context.scene.objects)==823+len(rows)
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True,check_existing=False);bpy.ops.wm.open_mainfile(filepath=str(target),use_scripts=False,load_ui=False);verify_original()
 for row in rows:
  o=bpy.data.objects[row['name']];assert max(abs(a-b) for a,b in zip(o.scale,row['scale']))<5e-7,row['name']
 (H/'source-manifest-initial.json').write_text(json.dumps(manifest,indent=2));manifest.update(sha256=sha(target),placements_sha256=sha(H/'placements-retained.json'),placements_file='placements-retained.json',final_art_scale_synchronized=True,native_material_note='Native grass clip/value and pebble colour graph are runtime art settings in native-art-refinement.json; source surface preview remains approximate.');(H/'source-manifest.json').write_text(json.dumps(manifest,indent=2))
 native=json.loads((H/'study-manifest.json').read_text());native.update(source_sha256=manifest['sha256'],source_final_scale_sync='sync-source-proof.json');(H/'study-manifest.json').write_text(json.dumps(native,indent=2))
 r=dict(result='GROUND_DRESSING_FINAL_SOURCE_SAVED_REOPENED',pid=os.getpid(),source_sha256=manifest['sha256'],original_823_geometry_poses_exact=True,root_231_parameters_exact=True,dressing_5282_scales_match_native=True,unique_original_meshes_verified=meshes,source_object_count=len(bpy.context.scene.objects));(H/'sync-source-proof.json').write_text(json.dumps(r,indent=2));return r
