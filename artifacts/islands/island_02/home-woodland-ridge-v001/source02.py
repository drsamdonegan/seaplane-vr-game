"""Persist native-supported small-plant corrections without changing crown geometry."""
from pathlib import Path
import bpy,json,hashlib,os
from mathutils import Matrix,Quaternion,Vector
H=Path(__file__).parent;R=H.parents[3]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def inspect():
 assert os.getpid()==read(H/'blender-owner.json')['pid'] and not bpy.data.is_dirty
 old=read(H/'source-manifest.json');assert sha(Path(old['source']))==old['sha256'];bpy.ops.wm.open_mainfile(filepath=old['source'],load_ui=False,use_scripts=False);assert len(bpy.data.objects)==5 and not bpy.data.is_dirty
 r=dict(result='CROWN01_INSPECTED_FOR_PLANT_REVISION',source=old['source'],sha256=old['sha256'],objects=[o.name for o in bpy.data.objects]);(H/'source02-inspection.json').write_text(json.dumps(r,indent=2));return r
def author():
 assert os.getpid()==read(H/'blender-owner.json')['pid'] and not bpy.data.is_dirty;old=read(H/'source-manifest.json');assert Path(bpy.data.filepath).resolve()==Path(old['source']).resolve();out=H/'HomeWoodlandRidge02.blend';assert not out.exists();p=read(H/'proposal02.json');original=read(H/'proposal.json');assert p['rocks']==original['rocks'] and p['canopy_groups']==original['canopy_groups'];assets=dict(old['assets']);reflect=Matrix.Diagonal((1,-1,1,1))
 def matrix(t):return Matrix.LocRotScale(Vector([x*.01 for x in t[:3]]),Quaternion((t[6],*t[3:6])),Vector(t[7:]))
 for g in p['small_plant_groups']:
  for path in [g['mesh']]+g['materials']:
   f=R/'unreal/SeaplaneVR/Content'/(path.split('.')[0][6:]+'.uasset');assets[path]=dict(file=str(f),sha256=sha(f))
 for row in p['small_plant_moves']+p.get('small_plant_additions',[]):
  g=next(g for g in p['small_plant_groups'] if g['component']==row['component']);o=bpy.data.objects.new(row['label']+'_'+str(row['index']),None);bpy.context.scene.collection.objects.link(o);o.matrix_world=reflect@matrix(g['component_transform'])@matrix(row['after_local'])@reflect;o.empty_display_type='CONE';o.empty_display_size=1;o['native_mesh']=g['mesh'];o['native_materials']=json.dumps(g['materials']);o['source_index']=row['index'];o['native_component']=row['component'];o['native_local_transform']=json.dumps(row['after_local'])
 text=bpy.data.texts.new('H226_FinalPlacement.json');text.write(json.dumps(p,sort_keys=True));text=bpy.data.texts.new('H226_ReferencedAssets.json');text.write(json.dumps(assets,sort_keys=True));bpy.context.scene['scope']='Five slope-fitted adjoining ridge masses with intersection-only tree removal and native-supported small-plant placement. Full counts and poses are in H226_FinalPlacement.json; all other terrain/vegetation retained.';bpy.context.scene['proposal_sha256']=sha(H/'proposal02.json');bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True);digest=sha(out);bpy.ops.wm.open_mainfile(filepath=str(out),load_ui=False,use_scripts=False);assert not bpy.data.is_dirty and len(bpy.data.objects)==5+len(p['small_plant_moves'])+len(p.get('small_plant_additions',[])) and json.loads(bpy.data.texts['H226_FinalPlacement.json'].as_string())==p
 r=dict(result='ROCKY_CROWN_AND_PLANTS_SOURCE_SAVED_REOPENED',source=str(out),sha256=digest,parent_source=old['source'],parent_sha256=old['sha256'],proposal_file='proposal02.json',proposal_sha256=sha(H/'proposal02.json'),rocks=5,large_trees_removed=len(p['removed']),small_plants_moved=len(p['small_plant_moves']),small_plants_removed=len(p['small_plants_removed']),small_plants_added=len(p.get('small_plant_additions',[])),rock_geometry_unchanged=True,assets=assets,native_final_review_pending=True);(H/'source-final.json').write_text(json.dumps(r,indent=2));return r
def close():
 proof=read(H/'source-final.json');assert Path(bpy.data.filepath).resolve()==Path(proof['source']).resolve() and not bpy.data.is_dirty and sha(Path(proof['source']))==proof['sha256'];r=dict(pid=os.getpid(),source=proof['source'],sha256=proof['sha256'],dirty=False,saved_reopened=True);(H/'blender02-ready-to-close.json').write_text(json.dumps(r,indent=2));return r
