from pathlib import Path
import json,gzip,copy,os,traceback,runpy,math
H=Path(__file__).parent;KEY='_island02_jetty_shape2';DEST='/Game/SeaplaneVR/Islands/Island02/JettyShape_V2Trial'
def main(N,mode,run_id):
 U=N.U;J=N.module('new_island_jetty_native');V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);S=U.get_editor_subsystem(U.StaticMeshEditorSubsystem)
 observe=lambda:O.observe(U,V);p=json.loads((H/'authoring-config.json').read_text());saved=json.loads((H/'baseline.json').read_text())['saved'];content=N.ROOT/'unreal/SeaplaneVR/Content';s=getattr(U,KEY,None)
 owners=[json.loads(x.read_text(encoding='utf-8-sig')) for x in (N.ROOT/'gates/mcp').glob('aaa54-jetty-shape-*/editor-process.json')];assert sum(x['pid']==os.getpid() for x in owners)==1
 if mode in ('MOTION_STATUS','MOTION_CANCEL'):
  assert s and s.get('motion',{}).get('run_id')==run_id
  if mode.endswith('CANCEL') and s['motion']['active']:s['motion']['finish']('Explicit cancellation')
  return json.dumps(s['motion']['record'])
 out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',pid=os.getpid(),mode=mode,whole_goal_accepted=False)
 def verify():
  N.clean_world(False);V.C.equal(observe(),s['after'],'Declared short jetty world');assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1.umap')==s.get('saved_map_sha',saved['map_sha256'])
 def scope(world):
  before=copy.deepcopy(s['before']);actual=copy.deepcopy(world);ak=J.owned_actors()[0].get_path_name();left=before['actors'][ak];right=actual['actors'][ak];changes=[]
  for key in ('transform',):
   if left[key]!=right[key]:changes.append('actor.'+key);left[key]=right[key]
  for ck,lc in left['components'].items():
   rc=right['components'][ck]
   for k in ('relative_transform','world_transform','mesh'):
    if lc.get(k)!=rc.get(k):changes.append(ck+'.'+k);lc[k]=rc[k]
  V.C.equal(before,actual,'Only jetty transforms and two mesh references may differ');assert len(changes)<=9
  return changes
 try:
  if mode=='PLAY_STOP':
   assert s and s.get('play_started');level.editor_request_end_play();r['result']='PIE_STOP_REQUESTED';N.write(out/'result.json',r);return json.dumps(r)
  if mode=='PLAY_WATCH':
   assert s and s.get('saved') and level.is_in_play_in_editor();return json.dumps(J.watch(p,out))
  if mode in ('INSPECT','LOAD_SAVED'):
   assert not s;N.clean_world();world=observe();baseline=json.loads(gzip.decompress((H/'world-baseline.json.gz').read_bytes()));s=dict(pid=os.getpid(),before=baseline,after=world,camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view());setattr(U,KEY,s)
   if mode=='INSPECT':
    V.C.equal(world,baseline,'Fresh retained Surface03 scene');s['selected']='Original';a=J.owned_actors()[0];r.update(result='JETTY_SHAPE_INSPECTED',actor=a.get_path_name(),pose=J.pose_record(a,json.loads((H/'prior-config.json').read_text())))
    N.write(H/'native-inspection.json',dict(world_actor=world['actors'][a.get_path_name()],properties={k:str(a.get_editor_property(k)) for k in J.properties(p)}));(H/'world-before.json.gz').write_bytes(gzip.compress(json.dumps(world).encode(),mtime=0))
   else:
    proof=json.loads((H/'saved-candidate.json').read_text());assert proof['pid']!=os.getpid();V.C.equal(world,json.loads(gzip.decompress((H/'world-candidate.json.gz').read_bytes())),'Fresh saved short jetty');s.update(selected='Rickety02',saved=True,saved_map_sha=proof['map_sha256']);verify();scope(world);r.update(result='JETTY_SHAPE_FRESH_VERIFIED',verification=J.verify(ed.get_editor_world(),p,out));proof.update(result=r['result'],save_pid=proof['pid'],pid=os.getpid());N.write(H/'saved-manifest.json',proof)
  else:
   assert s and s['pid']==os.getpid();verify()
   if mode=='IMPORT':
    J.source(p);a=J.owned_actors()[0];I=N.module('import_navigation_runtime');I.common.DEST=DEST;I.common.enable_interchange_fbx();rows=[]
    for prop,name in [('floating_deck','SM_Island02_FloatingJetty'),('shore_link','SM_Island02_ShoreLink')]:
     assert not U.EditorAssetLibrary.does_asset_exist(DEST+'/'+name);c=a.get_editor_property(prop);fbx=H/(name+'.fbx');override,settings=I.pipeline(fbx);task=U.AssetImportTask();task.filename=str(fbx);task.destination_path=DEST;task.automated=True;task.save=False;task.options=override;U.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task]);U.InterchangeManager.get_interchange_manager_scripted().wait_until_all_tasks_done(False);assert len(task.imported_object_paths)==1;mesh=U.load_asset(task.imported_object_paths[0]);slots=[str(x.material_slot_name) for x in mesh.static_materials];assert slots==[str(x.material_slot_name) for x in c.static_mesh.static_materials]
     for i in range(len(slots)):mesh.set_material(i,c.get_material(i));S.enable_section_collision(mesh,True,0,i)
     body=mesh.get_editor_property('body_setup');body.set_editor_property('collision_trace_flag',U.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE);body.set_editor_property('double_sided_geometry',True)
     rows.append(dict(name=name,slots=slots,fbx_sha256=N.sha(fbx),sections=[dict(vertices=[N.xyz(x) for x in d[0]],indices=list(d[1]),normals=[N.xyz(x) for x in d[2]],uvs=[[x.x,x.y] for x in d[3]]) for d in [U.ProceduralMeshLibrary.get_section_from_static_mesh(mesh,0,i) for i in range(mesh.get_num_sections(0))]]))
    N.write(H/'pending-import.json',rows);r['result']='JETTY_SHAPE_IMPORTED_PENDING_VERIFICATION'
   elif mode=='SAVE_IMPORT':
    proof=json.loads((H/'import-analysis.json').read_text());assert proof['result']=='JETTY_SHAPE_GEOMETRY_UV_NORMALS_VERIFIED' and proof['pending_sha256']==N.sha(H/'pending-import.json')
    for row in json.loads((H/'manifest.json').read_text())['meshes']:
     mesh=U.load_asset(DEST+'/'+row['name']);U.EditorAssetLibrary.set_metadata_tag(mesh,'SeaplaneVR.SourceFbxSha256',row['fbx_sha256']);assert U.EditorAssetLibrary.save_loaded_asset(mesh,False)
    r['result']='JETTY_SHAPE_IMPORT_SAVED'
   elif mode=='SELECT':
    a=J.owned_actors()[0];a.modify()
    for prop,name in [('floating_deck','SM_Island02_FloatingJetty'),('shore_link','SM_Island02_ShoreLink')]:c=a.get_editor_property(prop);c.modify();assert c.set_static_mesh(U.load_asset(DEST+'/'+name))
    a.set_actor_location(N.local_world(N.config(),p['anchor_island_local_m']),False,False)
    for k,v in J.properties(p).items():a.set_editor_property(k,v)
    assert a.refresh_editor_pose();world=observe();r['changes']=scope(world);s.update(after=world,selected='Rickety02');r.update(result='JETTY_SHAPE_SELECTED',verification=J.verify(ed.get_editor_world(),p,out));N.write(H/'physical.json',r['verification'])
   elif mode=='CHECK':r.update(result='JETTY_SHAPE_CHECK_PASS',verification=J.verify(ed.get_editor_world(),p,out))
   elif mode=='MOTION_START':return runpy.run_path(str(H/'motion.py'))['start'](N,s,out,run_id,observe)
   elif mode=='PLAY_START':
    assert s.get('saved');s['play_started']=True;level.editor_play_simulate();r['result']='PIE_SIMULATION_REQUESTED'
   elif mode=='SAVE':
    assert s['selected']=='Rickety02' and not s.get('saved');scope(observe());J.verify(ed.get_editor_world(),p,out);file=content/'SeaplaneVR/Maps/L_IslandJourney_V1.umap';backup=H/'JourneyBeforeRicketyJetty.umap.rollback';assert not backup.exists();backup.write_bytes(file.read_bytes());assert N.sha(backup)==saved['map_sha256'];assert level.save_current_level();N.clean_world();proof=copy.deepcopy(saved);proof.update(result='JETTY_SHAPE_SAVED_REOPEN_REQUIRED',pid=os.getpid(),map_sha256=N.sha(file),prior_map_sha256=saved['map_sha256'],jetty_source_file=str(H/'DriftwoodCove_RicketyJetty02.blend'),jetty_source_sha256=N.sha(H/'DriftwoodCove_RicketyJetty02.blend'),new_packages={x.relative_to(content).as_posix():N.sha(x) for x in (content/'SeaplaneVR/Islands/Island02/JettyShape_V2Trial').glob('*.uasset')});proof.pop('save_pid',None);s.update(saved=True,saved_map_sha=proof['map_sha256']);N.write(H/'saved-candidate.json',proof);(H/'world-candidate.json.gz').write_bytes(gzip.compress(json.dumps(observe()).encode(),mtime=0));r.update(result=proof['result'],map_sha256=proof['map_sha256'])
   elif mode.startswith('VIEW_'):
    views=dict(overview=dict(position=[10,212,10],target=[0,227,.5]),deck=dict(position=[.5,217,2.5],target=[0,226,.45]),shore=dict(position=[6,238,4],target=[0,232,.7]),barrel=dict(position=[3,224.5,1.15],target=[.72,223.87,.15]));name=mode.removeprefix('VIEW_').lower();layout=N.config();layout['review_cameras_local_m']=views;r.update(N.capture_view(layout,out,name))
   elif mode=='CLOSE':
    assert s.get('saved');verify();N.clean_world();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);r['result']='JETTY_SHAPE_CLOSED';N.write(out/'result.json',r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
   else:raise ValueError(mode)
  N.write(out/'result.json',r);return json.dumps(r)
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
