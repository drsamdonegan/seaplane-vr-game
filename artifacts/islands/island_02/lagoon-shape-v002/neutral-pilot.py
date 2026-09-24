"""Temporarily inspect the thirteen nonempty rock surfaces with Unreal's plain material."""
from pathlib import Path
import gc,json,os,traceback
KEY='_island02_lagoon_shape_v2_neutral'
GEOMETRY_KEY='_island02_lagoon_shape_v2'

def main(N,mode,run_id):
 U=N.U;H=Path(__file__).parent;q=json.loads((H/'native-config.json').read_text())
 out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False)
 (out/'executed-helper.py').write_bytes(Path(__file__).read_bytes())
 map_file=N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap'
 V=N.module('make_navigation_scene');observe=lambda:N.module('assign_production_cockpit').observe(U,V)
 def target(label):
  found=[a for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors() if a.get_actor_label()==label]
  assert len(found)==1 and isinstance(found[0],U.StaticMeshActor);return found[0].static_mesh_component
 r=dict(mode=mode,pid=os.getpid(),result='FAIL')
 try:
  assert mode in ('NEUTRAL','LIT','RECOVER_RELOAD') and N.sha(map_file)==q['expected_map_sha256'];N.clean_world(False)
  if mode=='RECOVER_RELOAD':
   # A prior LIT call misclassified an unmarked geometry preview as a baseline,
   # then loaded the saved map. Verify the entire canonical state before clearing
   # only these two helper-owned records. Never conceal other differences.
   s=getattr(U,KEY,None);g=getattr(U,GEOMETRY_KEY,None)
   assert s and g and s['pid']==g['pid']==os.getpid()
   assert N.packages()==s['packages']==g['packages'];N.clean_world()
   V.C.equal(observe(),g['before'],'Reloaded complete canonical world is exact')
   V.C.equal(s['before'],g['after'],'Failed plain restoration began from owned geometry preview')
   C=N.module('new_island_canopy_placement');r['canopy']=C.verify(N,C.recipe(),out)
   p=json.loads((N.ROOT/q['terrain']).read_text());r['preservation'],unused=N.preserve_home(p,True)
   setattr(U,KEY,None);setattr(U,GEOMETRY_KEY,None)
   r.update(result='LAGOON_SHAPE_EXACT_WORLD_RESTORED',map_sha256=N.sha(map_file),restore_required=False,recovery='Verified saved map already reloaded; cleared stale owned preview records only')
   N.write(out/'result.json',r);return json.dumps(r)
  if mode=='NEUTRAL':
   assert not getattr(U,KEY,None)
   dirty=[p.get_path_name() for p in list(U.EditorLoadingAndSavingUtils.get_dirty_content_packages())+list(U.EditorLoadingAndSavingUtils.get_dirty_map_packages())]
   assert all(p==N.MAP for p in dirty)
   material=U.load_asset('/Engine/BasicShapes/BasicShapeMaterial');assert isinstance(material,U.Material)
   expressions=[x.get_class().get_name() for x in U.MaterialEditingLibrary.get_material_expressions(material)]
   assert not any('TextureSample' in x for x in expressions),'Plain material must not introduce texture detail'
   rows=[r for r in json.loads((H/'export-manifest.json').read_text())['meshes'] if r['section_triangles'].get('0',0)>0];assert len(rows)==13
   old=[]
   for row in rows:
    label='Island02_'+row['name'];c=target(label);mesh=c.static_mesh
    assert str(mesh.get_editor_property('static_materials')[0].material_slot_name)=='Island02_rock'
    old.append((label,list(c.get_editor_property('override_materials'))))
   g=getattr(U,GEOMETRY_KEY,None)
   if g:assert g['pid']==os.getpid()
   s=dict(pid=os.getpid(),before=observe(),overrides=old,packages=N.packages(),was_dirty=bool(dirty),had_geometry_preview=bool(g));setattr(U,KEY,s)
   try:
    with U.ScopedEditorTransaction('Review main lagoon rock form with plain material'):
     for label,unused in old:target(label).set_material(0,material)
   finally:s['after']=observe()
   assert N.packages()==s['packages']
   r.update(result='PLAIN_ROCK_PREVIEW_ACTIVE',material=material.get_path_name(),material_expression_types=expressions,changed_rock_slots=13,restore_required=True)
  else:
   s=getattr(U,KEY,None);assert s and s['pid']==os.getpid() and N.packages()==s['packages']
   V.C.equal(observe(),s['after'],'Exact owned plain material preview')
   for label,overrides in s['overrides']:target(label).set_editor_property('override_materials',overrides)
   V.C.equal(observe(),s['before'],'Every original production material/world field restored')
   baseline_reload=not s['was_dirty'] and not s['had_geometry_preview']
   if baseline_reload:
    gc.collect();assert U.EditorLoadingAndSavingUtils.load_map(str(map_file));N.clean_world()
    V.C.equal(observe(),s['before'],'Clean original map reopened after plain baseline')
   assert N.packages()==s['packages'];setattr(U,KEY,None)
   r.update(result='PRODUCTION_MATERIALS_EXACTLY_RESTORED',restore_required=False,baseline_map_reopened=baseline_reload)
  N.write(out/'result.json',r);return json.dumps(r)
 except Exception:
  r.update(error=traceback.format_exc(),restore_required=bool(getattr(U,KEY,None)));N.write(out/'result.json',r);raise
