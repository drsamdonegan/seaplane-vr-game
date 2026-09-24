"""Local shallow beach profile and matching optical atlas; accepted cliffs and scene pinned."""
from pathlib import Path
import json,gzip,os,copy,array,gc,traceback,time,runpy
H=Path(__file__).parent
B=Path('D:/SeaplaneVR-Authoring/new-island/art-native')
DEST='/Game/SeaplaneVR/Islands/Island02/BeachProfile_V2Trial'
KEY='_island02_beach_profile2'

def main(N,mode,run_id):
 U=N.U;V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');R=N.module('probe_production_water')
 ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem)
 content=N.ROOT/'unreal/SeaplaneVR/Content';observe=lambda:O.observe(U,V)
 export=json.loads((H/'export-manifest.json').read_text());asset=DEST+'/'+export['mesh'];s=getattr(U,KEY,None)
 prior=json.loads((H.with_name('beach-polish-v001')/'saved-manifest.json').read_text())
 if mode in ('PERF_STATUS','PERF_CANCEL'):
  assert s and s.get('motion',{}).get('run_id')==run_id
  if mode=='PERF_CANCEL' and s['motion']['active']:s['motion']['finish']('Explicit cancellation')
  return json.dumps(s['motion']['record'])
 assert not s or not s.get('motion',{}).get('active'),'Native performance callback active'
 out=B/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes())
 r=dict(result='FAIL',mode=mode,pid=os.getpid(),whole_goal_accepted=False)
 def clean():
  assert not level.is_in_play_in_editor();assert not U.EditorLoadingAndSavingUtils.get_dirty_content_packages()
  assert {x.get_path_name() for x in U.EditorLoadingAndSavingUtils.get_dirty_map_packages()}<=({N.MAP} if s and s.get('applied') else set())
 def surfaces():
  expected=json.loads((H.with_name('playable-delivery-v001')/'surface-fields.json').read_text());fields=dict(lights={},canopy={});F=N.module('place_foliage_rollout');E=U.MaterialEditingLibrary
  for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors():
   for c in a.get_components_by_class(U.LightComponentBase):
    key=a.get_actor_label()+'/'+c.get_name();fields['lights'][key]={k:R.encode(c.get_editor_property(k)) for k in expected['lights'][key]}
   if a.get_actor_label().startswith('Island02_Canopy_'):
    c=F.live_hism(a);fields['canopy'][a.get_actor_label()]=dict(custom=list(c.get_editor_property('per_instance_sm_custom_data')),floats=c.get_editor_property('num_custom_data_floats'),lod=c.get_lod_distance_scale(),velocity=c.get_editor_property('world_position_offset_writes_velocity'),count=c.get_instance_count())
  shore=json.loads((H.with_name('cove-integration-v001')/'shore-proof.json').read_text());mi=U.load_asset(shore['material']);fields['beach']={str(n):E.get_material_instance_scalar_parameter_value(mi,n) for n in E.get_scalar_parameter_names(mi)}
  V.C.equal(fields,expected,'All accepted lighting, beach and canopy extras');return fields
 def settings(mesh):
  body=mesh.get_editor_property('body_setup');build=sub.get_lod_build_settings(mesh,0);bounds=mesh.get_bounds()
  return dict(build={k:R.encode(build.get_editor_property(k)) for k in ['recompute_normals','recompute_tangents','use_mikk_t_space','remove_degenerates','build_reversed_index_buffer','use_high_precision_tangent_basis','use_full_precision_u_vs','generate_lightmap_u_vs','build_scale3d','distance_field_resolution_scale']},body={k:R.encode(body.get_editor_property(k)) for k in ['collision_trace_flag','double_sided_geometry']},lods=mesh.get_num_lods(),sections=mesh.get_num_sections(0),slots=[str(a.material_slot_name) for a in mesh.get_editor_property('static_materials')],bounds=dict(origin=N.xyz(bounds.origin),extent=N.xyz(bounds.box_extent),radius=bounds.sphere_radius))
 def verify():
  assert s and s['pid']==os.getpid();assert ed.get_editor_world().get_outermost().get_path_name()==N.MAP
  V.C.equal(observe(),s['after'],'Exact current beach trial world');clean()
 try:
  if mode=='OPEN_SAVED':
   N.clean_world();assert not s;record=json.loads((H/'saved-candidate.json').read_text());inspection=json.loads((H/'native-inspection.json').read_text());world=observe();V.C.equal(world,json.loads(gzip.decompress((H/'world-candidate.json.gz').read_bytes())),'Fresh reopened full beach world');assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1.umap')==record['map_sha256'];assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData.uasset')==record['built_data_sha256']
   for path,digest in record['new_packages'].items():assert N.sha(content/path)==digest,path
   mesh=U.load_asset(asset);V.C.equal(settings(mesh),json.loads((H/'native-import.json').read_text())['settings'],'Fresh native settings')
   s=dict(pid=os.getpid(),before=json.loads(gzip.decompress((H/'world-before.json.gz').read_bytes())),after=world,applied=True,saved=True,original_camera=ed.get_level_viewport_camera_info(),original_game_view=level.editor_get_game_view(),**{k:inspection[k] for k in ['actor','component','old_mesh','materials']});setattr(U,KEY,s);verify();N.write(H/'surface-fields-verified.json',surfaces());r.update(record,result='BEACH_PROFILE2_FRESH_EDITOR_REOPEN_VERIFIED',mode=mode,pid=os.getpid(),save_pid=record['pid'],actors=len(world['actors']),built_data=N.MAP+'_BuiltData');N.write(H/'saved-manifest.json',r)
  elif mode=='INSPECT':
   N.clean_world();assert not s;assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1.umap')==prior['map_sha256'];assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData.uasset')==prior['built_data_sha256']
   world=observe();V.C.equal(world,json.loads(gzip.decompress((H.with_name('beach-polish-v001')/'world-candidate.json.gz').read_bytes())),'Current shipped world')
   actor=next(a for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors() if a.get_actor_label()=='Island02_Continuous69_Diagnostic');c=actor.static_mesh_component;mesh=c.static_mesh
   s=dict(pid=os.getpid(),before=world,after=world,applied=False,saved=False,component=c.get_path_name(),actor=actor.get_path_name(),old_mesh=mesh.get_path_name(),materials={str(slot.material_slot_name):c.get_material(i).get_path_name() for i,slot in enumerate(mesh.get_editor_property('static_materials'))},settings=settings(mesh),original_camera=ed.get_level_viewport_camera_info(),original_game_view=level.editor_get_game_view())
   assert s['old_mesh']=='/Game/SeaplaneVR/Islands/Island02/BeachPolish_V1Trial/SM_Island02_BeachPolish01.SM_Island02_BeachPolish01'
   setattr(U,KEY,s);verify();runpy.run_path(str(H/'water-native.py'))['inspect'](N,s);N.write(H/'surface-fields-before.json',surfaces());(H/'world-before.json.gz').write_bytes(gzip.compress(json.dumps(world).encode()));N.write(H/'native-inspection.json',{k:s[k] for k in ['pid','actor','component','old_mesh','materials','settings']});r.update(result='BEACH_PROFILE2_CURRENT_INSPECTION_PASS',actors=len(world['actors']),settings=s['settings'])
  else:
   verify()
   if mode=='WATER_PREPARE':
    r.update(runpy.run_path(str(H/'water-native.py'))['prepare'](N,s,out));verify()
   elif mode=='IMPORT':
    assert not s['applied'] and not U.EditorAssetLibrary.does_asset_exist(asset);assert N.sha(Path(export['fbx']))==export['fbx_sha256'];s['settings']=settings(U.load_asset(s['old_mesh']));N.write(out/'baseline-settings.json',s['settings']);I=N.module('import_s21');I.FBX=export['fbx'];I.DEST=DEST;override,pipeline=I.get_fbx_pipeline();N.write(out/'pipeline.json',pipeline);I.import_fbx(override)
    mesh=U.load_asset(asset);old=U.load_asset(s['old_mesh']);assert isinstance(mesh,U.StaticMesh);assert [str(a.material_slot_name) for a in mesh.get_editor_property('static_materials')]==export['material_slots']
    body=mesh.get_editor_property('body_setup');oldbody=old.get_editor_property('body_setup')
    for k in s['settings']['body']:body.set_editor_property(k,oldbody.get_editor_property(k))
    sub.set_lod_build_settings(mesh,0,sub.get_lod_build_settings(old,0))
    for i,slot in enumerate(export['material_slots']):mesh.set_material(i,U.load_asset(s['materials'][slot]))
    U.EditorAssetLibrary.set_metadata_tag(mesh,'SeaplaneVR.SourceFbxSha256',export['fbx_sha256']);U.EditorAssetLibrary.set_metadata_tag(mesh,'SeaplaneVR.IslandId','island_02');assert U.EditorAssetLibrary.save_loaded_asset(mesh,False)
    actual=settings(mesh);V.C.equal(actual,s['settings'],'Native mesh build/collision/slots/bounds retained');verify();r.update(result='BEACH_PROFILE2_IMPORTED_UNASSIGNED',mesh=mesh.get_path_name(),settings=actual);N.write(H/'native-import.json',r)
   elif mode in ('DUMP_BASELINE','DUMP_CANDIDATE'):
    mesh=U.load_asset(s['old_mesh'] if mode=='DUMP_BASELINE' else asset);sections=[];started=time.monotonic()
    for section in range(mesh.get_num_sections(0)):
     N.write(out/'progress.json',dict(section=section,elapsed=time.monotonic()-started));values=U.ProceduralMeshLibrary.get_section_from_static_mesh(mesh,0,section);files={}
     for label,typ,items in [('positions','f',(v for p in values[0] for v in (p.x,p.y,p.z))),('normals','f',(v for p in values[2] for v in (p.x,p.y,p.z))),('uv','f',(v for p in values[3] for v in (p.x,p.y))),('indices','I',values[1])]:
      path=out/f'section{section}-{label}.bin';payload=array.array(typ,items)
      with path.open('wb') as stream:payload.tofile(stream)
      files[label]=dict(path=str(path),sha256=N.sha(path),bytes=path.stat().st_size);del payload
     sections.append(dict(section=section,role=str(mesh.get_editor_property('static_materials')[section].material_slot_name),vertices=len(values[0]),triangles=len(values[1])//3,files=files));del values;gc.collect()
    r.update(result='BEACH_PROFILE2_NATIVE_ARRAYS_DUMPED',mesh=mesh.get_path_name(),sections=sections,triangles=sum(x['triangles'] for x in sections),elapsed=time.monotonic()-started)
   elif mode in ('APPLY','SELECT_BASELINE','SELECT_CANDIDATE'):
    if mode=='APPLY':
     proof=json.loads((H/'native-fidelity-review.json').read_text());assert proof['result']=='BEACH_PROFILE2_NATIVE_FIDELITY_PASS' and proof['source_sha256']==export['source_sha256'] and proof['protected_sections_exact']
    c=U.find_object(None,s['component']);mesh=U.load_asset(s['old_mesh'] if mode=='SELECT_BASELINE' else asset)
    with U.ScopedEditorTransaction('Review shallow sand shelf and coherent optical depth'):
     c.get_owner().modify();c.modify();c.set_static_mesh(mesh)
    expected=copy.deepcopy(s['before']);expected['actors'][s['actor']]['components'][s['component']]['mesh']=mesh.get_path_name();runpy.run_path(str(H/'water-native.py'))['select'](N,s,mode!='SELECT_BASELINE',expected);s.update(after=expected,applied=True);verify();surfaces()
    if mode!='SELECT_BASELINE':(H/'world-candidate.json.gz').write_bytes(gzip.compress(json.dumps(observe()).encode()))
    r.update(result='BEACH_PROFILE2_REVIEW_SELECTED',mesh=mesh.get_path_name(),only_terrain_and_depth_atlas_bindings_changed=True)
   elif mode=='CONTACTS':
    r.update(runpy.run_path(str(H/'native-contacts.py'))['run'](N,s,out));verify()
   elif mode=='PERF_START':
    helper=H/'perf.py';(out/'executed-perf.py').write_bytes(helper.read_bytes());return runpy.run_path(str(helper))['start'](N,s,out,run_id,observe)
   elif mode=='SAVE':
    assert s['applied'] and not s.get('saved');assert U.find_object(None,s['component']).static_mesh.get_path_name()==asset+'.'+export['mesh'];assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1.umap')==prior['map_sha256'];assert N.sha(H/'JourneyBeforeBeachProfile.umap.rollback')==prior['map_sha256'];assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData.uasset')==prior['built_data_sha256'];surfaces();assert {x.get_path_name() for x in U.EditorLoadingAndSavingUtils.get_dirty_map_packages()}=={N.MAP};assert level.save_current_level();N.clean_world();verify();assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData.uasset')==prior['built_data_sha256'];s['saved']=True
    packages={p.relative_to(content).as_posix():N.sha(p) for p in (content/DEST[6:]).glob('*.uasset')};r.update(result='BEACH_PROFILE2_SAVED_FRESH_REOPEN_REQUIRED',map=N.MAP,map_sha256=N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1.umap'),built_data_sha256=prior['built_data_sha256'],prior_map_sha256=prior['map_sha256'],source_sha256=export['source_sha256'],mesh=asset+'.'+export['mesh'],new_packages=packages,only_terrain_and_depth_atlas_bindings_changed=True);N.write(H/'saved-candidate.json',r)
   elif mode=='CLOSE':
    assert s.get('saved');N.clean_world();surfaces();ed.set_level_viewport_camera_info(*s['original_camera']);level.editor_set_game_view(s['original_game_view']);setattr(U,KEY,None);r.update(result='BEACH_PROFILE2_SAVED_SESSION_CLOSED')
   elif mode.startswith('VIEW_'):
    p=json.loads((H.with_name('massing-v035')/'runtime-config.json').read_text());views=json.loads((N.ROOT/'scripts/game/new_island_art_views.json').read_text())['views'];views.update(json.loads((H.with_name('cliff-cage-v063')/'native-config.json').read_text())['camera_overrides']);views.update(camp_arrival=dict(position=[-9,215,2.8],target=[9,236,4]),beach_detail=dict(position=[7,225,3.4],target=[-23,234,2]),shore_detail=dict(position=[16,221,1.5],target=[25,226,.6]));p['review_cameras_local_m']=views;name={'VIEW_CAMP':'camp_arrival','VIEW_DETAIL':'beach_detail','VIEW_SHORE':'shore_detail','VIEW_BEACH':'beach_to_water','VIEW_OVERHEAD':'lagoon_overhead'}[mode];r.update(N.capture_view(p,out,name));r.update(view_definition=views[name],mesh=U.find_object(None,s['component']).static_mesh.get_path_name())
   elif mode=='ROUTES':
    world=ed.get_editor_world();p=json.loads((H.with_name('massing-v035')/'runtime-config.json').read_text());Pq=N.module('probe_journey_spawn');depths=[]
    for x,y in p['depth_control_points_local_m']:
     hit=U.SystemLibrary.line_trace_single_by_profile(world,N.local_world(p,[x,y,1]),N.local_world(p,[x,y,-60]),U.Name('PhysicsActor'),True,[],U.DrawDebugTrace.NONE,False);rec=Pq.hit_record(U,hit);depths.append(dict(local_xy_m=[x,y],hit=rec,depth_m=-rec['impact_point_cm'][2]/100 if rec['blocking_hit'] else None))
    routes=N.route_queries(world,p);N.write(out/'collision.json',dict(depths=depths,routes=routes));assert all(x['depth_m'] is None or x['depth_m']>=p['route_local_m']['depth_required'] for x in depths);assert not any(x['hit']['blocking_hit'] for x in routes);r.update(result='BEACH_PROFILE2_STATIC_ROUTES_CLEAR',depth_samples=len(depths),route_sweeps=len(routes))
   elif mode=='RESTORE':
    c=U.find_object(None,s['component']);c.modify();c.set_static_mesh(U.load_asset(s['old_mesh']));runpy.run_path(str(H/'water-native.py'))['select'](N,s,False,copy.deepcopy(s['before']));s.update(after=s['before'],applied=True);verify();surfaces();r.update(result='BEACH_PROFILE2_ORIGINAL_WORLD_RESTORED_UNSAVED',canonical_file_unchanged=N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1.umap')==prior['map_sha256'])
   elif mode=='CLOSE_UNSAVED':
    assert U.find_object(None,s['component']).static_mesh.get_path_name()==s['old_mesh'];V.C.equal(observe(),s['before'],'Original complete scene restored');surfaces();assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1.umap')==prior['map_sha256'];assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData.uasset')==prior['built_data_sha256'];ed.set_level_viewport_camera_info(*s['original_camera']);level.editor_set_game_view(s['original_game_view']);setattr(U,KEY,None);r.update(result='BEACH_PROFILE2_TRIAL_CLOSED_WITHOUT_CANONICAL_SAVE')
   else:raise ValueError(mode)
  N.write(out/'result.json',r);return json.dumps(r)
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
