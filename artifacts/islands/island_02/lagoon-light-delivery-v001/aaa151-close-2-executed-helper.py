"""Deliver the reviewed local fill change; preserve the rest of the world."""
from pathlib import Path
import json,gzip,re,os,copy,traceback,runpy,struct
H=Path(__file__).parent;P=H.with_name('shore-release-v001');Q=H.with_name('lagoon-light-review-v001');KEY='_island02_soft_light_delivery1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def norm(w):return json.loads(re.sub(r'0x[0-9A-Fa-f]+','ADDR',json.dumps(w)))
def world(p):return norm(json.loads(gzip.decompress(p.read_bytes())))
def main(N,mode,run_id):
 U=N.U;V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);observe=lambda:norm(O.observe(U,V));s=getattr(U,KEY,None)
 assert os.getpid() in {read(p)['pid'] for p in (N.ROOT/'gates/mcp').glob('aaa151-soft-light-native-*/editor-process.json')}
 if mode in ('MOTION_STATUS','MOTION_CANCEL'):
  assert s and s['motion']['run_id']==run_id
  if mode=='MOTION_CANCEL' and s['motion']['active']:s['motion']['finish']('Explicit cancellation')
  return json.dumps(s['motion']['record'])
 assert not s or not s.get('motion',{}).get('active')
 out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',mode=mode,pid=os.getpid(),whole_goal_accepted=False)
 canonical=lambda:H if (H/'production-manifest.json').exists() else P
 mapfile=N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap';built=mapfile.with_name('L_IslandJourney_V1_BuiltData.uasset')
 def verify():
  N.clean_world(False);V.C.equal(observe(),s['after'],'Exact soft light world');saved=read(canonical()/'production-manifest.json');assert N.sha(mapfile)==saved['map_sha256'];assert N.sha(built)==saved['built_data_sha256']
 try:
  if mode=='OPEN':
   assert not s;N.clean_world();actual=observe();V.C.equal(actual,world(canonical()/'production-world.json.gz'),'Current canonical625world exact');saved=read(canonical()/'production-manifest.json')
   for p,d in saved['packages'].items():assert N.sha(N.ROOT/p)==d
   for p,d in read(Q/'candidate-manifest.json')['packages'].items():assert N.sha(N.ROOT/p)==d
   actor=next(a for a in actual['actors'].values() if a['label']=='Island02_CoveFill_BeachBounce');cp=next(k for k,c in actor['components'].items() if c['class'].endswith('.PointLightComponent'))
   s=dict(pid=os.getpid(),before=actual,after=copy.deepcopy(actual),camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),fill=cp,promoted=canonical()==H);setattr(U,KEY,s)
   r.update(result='SOFT_LIGHT_CURRENT_VERIFIED',actors=625,production_promoted=s['promoted'],intensity=U.find_object(None,cp).get_editor_property('intensity'));N.write(H/('inspection-'+str(os.getpid())+'.json'),r)
  else:
   assert s and s['pid']==os.getpid();verify()
   if mode=='APPLY':
    assert not s['promoted'];c=U.find_object(None,s['fill']);c.get_owner().modify();c.modify();c.set_intensity(.9);value=struct.unpack('f',struct.pack('f',.9))[0];assert c.get_editor_property('intensity')==value;s['after']['actors'][c.get_owner().get_path_name()]['components'][c.get_path_name()]['lighting_settings']['intensity']=str(value);V.C.equal(observe(),world(Q/'candidate-world.json.gz'),'Exact reviewed candidate');r['result']='REVIEWED_SOFT_FILL_APPLIED'
   elif mode.startswith('MOTION_'):
    assert observe()==world(Q/'candidate-world.json.gz');s['review_name']=mode.removeprefix('MOTION_').lower();s['review_config']=read(H/'motion-configs.json')[s['review_name']];return runpy.run_path(str(H/'motion.py'))['start'](N,s,out,run_id,observe)
   elif mode=='PROMOTE':
    assert not s['promoted'];assert read(H/'motion-review.json')['result']=='SOFT_FILL_MOVING_REVIEWED';assert read(H/'preservation-prepromotion.json')['result']=='INTEGRATED_PRESERVATION_PASS';V.C.equal(observe(),world(Q/'candidate-world.json.gz'),'Reviewed candidate exact before save')
    backup=H/'JourneyBeforeSoftLight.umap.rollback';assert not backup.exists();backup.write_bytes(mapfile.read_bytes());assert N.sha(backup)==read(P/'production-manifest.json')['map_sha256'];N.write(H/'promotion-pending.json',dict(backup=str(backup),sha256=N.sha(backup)))
    assert level.save_current_level();assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);V.C.equal(observe(),s['after'],'Soft light saved/reopened exact');N.clean_world();(H/'production-world.json.gz').write_bytes(gzip.compress(json.dumps(observe()).encode(),mtime=0))
    saved=read(P/'production-manifest.json');saved.update(result='SOFT_LIGHT_PRODUCTION_SAVED_REOPENED',map_sha256=N.sha(mapfile),prior_production=str(P/'production-manifest.json'),fill_intensity=.8999999761581421,fill_component=s['fill'],package_pending=True,whole_goal_accepted=False)
    for k in ('package','package_sha256'):saved.pop(k,None)
    N.write(H/'production-manifest.json',saved);s.update(before=copy.deepcopy(s['after']),promoted=True);r.update(result=saved['result'],map_sha256=saved['map_sha256'])
   elif mode=='CLOSE':
    assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);s['after']=copy.deepcopy(s['before']);verify();N.clean_world();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);r['result']='SOFT_LIGHT_CLOSED';N.write(out/'result.json',r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
   else:raise ValueError(mode)
  verify();N.write(out/'result.json',r);return json.dumps(r)
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
