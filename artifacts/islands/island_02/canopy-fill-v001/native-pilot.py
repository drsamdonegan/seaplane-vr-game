"""Append root-tested canopy placements to six existing HISM groups; independent trial map."""
from pathlib import Path
import json,gzip,copy,os,traceback,runpy
H=Path(__file__).parent;KEY='_island02_canopy_fill1'
MAP='/Game/SeaplaneVR/Islands/Island02/CanopyFill_V1Trial/L_CanopyFill01'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def main(N,mode,run_id):
 if mode.startswith('ROOTED_'):return runpy.run_path(str(H/'native-rooted.py'))['main'](N,mode.removeprefix('ROOTED_'),run_id)
 U=N.U;V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');F=N.module('place_foliage_rollout');ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);actors=U.get_editor_subsystem(U.EditorActorSubsystem);observe=lambda:O.observe(U,V);s=getattr(U,KEY,None);canonical=N.MAP;content=N.ROOT/'unreal/SeaplaneVR/Content';p=read(H.with_name('massing-v035')/'runtime-config.json');source=read(H/'source-manifest.json');baseline=read(H/'baseline.json');before=json.loads(gzip.decompress((H/'world-baseline.json.gz').read_bytes()))
 assert sum(read(f)['pid']==os.getpid() for f in (N.ROOT/'gates/mcp').glob('aaa64-canopy-fill-native-*/editor-process.json'))==1
 if mode in ('MOTION_STATUS','PERF_STATUS','MOTION_CANCEL'):
  assert s and s.get('motion',{}).get('run_id')==run_id
  if mode.endswith('CANCEL') and s['motion']['active']:s['motion']['finish']('Explicit cancellation')
  return json.dumps(s['motion']['record'])
 assert not s or not s.get('motion',{}).get('active')
 out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',pid=os.getpid(),mode=mode,whole_goal_accepted=False)
 def normalize(w):return json.loads(json.dumps(w).replace(MAP,canonical).replace('.L_CanopyFill01:', '.L_IslandJourney_V1:'))
 def path(v):return v.replace(canonical,s['active_map']).replace('.L_IslandJourney_V1:', '.L_CanopyFill01:' if s['active_map']==MAP else '.L_IslandJourney_V1:')
 def verify():
  N.MAP=s['active_map'];N.clean_world(False);V.C.equal(observe(),s['after'],'Current canopy trial exact');assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1.umap')==baseline['saved']['map_sha256'];assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData.uasset')==baseline['saved']['built_data_sha256']
 def scope():
  world=normalize(observe());added=0
  for g in read(H/'groups.json'):
   row=world['actors'][g['actor']]['components'][g['component']];old=before['actors'][g['actor']]['components'][g['component']];count=old['instance_count'];V.C.equal(row['instance_local_transforms'][:count],old['instance_local_transforms'],'Original instance transforms exact');added+=row['instance_count']-count
   for k in ('instance_count','instance_local_transforms','instance_transforms_sha256','instance_custom_data_sha256'):row[k]=old[k]
   live=U.find_object(None,path(g['component']));data=list(live.get_editor_property('per_instance_sm_custom_data'));orig=s['groups'][g['component']];assert data[:len(orig['custom'])]==orig['custom'];assert all(v==0 for v in data[len(orig['custom']):]);assert live.get_editor_property('num_custom_data_floats')==orig['floats'];assert live.get_lod_distance_scale()==orig['lod'];assert live.get_editor_property('world_position_offset_writes_velocity')==orig['velocity']
  V.C.equal(world,before,'All original actor fields exact except appended canopy instances');assert added==source['added_plants'];return added
 def poses():
  by={}
  for row in source['placements']:by.setdefault(row['component'],[]).append(row)
  for component,rows in by.items():
   c=U.find_object(None,path(component));start=s['groups'][component]['count']
   intended=[U.Transform(N.local_world(p,row['location_m']),U.Rotator(pitch=0,yaw=p['world_transform']['yaw_deg']+row['yaw_deg'],roll=0),U.Vector(*row['scale'])) for row in rows]
   assert c.get_instance_count()==start+len(rows)
   N.module('place_groundcover').verify_generated_poses([F.observed_pose(c.get_instance_transform(i,True)) for i in range(start,start+len(rows))],[F.observed_pose(t) for t in intended])
  return by
 try:
  if mode=='INSPECT':
   assert not s;N.clean_world();world=observe();V.C.equal(world,before,'Delivered AAA63 world exact');s=dict(pid=os.getpid(),after=world,before=world,camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),groups={},active_map=canonical,applied=False);setattr(U,KEY,s)
   assert N.sha(Path(source['source']))==source['source_sha256'];assert N.sha(H/'config.json')==source['config_sha256']
   for g in read(H/'groups.json'):
    c=U.find_object(None,g['component']);assert c.static_mesh.get_path_name()==g['mesh'];s['groups'][g['component']]=dict(count=c.get_instance_count(),custom=list(c.get_editor_property('per_instance_sm_custom_data')),floats=c.get_editor_property('num_custom_data_floats'),lod=c.get_lod_distance_scale(),velocity=c.get_editor_property('world_position_offset_writes_velocity'))
   verify();N.write(H/'native-inspection.json',dict(pid=os.getpid(),groups=s['groups'],actors=len(world['actors']),source_sha256=source['source_sha256']));r.update(result='CANOPY_FILL_NATIVE_INSPECTED',actors=len(world['actors']),plants=1162)
  else:
   assert s and s['pid']==os.getpid();verify()
   if mode=='APPLY':
    assert not s['applied'] and s['active_map']==canonical
    by={}
    for row in source['placements']:by.setdefault(row['component'],[]).append(row)
    for component,rows in by.items():
     c=U.find_object(None,component);assert c.static_mesh.get_path_name()==rows[0]['mesh'];c.get_owner().modify();c.modify();start=c.get_instance_count();transforms=[U.Transform(N.local_world(p,row['location_m']),U.Rotator(pitch=0,yaw=p['world_transform']['yaw_deg']+row['yaw_deg'],roll=0),U.Vector(*row['scale'])) for row in rows];ids=c.add_instances(transforms,True,True,False);assert list(ids)==list(range(start,start+len(rows)))
    s.update(applied=True,after=observe());count=scope();poses();verify();r.update(result='CANOPY_FILL_APPENDED_UNSAVED',added=count,groups=len(by));N.write(H/'native-placement-proof.json',r)
   elif mode=='COLLISION':
    assert s['applied'];probe=N.module('probe_journey_spawn');terrain=next(a for a in actors.get_all_level_actors() if a.get_actor_label()=='Island02_Continuous69_Diagnostic');ignore=[a for a in actors.get_all_level_actors() if a!=terrain];rows=[]
    for row in source['placements']:
     x,y,z=row['location_m'];hit=probe.hit_record(U,U.SystemLibrary.line_trace_single_by_profile(ed.get_editor_world(),N.local_world(p,[x,y,130]),N.local_world(p,[x,y,0]),U.Name('PhysicsActor'),True,ignore,U.DrawDebugTrace.NONE,False));assert hit['blocking_hit'];error=abs(hit['impact_point_cm'][2]-row['ground_z']*100);assert error<.2,(row['index'],error);rows.append(dict(index=row['index'],ground_error_cm=error,hit=hit))
    scope();r.update(result='CANOPY_FILL_GROUND_TRACES_PASS',samples=len(rows),maximum_error_cm=max(x['ground_error_cm'] for x in rows),rows=rows);N.write(H/'collision-proof.json',r)
   elif mode=='VIEW_ROOT2':
    row=source['placements'][4];x,y,z=row['location_m'];p['review_cameras_local_m']=dict(root_contact2=dict(position=[x+5,y+3.5,z+1.0],target=[x,y,z+.3]));r.update(N.capture_view(p,out,'root_contact2'))
   elif mode=='VIEW_ROOT':
    row=source['placements'][7];x,y,z=row['location_m'];p['review_cameras_local_m']=dict(root_contact=dict(position=[x+3.6,y+2.5,z+2],target=[x,y,z+.6]));r.update(N.capture_view(p,out,'root_contact'))
   elif mode=='VIEW_BACK':
    p['review_cameras_local_m']=dict(back_aerial=dict(position=[0,345,125],target=[0,165,20]));r.update(N.capture_view(p,out,'back_aerial'))
   elif mode.startswith('VIEW_'):
    views=read(N.ROOT/'scripts/game/new_island_art_views.json')['views'];views.update(read(H.with_name('cliff-cage-v063')/'native-config.json')['camera_overrides']);views.update(upper_shoulder=dict(position=[-93,304,110],target=[-42,247,54]),canopy_detail=dict(position=[77,196,72],target=[65,224,48]));name={'VIEW_AERIAL':'whole_island','VIEW_ARCH':'arch_passage','VIEW_INNER':'inner_wall','VIEW_SHOULDER':'upper_shoulder','VIEW_CANOPY':'canopy_detail'}[mode];p['review_cameras_local_m']=views;r.update(N.capture_view(p,out,name))
   elif mode=='SAVE_TRIAL':
    assert s['applied'] and s['active_map']==canonical and not U.EditorAssetLibrary.does_asset_exist(MAP);assert read(H/'visual-review.json')['decision']=='retain_trial_for_fresh_validation';assert read(H/'collision-proof.json')['result']=='CANOPY_FILL_GROUND_TRACES_PASS';scope();poses();assert U.EditorLoadingAndSavingUtils.save_map(ed.get_editor_world(),MAP);assert U.EditorLoadingAndSavingUtils.load_map(MAP);s.update(active_map=MAP,after=observe());N.MAP=MAP;scope();poses();N.clean_world();(H/'world-trial.json.gz').write_bytes(gzip.compress(json.dumps(s['after']).encode(),mtime=0));record=dict(result='CANOPY_FILL_TRIAL_SAVED_REOPENED',pid=os.getpid(),map=MAP,map_sha256=N.sha(content/(MAP[6:]+'.umap')),source_sha256=source['source_sha256'],added_plants=source['added_plants'],production_map_sha256=baseline['saved']['map_sha256'],production_promoted=False);N.write(H/'trial-manifest.json',record);r.update(record)
   elif mode=='LOAD_TRIAL':
    assert not s['applied'];proof=read(H/'trial-manifest.json');assert N.sha(content/(MAP[6:]+'.umap'))==proof['map_sha256'];assert U.EditorLoadingAndSavingUtils.load_map(MAP);s.update(active_map=MAP,after=observe(),applied=True);N.MAP=MAP;V.C.equal(s['after'],json.loads(gzip.decompress((H/'world-trial.json.gz').read_bytes())),'Saved trial exact');scope();poses();N.clean_world();r.update(result='CANOPY_FILL_TRIAL_FRESH_VERIFIED',saved_pid=proof['pid'],map_sha256=proof['map_sha256']);N.write(H/('fresh-'+str(os.getpid())+'.json'),r)
   elif mode=='PERF_ABAB':
    assert s['active_map']==MAP and s['applied'];scope();s['canopy_selected']='CanopyFill01';camera=ed.get_level_viewport_camera_info()
    def select(name):
     target=MAP if name=='CanopyFill01' else canonical;assert U.EditorLoadingAndSavingUtils.load_map(target);s.update(active_map=target,applied=target==MAP,after=observe(),canopy_selected=name);ed.set_level_viewport_camera_info(*camera);level.editor_set_game_view(True)
     V.C.equal(s['after'],json.loads(gzip.decompress((H/('world-trial.json.gz' if target==MAP else 'world-baseline.json.gz')).read_bytes())),'Exact saved timing phase world')
    return runpy.run_path(str(H/'perf.py'))['start'](N,s,out,run_id,observe,select,True)
   elif mode=='MOTION_ORBIT':
    assert s['active_map']==MAP and s['applied'];scope();s.update(review_name='orbit',review_config=read(H/'motion-configs.json')['orbit']);return runpy.run_path(str(H/'motion.py'))['start'](N,s,out,run_id,observe)
   elif mode=='RESTORE':
    assert U.EditorLoadingAndSavingUtils.load_map(canonical);s.update(active_map=canonical,after=observe(),applied=False);N.MAP=canonical;V.C.equal(s['after'],before,'AAA63 production restored exactly');N.clean_world();r['result']='CANOPY_FILL_PRODUCTION_RESTORED'
   elif mode=='CLOSE':
    assert not s['applied'] and s['active_map']==canonical;N.clean_world();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);r['result']='CANOPY_FILL_OWNER_CLOSED';N.write(out/'result.json',r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
   else:raise ValueError(mode)
  N.write(out/'result.json',r);return json.dumps(r)
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
 finally:N.MAP=canonical
