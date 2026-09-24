"""Current ShoreFinish water study, invoked only through serial Unreal MCP."""
from pathlib import Path
import json,gzip,os,copy,traceback
H=Path(__file__).parent
P=H.with_name('shore-finish-v001')
KEY='_island02_water_reflection1'
DEST='/Game/SeaplaneVR/Islands/Island02/WaterReflection_V1Trial'

def main(N,mode,run_id):
 U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');R=N.module('probe_production_water');V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit')
 ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);content=N.ROOT/'unreal/SeaplaneVR/Content';record=json.loads((P/'saved-manifest.json').read_text());observe=lambda:O.observe(U,V);s=getattr(U,KEY,None)
 out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',mode=mode,pid=os.getpid(),whole_goal_accepted=False)
 def verify():
  assert s and s['pid']==os.getpid() and not level.is_in_play_in_editor();V.C.equal(observe(),s['after'],'Exact reviewed water scene');assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1.umap')==record['map_sha256'];assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData.uasset')==record['built_data_sha256'];assert {x.get_path_name() for x in U.EditorLoadingAndSavingUtils.get_dirty_content_packages()}<=({N.MAP+'_BuiltData'} if s.get('capture_trial') else set())
 try:
  if mode in ('INSPECT','INSPECT_REOPEN'):
   N.clean_world();assert not s;world=observe();V.C.equal(world,json.loads(gzip.decompress((P/'world-candidate.json.gz').read_bytes())),'Current ShoreFinish world');c=U.load_object(None,W.recipe()['component']);mi=c.get_material(0);mat=mi.get_editor_property('parent');sig,graph=W.graph_proof(N,mat)
   s=dict(pid=os.getpid(),before=world,after=world,component=c.get_path_name(),material=mi.get_path_name(),parent=mat.get_path_name(),signature=sig,graph=graph,camera=ed.get_level_viewport_camera_info(),game_view=level.editor_get_game_view(),applied=False);setattr(U,KEY,s);verify()
   captures=[]
   for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors():
    for rc in a.get_components_by_class(U.ReflectionCaptureComponent):
     captures.append(dict(actor=a.get_path_name(),label=a.get_actor_label(),component=rc.get_path_name(),position=N.xyz(rc.get_world_location()),properties={k:R.encode(rc.get_editor_property(k)) for k in ['brightness','capture_offset','cubemap','reflection_source_type']},radius=R.encode(rc.get_editor_property('influence_radius')) if isinstance(rc,U.SphereReflectionCaptureComponent) else None))
   props={k:R.encode(mat.get_editor_property(k)) for k in ['use_hq_forward_reflections','use_planar_forward_reflections','screen_space_reflections','translucency_lighting_mode','blend_mode','shading_model','translucency_directional_lighting_intensity']}
   params={kind:{str(n):R.encode(getattr(E,'get_material_instance_'+kind+'_parameter_value')(mi,n)) for n in getattr(E,'get_'+kind+'_parameter_names')(mi)} for kind in ('scalar','vector','texture')}
   N.write(H/('inspection-reopened.json' if mode=='INSPECT_REOPEN' else 'inspection.json'),dict(material=s['material'],parent=s['parent'],signature=sig,graph=graph,parameters=params,properties=props,captures=captures,cvars={k:U.SystemLibrary.get_console_variable_string_value(k) for k in ['r.AllowGlobalClipPlane','r.ForwardShading','r.MSAACount','r.ReflectionEnvironment','r.ReflectionCaptureResolution']}));(H/('world-reopened.json.gz' if mode=='INSPECT_REOPEN' else 'world-before.json.gz')).write_bytes(gzip.compress(json.dumps(world).encode()));r.update(result='WATER_REFLECTION1_CURRENT_WORLD_VERIFIED',actors=len(world['actors']),material=s['material'],captures=captures,properties=props)
  else:
   verify()
   if mode.startswith('VIEW_'):
    if mode=='VIEW_HOME':r.update(W.home_view(N,out))
    else:
     p=json.loads((H.with_name('massing-v035')/'runtime-config.json').read_text());views=json.loads((N.ROOT/'scripts/game/new_island_art_views.json').read_text())['views'];views.update(json.loads((H.with_name('cliff-cage-v063')/'native-config.json').read_text())['camera_overrides']);views.update(canopy_detail=dict(position=[77,196,72],target=[65,224,48]),water_detail=dict(position=[5,180,1.5],target=[0,60,4]));p['review_cameras_local_m']=views;name={'VIEW_BEACH':'beach_to_water','VIEW_ARCH':'arch_passage','VIEW_OVERHEAD':'lagoon_overhead','VIEW_CANOPY':'canopy_detail','VIEW_WATER':'water_detail'}[mode];r.update(N.capture_view(p,out,name));r['view_definition']=views[name]
    r['material']=U.find_object(None,s['component']).get_material(0).get_path_name()
   elif mode=='INSPECT_GEOMETRY':
    rows=[]
    for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors():
     for c in a.get_components_by_class(U.StaticMeshComponent):
      mats=[m.get_path_name() if m else None for m in c.get_materials()]
      if not any(m and any(word in m.lower() for word in ('water','ocean','seabed')) for m in mats):continue
      rows.append(dict(actor=a.get_path_name(),label=a.get_actor_label(),component=c.get_path_name(),mesh=c.static_mesh.get_path_name() if c.static_mesh else None,materials=mats,pose=N.pose(c.get_world_transform()),bounds=R.encode(c.get_local_bounds()) if c.static_mesh else None,visible=c.get_editor_property('visible')))
    r.update(result='WATER_REFLECTION1_GEOMETRY_INSPECTED',components=rows);N.write(H/'water-components.json',r)
   elif mode=='EXCLUDE_SEA_CAPTURE':
    assert not s['applied'] and not s.get('capture_trial');c=U.find_object(None,s['component']);assert c.get_editor_property('visible_in_reflection_captures');c.modify();c.set_editor_property('visible_in_reflection_captures',False);s['capture_trial']=True;assert not c.get_editor_property('visible_in_reflection_captures');verify();r.update(result='WATER_REFLECTION1_SEA_EXCLUDED_FROM_CAPTURE_UNSAVED',visible_in_reflection_captures=False)
   elif mode=='LOWER_CAPTURE':
    assert s.get('capture_trial') and not s['applied'];c=U.find_object(None,s['component']);assert not c.get_editor_property('visible_in_reflection_captures');c.modify();c.set_editor_property('visible_in_reflection_captures',True)
    item=json.loads((H/'inspection.json').read_text())['captures'][0];a=U.find_object(None,item['actor']);assert abs(a.get_actor_location().z-600)<.001;a.modify();a.set_actor_location(U.Vector(item['position'][0],item['position'][1],20),False,False);expected=copy.deepcopy(s['before']);row=expected['actors'][item['actor']];row['transform'][2]=20
    for path,component in row['components'].items():
     component['world_transform'][2]-=580
     if path==item['component']:component['relative_transform'][2]=20
    s['after']=expected;verify();r.update(result='WATER_REFLECTION1_CAPTURE_HEIGHT_TRIAL_UNSAVED',previous_height_cm=600,trial_height_cm=20,sea_capture_visible_restored=True)
   elif mode=='RESTORE_CAPTURE':
    assert s.get('capture_trial') and not s['applied'];item=json.loads((H/'inspection.json').read_text())['captures'][0];a=U.find_object(None,item['actor']);a.modify();a.set_actor_location(U.Vector(*item['position']),False,False);c=U.find_object(None,s['component']);c.modify();c.set_editor_property('visible_in_reflection_captures',True);s['after']=s['before'];verify();r.update(result='WATER_REFLECTION1_ACTOR_AND_MATERIAL_BASELINE_RESTORED',built_data_trial_still_unsaved=True)
   elif mode=='INSPECT_CANOPY':
    rows=[];graphs={}
    for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors():
     if not a.get_actor_label().startswith('Island02_Canopy_'):continue
     c=N.module('place_foliage_rollout').live_hism(a);mats=[]
     for m in c.get_materials():
      if not m:continue
      mats.append(m.get_path_name());parent=m.get_editor_property('parent') if isinstance(m,U.MaterialInstanceConstant) else m
      if parent.get_path_name() not in graphs:
       sig,g=W.graph_proof(N,parent);graphs[parent.get_path_name()]=dict(signature=sig,graph=g)
     rows.append(dict(label=a.get_actor_label(),component=c.get_path_name(),mesh=c.static_mesh.get_path_name(),materials=mats,count=c.get_instance_count(),lod=c.get_lod_distance_scale()))
    N.write(H/'canopy-inspection.json',dict(rows=rows,graphs=graphs));r.update(result='WATER_REFLECTION1_CURRENT_CANOPY_INSPECTED',groups=len(rows),materials=len(graphs),plants=sum(x['count'] for x in rows))
   elif mode in ('CAPTURE_ZERO','CAPTURE_ONE'):
    assert not s['applied'];item=json.loads((H/'inspection.json').read_text())['captures'][0];c=U.find_object(None,item['component']);c.modify();value=0.0 if mode=='CAPTURE_ZERO' else 1.0;c.set_editor_property('brightness',value);assert c.get_editor_property('brightness')==value;verify();r.update(result='WATER_REFLECTION1_CAPTURE_BRIGHTNESS_CONTROL',brightness=value)
   elif mode in ('SUN_SPEC_ZERO','SUN_SPEC_ONE'):
    a=next(a for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors() if a.get_actor_label()=='Sun');c=a.get_component_by_class(U.LightComponent);value=0.0 if mode=='SUN_SPEC_ZERO' else 1.0;c.set_specular_scale(value);assert c.get_editor_property('specular_scale')==value;verify();r.update(result='WATER_REFLECTION1_SUN_SPECULAR_CONTROL',specular_scale=value)
   elif mode=='CAPTURE_STATUS':
    r.update(result='WATER_REFLECTION1_CAPTURE_STATUS',capture_trial=s.get('capture_trial',False),dirty_content=[x.get_path_name() for x in U.EditorLoadingAndSavingUtils.get_dirty_content_packages()],dirty_maps=[x.get_path_name() for x in U.EditorLoadingAndSavingUtils.get_dirty_map_packages()],sea_capture_visible=U.find_object(None,s['component']).get_editor_property('visible_in_reflection_captures'))
   elif mode=='PREPARE':
    cfg=json.loads((H/'config.json').read_text());assert not U.EditorAssetLibrary.does_asset_exist(DEST+'/M_WaterReflection01');parent=U.EditorAssetLibrary.duplicate_asset(s['parent'],DEST+'/M_WaterReflection01');assert parent;expected=json.loads(json.dumps(s['graph']).replace(s['parent'],parent.get_path_name()))
    for name,code in cfg['node_code'].items():
     node=U.find_object(None,parent.get_path_name()+':'+name);assert isinstance(node,U.MaterialExpressionCustom);node.set_editor_property('code',code);next(n for n in expected['nodes'] if n['node']==node.get_path_name())['properties']['code']=code
    sig,graph=W.graph_proof(N,parent);V.C.equal(graph,expected,'Only configured normal code changed');errors=list(E.recompile_material(parent));assert not errors,errors;assert U.EditorAssetLibrary.save_loaded_asset(parent,False)
    mi=U.EditorAssetLibrary.duplicate_asset(s['material'],DEST+'/MI_WaterReflection01');assert mi;E.set_material_instance_parent(mi,parent);E.update_material_instance(mi);assert U.EditorAssetLibrary.save_loaded_asset(mi,False);verify();r.update(result='WATER_REFLECTION1_MATERIAL_PREPARED',material=mi.get_path_name(),parent=parent.get_path_name(),signature=sig,compile_errors=errors);N.write(H/'material-proof.json',dict(r,graph=graph,config=cfg))
   elif mode=='PREPARE_NO_REFRACTION':
    assert not U.EditorAssetLibrary.does_asset_exist(DEST+'/M_NoRefraction');parent=U.EditorAssetLibrary.duplicate_asset(s['parent'],DEST+'/M_NoRefraction');assert parent;node=U.find_object(None,parent.get_path_name()+':MaterialExpressionCustom_10');node.set_editor_property('code','return 1.0;');errors=list(E.recompile_material(parent));assert not errors,errors;assert U.EditorAssetLibrary.save_loaded_asset(parent,False);mi=U.EditorAssetLibrary.duplicate_asset(s['material'],DEST+'/MI_NoRefraction');E.set_material_instance_parent(mi,parent);E.update_material_instance(mi);assert U.EditorAssetLibrary.save_loaded_asset(mi,False);verify();r.update(result='WATER_REFLECTION1_NO_REFRACTION_CONTROL_PREPARED',compile_errors=errors)
   elif mode=='PREPARE_REFLECTION_ONLY':
    assert not U.EditorAssetLibrary.does_asset_exist(DEST+'/M_ReflectionOnly');parent=U.EditorAssetLibrary.duplicate_asset(s['parent'],DEST+'/M_ReflectionOnly');assert parent;zero=E.create_material_expression(parent,U.MaterialExpressionConstant);zero.set_editor_property('r',0);one=E.create_material_expression(parent,U.MaterialExpressionConstant);one.set_editor_property('r',1)
    for prop in [U.MaterialProperty.MP_BASE_COLOR,U.MaterialProperty.MP_EMISSIVE_COLOR]:assert E.connect_material_property(zero,'',prop)
    assert E.connect_material_property(one,'',U.MaterialProperty.MP_OPACITY);U.find_object(None,parent.get_path_name()+':MaterialExpressionCustom_10').set_editor_property('code','return 1.0;');errors=list(E.recompile_material(parent));assert not errors,errors;assert U.EditorAssetLibrary.save_loaded_asset(parent,False);mi=U.EditorAssetLibrary.duplicate_asset(s['material'],DEST+'/MI_ReflectionOnly');E.set_material_instance_parent(mi,parent);E.update_material_instance(mi);assert U.EditorAssetLibrary.save_loaded_asset(mi,False);verify();r.update(result='WATER_REFLECTION1_REFLECTION_ONLY_CONTROL_PREPARED',compile_errors=errors)
   elif mode=='PREPARE_VARIANCE':
    cfg=json.loads((H/'variance-config.json').read_text());assert not U.EditorAssetLibrary.does_asset_exist(DEST+'/M_WaterReflection02');parent=U.EditorAssetLibrary.duplicate_asset(s['parent'],DEST+'/M_WaterReflection02');assert parent;node=U.find_object(None,parent.get_path_name()+':MaterialExpressionCustom_9');inputs=list(node.get_editor_property('inputs'));assert [str(x.get_editor_property('input_name')) for x in inputs]==['F']
    for name,source in cfg['inputs'].items():
     pin=U.CustomInput();pin.set_editor_property('input_name',U.Name(name));inputs.append(pin)
    node.set_editor_property('inputs',inputs)
    for name,source in cfg['inputs'].items():assert E.connect_material_expressions(U.find_object(None,parent.get_path_name()+':'+source),'',node,name)
    node.set_editor_property('code',cfg['code']);errors=list(E.recompile_material(parent));assert not errors,errors;assert U.EditorAssetLibrary.save_loaded_asset(parent,False);mi=U.EditorAssetLibrary.duplicate_asset(s['material'],DEST+'/MI_WaterReflection02');E.set_material_instance_parent(mi,parent);E.update_material_instance(mi);assert U.EditorAssetLibrary.save_loaded_asset(mi,False);verify();sig,graph=W.graph_proof(N,parent);r.update(result='WATER_REFLECTION2_VARIANCE_CONTROL_PREPARED',material=mi.get_path_name(),parent=parent.get_path_name(),signature=sig,compile_errors=errors);N.write(H/'variance-proof.json',dict(r,graph=graph,config=cfg))
   elif mode in ('SELECT_CANDIDATE','SELECT_BASELINE','SELECT_NO_REFRACTION','SELECT_REFLECTION_ONLY','SELECT_VARIANCE'):
    target={'SELECT_BASELINE':s['material'],'SELECT_CANDIDATE':DEST+'/MI_WaterReflection01.MI_WaterReflection01','SELECT_NO_REFRACTION':DEST+'/MI_NoRefraction.MI_NoRefraction','SELECT_REFLECTION_ONLY':DEST+'/MI_ReflectionOnly.MI_ReflectionOnly','SELECT_VARIANCE':DEST+'/MI_WaterReflection02.MI_WaterReflection02'}[mode];mi=U.load_asset(target);assert mi;c=U.find_object(None,s['component']);c.modify();c.set_material(0,mi);expected=copy.deepcopy(s['before']);row=expected['actors'][c.get_owner().get_path_name()]['components'][s['component']];row['materials']=[target];row['override_materials']=[target];s.update(after=expected,applied=(mode!='SELECT_BASELINE'));verify();r.update(result='WATER_REFLECTION1_REVIEW_SELECTED',material=target)
   elif mode=='VERIFY_REOPEN':
    N.clean_world();expected=json.loads((P/'surface-fields-verified.json').read_text());fields=dict(lights={},canopy={});F=N.module('place_foliage_rollout')
    for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors():
     for c in a.get_components_by_class(U.LightComponentBase):
      key=a.get_actor_label()+'/'+c.get_name();fields['lights'][key]={k:R.encode(c.get_editor_property(k)) for k in expected['lights'][key]}
     if a.get_actor_label().startswith('Island02_Canopy_'):
      c=F.live_hism(a);fields['canopy'][a.get_actor_label()]=dict(custom=list(c.get_editor_property('per_instance_sm_custom_data')),floats=c.get_editor_property('num_custom_data_floats'),lod=c.get_lod_distance_scale(),velocity=c.get_editor_property('world_position_offset_writes_velocity'),count=c.get_instance_count())
    mi=U.load_asset('/Game/SeaplaneVR/Islands/Island02/ShoreFinish_V1Trial/MI_ShoreFinish03');fields['beach']={str(n):E.get_material_instance_scalar_parameter_value(mi,n) for n in E.get_scalar_parameter_names(mi)};V.C.equal(fields,expected,'All light, beach and canopy extra fields restored');V.C.equal(json.loads((H/'inspection.json').read_text()),json.loads((H/'inspection-reopened.json').read_text()),'Original water graph/parameters/capture/settings restored');assert U.find_object(None,s['component']).get_editor_property('visible_in_reflection_captures')
    for path,digest in record['new_packages'].items():assert N.sha(content/path)==digest
    packages={p.relative_to(content).as_posix():N.sha(p) for p in (content/DEST[6:]).glob('*.uasset')};assert len(packages)==8;r.update(result='WATER_REFLECTION1_FRESH_BASELINE_RESTORATION_PASS',actors=len(s['after']['actors']),canopy_instances=sum(x['count'] for x in fields['canopy'].values()),map_sha256=record['map_sha256'],built_data_sha256=record['built_data_sha256'],diagnostic_packages=packages,production_art_change_retained=False);N.write(H/'restoration.json',r)
   elif mode=='CLOSE_REJECTED':
    assert not s['applied'];V.C.equal(observe(),s['before'],'Original authored scene restored');item=json.loads((H/'inspection.json').read_text())['captures'][0];a=U.find_object(None,item['actor']);assert N.xyz(a.get_actor_location())==item['position'];assert U.find_object(None,item['component']).get_editor_property('brightness')==1;assert U.find_object(None,s['component']).get_editor_property('visible_in_reflection_captures');sun=next(a for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors() if a.get_actor_label()=='Sun');assert sun.get_component_by_class(U.LightComponent).get_editor_property('specular_scale')==1
    dirty=[p.get_path_name() for p in U.EditorLoadingAndSavingUtils.get_dirty_map_packages()+U.EditorLoadingAndSavingUtils.get_dirty_content_packages()];assert set(dirty)<={N.MAP,N.MAP+'_BuiltData'};ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game_view']);r.update(result='WATER_REFLECTION1_REJECTED_CLOSE_REQUESTED',discard_packages=dirty,saved_map_and_built_data_exact=True);N.write(H/'close-request.json',r);N.write(out/'result.json',r);setattr(U,KEY,None);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
   elif mode=='CLOSE':
    assert not s['applied'];N.clean_world();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game_view']);setattr(U,KEY,None);r.update(result='WATER_REFLECTION1_BASELINE_CLOSED_UNCHANGED');N.write(out/'result.json',r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
   else:raise ValueError(mode)
  N.write(out/'result.json',r);return json.dumps(r)
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
