"""Bounded shore material study; current BeachProfile02 world remains the baseline."""
from pathlib import Path
import json,gzip,os,copy,traceback,array,gc,time
H=Path(__file__).parent
B=Path('D:/SeaplaneVR-Authoring/new-island/art-native')
KEY='_island02_shore_finish1'
DEST='/Game/SeaplaneVR/Islands/Island02/ShoreFinish_V1Trial'
BEACH='/Game/SeaplaneVR/Islands/Island02/CoveIntegration_V1Trial/MI_CoveBeach01.MI_CoveBeach01'

def main(N,mode,run_id):
 U=N.U;V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');R=N.module('probe_production_water');E=U.MaterialEditingLibrary
 ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem)
 content=N.ROOT/'unreal/SeaplaneVR/Content';parent=H.with_name('beach-profile-v002');prior=json.loads((parent/'saved-manifest.json').read_text());observe=lambda:O.observe(U,V)
 s=getattr(U,KEY,None);out=B/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes())
 r=dict(result='FAIL',mode=mode,pid=os.getpid(),whole_goal_accepted=False)
 def verify():
  assert s and s['pid']==os.getpid();assert not level.is_in_play_in_editor();assert ed.get_editor_world().get_outermost().get_path_name()==N.MAP
  V.C.equal(observe(),s['after'],'Exact scoped shore world')
  assert not U.EditorLoadingAndSavingUtils.get_dirty_content_packages()
  assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1.umap')==s.get('saved_map_sha',prior['map_sha256'])
 def surfaces():
  expected=json.loads((parent/'surface-fields-verified.json').read_text());expected['beach']=json.loads((H/'wet-material.json').read_text())['after'];fields=dict(lights={},canopy={});F=N.module('place_foliage_rollout')
  for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors():
   for c in a.get_components_by_class(U.LightComponentBase):
    key=a.get_actor_label()+'/'+c.get_name();fields['lights'][key]={k:R.encode(c.get_editor_property(k)) for k in expected['lights'][key]}
   if a.get_actor_label().startswith('Island02_Canopy_'):
    c=F.live_hism(a);fields['canopy'][a.get_actor_label()]=dict(custom=list(c.get_editor_property('per_instance_sm_custom_data')),floats=c.get_editor_property('num_custom_data_floats'),lod=c.get_lod_distance_scale(),velocity=c.get_editor_property('world_position_offset_writes_velocity'),count=c.get_instance_count())
  mi=U.find_object(None,s['component']).get_material(1);assert mi.get_path_name()==DEST+'/MI_ShoreFinish03.MI_ShoreFinish03'
  fields['beach']={str(n):E.get_material_instance_scalar_parameter_value(mi,n) for n in E.get_scalar_parameter_names(mi)};V.C.equal(fields,expected,'Lighting/canopy preserved, four beach parameters changed');return fields
 def graph(mat):
  signature,data=N.module('new_island_water_native').graph_proof(N,mat)
  return dict(signature=signature,graph=data)
 try:
  if mode=='OPEN_SAVED':
   N.clean_world();assert not s;record=json.loads((H/'saved-candidate.json').read_text());inspection=json.loads((H/'inspection.json').read_text());world=observe();V.C.equal(world,json.loads(gzip.decompress((H/'world-candidate.json.gz').read_bytes())),'Fresh saved shore world')
   assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1.umap')==record['map_sha256'];assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData.uasset')==prior['built_data_sha256']
   for path,digest in record['new_packages'].items():assert N.sha(content/path)==digest
   s=dict(pid=os.getpid(),before=json.loads(gzip.decompress((H/'world-before.json.gz').read_bytes())),after=world,component=inspection['component'],actor=inspection['actor'],materials=inspection['materials'],original_camera=ed.get_level_viewport_camera_info(),original_game_view=level.editor_get_game_view(),applied=True,saved=True,saved_map_sha=record['map_sha256']);setattr(U,KEY,s);verify();N.write(H/'surface-fields-verified.json',surfaces());r.update(record,result='SHORE_FINISH1_FRESH_EDITOR_REOPEN_VERIFIED',mode=mode,pid=os.getpid(),save_pid=record['pid']);N.write(H/'saved-manifest.json',r)
  elif mode=='INSPECT':
   N.clean_world();assert not s;world=observe();V.C.equal(world,json.loads(gzip.decompress((parent/'world-candidate.json.gz').read_bytes())),'Current production world')
   for path,digest in prior['new_packages'].items():assert N.sha(content/path)==digest
   actor=next(a for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors() if a.get_actor_label()=='Island02_Continuous69_Diagnostic');c=actor.static_mesh_component
   materials=[c.get_material(i).get_path_name() for i in range(c.get_num_materials())];assert materials[1]==BEACH and materials[3]==BEACH
   s=dict(pid=os.getpid(),before=world,after=world,component=c.get_path_name(),actor=actor.get_path_name(),materials=materials,original_camera=ed.get_level_viewport_camera_info(),original_game_view=level.editor_get_game_view(),applied=False);setattr(U,KEY,s);verify()
   mi=U.load_asset(BEACH);mat=mi.get_editor_property('parent');proof=graph(mat)
   proof.update(material=BEACH,parent=mat.get_path_name(),parameters={str(n):E.get_material_instance_scalar_parameter_value(mi,n) for n in E.get_scalar_parameter_names(mi)},textures={str(n):R.encode(E.get_material_instance_texture_parameter_value(mi,n)) for n in E.get_texture_parameter_names(mi)},materials=materials)
   N.write(H/'beach-before.json',proof);(H/'world-before.json.gz').write_bytes(gzip.compress(json.dumps(world).encode()));N.write(H/'inspection.json',dict(pid=os.getpid(),component=s['component'],actor=s['actor'],materials=materials,map_sha256=prior['map_sha256']))
   r.update(result='SHORE_FINISH1_CURRENT_WORLD_VERIFIED',actors=len(world['actors']),beach_graph_signature=proof['signature'])
  else:
   verify()
   if mode=='IMPORT':
    export=json.loads((H/'export-manifest.json').read_text());asset=DEST+'/'+export['mesh'];assert not U.EditorAssetLibrary.does_asset_exist(asset);assert N.sha(Path(export['fbx']))==export['fbx_sha256']
    c=U.find_object(None,s['component']);old=c.static_mesh;s['old_mesh']=old.get_path_name();sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem)
    I=N.module('import_s21');I.FBX=export['fbx'];I.DEST=DEST;override,pipeline=I.get_fbx_pipeline();N.write(out/'pipeline.json',pipeline);I.import_fbx(override)
    mesh=U.load_asset(asset);assert isinstance(mesh,U.StaticMesh);assert [str(x.material_slot_name) for x in mesh.get_editor_property('static_materials')]==export['material_slots'];sub.set_lod_build_settings(mesh,0,sub.get_lod_build_settings(old,0))
    body=mesh.get_editor_property('body_setup');oldbody=old.get_editor_property('body_setup')
    for key in ['collision_trace_flag','double_sided_geometry']:body.set_editor_property(key,oldbody.get_editor_property(key))
    for i,material in enumerate(s['materials']):mesh.set_material(i,U.load_asset(material))
    U.EditorAssetLibrary.set_metadata_tag(mesh,'SeaplaneVR.SourceFbxSha256',export['fbx_sha256']);assert U.EditorAssetLibrary.save_loaded_asset(mesh,False);verify()
    r.update(result='SHORE_FINISH1_MESH_IMPORTED_UNASSIGNED',mesh=mesh.get_path_name(),build_settings=R.encode(sub.get_lod_build_settings(mesh,0)),body={k:R.encode(body.get_editor_property(k)) for k in ['collision_trace_flag','double_sided_geometry']});N.write(H/'native-import.json',r)
   elif mode=='DUMP_CANDIDATE':
    export=json.loads((H/'export-manifest.json').read_text());mesh=U.load_asset(DEST+'/'+export['mesh']);sections=[]
    for section in range(mesh.get_num_sections(0)):
     values=U.ProceduralMeshLibrary.get_section_from_static_mesh(mesh,0,section);files={}
     for label,typ,items in [('positions','f',(v for p in values[0] for v in (p.x,p.y,p.z))),('normals','f',(v for p in values[2] for v in (p.x,p.y,p.z))),('uv','f',(v for p in values[3] for v in (p.x,p.y))),('indices','I',values[1])]:
      path=out/f'section{section}-{label}.bin';payload=array.array(typ,items)
      with path.open('wb') as stream:payload.tofile(stream)
      files[label]=dict(path=str(path),sha256=N.sha(path),bytes=path.stat().st_size);del payload
     sections.append(dict(section=section,role=str(mesh.get_editor_property('static_materials')[section].material_slot_name),vertices=len(values[0]),triangles=len(values[1])//3,files=files));del values;gc.collect()
    r.update(result='SHORE_FINISH1_NATIVE_ARRAYS_DUMPED',sections=sections)
   elif mode=='PREPARE_WET':
    cfg=json.loads((H/'wet-config.json').read_text());asset=DEST+'/'+cfg['material'];assert not U.EditorAssetLibrary.does_asset_exist(asset);original=U.load_asset(BEACH);mi=U.EditorAssetLibrary.duplicate_asset(BEACH,asset);assert mi
    before={str(n):E.get_material_instance_scalar_parameter_value(original,n) for n in E.get_scalar_parameter_names(original)}
    for key,value in cfg['parameters'].items():assert key in before;E.set_material_instance_scalar_parameter_value(mi,key,value)
    E.update_material_instance(mi);assert U.EditorAssetLibrary.save_loaded_asset(mi,False)
    after={str(n):E.get_material_instance_scalar_parameter_value(mi,n) for n in E.get_scalar_parameter_names(mi)}
    assert {k for k in before if before[k]!=after[k]}==set(cfg['parameters'])
    for key,value in cfg['parameters'].items():assert abs(after[key]-value)<1e-5
    assert mi.get_editor_property('parent')==original.get_editor_property('parent');verify();r.update(result='SHORE_FINISH1_WET_MATERIAL_PREPARED',material=mi.get_path_name(),before=before,after=after,config=cfg,graph_unchanged=True);N.write(H/'wet-material.json',r)
   elif mode=='PREPARE_CAVITY':
    asset=DEST+'/MI_ShoreFinish02';assert not U.EditorAssetLibrary.does_asset_exist(asset);mi=U.EditorAssetLibrary.duplicate_asset(DEST+'/MI_ShoreFinish01',asset);assert mi;E.set_material_instance_scalar_parameter_value(mi,'SandCavityAmount',0);E.update_material_instance(mi);assert U.EditorAssetLibrary.save_loaded_asset(mi,False);verify();r.update(result='SHORE_FINISH2_VERTEX_CAVITY_ISOLATION_PREPARED',material=mi.get_path_name(),parameters={str(n):E.get_material_instance_scalar_parameter_value(mi,n) for n in E.get_scalar_parameter_names(mi)});N.write(H/'cavity-material.json',r)
   elif mode=='PREPARE_SLOPE':
    asset=DEST+'/M_ShoreFinish03';assert not U.EditorAssetLibrary.does_asset_exist(asset);original=U.load_asset(BEACH).get_editor_property('parent');mat=U.EditorAssetLibrary.duplicate_asset(original.get_path_name(),asset);assert mat
    node=U.find_object(None,mat.get_path_name()+':MaterialExpressionCustom_9');code=node.get_editor_property('code');assert code.endswith('return beach*smoothstep(0.55,0.85,N.z);');lo,hi=json.loads((H/'wet-config.json').read_text())['sand_slope_blend_normal_z'];node.set_editor_property('code',code.replace('smoothstep(0.55,0.85,N.z)',f'smoothstep({lo:.2f},{hi:.2f},N.z)'))
    errors=list(E.recompile_material(mat));assert not errors,errors;assert U.EditorAssetLibrary.save_loaded_asset(mat,False);mi=U.EditorAssetLibrary.duplicate_asset(DEST+'/MI_ShoreFinish01',DEST+'/MI_ShoreFinish03');assert mi;E.set_material_instance_parent(mi,mat);E.update_material_instance(mi);assert U.EditorAssetLibrary.save_loaded_asset(mi,False);verify()
    r.update(result='SHORE_FINISH3_SAND_SLOPE_BLEND_PREPARED',material=mi.get_path_name(),compile_errors=errors,previous_code=code,new_code=node.get_editor_property('code'),proof=graph(mat));N.write(H/'slope-material.json',r)
   elif mode in ('SELECT_WET','SELECT_CAVITY','SELECT_SLOPE','SELECT_DRY_BASELINE','SELECT_NORMAL_EXISTING','SELECT_FLAT_EXISTING'):
    cfg=json.loads((H/'wet-config.json').read_text());path={'SELECT_WET':DEST+'/'+cfg['material'],'SELECT_CAVITY':DEST+'/MI_ShoreFinish02','SELECT_SLOPE':DEST+'/MI_ShoreFinish03','SELECT_DRY_BASELINE':BEACH,'SELECT_NORMAL_EXISTING':DEST+'/MI_DiagnosticNormal','SELECT_FLAT_EXISTING':DEST+'/MI_DiagnosticFlat'}[mode];mi=U.load_asset(path);assert mi;c=U.find_object(None,s['component'])
    with U.ScopedEditorTransaction('Refine damp sand shoreline'):
     c.get_owner().modify();c.modify()
     for i in (1,3):c.set_material(i,mi)
    expected=copy.deepcopy(s['after']);row=expected['actors'][s['actor']]['components'][s['component']]
    for field in ('materials','override_materials'):
     for i in (1,3):row[field][i]=mi.get_path_name()
    s.update(after=expected,applied=True);verify();(H/'world-candidate.json.gz').write_bytes(gzip.compress(json.dumps(observe()).encode()));r.update(result='SHORE_FINISH1_WET_REVIEW_SELECTED',material=mi.get_path_name())
   elif mode=='APPLY_MESH':
    proof=json.loads((H/'native-fidelity-review.json').read_text());assert proof['result']=='SHORE_FINISH1_NATIVE_FIDELITY_PASS';export=json.loads((H/'export-manifest.json').read_text());assert proof['source_sha256']==export['source_sha256']
    c=U.find_object(None,s['component']);mesh=U.load_asset(DEST+'/'+export['mesh'])
    with U.ScopedEditorTransaction('Correct two stray cliff-material faces in sand'):
     c.get_owner().modify();c.modify();c.set_static_mesh(mesh)
    expected=copy.deepcopy(s['after']);expected['actors'][s['actor']]['components'][s['component']]['mesh']=mesh.get_path_name();s.update(after=expected,applied=True);verify();(H/'world-candidate.json.gz').write_bytes(gzip.compress(json.dumps(observe()).encode()));r.update(result='SHORE_FINISH1_MESH_SELECTED',material_assignments_changed=2,geometry_changed=False)
   elif mode in ('DIAG_NORMAL','DIAG_FLAT','SELECT_BASELINE'):
    if mode=='SELECT_BASELINE':mi=U.load_asset(BEACH)
    else:
     name='Normal' if mode=='DIAG_NORMAL' else 'Flat';asset=DEST+'/M_Diagnostic'+name
     assert not U.EditorAssetLibrary.does_asset_exist(asset)
     original=U.load_asset(BEACH);mat=U.EditorAssetLibrary.duplicate_asset(original.get_editor_property('parent').get_path_name(),asset);assert mat
     g=N.module('build_forest_floor_materials').Graph(mat)
     g.out(g.node('Constant3Vector',constant=U.LinearColor(0,0,1,0)),'NORMAL')
     if mode=='DIAG_FLAT':
      g.out(g.node('Constant3Vector',constant=U.LinearColor(.35,.30,.23,0)),'BASE_COLOR');g.out(g.node('Constant',r=.9),'ROUGHNESS');g.out(g.node('Constant',r=.1),'SPECULAR')
     errors=list(E.recompile_material(mat));assert not errors,errors;assert U.EditorAssetLibrary.save_loaded_asset(mat,False)
     mi=U.EditorAssetLibrary.duplicate_asset(BEACH,DEST+'/MI_Diagnostic'+name);assert mi;E.set_material_instance_parent(mi,mat);E.update_material_instance(mi);assert U.EditorAssetLibrary.save_loaded_asset(mi,False)
     N.write(out/'diagnostic-graph.json',graph(mat))
    c=U.find_object(None,s['component'])
    with U.ScopedEditorTransaction('Isolate beach shading defect'):
     c.get_owner().modify();c.modify()
     for i in (1,3):c.set_material(i,mi)
    expected=copy.deepcopy(s['before']);row=expected['actors'][s['actor']]['components'][s['component']]
    for field in ('materials','override_materials'):
     for i in (1,3):row[field][i]=mi.get_path_name()
    s.update(after=expected,applied=mode!='SELECT_BASELINE');verify();r.update(result='SHORE_FINISH1_DIAGNOSTIC_SELECTED',material=mi.get_path_name(),canonical_map_unchanged=True)
   elif mode=='CHECK_ROUTE':
    world=ed.get_editor_world();p=json.loads((H.with_name('massing-v035')/'runtime-config.json').read_text());routes=N.route_queries(world,p);assert not any(x['hit']['blocking_hit'] for x in routes)
    Pq=N.module('probe_journey_spawn');old=json.loads((H/'patch-traces.json').read_text());rows=[]
    for row in old['rays']:
     prior_hit=row['hit'];start=U.Vector(*prior_hit['trace_start_cm']);end=U.Vector(*prior_hit['trace_end_cm']);hit=U.SystemLibrary.line_trace_single_by_profile(world,start,end,U.Name('PhysicsActor'),True,[],U.DrawDebugTrace.NONE,False);rec=Pq.hit_record(U,hit);assert rec['blocking_hit'] and rec['actor']==s['actor'];error=max(abs(a-b) for a,b in zip(rec['impact_point_cm'],prior_hit['impact_point_cm']));assert error<.001;rows.append(dict(hit=rec,maximum_position_error_cm=error))
    r.update(result='SHORE_FINISH1_ROUTE_AND_PATCH_CONTACTS_PASS',route_sweeps=len(routes),patch_rays=len(rows),maximum_position_error_cm=max(x['maximum_position_error_cm'] for x in rows));N.write(out/'contacts.json',dict(routes=routes,patch=rows));N.write(H/'contacts.json',r);N.write(H/'surface-fields-verified.json',surfaces())
   elif mode=='SAVE':
    assert s['applied'] and not s.get('saved');assert json.loads((H/'contacts.json').read_text())['result']=='SHORE_FINISH1_ROUTE_AND_PATCH_CONTACTS_PASS';assert N.sha(H/'JourneyBeforeShoreFinish.umap.rollback')==prior['map_sha256'];surfaces()
    assert U.find_object(None,s['component']).static_mesh.get_path_name()==DEST+'/SM_Island02_ShoreFinish01.SM_Island02_ShoreFinish01'
    assert {x.get_path_name() for x in U.EditorLoadingAndSavingUtils.get_dirty_map_packages()}=={N.MAP};assert level.save_current_level();s.update(saved=True,saved_map_sha=N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1.umap'));N.clean_world();verify();assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData.uasset')==prior['built_data_sha256']
    paths=[content/DEST[6:]/(name+'.uasset') for name in ['SM_Island02_ShoreFinish01','M_ShoreFinish03','MI_ShoreFinish03']];packages={p.relative_to(content).as_posix():N.sha(p) for p in paths}
    r.update(result='SHORE_FINISH1_SAVED_FRESH_REOPEN_REQUIRED',map=N.MAP,map_sha256=s['saved_map_sha'],built_data=N.MAP+'_BuiltData',built_data_sha256=prior['built_data_sha256'],prior_map_sha256=prior['map_sha256'],source_sha256=json.loads((H/'source-manifest.json').read_text())['sha256'],new_packages=packages,actors=len(s['after']['actors']));N.write(H/'saved-candidate.json',r)
   elif mode=='CLOSE_SAVED':
    assert s.get('saved');N.clean_world();surfaces();ed.set_level_viewport_camera_info(*s['original_camera']);level.editor_set_game_view(s['original_game_view']);setattr(U,KEY,None);r.update(result='SHORE_FINISH1_SAVED_EDITOR_CLOSED');N.write(out/'result.json',r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
   elif mode=='CLOSE_BASELINE':
    assert not s['applied'];V.C.equal(observe(),s['before'],'Original world restored')
    assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);N.clean_world();V.C.equal(observe(),s['before'],'Saved original world reopened')
    ed.set_level_viewport_camera_info(*s['original_camera']);level.editor_set_game_view(s['original_game_view']);setattr(U,KEY,None)
    r.update(result='SHORE_FINISH1_BASELINE_CLOSED_UNCHANGED');N.write(out/'result.json',r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
   elif mode=='TRACE_PATCH':
    world=ed.get_editor_world();p=json.loads((H.with_name('massing-v035')/'runtime-config.json').read_text());Pq=N.module('probe_journey_spawn');rows=[]
    origin,rotation=ed.get_level_viewport_camera_info();size=ed.get_level_viewport_size()
    for x,y in [(0.368,.646),(.379,.637),(.353,.649),(.36,.66),(.37,.625),(.365,.675)]:
     position,direction=ed.screen_to_world(U.Vector2D(x*size.x,y*size.y));hit=U.SystemLibrary.line_trace_single_by_profile(world,position,position+direction*5000,U.Name('PhysicsActor'),True,[],U.DrawDebugTrace.NONE,False);rec=Pq.hit_record(U,hit)
     if hit:
      actor=U.find_object(None,rec['actor']);comp=U.find_object(None,rec['component']);rec['label']=actor.get_actor_label();rec['mesh']=comp.static_mesh.get_path_name() if isinstance(comp,U.StaticMeshComponent) else None;rec['materials']=[comp.get_material(i).get_path_name() for i in range(comp.get_num_materials())] if isinstance(comp,U.MeshComponent) else []
      a,b,z=rec['impact_point_cm'];dx=a-234000;dy=b-312000;rec['island_local_m']=[(.8*dx-.6*dy)/100,(.6*dx+.8*dy)/100,z/100]
     rows.append(dict(screen=[x,y],hit=rec))
    r.update(result='SHORE_FINISH1_PATCH_NATIVE_TRACES',viewport_size=[size.x,size.y],rays=rows);N.write(H/'patch-traces.json',r)
   elif mode.startswith('VIEW_'):
    p=json.loads((H.with_name('massing-v035')/'runtime-config.json').read_text());views=json.loads((N.ROOT/'scripts/game/new_island_art_views.json').read_text())['views'];views.update(json.loads((H.with_name('cliff-cage-v063')/'native-config.json').read_text())['camera_overrides']);views.update(camp_arrival=dict(position=[-9,215,2.8],target=[9,236,4]),beach_detail=dict(position=[7,225,3.4],target=[-23,234,2]),shore_detail=dict(position=[16,221,1.5],target=[25,226,.6]));p['review_cameras_local_m']=views;name={'VIEW_CAMP':'camp_arrival','VIEW_DETAIL':'beach_detail','VIEW_SHORE':'shore_detail','VIEW_BEACH':'beach_to_water','VIEW_OVERHEAD':'lagoon_overhead'}[mode];r.update(N.capture_view(p,out,name));r.update(view_definition=views[name],materials=[U.find_object(None,s['component']).get_material(i).get_path_name() for i in range(4)])
   else:raise ValueError(mode)
  N.write(out/'result.json',r);return json.dumps(r)
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
