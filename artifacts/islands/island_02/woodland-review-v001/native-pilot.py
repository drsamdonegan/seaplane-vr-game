"""Serial current-world woodland inspection and bounded versioned art review."""
from pathlib import Path
import json,gzip,re,os,copy,traceback,runpy
H=Path(__file__).parent;P=H.with_name('camp-review-v001');KEY='_island02_woodland_review1';TRIAL='/Game/SeaplaneVR/Islands/Island02/Understorey_V1Trial/L_Understorey01'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def norm(w):return json.loads(re.sub(r'0x[0-9A-Fa-f]+','ADDR',json.dumps(w)))
def main(N,mode,run_id):
 if mode.startswith('ISOLATED_'):return runpy.run_path(str(H/'native-isolated.py'))['main'](N,mode.removeprefix('ISOLATED_'),run_id)
 U=N.U;V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);actors=U.get_editor_subsystem(U.EditorActorSubsystem);observe=lambda:norm(O.observe(U,V));s=getattr(U,KEY,None)
 assert read(N.ROOT/'gates/mcp/aaa91-canopy-review-1/editor-process.json')['pid']==os.getpid()
 if mode in ('MOTION_STATUS','TIMING_STATUS','MOTION_CANCEL'):
  assert s and s.get('motion');m=s['motion']
  if mode=='MOTION_CANCEL' and m['active']:m['finish']('Requested cancellation')
  return json.dumps(m['record'])
 assert not s or not s.get('motion',{}).get('active')
 out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',mode=mode,pid=os.getpid(),whole_goal_accepted=False)
 canonical=N.MAP
 def normalize(w):return norm(json.loads(json.dumps(w).replace(TRIAL,canonical).replace('.L_Understorey01:', '.L_IslandJourney_V1:')))
 def path(v):return v.replace(canonical,s['map']).replace('.L_IslandJourney_V1:', '.L_Understorey01:' if s['map']==TRIAL else '.L_IslandJourney_V1:')
 def scope():
  w=normalize(observe());count=0
  for g in read(H/'groups.json'):
   if 'small_tree' not in g['label']:continue
   actual=w['actors'][g['actor']]['components'][g['component']];old=s['before']['actors'][g['actor']]['components'][g['component']];n=old['instance_count'];V.C.equal(actual['instance_local_transforms'][:n],old['instance_local_transforms'],'Original shrub transforms');count+=actual['instance_count']-n
   for key in ('instance_count','instance_local_transforms','instance_transforms_sha256','instance_custom_data_sha256'):actual[key]=old[key]
  V.C.equal(w,s['before'],'Whole622actor scene unchanged except appended shrubs');assert count==(read(H/'source-manifest.json')['added'] if s['applied'] else 0);return count
 def verify():
  N.MAP=s['map']
  try:N.clean_world(not s['applied'] or s['map']==TRIAL)
  finally:N.MAP=canonical
  scope();assert N.sha(N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap')==read(P/'production-manifest.json')['map_sha256']
 try:
  if mode=='OPEN':
   assert not s;N.clean_world();w=observe();V.C.equal(w,norm(json.loads(gzip.decompress((P/'production-world.json.gz').read_bytes()))),'Fresh622actor production');s=dict(pid=os.getpid(),before=w,camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),map=canonical,applied=False);setattr(U,KEY,s)
   groups=[]
   for a in actors.get_all_level_actors():
    if 'Island02' not in a.get_actor_label():continue
    for c in a.get_components_by_class(U.InstancedStaticMeshComponent):
     groups.append(dict(actor=a.get_path_name(),label=a.get_actor_label(),component=c.get_path_name(),mesh=c.static_mesh.get_path_name(),count=c.get_instance_count(),materials=[m.get_path_name() if m else None for m in c.get_materials()],poses=[N.pose(c.get_instance_transform(i,True)) for i in range(c.get_instance_count())]))
   if not (H/'groups.json').exists():N.write(H/'groups.json',groups)
   else:V.C.equal(groups,read(H/'groups.json'),'Original inspected groups')
   r.update(result='WOODLAND_BASELINE_VERIFIED',actors=len(w['actors']),groups=len(groups),instances=sum(g['count'] for g in groups),trees_and_shrubs=sum(g['count'] for g in groups if g['label'].startswith('Island02_Canopy_')))
  else:
   assert s and s['pid']==os.getpid();verify()
   if mode=='APPLY':
    assert not s['applied'] and s['map']==canonical;source=read(H/'source-manifest.json');assert N.sha(Path(source['source']))==source['source_sha256'];p=read(H.with_name('massing-v035')/'runtime-config.json');by={};custom={}
    for row in source['placements']:by.setdefault(row['component'],[]).append(row)
    for component,rows in by.items():
     c=U.find_object(None,component);assert c.static_mesh.get_path_name()==rows[0]['mesh'];n=c.get_instance_count();floats=c.get_editor_property('num_custom_data_floats');data=list(c.get_editor_property('per_instance_sm_custom_data'));c.get_owner().modify();c.modify();transforms=[U.Transform(N.local_world(p,row['location_m']),U.Rotator(pitch=0,yaw=p['world_transform']['yaw_deg']+row['yaw_deg'],roll=0),U.Vector(*row['scale'])) for row in rows];ids=c.add_instances(transforms,True,True,False);assert list(ids)==list(range(n,n+len(rows)))
     F=N.module('place_foliage_rollout');N.module('place_groundcover').verify_generated_poses([F.observed_pose(c.get_instance_transform(i,True)) for i in ids],[F.observed_pose(t) for t in transforms]);new=list(c.get_editor_property('per_instance_sm_custom_data'));assert new[:len(data)]==data and all(v==0 for v in new[len(data):]);custom[component]=dict(floats=floats,original_count=n,added=len(rows),custom_prefix_exact=True)
    s['applied']=True;r.update(result='UNDERSTOREY_APPLIED_UNSAVED',added=scope(),groups=custom);N.write(H/'native-placement-proof.json',r)
   elif mode=='GROUND':
    assert s['applied'];p=read(H.with_name('massing-v035')/'runtime-config.json');probe=N.module('probe_journey_spawn');terrain=next(a for a in actors.get_all_level_actors() if a.get_actor_label()=='Island02_Continuous69_Diagnostic');ignore=[a for a in actors.get_all_level_actors() if a!=terrain];rows=[]
    for row in read(H/'source-manifest.json')['placements']:
     x,y,z=row['location_m'];hit=probe.hit_record(U,U.SystemLibrary.line_trace_single_by_profile(ed.get_editor_world(),N.local_world(p,[x,y,140]),N.local_world(p,[x,y,0]),U.Name('PhysicsActor'),True,ignore,U.DrawDebugTrace.NONE,False));assert hit['blocking_hit'];err=abs(hit['impact_point_cm'][2]-row['ground_m']*100);assert err<.2,(row['index'],err);rows.append(dict(index=row['index'],error_cm=err,hit=hit))
    r.update(result='UNDERSTOREY_GROUND_VERIFIED',samples=len(rows),maximum_error_cm=max(x['error_cm'] for x in rows));N.write(H/'ground-proof.json',dict(r,rows=rows))
   elif mode=='SAVE_TRIAL':
    assert s['applied'] and s['map']==canonical;assert not U.EditorAssetLibrary.does_asset_exist(TRIAL);assert read(H/'visual-review.json')['decision']=='retain_trial';assert read(H/'ground-proof.json')['result']=='UNDERSTOREY_GROUND_VERIFIED';assert U.EditorLoadingAndSavingUtils.save_map(ed.get_editor_world(),TRIAL);assert U.EditorLoadingAndSavingUtils.load_map(TRIAL);s['map']=TRIAL;verify();(H/'world-trial.json.gz').write_bytes(gzip.compress(json.dumps(observe()).encode(),mtime=0));r.update(result='UNDERSTOREY_TRIAL_SAVED_REOPENED',map=TRIAL,map_sha256=N.sha(N.ROOT/'unreal/SeaplaneVR/Content'/(TRIAL[6:]+'.umap')),source_sha256=read(H/'source-manifest.json')['source_sha256'],added=420,production_promoted=False);N.write(H/'trial-manifest.json',r)
   elif mode=='TIMING_START':
    assert s['map']==TRIAL and s['applied'];s['selected']=True;camera=ed.get_level_viewport_camera_info()
    def select(candidate):
     target=TRIAL if candidate else canonical;assert U.EditorLoadingAndSavingUtils.load_map(target);s.update(map=target,applied=candidate,selected=candidate);ed.set_level_viewport_camera_info(*camera);level.editor_set_game_view(True);verify()
    return runpy.run_path(str(H/'perf.py'))['start'](N,s,out,run_id,observe,select,True)
   elif mode=='MOTION_START_APPROACH':
    assert s['map']==TRIAL and s['applied'];s.update(motion_kind='approach',after=observe());return runpy.run_path(str(H/'motion.py'))['start'](N,s,out,run_id,observe)
   elif mode=='RESTORE':
    assert U.EditorLoadingAndSavingUtils.load_map(canonical);s.update(map=canonical,applied=False);r['result']='WOODLAND_PRODUCTION_RESTORED'
   elif mode=='LOAD_TRIAL':
    assert not s['applied'];m=read(H/'trial-manifest.json');assert N.sha(N.ROOT/'unreal/SeaplaneVR/Content'/(TRIAL[6:]+'.umap'))==m['map_sha256'];assert U.EditorLoadingAndSavingUtils.load_map(TRIAL);s.update(map=TRIAL,applied=True);V.C.equal(observe(),norm(json.loads(gzip.decompress((H/'world-trial.json.gz').read_bytes()))),'Saved trial world exact');r.update(result='UNDERSTOREY_TRIAL_FRESH_VERIFIED',map_sha256=m['map_sha256']);N.write(H/('fresh-'+str(os.getpid())+'.json'),r)
   elif mode.startswith('VIEW_'):
    name=mode.removeprefix('VIEW_').lower();p=read(H.with_name('massing-v035')/'runtime-config.json');p['review_cameras_local_m']=read(H/'views.json');r.update(N.capture_view(p,out,name))
   elif mode=='CLOSE':
    assert not s['applied'];ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);r['result']='WOODLAND_EDITOR_CLOSED';N.write(out/'result.json',r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
   else:raise ValueError(mode)
  verify();N.write(out/'result.json',r);return json.dumps(r)
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
