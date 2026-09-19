"""Serial native foliage diagnosis over the saved Sediment03 world."""
from pathlib import Path
import os,json,gzip,copy,traceback,runpy
H=Path(__file__).parent;P=H.with_name('sediment-mosaic-v001');KEY='_island02_foliage_transition1'

def main(N,mode,run_id):
 U=N.U;V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');R=N.module('probe_production_water');W=N.module('new_island_water_native');ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem);observe=lambda:O.observe(U,V);s=getattr(U,KEY,None);saved=json.loads((P/'saved-manifest.json').read_text());content=N.ROOT/'unreal/SeaplaneVR/Content'
 if mode in ('MOTION_STATUS','MOTION_CANCEL'):
  assert s and s.get('motion',{}).get('run_id')==run_id
  if mode.endswith('CANCEL') and s['motion']['active']:s['motion']['finish']('Explicit cancellation')
  return json.dumps(s['motion']['record'])
 assert not s or not s.get('motion',{}).get('active')
 out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',mode=mode,pid=os.getpid(),whole_goal_accepted=False)
 def verify():
  N.clean_world(False);V.C.equal(observe(),s['after'],'Declared foliage preview only');assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1.umap')==saved['map_sha256'];assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData.uasset')==saved['built_data_sha256']
 try:
  if mode=='LOAD_BASELINE':
   assert not s;N.clean_world();world=observe();V.C.equal(world,json.loads(gzip.decompress((H/'world-before.json.gz').read_bytes())),'Fresh exact foliage baseline');s=dict(pid=os.getpid(),before=world,after=copy.deepcopy(world),camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),groups=json.loads((H/'groups.json').read_text()),materials=json.loads((H/'materials.json').read_text()),selected='Original',cvars={k:U.SystemLibrary.get_console_variable_int_value(k) for k in ('foliage.ForceLOD','foliage.DitheredLOD')});setattr(U,KEY,s);verify();r.update(result='FOLIAGE_TRANSITION_BASELINE_REOPENED',actors=len(world['actors']))
  elif mode=='INSPECT':
   assert not s;N.clean_world();world=observe();V.C.equal(world,json.loads(gzip.decompress((P/'world-candidate.json.gz').read_bytes())),'Fresh saved Sediment03 world');s=dict(pid=os.getpid(),before=world,after=copy.deepcopy(world),camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),groups=[],materials={},selected='Original',cvars={k:U.SystemLibrary.get_console_variable_int_value(k) for k in ('foliage.ForceLOD','foliage.DitheredLOD')});setattr(U,KEY,s)
   for actor,a in world['actors'].items():
    if not a['label'].startswith('Island02_Canopy_'):continue
    for path,c in a['components'].items():
     if not c.get('instance_count'):continue
     live=U.find_object(None,path);mesh=live.static_mesh;s['groups'].append(dict(actor=actor,component=path,label=a['label'],count=c['instance_count'],mesh=c['mesh'],materials=c['materials'],overrides=c['override_materials'],triangles=[mesh.get_num_triangles(i) for i in range(mesh.get_num_lods())],screens=list(sub.get_lod_screen_sizes(mesh)),forced_lod=live.get_editor_property('forced_lod_model'),custom=list(live.get_editor_property('per_instance_sm_custom_data')),lod_distance=live.get_lod_distance_scale(),bounds=R.encode(mesh.get_bounds())))
     for mat in c['materials']:
      if mat not in s['materials']:
       obj=U.load_asset(mat);parent=obj.get_editor_property('parent') if isinstance(obj,U.MaterialInstanceConstant) else obj;sig,graph=W.graph_proof(N,parent);s['materials'][mat]=dict(signature=sig,graph=graph)
   N.write(H/'groups.json',s['groups']);N.write(H/'materials.json',s['materials']);(H/'world-before.json.gz').write_bytes(gzip.compress(json.dumps(world).encode(),mtime=0));verify();r.update(result='FOLIAGE_TRANSITION_INSPECTED',groups=len(s['groups']),plants=sum(x['count'] for x in s['groups']),actors=len(world['actors']),cvars=s['cvars']);N.write(H/'inspection.json',r)
  else:
   assert s and s['pid']==os.getpid();verify()
   if mode=='VERIFY_PERSISTED':
    r.update(runpy.run_path(str(H/'verify-persisted.py'))['main'](N,s,H));verify();N.write(H/'fresh-verification.json',r)
   elif mode=='IMPORT_PILOT':
    assert s['selected']=='Original';r.update(runpy.run_path(str(H/'import-pilot.py'))['main'](N,s,H,out));verify()
   elif mode=='SELECT_PILOT':
    record=json.loads((H/json.loads((H/'active-pilot.json').read_text())['folder']/'native-import.json').read_text());assert json.loads((H/json.loads((H/'active-pilot.json').read_text())['folder']/'native-verification.json').read_text())['result']=='TRANSITION_SOURCE_NATIVE_PASS';g=record['group'];c=U.find_object(None,g['component']);c.get_owner().modify();c.modify();mesh=U.load_asset(record['mesh']);assert c.set_static_mesh(mesh);expected=copy.deepcopy(s['before']);expected['actors'][g['actor']]['components'][g['component']]['mesh']=record['mesh'];s.update(after=expected,selected='Pilot');verify();r.update(result='FOLIAGE_TRANSITION_PILOT_SELECTED',plants=g['count'])
   elif mode=='PILOT_INSTANCES':
    g=next(g for g in s['groups'] if g['mesh'].endswith('SM_Island02_Twig01_Crown_A01.SM_Island02_Twig01_Crown_A01'));c=U.find_object(None,g['component']);r.update(result='FOLIAGE_TRANSITION_PILOT_INSTANCES',group=g,positions=[N.xyz(c.get_instance_transform(i,True).translation) for i in range(c.get_instance_count())]);N.write(H/'pilot-instances.json',r)
   elif mode in ('PILOT_FORCE_MID','PILOT_AUTO'):
    assert s['selected']=='Pilot';g=json.loads((H/json.loads((H/'active-pilot.json').read_text())['folder']/'native-import.json').read_text())['group'];c=U.find_object(None,g['component']);value=1 if mode=='PILOT_FORCE_MID' else g['forced_lod'];c.set_forced_lod_model(value);assert c.get_editor_property('forced_lod_model')==value;s['pilot_forced']=value;verify();r.update(result='TEMPORARY_PILOT_LOD_CONTROL',forced_lod_model=value,scope='Component-only diagnostic; reset before retaining or closing')
   elif mode=='PILOT_TRANSFORMS':
    g=json.loads((H/json.loads((H/'active-pilot.json').read_text())['folder']/'native-import.json').read_text())['group'];c=U.find_object(None,g['component']);r.update(result='PILOT_TRANSFORMS',transforms=[dict(index=i,transform=R.encode(c.get_instance_transform(i,True))) for i in (0,23,25)],distance_scale=c.get_lod_distance_scale(),global_distance_scale=U.SystemLibrary.get_console_variable_float_value('foliage.LODDistanceScale'));N.write(H/'pilot-transforms.json',r)
   elif mode=='LOG_LOD_FRAME':
    U.SystemLibrary.execute_console_command(ed.get_editor_world(),'foliage.LogFoliageFrame');level.editor_invalidate_viewports();r.update(result='LOD_FRAME_LOG_REQUESTED',cvars={k:U.SystemLibrary.get_console_variable_float_value(k) for k in ('r.ForceLOD','foliage.ForceLOD','foliage.MinLOD','foliage.LODDistanceScale','foliage.DitheredLOD','r.StaticMeshLODDistanceScale')},selected=s['selected'])
   elif mode in ('LOD_AUTO','LOD0','LOD1'):
    value=s['cvars']['foliage.ForceLOD'] if mode=='LOD_AUTO' else int(mode[-1]);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'foliage.ForceLOD '+str(value));assert U.SystemLibrary.get_console_variable_int_value('foliage.ForceLOD')==value;r.update(result='TEMPORARY_FOLIAGE_LOD_CONTROL',value=value,scope='Renderer diagnostic only; not a retained quality or asset change');s['selected']=mode
   elif mode=='MOTION_START':return runpy.run_path(str(H/'motion.py'))['start'](N,s,out,run_id,observe)
   elif mode=='TIMING_START':
    record=json.loads((H/json.loads((H/'active-pilot.json').read_text())['folder']/'native-import.json').read_text());g=record['group'];c=U.find_object(None,g['component']);assert c.get_editor_property('forced_lod_model')==g['forced_lod'];assert U.SystemLibrary.get_console_variable_int_value('foliage.ForceLOD')==-1
    def select(value):
     pilot=value is True or value=='Pilot';path=record['mesh'] if pilot else g['mesh'];c.get_owner().modify();c.modify()
     if c.static_mesh.get_path_name()!=path:assert c.set_static_mesh(U.load_asset(path))
     expected=copy.deepcopy(s['before']);expected['actors'][g['actor']]['components'][g['component']]['mesh']=path;s.update(after=expected,selected='Pilot' if pilot else 'Original');verify()
    return runpy.run_path(str(H/'perf.py'))['start'](N,s,out,run_id,observe,select,True)
   elif mode in ('VIEW_PILOT_MID','VIEW_PILOT_NEAR','VIEW_PILOT_WIDE','VIEW_PILOT_CLOSE'):
    p=json.loads((H.with_name('massing-v035')/'runtime-config.json').read_text());p['review_cameras_local_m']=json.loads((H/'pilot-views.json').read_text());name='pilot_'+mode.rsplit('_',1)[1].lower();r.update(N.capture_view(p,out,name));r.update(selected=s['selected'],camera=p['review_cameras_local_m'][name])
   elif mode.startswith('VIEW_'):
    p=json.loads((H.with_name('massing-v035')/'runtime-config.json').read_text());views=json.loads((N.ROOT/'scripts/game/new_island_art_views.json').read_text())['views'];views.update(canopy_detail=dict(position=[77,196,72],target=[65,224,48]),leaf_close=dict(position=[72,198,53],target=[65,204,53]),bowl_waterline=dict(position=[0,145,1.4],target=[0,238,20]));p['review_cameras_local_m']=views;name={'VIEW_LEAF':'leaf_close','VIEW_CANOPY':'canopy_detail','VIEW_AERIAL':'whole_island','VIEW_BOWL':'bowl_waterline'}[mode];r.update(N.capture_view(p,out,name));r.update(camera=views[name],force_lod=U.SystemLibrary.get_console_variable_int_value('foliage.ForceLOD'))
   elif mode in ('RESTORE','CLOSE'):
    for k,v in s['cvars'].items():U.SystemLibrary.execute_console_command(ed.get_editor_world(),k+' '+str(v));assert U.SystemLibrary.get_console_variable_int_value(k)==v
    assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);s.update(after=copy.deepcopy(s['before']),selected='Original');verify();N.clean_world();r.update(result='FOLIAGE_TRANSITION_ORIGINAL_RESTORED',cvars=s['cvars'])
    if mode=='CLOSE':
     ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);r['result']='FOLIAGE_TRANSITION_CLOSED';N.write(out/'result.json',r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
   else:raise ValueError(mode)
  N.write(out/'result.json',r);return json.dumps(r)
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
