from pathlib import Path
H=Path(__file__).absolute().parent
p=H/'native-pilot.py';s=p.read_text();assert "elif mode=='LOD':" not in s
s=s.replace(" U=N.U;assert os.getpid()", " assert not (H/'native-slot-release.json').exists(),'H230 is closed'\n U=N.U;assert os.getpid()")
block=''' elif mode=='LOD':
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
'''
s=s.replace(" elif mode=='RESTORE':",block+" elif mode=='RESTORE':");compile(s,str(p),'exec');p.write_text(s)
