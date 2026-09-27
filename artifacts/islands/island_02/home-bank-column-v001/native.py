from pathlib import Path
import os,json,gzip,math,runpy,traceback,copy
H=Path(__file__).parent;P=H.with_name('home-bank-plants-v001');KEY='_aaa222_bank_column';DEST='/Game/SeaplaneVR/Islands/HomeBankColumn_V1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def stable(w):return runpy.run_path(str(H.with_name('two-island-art-v001')/'native.py'))['stable_world'](w)
def verify(s,w):
 a=copy.deepcopy(w)
 if s.get('applied'):
  for row in s['rows']:
   c=a['actors'][row['actor']]['components'][row['component']];assert c['mesh']==s['candidate'];c['mesh']=row['facts']['mesh']
 for cp,row in s.get('dressing_controls',{}).items():
  now=a['actors'][row['actor']]['components'][cp];old=s['before']['actors'][row['actor']]['components'][cp];assert now['instance_transforms_sha256']==row['transforms_sha256']
  for idx,pose in row['poses'].items():
   assert now['instance_local_transforms'][idx]==pose;now['instance_local_transforms'][idx]=old['instance_local_transforms'][idx]
  assert now['instance_local_transforms']==old['instance_local_transforms'];now['instance_transforms_sha256']=old['instance_transforms_sha256']
 assert stable(a)==stable(s['before']),'Unexpected scene change'
def main(N,mode,run_id):
 try:return operate(N,mode,run_id)
 except Exception:
  r=dict(mode=mode,error=traceback.format_exc());N.write(H/(run_id+'-failure.json'),r);return json.dumps(r)
def operate(N,mode,run_id):
 U=N.U;assert os.getpid()==read(H/'editor-owner.json')['pid'];world=N.clean_world(mode=='OPEN');O=N.module('assign_production_cockpit');V=N.module('make_navigation_scene');ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);actors=U.get_editor_subsystem(U.EditorActorSubsystem);s=getattr(U,KEY,None);r=dict(mode=mode,pid=os.getpid())
 if mode=='OPEN':
  assert s is None;w=O.observe(U,V);expected=json.loads(gzip.decompress((H/'world-baseline.json.gz').read_bytes()));assert stable(w)==stable(expected)
  ap,a=next((p,a) for p,a in w['actors'].items() if a['label']=='SM_CliffMass_Rear03');cp,c=next((p,c) for p,c in a['components'].items() if c.get('mesh'));m=U.load_asset(c['mesh']);rows=[]
  for bp,b in w['actors'].items():
   for dp,d in b['components'].items():
    if d.get('mesh')==c['mesh']:rows.append(dict(actor=bp,label=b['label'],component=dp,facts=d))
  originals=read(H.with_name('home-low-shore-v001')/'saved-manifest.json')['packages'];originals.update(read(P/'saved-manifest.json')['packages'])
  for p,d in originals.items():assert N.sha(N.ROOT/p)==d,p
  s=dict(before=w,camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),rows=rows,water_hidden=False);setattr(U,KEY,s)
  (H/'world-before.json.gz').write_bytes(gzip.compress(json.dumps(w).encode(),mtime=0));N.write(H/'original-assets.json',originals);N.write(H/'inspection.json',dict(rows=rows,mesh=c['mesh'],lods=m.get_num_lods(),triangles=[m.get_num_triangles(i) for i in range(m.get_num_lods())],sections=m.get_num_sections(0)));r.update(result='CURRENT_REAR_SHORE_BINDINGS_INSPECTED',actors=len(w['actors']),bindings=len(rows),mesh=c['mesh'],triangles=m.get_num_triangles(0))
 elif mode=='REFRESH':
  U.SystemLibrary.execute_console_command(world,'ModelContextProtocol.RefreshTools');r['result']='TOOLSET_REFRESH_REQUESTED_RECONNECT_CLIENT'
 elif mode in ['LOD0','AUTOLOD']:
  target=1 if mode=='LOD0' else 0;controls=[]
  for row in s['rows']:
   c=U.find_object(None,row['component']);prior=c.get_editor_property('forced_lod_model');assert prior==(0 if target==1 else 1);c.set_forced_lod_model(target);assert c.get_editor_property('forced_lod_model')==target;controls.append(dict(component=row['component'],before=prior,after=target))
  s['force_lod0']=target==1;r.update(result='COMPARISON_TERRAIN_DETAIL_SET',controls=controls)
 elif mode in ['IMPORT','RECOVER_IMPORT_NAME']:
  if mode=='RECOVER_IMPORT_NAME':
   exp=read(H/'export-manifest.json');assert not s.get('candidate');paths=U.EditorAssetLibrary.list_assets(DEST,False,False);assert len(paths)==1;mesh=U.load_asset(paths[0]);assert mesh.get_name()=='HomeUnited_Rear03_01' and mesh.get_num_triangles(0)==exp['triangles'];N.write(H/'partial-import-inspection.json',dict(mesh=mesh.get_path_name(),triangles=mesh.get_num_triangles(0),source_sha256=N.sha(Path(exp['fbx'])),scene_unmodified=True));assert not U.EditorAssetLibrary.does_asset_exist(DEST+'/'+exp['mesh']);assert U.EditorAssetLibrary.rename_asset(mesh.get_path_name(),DEST+'/'+exp['mesh']);mesh=U.load_asset(DEST+'/'+exp['mesh'])
  else:
   exp=read(H/'export-manifest.json');assert not s.get('candidate') and N.sha(Path(exp['fbx']))==exp['fbx_sha256'] and not U.EditorAssetLibrary.does_asset_exist(DEST+'/'+exp['mesh']);I=N.module('import_navigation_runtime');I.common.enable_interchange_fbx();override,settings=I.pipeline(Path(exp['fbx']));N.write(H/'import-pipeline.json',settings);task=U.AssetImportTask();task.filename=exp['fbx'];task.destination_path=DEST;task.automated=True;task.save=False;task.replace_existing=False;task.options=override;U.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task]);U.InterchangeManager.get_interchange_manager_scripted().wait_until_all_tasks_done(False)
   assert len(task.imported_object_paths)==1;mesh=U.load_asset(task.imported_object_paths[0])
   if mesh.get_name()!=exp['mesh']:
    assert mesh.get_name()=='HomeUnited_Rear03_01' and mesh.get_num_triangles(0)==exp['triangles'];assert U.EditorAssetLibrary.rename_asset(mesh.get_path_name(),DEST+'/'+exp['mesh']);mesh=U.load_asset(DEST+'/'+exp['mesh'])
  assert mesh.get_name()==exp['mesh'] and mesh.get_num_triangles(0)==exp['triangles'];sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem);old=U.load_asset(s['rows'][0]['facts']['mesh']);sub.set_lod_build_settings(mesh,0,sub.get_lod_build_settings(old,0));mesh.set_editor_property('static_materials',old.get_editor_property('static_materials'))
  for key in ('collision_trace_flag','double_sided_geometry'):mesh.get_editor_property('body_setup').set_editor_property(key,old.get_editor_property('body_setup').get_editor_property(key))
  for i in range(mesh.get_num_sections(0)):sub.enable_section_collision(mesh,True,0,i)
  mesh.set_editor_property('lod_for_collision',old.get_editor_property('lod_for_collision'));s['candidate']=mesh.get_path_name();assert U.EditorAssetLibrary.save_loaded_asset(mesh,False);r.update(result='UNASSIGNED_LOW_SHORE_IMPORTED',candidate=s['candidate'],triangles=mesh.get_num_triangles(0));N.write(H/'import01.json',r)
 elif mode=='APPLY':
  assert s.get('candidate') and not s.get('applied');verify(s,O.observe(U,V))
  for row in s['rows']:
   c=U.find_object(None,row['component']);c.get_owner().modify();c.modify();c.set_static_mesh(U.load_asset(s['candidate']))
  s['applied']=True;r['result']='UNSAVED_LOW_SHORE_PREVIEW'
 elif mode=='DRESSING':
  assert s.get('applied') and not s.get('dressing_controls');proposal=read(H/'dressing-proposal.json');verify(s,O.observe(U,V));controls={};actual=[]
  for row in proposal['rows']:
   old=s['before']['actors'][row['actor']]['components'][row['component']]['instance_local_transforms'][row['index']];assert old==row['old_transform']
   c=U.find_object(None,row['component']);c.get_owner().modify();c.modify();t=c.get_instance_transform(row['index'],False);t.translation=U.Vector(*row['new_transform'][:3]);assert c.update_instance_transform(row['index'],t,False,True,True)
  after=O.observe(U,V)
  for row in proposal['rows']:
   c=after['actors'][row['actor']]['components'][row['component']];pose=c['instance_local_transforms'][row['index']];assert math.dist(pose[:3],row['new_transform'][:3])<.02;assert max(abs(a-b) for a,b in zip(pose[3:],row['old_transform'][3:]))<1e-12
   controls.setdefault(row['component'],dict(actor=row['actor'],transforms_sha256=c['instance_transforms_sha256'],poses={}));controls[row['component']]['poses'][row['index']]=pose;actual.append(dict(row,actual_transform=pose))
  s['dressing_controls']=controls;N.write(H/'dressing-actual.json',dict(result='SUPPORTED_DRESSING_MOVED_WITH_ROCK',rows=actual));r.update(result='SUPPORTED_DRESSING_MOVED_WITH_ROCK',instances=len(actual))
 elif mode=='RESTORE':
  assert s.get('applied');verify(s,O.observe(U,V));s['applied']=False;s['dressing_controls']={};assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);r['result']='PREVIEW_RESTORED_FROM_SAVED_MAP'
 elif mode=='DUMP':
  scope=runpy.run_path(str(H.with_name('arch-continuity-v001')/'native-import.py'));fn=scope['dump'];fn.__globals__['DEST']=DEST;out=H/'native-arrays';out.mkdir(exist_ok=True);r.update(fn(N,s,H,mode,out))
 elif mode=='LOD':
  mesh=U.load_asset(s['candidate']);old=U.load_asset(s['rows'][0]['facts']['mesh']);sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem);assert mesh.get_num_lods()==1 and old.get_num_lods()==5;screens=list(sub.get_lod_screen_sizes(old));build=[sub.get_lod_build_settings(old,i) for i in range(5)];settings=[]
  N.write(H/'lod-before.json',dict(screens=screens,build=[x.export_text() for x in build],triangles=[old.get_num_triangles(i) for i in range(5)]))
  for fraction,screen in zip([1,.4,.15,.05,.015],screens):
   q=U.StaticMeshReductionSettings();q.percent_triangles=fraction;q.screen_size=screen;settings.append(q)
  opts=U.StaticMeshReductionOptions();opts.reduction_settings=settings;opts.auto_compute_lod_screen_size=False;assert sub.set_lods(mesh,opts)==5
  for i in range(5):
   if sub.get_lod_build_settings(mesh,i).export_text()!=build[i].export_text():sub.set_lod_build_settings(mesh,i,build[i])
  assert sub.set_lod_screen_sizes(mesh,screens);assert U.EditorAssetLibrary.save_loaded_asset(mesh,False);r.update(result='FIVE_LOW_SHORE_LODS_SAVED',triangles=[mesh.get_num_triangles(i) for i in range(5)],screens=list(sub.get_lod_screen_sizes(mesh)));N.write(H/'lod-build.json',r)
 elif mode=='CONTACTS':
  assert s.get('applied');Q=N.module('probe_journey_spawn');rays=read(H/'contact-rays.json');hits=[]
  for row in s['rows']:
   if not row['label'].startswith('NavRuntime_COL'):continue
   ignored=[a for a in actors.get_all_level_actors() if a.get_path_name()!=row['actor']]
   for ray in rays:
    hit=Q.hit_record(U,U.SystemLibrary.line_trace_single_by_profile(world,U.Vector(*ray['start_cm']),U.Vector(*ray['end_cm']),U.Name('BlockAll'),True,ignored,U.DrawDebugTrace.NONE,False));assert hit['blocking_hit'] and hit['actor']==row['actor'];error=math.dist(hit['impact_point_cm'],ray['expected_cm']);assert error<.2;hits.append(error)
  r.update(result='LOW_SHORE_STATIC_CONTACTS_PASS',rays=len(hits),maximum_error_cm=max(hits),flight_tests=False);N.write(H/'contacts-final.json',r)
 elif mode=='FINAL_FACTS':
  r.update(result='LOW_SHORE_FINAL_ASSETS_INSPECTED',assets=[dict(path=p,cls=U.load_asset(p).get_class().get_name()) for p in U.EditorAssetLibrary.list_assets(DEST,False,False)],dirty=[p.get_name() for p in U.EditorLoadingAndSavingUtils.get_dirty_content_packages()]);N.write(H/'final-assets-inspection.json',r)
 elif mode=='SAVE':
  assert not s.get('force_lod0') and all(U.find_object(None,x['component']).get_editor_property('forced_lod_model')==0 for x in s['rows'])
  assert s.get('applied') and s.get('dressing_controls') and not s.get('saved') and not s['water_hidden'];proof=read(H/'visual-review.json');assert proof['reviewed'] and proof['native_accepted_for_delivery'];assert read(H/'contacts-final.json')['result']=='LOW_SHORE_STATIC_CONTACTS_PASS';assert read(H/'native-fidelity.json')['result']=='LOW_SHORE_RENDER_SOURCE_FIDELITY_PASS';source=read(H/'source-manifest.json');assert N.sha(Path(source['source']))==source['sha256'];mesh=U.load_asset(s['candidate']);assert mesh.get_num_lods()==5
  before=O.observe(U,V);verify(s,before);assert U.EditorAssetLibrary.save_loaded_asset(mesh,False);assert U.EditorLoadingAndSavingUtils.save_map(world,N.MAP) and U.EditorLoadingAndSavingUtils.load_map(N.MAP);after=O.observe(U,V);assert stable(before)==stable(after);N.clean_world();s.update(saved=True,after=after);(H/'world-after.json.gz').write_bytes(gzip.compress(json.dumps(after).encode(),mtime=0));path='unreal/SeaplaneVR/Content/'+s['candidate'][6:].split('.')[0]+'.uasset'
  for p,d in read(H/'original-assets.json').items():assert N.sha(N.ROOT/p)==d,p
  r.update(result='HOME_LOW_SHORE_SAVED_REOPENED',map_sha256=N.sha(N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap'),packages={path:N.sha(N.ROOT/path)},source_blends={Path(source['source']).name:source['sha256']},actor_count=len(after['actors']),changed_mesh_bindings=3,dressing_translations=sum(len(row['poses']) for row in s['dressing_controls'].values()),all_other_scene_fields_exact=True);N.write(H/'saved-manifest.json',r)
 elif mode=='CLOSE_SAVED':
  assert s.get('saved') and stable(O.observe(U,V))==stable(s['after']);N.clean_world();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);actors.clear_actor_selection_set();r['result']='SAVED_HOME_LOW_SHORE_SESSION_CLOSED';N.write(H/(run_id+'.json'),r);U.SystemLibrary.execute_console_command(world,'QUIT_EDITOR');return json.dumps(r)
 elif mode in ['HIDE_WATER','SHOW_WATER']:
  assert s['water_hidden']==(mode=='SHOW_WATER');a=next(a for a in actors.get_all_level_actors() if a.get_actor_label()=='GEN_Sea');a.set_is_temporarily_hidden_in_editor(mode=='HIDE_WATER');s['water_hidden']=mode=='HIDE_WATER';r['result']='EDITOR_WATER_VISIBILITY_DIAGNOSTIC_SET'
 elif mode.startswith('POSE_'):
  v=read(H/'views.json')[mode[5:].lower()];p=v['position_cm'];d=[b-a for a,b in zip(p,v['target_cm'])];rot=U.Rotator(math.degrees(math.atan2(d[2],math.hypot(d[0],d[1]))),math.degrees(math.atan2(d[1],d[0])),0);ed.set_level_viewport_camera_info(U.Vector(*p),rot);level.editor_set_game_view(True);actors.clear_actor_selection_set();r['result']='HOME_LOW_SHORE_CAMERA_SET'
 elif mode=='CLOSE_READONLY':
  assert not s.get('applied') and not s['water_hidden'] and stable(O.observe(U,V))==stable(s['before']);N.clean_world();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);actors.clear_actor_selection_set();r['result']='HOME_LOW_SHORE_INSPECTION_CLOSED';N.write(H/(run_id+'.json'),r);U.SystemLibrary.execute_console_command(world,'QUIT_EDITOR');return json.dumps(r)
 else:raise ValueError(mode)
 if s:verify(s,O.observe(U,V))
 N.write(H/(run_id+'.json'),r);return json.dumps(r)
