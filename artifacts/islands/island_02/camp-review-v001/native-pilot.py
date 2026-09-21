"""Fresh camp-study review with serial MCP, bounded motion and ABAB measurement."""
from pathlib import Path
import json,gzip,re,os,copy,traceback,runpy
H=Path(__file__).parent;P=H.with_name('camp-geometry-v002');B=H.with_name('coastal-boulders-v001');KEY='_island02_camp_review1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def norm(w):return json.loads(re.sub(r'0x[0-9A-Fa-f]+','ADDR',json.dumps(w)))
def main(N,mode,run_id):
 U=N.U;V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);observe=lambda:norm(O.observe(U,V));s=getattr(U,KEY,None);study=read(P/'study-manifest.json')['map'];content=N.ROOT/'unreal/SeaplaneVR/Content'
 assert read(N.ROOT/'gates/mcp/aaa90-camp-review-1/editor-process.json')['pid']==os.getpid()
 out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id
 if mode in ('MOTION_STATUS','MOTION_CANCEL'):
  assert s and s.get('motion');m=s['motion']
  if mode=='MOTION_CANCEL' and m['active']:m['finish']('Requested cancellation')
  return json.dumps(m['record'])
 out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',mode=mode,pid=os.getpid(),whole_goal_accepted=False)
 def verify():
  canonical=N.MAP
  try:
   N.MAP=s.get('active_map',study);N.clean_world(False)
  finally:N.MAP=canonical
  V.C.equal(observe(),s['after'],'Only declared camp mesh substitutions');assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1.umap')==s.get('map_sha',read(B/'production-manifest.json')['map_sha256'])
 def select(candidate):
  for key,cp in s['targets'].items():
   c=U.find_object(None,cp);mesh=U.load_asset(s['meshes'][key]['candidate' if candidate else 'original']);assert c.set_static_mesh(mesh) or c.static_mesh==mesh;s['after']['actors'][c.get_owner().get_path_name()]['components'][cp]['mesh']=mesh.get_path_name()
  s['selected']=candidate;verify()
 try:
  if mode=='OPEN_PRODUCTION':
   assert not s;N.clean_world();actual=observe();m=read(H/'production-manifest.json');assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1.umap')==m['map_sha256'];V.C.equal(actual,norm(json.loads(gzip.decompress((H/'production-world.json.gz').read_bytes()))),'Fresh production622actor world exact');assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData.uasset')==m['built_data_sha256'];s=dict(pid=os.getpid(),before=actual,after=copy.deepcopy(actual),camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),active_map=N.MAP,map_sha=m['map_sha256'],saved=True,selected=True);setattr(U,KEY,s);r.update(result='CAMP_REVIEW1_FRESH_PRODUCTION_VERIFIED',map=N.MAP,map_sha256=m['map_sha256'],actors=len(actual['actors']));N.write(H/'fresh-production.json',r)
  elif mode=='OPEN':
   assert not s;N.clean_world();before=observe();V.C.equal(before,norm(json.loads(gzip.decompress((B/'production-world.json.gz').read_bytes()))),'Canonical production before study');camera=ed.get_level_viewport_camera_info();game=level.editor_get_game_view()
   for row in read(P/'native-packages.json')['packages']:assert N.sha(N.ROOT/row['path'])==row['sha256'],row['path']
   assert U.EditorLoadingAndSavingUtils.load_map(study);actual=observe();V.C.equal(actual,norm(json.loads(gzip.decompress((P/'study-world.json.gz').read_bytes()))),'Fresh saved study exact');targets={};meshes={}
   for key,suffix in (('TENT','Tent01'),('BEDROLL','Bedroll01')):
    old=next(v for v in before['actors'].values() if v['label']=='Island02_Camp_SM_CoveCamp_'+suffix);new=next(v for v in actual['actors'].values() if v['label']==old['label']);cp=next(k for k,v in new['components'].items() if v.get('mesh'));targets[key]=cp;meshes[key]=dict(candidate=new['components'][cp]['mesh'],original=next(v['mesh'] for v in old['components'].values() if v.get('mesh')))
   s=dict(pid=os.getpid(),before=before,after=copy.deepcopy(actual),study=actual,camera=camera,game=game,targets=targets,meshes=meshes,selected=True);setattr(U,KEY,s);r.update(result='CAMP_REVIEW1_FRESH_STUDY_VERIFIED',map=study,actors=len(actual['actors']),meshes=meshes);N.write(H/'fresh-study.json',r)
  else:
   assert s and s['pid']==os.getpid();assert not s.get('motion',{}).get('active');verify()
   if mode in ('SELECT_CANDIDATE','SELECT_ORIGINAL'):select(mode=='SELECT_CANDIDATE');r.update(result='CAMP_REVIEW1_SELECTED',candidate=s['selected'])
   elif mode.startswith('VIEW_'):
    name=mode.removeprefix('VIEW_').lower();p=read(H.with_name('massing-v035')/'runtime-config.json');p['review_cameras_local_m']=read(P/'views.json');r.update(N.capture_view(p,out,name));r['candidate']=s['selected']
   elif mode.startswith('MOTION_START_'):
    assert s['selected'];s['motion_kind']=mode.removeprefix('MOTION_START_').lower();assert s['motion_kind'] in ('approach','orbit');return runpy.run_path(str(H/'motion.py'))['start'](N,s,out,run_id,observe)
   elif mode=='TIMING_START':return runpy.run_path(str(H/'perf.py'))['start'](N,s,out,run_id,observe,select,True)
   elif mode=='PROMOTE':
    assert read(H/'visual-review.json')['decision']=='retain_for_production';assert read(H/'timing-summary.json')['result']=='CAMP_REVIEW1_ABAB_VERIFIED';assert not (H/'production-manifest.json').exists()
    assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);V.C.equal(observe(),s['before'],'Production baseline before two binding changes');s['active_map']=N.MAP;s['after']=copy.deepcopy(s['before'])
    for key,suffix in (('TENT','Tent01'),('BEDROLL','Bedroll01')):
     a=next(v for v in s['after']['actors'].values() if v['label']=='Island02_Camp_SM_CoveCamp_'+suffix);s['targets'][key]=next(k for k,c in a['components'].items() if c.get('mesh'))
    probe=N.module('probe_journey_spawn');layout=N.config();controls=[([x,y,12],[x,y,-38]) for x in (-18,0,18) for y in (-350,-250,-150,-75,0,75,150,190,210)]+[([x,y,12],[x,y,-38]) for x in (-5,0,5) for y in (215,220,225,230,235,240)]
    def rays():return [probe.hit_record(U,U.SystemLibrary.line_trace_single_by_profile(ed.get_editor_world(),N.local_world(layout,a),N.local_world(layout,b),U.Name('PhysicsActor'),True,[],U.DrawDebugTrace.NONE,False)) for a,b in controls]
    route_before=rays();select(True);route_after=rays();V.C.equal(route_before,route_after,'45 entry/lagoon/jetty rays unchanged');N.write(H/'route-check.json',dict(result='CAMP_REVIEW1_ROUTE_PAIRS_MATCH',pairs=45,before=route_before,after=route_after,scope='Matched rays only; not a played arrival or full aircraft sweep.'))
    runpy.run_path(str(P/'contact.py'))['run'](N,s,H)
    file=content/'SeaplaneVR/Maps/L_IslandJourney_V1.umap';built=content/'SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData.uasset';backup=H/'JourneyBeforeCampGeometry.umap.rollback';assert not backup.exists();backup.write_bytes(file.read_bytes());assert N.sha(backup)==read(B/'production-manifest.json')['map_sha256'];assert level.save_current_level();s['map_sha']=N.sha(file);assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);verify();N.clean_world();assert N.sha(built)==read(B/'production-manifest.json')['built_data_sha256'];s['saved']=True;(H/'production-world.json.gz').write_bytes(gzip.compress(json.dumps(observe()).encode(),mtime=0))
    r.update(result='CAMP_GEOMETRY_PRODUCTION_SAVED_REOPENED',map=N.MAP,map_sha256=s['map_sha'],prior_map_sha256=N.sha(backup),built_data=N.MAP+'_BuiltData',built_data_sha256=N.sha(built),actors=622,meshes=s['meshes'],source_sha256=read(P/'source-manifest.json')['source_sha256'],package_pending=True);N.write(H/'production-manifest.json',r)
   elif mode=='CLOSE':
    expected=copy.deepcopy(s['after']) if s.get('saved') else s['before'];assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);s['after']=expected;s['active_map']=N.MAP;verify();N.clean_world();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);r['result']='CAMP_REVIEW1_PRODUCTION_CLOSED';r['camp_saved']=s.get('saved',False);N.write(out/'result.json',r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
   else:raise ValueError(mode)
  verify();N.write(out/'result.json',r);return json.dumps(r)
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
