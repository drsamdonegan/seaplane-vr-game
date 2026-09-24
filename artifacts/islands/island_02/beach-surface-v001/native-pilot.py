"""Serial beach material study; production map stays unchanged."""
from pathlib import Path
import json,gzip,re,os,copy,traceback,runpy
H=Path(__file__).parent;P=H.with_name('sunlight-delivery-v001');KEY='_island02_beach_surface1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def norm(w):return json.loads(re.sub(r'0x[0-9A-Fa-f]+','ADDR',json.dumps(w)))
def main(N,mode,run_id):
 U=N.U;E=U.MaterialEditingLibrary;V=N.module('make_navigation_scene');W=N.module('new_island_water_native');O=N.module('assign_production_cockpit');observe=lambda:norm(O.observe(U,V));ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);s=getattr(U,KEY,None)
 assert read(N.ROOT/'gates/mcp/aaa98-beach-surface-1/editor-process.json')['pid']==os.getpid()
 if mode in ('MOTION_STATUS','MOTION_CANCEL'):
  assert s and s.get('motion');m=s['motion']
  if mode=='MOTION_CANCEL' and m['active']:m['finish']('Requested cancellation')
  return json.dumps(m['record'])
 assert not s or not s.get('motion',{}).get('active')
 out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',mode=mode,pid=os.getpid(),whole_goal_accepted=False)
 def verify():
  N.clean_world(False);V.C.equal(observe(),s['after'],'Only declared beach material override');assert N.sha(N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap')==read(P/'production-manifest.json')['map_sha256'];assert not U.EditorLoadingAndSavingUtils.get_dirty_content_packages()
 def select(enabled):
  c=U.find_object(None,s['target']);original=read(H/'inspection.json')['materials'][0]['material'];path=read(H/'candidate.json')['material'] if enabled else original;c.set_material(0,U.load_asset(path));row=s['after']['actors'][c.get_owner().get_path_name()]['components'][s['target']]
  for key in ('materials','override_materials'):row[key][0]=path
  s['selected']=enabled;verify()
 try:
  if mode=='OPEN':
   assert not s;N.clean_world();w=observe();V.C.equal(w,norm(json.loads(gzip.decompress((P/'production-world.json.gz').read_bytes()))),'Fresh production625actors exact');a=next(a for a in w['actors'].values() if a['label']=='Island02_Continuous69_Diagnostic');cp=next(k for k,c in a['components'].items() if c.get('mesh'));c=U.find_object(None,cp)
   s=dict(pid=os.getpid(),before=w,after=copy.deepcopy(w),camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),target=cp,selected=False);setattr(U,KEY,s);materials=[]
   for index in range(c.get_num_materials()):
    mi=c.get_material(index);parent=mi.get_editor_property('parent') if isinstance(mi,U.MaterialInstance) else mi;sig,graph=W.graph_proof(N,parent);E.get_statistics(mi);materials.append(dict(slot=index,material=mi.get_path_name(),parent=parent.get_path_name(),signature=sig,graph=graph))
   N.write(H/'inspection.json',dict(component=cp,actor=a,materials=materials));r.update(result='BEACH_BASELINE_INSPECTED',actors=len(w['actors']),materials=[{k:v for k,v in row.items() if k!='graph'} for row in materials])
  else:
   assert s and s['pid']==os.getpid();verify()
   if mode.startswith('SAMPLE_'):
    first=int(mode.split('_')[-1]);assert first in (0,32,64,96);file=H/('coast-%03d.json'%first);assert not file.exists();actors=U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors();ignore=[a for a in actors if a.get_actor_label()!='Island02_Continuous69_Diagnostic'];assert len(actors)-len(ignore)==1;p=read(H.with_name('massing-v035')/'runtime-config.json');probe=N.module('probe_journey_spawn');rows=[]
    for y in range(first,first+32):
     for x in range(128):
      local=[-120+(x+.5)*240/128,45+(y+.5)*230/128];hit=probe.hit_record(U,U.SystemLibrary.line_trace_single_by_profile(ed.get_editor_world(),N.local_world(p,local+[150]),N.local_world(p,local+[-60]),U.Name('PhysicsActor'),True,ignore,U.DrawDebugTrace.NONE,False));rows.append(dict(x=x,y=y,local_m=local,hit=hit))
    N.write(file,rows);r.update(result='BEACH_COAST_RAYS_SAMPLED',first_row=first,rays=len(rows))
   elif mode=='PREPARE':r.update(runpy.run_path(str(H/'prepare.py'))['prepare'](N))
   elif mode in ('SELECT_CANDIDATE','SELECT_ORIGINAL'):
    select(mode=='SELECT_CANDIDATE');r.update(result='BEACH_LIGHT_SELECTED',candidate=s['selected'])
   elif mode=='PERF_START':return runpy.run_path(str(H/'perf.py'))['start'](N,s,out,run_id,observe,select,True)
   elif mode=='MOTION_START_WATERLINE':
    s['motion_kind']='waterline';return runpy.run_path(str(H/'motion.py'))['start'](N,s,out,run_id,observe)
   elif mode=='VERIFY_ASSETS':
    m=read(H/'candidate.json');assert W.graph_proof(N,U.load_asset(m['parent']))[0]==m['signature']
    for row in m['packages']:assert N.sha(N.ROOT/row['path'])==row['sha256']
    for path in (m['parent'],m['material']):E.get_statistics(U.load_asset(path))
    r.update(result='BEACH_LIGHT_SAVED_ASSETS_VERIFIED',signature=m['signature']);N.write(H/('asset-verification-'+str(os.getpid())+'.json'),r)
   elif mode.startswith('VIEW_'):
    name=mode.removeprefix('VIEW_').lower();p=read(H.with_name('massing-v035')/'runtime-config.json');p['review_cameras_local_m']=read(H/'views.json');r.update(N.capture_view(p,out,name));r['candidate']=s['selected']
   elif mode=='CLOSE':
    assert not s['selected'];assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);verify();N.clean_world();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);r['result']='BEACH_RESTORED_CLOSED';N.write(out/'result.json',r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
   else:raise ValueError(mode)
  verify();N.write(out/'result.json',r);return json.dumps(r)
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
