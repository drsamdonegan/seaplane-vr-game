"""Serial Unreal MCP wall-cliff preview. Art acceptance precedes delivery."""
from pathlib import Path
import os,json,gzip,copy,math,runpy,traceback
H=Path(__file__).parent;KEY='_aaa230_cliff_wall';DEST='/Game/SeaplaneVR/Islands/HomeCliffJoin_V1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def stable(w):return runpy.run_path(str(H.with_name('two-island-art-v001')/'native.py'))['stable_world'](w)
def verify(s,w):
 expected=copy.deepcopy(s['before'])
 if s.get('applied'):
  for row in s['bindings']:expected['actors'][row['actor']]['components'][row['component']]['mesh']=s['candidates'][row['key']]
 assert stable(w)==stable(expected),'Unexpected scene change'
def main(N,mode,run_id):
 try:return operate(N,mode,run_id)
 except Exception:
  r=dict(mode=mode,error=traceback.format_exc());N.write(H/(run_id+'-failure.json'),r);return json.dumps(r)
def operate(N,mode,run_id):
 assert not (H/'native-slot-release.json').exists(),'H230 is closed'
 U=N.U;assert os.getpid()==read(H/'editor-owner.json')['pid'];world=N.clean_world(mode=='OPEN');O=N.module('assign_production_cockpit');V=N.module('make_navigation_scene');ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);actors=U.get_editor_subsystem(U.EditorActorSubsystem);sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem);s=getattr(U,KEY,None);r=dict(mode=mode,pid=os.getpid())
 if mode=='OPEN':
  assert s is None;w=O.observe(U,V);assert stable(w)==stable(json.loads(gzip.decompress((H/'world-baseline.json.gz').read_bytes())));proof=read(H/'wall-source-manifest.json');assert N.sha(Path(proof['source']))==proof['sha256'];bindings=read(H/'wall-bindings.json');assert len(bindings)==6;facts=[];originals={}
  for b in bindings:
   c=w['actors'][b['actor']]['components'][b['component']];assert c['mesh']==b['mesh'] and c['world_transform']==b['transform'] and c['materials']==b['materials'];p=N.ROOT/('unreal/SeaplaneVR/Content/'+b['mesh'][6:].split('.')[0]+'.uasset');originals[str(p)]=N.sha(p)
  for key in ['coast','upper']:
   m=U.load_asset(next(b['mesh'] for b in bindings if b['key']==key));facts.append(dict(key=key,triangles=[m.get_num_triangles(i) for i in range(m.get_num_lods())],screens=list(sub.get_lod_screen_sizes(m)),sections=m.get_num_sections(0),collision=str(m.get_editor_property('body_setup').get_editor_property('collision_trace_flag'))))
  s=dict(before=w,camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),bindings=bindings,candidates={},originals=originals);setattr(U,KEY,s);r.update(result='H229_JOINED_CLIFF_INSPECTED',actors=len(w['actors']),meshes=facts);N.write(H/'wall-native-inspection.json',r)
 elif mode=='REFRESH':
  U.SystemLibrary.execute_console_command(world,'ModelContextProtocol.RefreshTools');r['result']='REFRESHED_RECONNECT_CLIENT'
 elif mode=='IMPORT':
  verify(s,O.observe(U,V));assert not s['candidates'];out=[]
  for e in read(H/'wall-export-manifest.json')['meshes']:
   assert N.sha(Path(e['fbx']))==e['sha256'] and not U.EditorAssetLibrary.does_asset_exist(DEST+'/'+e['mesh']);I=N.module('import_navigation_runtime');I.common.enable_interchange_fbx();override,settings=I.pipeline(Path(e['fbx']));task=U.AssetImportTask();task.filename=e['fbx'];task.destination_path=DEST;task.automated=True;task.save=False;task.replace_existing=False;task.options=override;U.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task]);U.InterchangeManager.get_interchange_manager_scripted().wait_until_all_tasks_done(False);assert len(task.imported_object_paths)==1;mesh=U.load_asset(task.imported_object_paths[0]);assert mesh.get_name()==e['mesh'] and mesh.get_num_triangles(0)==e['triangles'];old=U.load_asset(next(b['mesh'] for b in s['bindings'] if b['key']==e['key']));sub.set_lod_build_settings(mesh,0,sub.get_lod_build_settings(old,0));mesh.set_editor_property('static_materials',old.get_editor_property('static_materials'))
   for k in ['collision_trace_flag','double_sided_geometry']:mesh.get_editor_property('body_setup').set_editor_property(k,old.get_editor_property('body_setup').get_editor_property(k))
   for j in range(mesh.get_num_sections(0)):sub.enable_section_collision(mesh,True,0,j)
   mesh.set_editor_property('lod_for_collision',old.get_editor_property('lod_for_collision'));s['candidates'][e['key']]=mesh.get_path_name();assert U.EditorAssetLibrary.save_loaded_asset(mesh,False);out.append(dict(key=e['key'],mesh=mesh.get_path_name(),triangles=mesh.get_num_triangles(0)))
  r.update(result='JOINED_CLIFFS_IMPORTED_UNASSIGNED',meshes=out);N.write(H/'wall-import.json',r)
 elif mode=='APPLY':
  assert len(s['candidates'])==2 and not s.get('applied');verify(s,O.observe(U,V))
  for b in s['bindings']:
   c=U.find_object(None,b['component']);c.get_owner().modify();c.modify();c.set_static_mesh(U.load_asset(s['candidates'][b['key']]))
  s['applied']=True;r.update(result='UNSAVED_JOINED_CLIFF_PREVIEW',changed_bindings=6,all_dressing_unchanged=True)
 elif mode=='DUMP':
  verify(s,O.observe(U,V));rows=[]
  for key,path in s['candidates'].items():
   m=U.load_asset(path)
   for j in range(m.get_num_sections(0)):
    q=U.ProceduralMeshLibrary.get_section_from_static_mesh(m,0,j);p=H/('wall-native-'+key+'-%d.json.gz'%j);p.write_bytes(gzip.compress(json.dumps(dict(vertices=[N.xyz(v) for v in q[0]],triangles=list(q[1]),normals=[N.xyz(v) for v in q[2]],uvs=[[v.x,v.y] for v in q[3]])).encode(),mtime=0));rows.append(dict(key=key,section=j,file=p.name,sha256=N.sha(p),triangles=len(q[1])//3))
  N.write(H/'wall-native-dump.json',dict(rows=rows));r.update(result='JOINED_NATIVE_GEOMETRY_EXPORTED',triangles=sum(q['triangles'] for q in rows))
 elif mode=='LOD':
  verify(s,O.observe(U,V));rows=[]
  for key,path in s['candidates'].items():
   mesh=U.load_asset(path);old=U.load_asset(next(b['mesh'] for b in s['bindings'] if b['key']==key));assert mesh.get_num_lods()==1 and old.get_num_lods()==5;screens=list(sub.get_lod_screen_sizes(old));build=[sub.get_lod_build_settings(old,i) for i in range(5)];settings=[]
   for fraction,screen in zip(([1,.3,.1,.035,.012] if key=='coast' else [1,.4,.15,.05,.015]),screens):
    q=U.StaticMeshReductionSettings();q.percent_triangles=fraction;q.screen_size=screen;settings.append(q)
   opts=U.StaticMeshReductionOptions();opts.reduction_settings=settings;opts.auto_compute_lod_screen_size=False;assert sub.set_lods(mesh,opts)==5
   for i in range(5):
    if sub.get_lod_build_settings(mesh,i).export_text()!=build[i].export_text():sub.set_lod_build_settings(mesh,i,build[i])
   assert sub.set_lod_screen_sizes(mesh,screens);assert U.EditorAssetLibrary.save_loaded_asset(mesh,False);rows.append(dict(key=key,triangles=[mesh.get_num_triangles(i) for i in range(5)],screens=list(sub.get_lod_screen_sizes(mesh))))
  r.update(result='JOINED_FIVE_CLIFF_LODS_SAVED',meshes=rows);N.write(H/'wall-lod-build.json',r)
 elif mode=='CONTACT_INFO':
  verify(s,O.observe(U,V));Q=N.module('probe_journey_spawn');ray=next(x for x in read(H/'wall-surface-rays.json')['rows'] if x['key']=='coast');rows=[]
  for b in s['bindings']:
   if b['key']!='coast' or not b['label'].endswith(('_COLQ','_COLV')):continue
   mesh=U.load_asset(s['candidates']['coast']);ignored=[a for a in actors.get_all_level_actors() if a.get_path_name()!=b['actor']];hits=[]
   for rev in [False,True]:
    start,end=(ray['end_cm'],ray['start_cm']) if rev else (ray['start_cm'],ray['end_cm']);hits.append(dict(reverse=rev,hit=Q.hit_record(U,U.SystemLibrary.line_trace_single_by_profile(world,U.Vector(*start),U.Vector(*end),U.Name('BlockAll'),True,ignored,U.DrawDebugTrace.NONE,False))))
   rows.append(dict(actor=b['actor'],double_sided=mesh.get_editor_property('body_setup').get_editor_property('double_sided_geometry'),hits=hits))
  r.update(result='STATIC_CONTACT_DIRECTION_INSPECTED',rows=rows);N.write(H/'contact-direction.json',r)
 elif mode=='CONTACTS':
  assert s.get('applied');verify(s,O.observe(U,V));Q=N.module('probe_journey_spawn');rays=read(H/'wall-surface-rays.json');hits=[];allactors=list(actors.get_all_level_actors())
  for row in s['bindings']:
   if not (row['label'].startswith('NavRuntime_COL') or row['label'].endswith(('_COLQ','_COLV'))):continue
   ignored=[a for a in allactors if a.get_path_name()!=row['actor']]
   for ray in rays['rows']:
    if ray['key']!=row['key']:continue
    p=ray['expected_cm'];hit=Q.hit_record(U,U.SystemLibrary.line_trace_single_by_profile(world,U.Vector(*ray['start_cm']),U.Vector(*ray['end_cm']),U.Name('BlockAll'),True,ignored,U.DrawDebugTrace.NONE,False));assert hit['blocking_hit'] and hit['actor']==row['actor'],(ray,hit);error=math.dist(hit['impact_point_cm'],p);assert error<.2,(ray,error);hits.append(error)
  assert len(hits)==2*len(rays['rows']);r.update(result='JOINED_CLIFF_STATIC_CONTACTS_PASS',rays=len(hits),maximum_error_cm=max(hits),flight_tests=False);N.write(H/'wall-contacts-final.json',r);s['qualified']=True
 elif mode=='SAVE':
  assert s.get('applied') and s.get('qualified') and not s.get('saved');proof=read(H/'visual-review.json');assert proof['reviewed'] and proof['native_accepted_for_delivery'];assert read(H/'wall-native-fidelity.json')['result']=='JOINED_RENDER_SOURCE_FIDELITY_PASS';source=read(H/'wall-source-manifest.json');assert N.sha(Path(source['source']))==source['sha256'];packages={}
  for path in s['candidates'].values():
   mesh=U.load_asset(path);assert mesh.get_num_lods()==5;assert U.EditorAssetLibrary.save_loaded_asset(mesh,False);rel='unreal/SeaplaneVR/Content/'+path[6:].split('.')[0]+'.uasset';packages[rel]=N.sha(N.ROOT/rel)
  before=O.observe(U,V);verify(s,before);assert U.EditorLoadingAndSavingUtils.save_map(world,N.MAP) and U.EditorLoadingAndSavingUtils.load_map(N.MAP);after=O.observe(U,V);assert stable(before)==stable(after);N.clean_world();s.update(saved=True,after=after);(H/'world-after.json.gz').write_bytes(gzip.compress(json.dumps(after).encode(),mtime=0))
  for p,digest in s['originals'].items():assert N.sha(Path(p))==digest
  r.update(result='CLIFF_JOIN_SAVED_REOPENED',map_sha256=N.sha(N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap'),packages=packages,source_blends={Path(source['source']).name:source['sha256']},actor_count=len(after['actors']),changed_mesh_bindings=6,all_other_scene_fields_exact=True,flight_tests=False);N.write(H/'saved-manifest.json',r)
 elif mode=='CLOSE_SAVED':
  assert s.get('saved') and stable(O.observe(U,V))==stable(s['after']);N.clean_world();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);actors.clear_actor_selection_set();r['result']='SAVED_CLIFF_JOIN_SESSION_CLOSED';N.write(H/(run_id+'.json'),r);U.SystemLibrary.execute_console_command(world,'QUIT_EDITOR');return json.dumps(r)
 elif mode=='RESTORE':
  assert s.get('applied');verify(s,O.observe(U,V));assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);s['applied']=False;r['result']='SAVED_H229_RESTORED'
 elif mode=='DISCARD_TRIAL_ASSETS':
  assert not s.get('applied') and len(s['candidates'])==2;verify(s,O.observe(U,V));expected={e['key']:DEST+'/'+e['mesh']+'.'+e['mesh'] for e in read(H/'wall-export-manifest.json')['meshes']};assert s['candidates']==expected
  for p,digest in s['originals'].items():assert N.sha(Path(p))==digest
  removed=[]
  for key,path in s['candidates'].items():
   assert not any(c.get('mesh')==path for a in s['before']['actors'].values() for c in a.get('components',{}).values());assert U.EditorAssetLibrary.does_asset_exist(path);assert U.EditorAssetLibrary.delete_asset(path);assert not U.EditorAssetLibrary.does_asset_exist(path);removed.append(path)
  s['candidates']={};r.update(result='UNASSIGNED_OWNED_TRIAL_ASSETS_REMOVED',removed=removed);N.write(H/'wall-trial-assets-removed.json',r)
 elif mode.startswith('POSE_'):
  v=read(H/'views.json')[mode[5:].lower()];p=v['position_cm'];d=[b-a for a,b in zip(p,v['target_cm'])];ed.set_level_viewport_camera_info(U.Vector(*p),U.Rotator(math.degrees(math.atan2(d[2],math.hypot(d[0],d[1]))),math.degrees(math.atan2(d[1],d[0])),0));level.editor_set_game_view(True);actors.clear_actor_selection_set();r['result']='JOINED_CAMERA_SET'
 elif mode=='CLOSE_READONLY':
  assert not s.get('applied');verify(s,O.observe(U,V));N.clean_world();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);r['result']='JOINED_PREVIEW_SESSION_CLOSED';N.write(H/(run_id+'.json'),r);U.SystemLibrary.execute_console_command(world,'QUIT_EDITOR');return json.dumps(r)
 else:raise ValueError(mode)
 if s:verify(s,O.observe(U,V))
 N.write(H/(run_id+'.json'),r);return json.dumps(r)
