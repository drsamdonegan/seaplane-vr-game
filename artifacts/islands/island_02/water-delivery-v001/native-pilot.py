"""Fresh validation and scoped delivery of the existing Exterior04Live prototype."""
from pathlib import Path
import json,gzip,copy,os,traceback,runpy
H=Path(__file__).parent;P=H.with_name('water-band-v001');KEY='_island02_water_delivery1'
def main(N,mode,run_id):
 U=N.U;W=N.module('new_island_water_native');V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);observe=lambda:O.observe(U,V);s=getattr(U,KEY,None);proof=json.loads((H/'baseline.json').read_text())['saved'];manifest=json.loads((P/'prototype-manifest.json').read_text());candidate=json.loads((P/'controls.json').read_text())['Exterior04Live'];content=N.ROOT/'unreal/SeaplaneVR/Content'
 assert sum(json.loads(p.read_text(encoding='utf-8-sig'))['pid']==os.getpid() for p in (N.ROOT/'gates/mcp').glob('aaa58-water-delivery-native-*/editor-process.json'))==1
 if mode in ('MOTION_STATUS','MOTION_CANCEL'):
  assert s and s['motion']['run_id']==run_id
  if mode.endswith('CANCEL') and s['motion']['active']:s['motion']['finish']('Explicit cancellation')
  return json.dumps(s['motion']['record'])
 assert not s or not s.get('motion',{}).get('active')
 out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',pid=os.getpid(),mode=mode,whole_goal_accepted=False)
 def verify():
  N.clean_world(False);V.C.equal(observe(),s['after'],'Only sea material binding differs');assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1.umap')==s.get('saved_map_sha',proof['map_sha256']);assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData.uasset')==proof['built_data_sha256']
 def shader():
  assert W.graph_proof(N,U.load_asset(proof['parent']))[0]==proof['signature'];sig,g=W.graph_proof(N,U.load_asset(candidate['parent']));assert sig==manifest['signature']==candidate['signature'];assert U.load_asset(candidate['material']).get_editor_property('parent').get_path_name()==candidate['parent']
  for path,digest in manifest['assets'].items():assert N.sha(content/path)==digest,path
  return sig
 def select(name):
  assert name in ('Original','Exterior04Live');path=proof['material'] if name=='Original' else candidate['material'];c=U.find_object(None,s['component']);c.get_owner().modify();c.modify();c.set_material(0,U.load_asset(path));wanted=copy.deepcopy(s['before']);row=wanted['actors'][s['actor']]['components'][s['component']];row['materials'][0]=path;row['override_materials'][0]=path;s.update(after=wanted,selected=name);verify()
 try:
  if mode in ('INSPECT','LOAD_SAVED'):
   assert not s;N.clean_world();world=observe();before=json.loads(gzip.decompress((H/'world-baseline.json.gz').read_bytes()));c=U.find_object(None,W.recipe()['component']);s=dict(pid=os.getpid(),before=before,after=world,actor=c.get_owner().get_path_name(),component=c.get_path_name(),camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),selected='Original');setattr(U,KEY,s)
   if mode=='INSPECT':V.C.equal(world,before,'Delivered AAA55 world exact')
   else:
    saved=json.loads((H/'saved-candidate.json').read_text());assert saved['pid']!=os.getpid();V.C.equal(world,json.loads(gzip.decompress((H/'world-candidate.json.gz').read_bytes())),'Fresh saved water world');s.update(saved=True,saved_map_sha=saved['map_sha256'],selected='Exterior04Live');saved.update(result='WATER_DELIVERY_FRESH_EDITOR_VERIFIED',save_pid=saved['pid'],pid=os.getpid());N.write(H/'saved-manifest.json',saved)
   verify();r.update(result='WATER_DELIVERY_FRESH_INSPECTED',actors=len(world['actors']),signature=shader(),selected=s['selected'])
  else:
   assert s;verify()
   if mode.startswith('SELECT_'):select(mode.removeprefix('SELECT_'));r.update(result='WATER_DELIVERY_SELECTED',selected=s['selected'])
   elif mode=='TIMING_START':return runpy.run_path(str(H/'perf.py'))['start'](N,s,out,run_id,observe,select,True)
   elif mode.startswith('MOTION_'):
    key=mode.removeprefix('MOTION_').lower();s['review_config']=json.loads((H/'motion-configs.json').read_text())[key];s['review_name']=key;return runpy.run_path(str(H/'motion.py'))['start'](N,s,out,run_id,observe)
   elif mode=='VIEW_HOME':r.update(W.home_view(N,out));r['selected']=s['selected']
   elif mode.startswith('VIEW_'):
    name=mode.removeprefix('VIEW_').lower();views=dict(outer=dict(position=[-70,-75,10],target=[-40,38,0]),arch=dict(position=[0,-28,2.6],target=[0,115,7]),inner=dict(position=[0,108,2.6],target=[0,237,3.2]),aerial=dict(position=[0,345,125],target=[0,165,20]),oblique=dict(position=[95,5,65],target=[0,85,0]),exit=dict(position=[0,104,2.6],target=[0,-180,10]));p=json.loads((H.with_name('massing-v035')/'runtime-config.json').read_text());p['review_cameras_local_m']=views;r.update(N.capture_view(p,out,name));r['selected']=s['selected']
   elif mode=='SAVE':
    assert s['selected']=='Exterior04Live' and not s.get('saved');assert json.loads((H/'visual-review.json').read_text())['decision']=='retain_working_revision';shader();file=content/'SeaplaneVR/Maps/L_IslandJourney_V1.umap';backup=H/'JourneyBeforeWaterDelivery.umap.rollback';assert not backup.exists();backup.write_bytes(file.read_bytes());assert N.sha(backup)==proof['map_sha256'];assert level.save_current_level();N.clean_world();saved=copy.deepcopy(proof);saved.update(result='WATER_DELIVERY_SAVED_REOPEN_REQUIRED',pid=os.getpid(),map_sha256=N.sha(file),prior_map_sha256=proof['map_sha256'],material=candidate['material'],parent=candidate['parent'],signature=candidate['signature'],new_packages=manifest['assets']);s.update(saved=True,saved_map_sha=saved['map_sha256']);verify();N.write(H/'saved-candidate.json',saved);(H/'world-candidate.json.gz').write_bytes(gzip.compress(json.dumps(observe()).encode(),mtime=0));r.update(result=saved['result'],map_sha256=saved['map_sha256'])
   elif mode=='RESTORE':
    assert not s.get('saved');assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);s.update(after=copy.deepcopy(s['before']),selected='Original');verify();N.clean_world();r['result']='WATER_DELIVERY_RESTORED'
   elif mode=='CLOSE':
    assert s['selected']=='Original' or s.get('saved');verify();N.clean_world();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);r['result']='WATER_DELIVERY_CLOSED';N.write(out/'result.json',r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
   else:raise ValueError(mode)
  N.write(out/'result.json',r);return json.dumps(r)
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
