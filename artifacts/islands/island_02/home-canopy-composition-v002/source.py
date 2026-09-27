"""Blender MCP placement layer for retained production woodland assets."""
from pathlib import Path
import bpy,json,hashlib,os
from mathutils import Matrix,Quaternion,Vector
H=Path(__file__).parent;R=H.parents[3]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def inspect():
 assert os.getpid()==read(H/'blender-owner.json')['pid'] and not bpy.data.is_dirty
 r=dict(result='CLEAN_PLACEMENT_SESSION_INSPECTED',pid=os.getpid(),filepath=bpy.data.filepath,objects=[o.name for o in bpy.data.objects])
 (H/'source-inspection.json').write_text(json.dumps(r,indent=2));return r
def author():
 assert (H/'source-inspection.json').exists() and not bpy.data.is_dirty and os.getpid()==read(H/'blender-owner.json')['pid']
 config=read(H/'composition02.json');path=H/(config['proposal_stem']+'.json');proposal=read(path);out=H/'HomeCanopyComposition02.blend';assert not out.exists()
 assert proposal['world_sha256']==sha(H/'world-baseline.json.gz')
 assets={}
 for g in proposal['groups']:
  for asset in [g['mesh']]+g['materials']:
   p=R/'unreal/SeaplaneVR/Content'/(asset.split('.')[0][6:]+'.uasset');assets[asset]=dict(file=str(p),sha256=sha(p))
 bpy.ops.wm.read_homefile(use_empty=True,use_factory_startup=True)
 reflect=Matrix.Diagonal((1,-1,1,1))
 def matrix(p):
  return reflect@Matrix.LocRotScale(Vector([x*.01 for x in p[:3]]),Quaternion((p[6],p[3],p[4],p[5])),Vector(p[7:]))@reflect
 for g in proposal['groups']:
  parent=bpy.data.objects.new(g['label'],None);bpy.context.scene.collection.objects.link(parent);parent.matrix_world=matrix(g['component_transform']);parent.empty_display_type='PLAIN_AXES';parent.empty_display_size=.3
  parent['native_component']=g['component'];parent['native_mesh']=g['mesh'];parent['native_materials']=json.dumps(g['materials'])
  for source_index,p in zip(g['retained_source_indices'],g['after']):
   o=bpy.data.objects.new(g['label']+'_'+str(source_index).zfill(4),None);bpy.context.scene.collection.objects.link(o);o.parent=parent;o.matrix_local=matrix(p);o.empty_display_type='CONE';o.empty_display_size=1
   o['native_source_index']=source_index;o['native_transform']=json.dumps(p);o['native_mesh']=g['mesh']
 text=bpy.data.texts.new('H224_WoodlandPlacement.json');text.write(json.dumps(proposal,sort_keys=True));assets_text=bpy.data.texts.new('H224_UnchangedAssets.json');assets_text.write(json.dumps(assets,sort_keys=True))
 bpy.context.scene['scope']='Placement-only woodland composition; mesh/material geometry remains in the referenced unchanged production assets.'
 bpy.context.scene['proposal_sha256']=sha(path);bpy.context.scene['source_world_sha256']=proposal['world_sha256']
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True);digest=sha(out);bpy.ops.wm.open_mainfile(filepath=str(out),load_ui=False,use_scripts=False)
 assert not bpy.data.is_dirty and len(bpy.data.objects)==proposal['trees_after']+len(proposal['groups'])
 assert json.loads(bpy.data.texts['H224_WoodlandPlacement.json'].as_string())==proposal
 r=dict(result='WOODLAND_PLACEMENT_SOURCE_SAVED_REOPENED',source=str(out),sha256=digest,proposal_sha256=sha(path),trees_before=proposal['trees_before'],trees_after=proposal['trees_after'],removed=proposal['removed_count'],groups=len(proposal['groups']),referenced_assets=assets,pid=os.getpid(),native_visual_review_pending=True)
 (H/'source-manifest.json').write_text(json.dumps(r,indent=2));return r
