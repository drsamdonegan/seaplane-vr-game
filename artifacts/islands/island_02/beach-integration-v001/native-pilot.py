"""Integrated walking-height art review through official serial Unreal MCP."""
from pathlib import Path
import json,gzip,re,os,traceback,copy,runpy
H=Path(__file__).parent;P=H.with_name('coast-column-v001');KEY='_island02_beach_integration1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def norm(w):return json.loads(re.sub(r'0x[0-9A-Fa-f]+','ADDR',json.dumps(w)))
def main(N,mode,run_id):
 U=N.U;V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');W=N.module('new_island_water_native')
 ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem)
 observe=lambda:O.observe(U,V);original=N.MAP;s=getattr(U,KEY,None);study=read(P/'study-manifest.json');b=read(H/'baseline.json');content=N.ROOT/'unreal/SeaplaneVR/Content'
 assert sum(read(x)['pid']==os.getpid() for x in (N.ROOT/'gates/mcp').glob('aaa73-beach-integration-native-*/editor-process.json'))==1
 if mode in ('MOTION_STATUS','MOTION_CANCEL'):
  assert s and s['motion']['run_id']==run_id
  if mode.endswith('CANCEL') and s['motion']['active']:s['motion']['finish']('Explicit cancellation')
  return json.dumps(s['motion']['record'])
 assert not s or not s.get('motion',{}).get('active')
 out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',mode=mode,pid=os.getpid(),whole_goal_accepted=False)
 def verify():
  N.clean_world(False);V.C.equal(norm(observe()),norm(s['after']),'Only declared beach integration changes');assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1.umap')==b['saved']['map_sha256'];assert N.sha(content/(study['map'][6:]+'.umap'))==study['map_sha256']
 try:
  if mode=='OPEN':
   assert not s;N.clean_world();before=observe();V.C.equal(norm(before),norm(json.loads(gzip.decompress((P/'world-baseline.json.gz').read_bytes()))),'Production exact')
   s=dict(pid=os.getpid(),before=before,camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),active_map=study['map']);setattr(U,KEY,s)
   assert N.sha(content/(study['map'][6:]+'.umap'))==study['map_sha256'];assert U.EditorLoadingAndSavingUtils.load_map(study['map']);N.MAP=study['map'];N.clean_world();world=observe();V.C.equal(norm(world),norm(json.loads(gzip.decompress((P/'study-world.json.gz').read_bytes()))),'AAA72 integrated world exact');s['after']=world
   r.update(result='BEACH_WORKING_SCENE_OPENED',actors=len(world['actors']),map=study['map'])
  else:
   assert s and s['pid']==os.getpid();N.MAP=s['active_map'];verify()
   if mode=='INSPECT':
    selected={k:a for k,a in s['after']['actors'].items() if any(x in a['label'].lower() for x in ['camp','beach','jetty','continuous69','grass','tuft'])};N.write(H/'art-inspection.json',selected)
    r.update(result='BEACH_ACTORS_INSPECTED',labels=[a['label'] for a in selected.values()],actors=len(selected))
   elif mode in ('SURVEY','APPLY_TALUS','LIMESTONE','REMOVE_TALUS','SAVE_STUDY','VERIFY_STUDY','CONTACT'):
    r.update(runpy.run_path(str(H/'talus.py'))['main'](N,s,mode,out,observe));N.MAP=s['active_map']
   elif mode=='TIMING_ABAB':
    assert s.get('talus')
    def select(name):
     for path in s['talus']:
      c=U.find_object(None,path).static_mesh_component;visible=name=='Candidate';c.set_visibility(visible);row=s['after']['actors'][path]['components'][c.get_path_name()];row['visible']=visible;row['observable_render_eligible']=visible
    return runpy.run_path(str(H/'perf.py'))['start'](N,s,out,run_id,observe,select,True)
   elif mode=='MOTION_WALK':
    s['review_config']=read(H/'motion-configs.json')['walk'];s['review_name']='walk';return runpy.run_path(str(H/'motion.py'))['start'](N,s,out,run_id,observe)
   elif mode.startswith('VIEW_'):
    name=mode.removeprefix('VIEW_').lower();p=read(H.with_name('massing-v035')/'runtime-config.json');views=read(N.ROOT/'scripts/game/new_island_art_views.json')['views']
    views.update(beach_broad=dict(position=[0,207,6],target=[0,237,2]),beach_detail=dict(position=[7,225,3.4],target=[-23,234,2]),grass_mid=dict(position=[-18,225,3.1],target=[-25,234,1.6]),camp_close=dict(position=[18,230,3.1],target=[14,234,2.4]),camp_ground=dict(position=[17,230,1.8],target=[14,234,1.6]))
    views.update(talus_close=dict(position=[-30,219,3.3],target=[-34,223,2.3]),talus_east=dict(position=[27,226,3],target=[24.5,232,2.2]))
    p['review_cameras_local_m']=views;r.update(N.capture_view(p,out,name))
   elif mode=='CLOSE':
    assert U.EditorLoadingAndSavingUtils.load_map(original);N.MAP=original;s['active_map']=original;s['after']=copy.deepcopy(s['before']);verify();N.clean_world();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);r['result']='BEACH_NATIVE_CLOSED';N.write(out/'result.json',r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
   else:raise ValueError(mode)
  verify();N.write(out/'result.json',r);return json.dumps(r)
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
 finally:N.MAP=original
