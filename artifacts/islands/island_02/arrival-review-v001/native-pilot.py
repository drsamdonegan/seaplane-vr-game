"""Read-only integrated arrival inspection and reversible camera review."""
from pathlib import Path
import json,gzip,os,runpy,traceback
H=Path(__file__).parent;KEY='_island02_arrival_review1'
def main(N,mode,run_id):
 U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');P=N.module('probe_production_water');ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);observe=lambda:O.observe(U,V);s=getattr(U,KEY,None);proof=json.loads((H/'baseline.json').read_text())['saved'];content=N.ROOT/'unreal/SeaplaneVR/Content'
 owner=json.loads((N.ROOT/'gates/mcp/aaa56-arrival-review-native-1/editor-process.json').read_text(encoding='utf-8-sig'));assert owner['pid']==os.getpid()
 if mode in ('MOTION_STATUS','MOTION_CANCEL'):
  assert s and s['motion']['run_id']==run_id
  if mode.endswith('CANCEL') and s['motion']['active']:s['motion']['finish']('Explicit cancellation')
  return json.dumps(s['motion']['record'])
 assert not s or not s.get('motion',{}).get('active')
 out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',pid=os.getpid(),mode=mode,whole_goal_accepted=False)
 def verify():
  N.clean_world();V.C.equal(observe(),s['after'],'Exact delivered AAA55 scene');assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1.umap')==proof['map_sha256'];assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData.uasset')==proof['built_data_sha256']
 try:
  if mode=='INSPECT':
   assert not s;N.clean_world();world=observe();V.C.equal(world,json.loads(gzip.decompress((H/'world-baseline.json.gz').read_bytes())),'Current AAA55 world');c=U.find_object(None,W.recipe()['component']);mi=c.get_material(0);assert mi.get_path_name()==proof['material'];mat=mi.get_editor_property('parent');sig,g=W.graph_proof(N,mat);assert sig==proof['signature'];params={kind:{str(n):P.encode(getattr(E,'get_material_instance_'+kind+'_parameter_value')(mi,n)) for n in getattr(E,'get_'+kind+'_parameter_names')(mi)} for kind in ('scalar','vector','texture')};textures={n.get_name():P.encode(n.get_editor_property('texture')) for n in E.get_material_expressions(mat) if isinstance(n,(U.MaterialExpressionTextureObject,U.MaterialExpressionTextureSample))}
   s=dict(pid=os.getpid(),before=world,after=world,camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),selected='Original');setattr(U,KEY,s);N.write(H/'water-inspection.json',dict(material=mi.get_path_name(),parent=mat.get_path_name(),signature=sig,graph=g,parameters=params,texture_objects=textures));verify();r.update(result='ARRIVAL_REVIEW_INSPECTED',actors=len(world['actors']),material=mi.get_path_name(),source_cycles=0,native_cycles=0)
  else:
   assert s and s['pid']==os.getpid();verify()
   if mode.startswith('MOTION_'):
    key=mode.removeprefix('MOTION_').lower();s['review_config']=json.loads((H/'motion-configs.json').read_text())[key];s['review_name']=key;return runpy.run_path(str(H/'motion.py'))['start'](N,s,out,run_id,observe)
   elif mode.startswith('VIEW_'):
    views=json.loads((N.ROOT/'scripts/game/new_island_art_views.json').read_text())['views'];views.update(bowl_waterline=dict(position=[0,145,1.4],target=[0,238,20]),shelf_detail=dict(position=[4,217,2.2],target=[18,226,-.6]));name=mode.removeprefix('VIEW_').lower();p=json.loads((H.with_name('massing-v035')/'runtime-config.json').read_text());p['review_cameras_local_m']=views;r.update(N.capture_view(p,out,name))
   elif mode=='CLOSE':
    verify();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);r['result']='ARRIVAL_REVIEW_CLOSED';N.write(out/'result.json',r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
   else:raise ValueError(mode)
  N.write(out/'result.json',r);return json.dumps(r)
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
