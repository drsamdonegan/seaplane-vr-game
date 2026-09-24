"""Serial official Unreal MCP beach-only geometry pilot."""
from pathlib import Path
import json,gzip,copy,os,runpy,traceback
H=Path(__file__).parent;KEY='_island02_beach_tufts2';DEST='/Game/SeaplaneVR/Islands/Island02/BeachTufts_V2Trial'
def main(N,mode,run_id):
 U=N.U;V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');F=N.module('place_foliage_rollout');ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);observe=lambda:O.observe(U,V);base=json.loads((H/'baseline.json').read_text());saved=base['saved'];content=N.ROOT/'unreal/SeaplaneVR/Content';s=getattr(U,KEY,None)
 if mode in ('MOTION_STATUS','MOTION_CANCEL'):
  assert s and s.get('motion',{}).get('run_id')==run_id
  if mode.endswith('_CANCEL') and s['motion']['active']:s['motion']['finish']('Explicit cancellation')
  return json.dumps(s['motion']['record'])
 assert not s or not s.get('motion',{}).get('active')
 out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',pid=os.getpid(),mode=mode,whole_goal_accepted=False)
 def verify():
  assert s and s['pid']==os.getpid();N.clean_world(False);V.C.equal(observe(),s['after'],'Only five beach mesh bindings');assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1.umap')==s.get('saved_map_sha',saved['map_sha256']);assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData.uasset')==saved['built_data_sha256']
 def select(enabled):
  expected=copy.deepcopy(s['before'])
  for g in s['groups']:
   c=U.find_object(None,g['component']);path=DEST+'/SM_BeachTuft02_'+g['variant'] if enabled else g['mesh'];mesh=U.load_asset(path);assert mesh
   if c.static_mesh!=mesh:c.get_owner().modify();c.modify();assert c.set_static_mesh(mesh)
   expected['actors'][g['actor']]['components'][g['component']]['mesh']=mesh.get_path_name()
  s.update(after=expected,selected='BeachTufts02' if enabled else 'Original');verify()
 try:
  if mode in ('INSPECT','LOAD_SAVED'):
   assert not s;N.clean_world();world=observe();candidate=mode=='LOAD_SAVED';prior=json.loads((H/'saved-candidate.json').read_text()) if candidate else saved;V.C.equal(world,json.loads(gzip.decompress((H/('world-candidate.json.gz' if candidate else 'world-before.json.gz')).read_bytes())),'Exact current world including delivered Guns');groups=[];S=U.get_editor_subsystem(U.StaticMeshEditorSubsystem)
   for key,a in world['actors'].items():
    if not a['label'].startswith('Island02_BeachGrass_'):continue
    c=F.live_hism(U.find_object(None,key));m=c.static_mesh;assert c.get_collision_enabled()==U.CollisionEnabled.NO_COLLISION;groups.append(dict(actor=key,component=c.get_path_name(),variant=a['label'][-1],mesh=m.get_path_name(),material=c.get_material(0).get_path_name(),count=c.get_instance_count(),triangles=[m.get_num_triangles(i) for i in range(m.get_num_lods())],screens=list(S.get_lod_screen_sizes(m))))
   assert len(groups)==5 and sum(g['count'] for g in groups)==283
   s=dict(pid=os.getpid(),before=json.loads(gzip.decompress((H/'world-before.json.gz').read_bytes())),after=world,camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),groups=json.loads((H/'groups.json').read_text()) if candidate else groups,selected='BeachTufts02' if candidate else 'Original',saved=candidate,saved_map_sha=prior['map_sha256']);setattr(U,KEY,s);verify()
   if candidate:
    for path,digest in prior['new_packages'].items():assert N.sha(content/path)==digest,path
    expected=copy.deepcopy(s['before'])
    for g in s['groups']:expected['actors'][g['actor']]['components'][g['component']]['mesh']=DEST+'/SM_BeachTuft02_'+g['variant']+'.SM_BeachTuft02_'+g['variant']
    V.C.equal(world,expected,'Only saved five grass meshes differ');r.update(prior,result='BEACH_TUFTS_FRESH_EDITOR_VERIFIED',pid=os.getpid(),save_pid=prior['pid']);N.write(H/'saved-manifest.json',r)
   else:N.write(H/'groups.json',groups);r.update(result='BEACH_TUFTS_NATIVE_INSPECTED',actors=593,groups=groups)
  else:
   verify()
   if mode=='RECOVER_TIMING':
    failed=json.loads((out.parent/'aaa43-clusters-perf-1/result.json').read_text());assert failed['result']=='FAIL' and len(failed['phases'])==4 and len(failed['restore_errors'])==1 and 'c.set_static_mesh(mesh)' in failed['restore_errors'][0];assert s['selected']=='BeachTufts02';select(True)
    old=json.loads((out.parent/'aaa43-clusters-motion-1/result.json').read_text());settings=U.get_default_object(U.load_class(None,'/Script/UnrealEd.EditorPerformanceSettings'));settings.set_editor_property('bThrottleCPUWhenNotForeground',old['original_throttle']);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'csvprofile STOP');U.SystemLibrary.execute_console_command(ed.get_editor_world(),'csvprofile STARTFILE=');U.SystemLibrary.execute_console_command(ed.get_editor_world(),'r.GPUCsvStatsEnabled 0');assert U.SystemLibrary.get_console_variable_int_value('r.GPUCsvStatsEnabled')==0;verify();r.update(result='TIMING_RESTORE_REPAIRED',scope='No-op SetStaticMesh returned false after all four phases. World remained candidate-exact. Throttle restored from preceding motion receipt; GPU CSV reset to inspected Engine/RHI/GPUProfiler.cpp startup default0. r.GPUStatsEnabled does not exist in this engine. First timing run remains FAIL, not acceptance evidence.')
   elif mode=='IMPORT':r.update(runpy.run_path(str(H/'import.py'))['run'](N,H,DEST));verify()
   elif mode=='READ_BUFFERS':r.update(runpy.run_path(str(H/'import.py'))['read_buffers'](N,H,DEST));verify()
   elif mode in ('APPLY','SELECT_ORIGINAL'):
    assert not s['saved'];assert json.loads((H/'native-fidelity.json').read_text())['result']=='BEACH_TUFTS_SOURCE_NATIVE_PASS';select(mode=='APPLY');r.update(result='BEACH_TUFTS_SELECTED',selected=s['selected'],mesh_bindings=5,poses_materials_and_all_other_observed_fields_exact=True)
   elif mode.startswith('VIEW_'):
    p=json.loads((H.with_name('massing-v035')/'runtime-config.json').read_text());views=dict(grass_mid=dict(position=[-18,225,3.1],target=[-25,234,1.6]),contact_close=dict(position=[-25,232,2.7],target=[-25,235,2]),beach_detail=dict(position=[7,225,3.4],target=[-23,234,2]),beach_broad=dict(position=[0,207,6],target=[0,237,2]));p['review_cameras_local_m']=views;name={'VIEW_MID':'grass_mid','VIEW_CLOSE':'contact_close','VIEW_BEACH':'beach_detail','VIEW_BROAD':'beach_broad'}[mode];r.update(N.capture_view(p,out,name));r.update(selected=s['selected'],camera=views[name])
   elif mode=='MOTION_START':return runpy.run_path(str(H/'motion.py'))['start'](N,s,out,run_id,observe)
   elif mode=='TIMING_START':return runpy.run_path(str(H/'perf.py'))['start'](N,s,out,run_id,observe,select,True)
   elif mode=='RESTORE':
    assert not s['saved'];assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);s.update(after=copy.deepcopy(s['before']),selected='Original');verify();N.clean_world();r['result']='BEACH_TUFTS_ORIGINAL_RESTORED'
   elif mode=='SAVE':
    assert s['selected']=='BeachTufts02' and not s['saved'];assert json.loads((H/'visual-review.json').read_text())['decision']=='retain_working_revision';mapfile=content/'SeaplaneVR/Maps/L_IslandJourney_V1.umap';backup=H/'JourneyBeforeBeachTufts.umap.rollback';assert not backup.exists();backup.write_bytes(mapfile.read_bytes());assert N.sha(backup)==saved['map_sha256'];assert level.save_current_level();N.clean_world();source=json.loads((H/'source-manifest.json').read_text());proof=dict(result='BEACH_TUFTS_SAVED_REOPEN_REQUIRED',pid=os.getpid(),map=N.MAP,map_sha256=N.sha(mapfile),prior_map_sha256=saved['map_sha256'],built_data_sha256=saved['built_data_sha256'],source_file=saved['source_file'],source_sha256=saved['source_sha256'],tree_source_sha256=saved['tree_source_sha256'],tree_derivatives=saved['tree_derivatives'],grass_source_file=source['source'],grass_source_sha256=source['sha256'],actors=593,plants=1162,pebbles=1855,reef_stones=599,beach_grass=283,upper_grass=4606,mesh_bindings=5,all_other_observed_fields_exact=True,new_packages={p.relative_to(content).as_posix():N.sha(p) for p in (content/'SeaplaneVR/Islands/Island02/BeachTufts_V2Trial').glob('*.uasset')});s.update(saved=True,saved_map_sha=proof['map_sha256']);verify();N.write(H/'saved-candidate.json',proof);(H/'world-candidate.json.gz').write_bytes(gzip.compress(json.dumps(observe()).encode(),mtime=0));r.update(proof)
   elif mode=='CLOSE':
    assert s['saved'] or s['selected']=='Original';N.clean_world();verify();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);r['result']='BEACH_TUFTS_EDITOR_CLOSED';N.write(out/'result.json',r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
   else:raise ValueError(mode)
  N.write(out/'result.json',r);return json.dumps(r)
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
