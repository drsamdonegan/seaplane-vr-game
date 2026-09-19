"""Render the production water's fields via serial Unreal MCP; do not save the map."""
from pathlib import Path
import json,gzip,os,copy,traceback
H=Path(__file__).parent;P=H.with_name('crown-lod-v001');KEY='_island02_water_fields1'
DEST='/Game/SeaplaneVR/Islands/Island02/WaterFields_V1Trial'

def main(N,mode,run_id):
 U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');R=N.module('probe_production_water');V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit')
 ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);content=N.ROOT/'unreal/SeaplaneVR/Content';record=json.loads((P/'saved-manifest.json').read_text());observe=lambda:O.observe(U,V);s=getattr(U,KEY,None)
 out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',mode=mode,pid=os.getpid(),whole_goal_accepted=False)
 def verify():
  assert s and s['pid']==os.getpid() and not level.is_in_play_in_editor();V.C.equal(observe(),s['after'],'Only scoped water preview');assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1.umap')==record['map_sha256'];assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData.uasset')==record['built_data_sha256'];assert {p.get_path_name() for p in U.EditorLoadingAndSavingUtils.get_dirty_content_packages()}<=({N.MAP+'_BuiltData'} if s.get('capture_trial') else set())
 def scalar(mat,value):
  node=E.create_material_expression(mat,U.MaterialExpressionConstant);node.set_editor_property('r',value);return node
 try:
  if mode in ('INSPECT','INSPECT_REOPEN'):
   N.clean_world();assert not s;world=observe();V.C.equal(world,json.loads(gzip.decompress((P/'world-candidate.json.gz').read_bytes())),'Fresh CrownLOD world');c=U.load_object(None,W.recipe()['component']);mi=c.get_material(0);mat=mi.get_editor_property('parent');sig,graph=W.graph_proof(N,mat)
   s=dict(pid=os.getpid(),before=world,after=world,component=c.get_path_name(),material=mi.get_path_name(),parent=mat.get_path_name(),signature=sig,graph=graph,camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view());setattr(U,KEY,s);verify()
   suffix='reopened' if mode=='INSPECT_REOPEN' else 'before';N.write(H/('inspection-reopened.json' if mode=='INSPECT_REOPEN' else 'inspection.json'),dict(material=s['material'],parent=s['parent'],signature=sig,graph=graph,cvars={k:U.SystemLibrary.get_console_variable_string_value(k) for k in ['r.ReflectionEnvironment','r.ForwardShading','r.MSAACount','ShowFlag.ReflectionEnvironment','ShowFlag.SkyLighting','ShowFlag.Specular']}));(H/('world-'+suffix+'.json.gz')).write_bytes(gzip.compress(json.dumps(world).encode()));r.update(result='WATER_FIELDS1_CURRENT_WORLD_VERIFIED',actors=len(world['actors']),material=s['material'])
   if mode=='INSPECT_REOPEN':
    expected=json.loads((P/'surface-fields-verified.json').read_text());fields=dict(lights={},canopy={});F=N.module('place_foliage_rollout')
    for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors():
     for c in a.get_components_by_class(U.LightComponentBase):
      key=a.get_actor_label()+'/'+c.get_name();fields['lights'][key]={k:R.encode(c.get_editor_property(k)) for k in expected['lights'][key]}
     if a.get_actor_label().startswith('Island02_Canopy_'):
      c=F.live_hism(a);fields['canopy'][a.get_actor_label()]=dict(custom=list(c.get_editor_property('per_instance_sm_custom_data')),floats=c.get_editor_property('num_custom_data_floats'),lod=c.get_lod_distance_scale(),velocity=c.get_editor_property('world_position_offset_writes_velocity'),count=c.get_instance_count())
    mi=U.load_asset('/Game/SeaplaneVR/Islands/Island02/ShoreFinish_V1Trial/MI_ShoreFinish03');fields['beach']={str(n):E.get_material_instance_scalar_parameter_value(mi,n) for n in E.get_scalar_parameter_names(mi)};V.C.equal(fields,expected,'All protected extra fields');V.C.equal(json.loads((H/'inspection-reopened.json').read_text()),json.loads((H/'inspection.json').read_text()),'Original water graph and flags');r.update(result='WATER_FIELDS1_FRESH_RESTORATION_PASS',map_sha256=record['map_sha256'],built_data_sha256=record['built_data_sha256'],actors=584,plants=sum(x['count'] for x in fields['canopy'].values()),production_art_change_retained=False);N.write(H/'restoration.json',r)
  else:
   verify()
   if mode=='VIEW_HOME':r.update(W.home_view(N,out))
   elif mode.startswith('VIEW_'):
    p=json.loads((H.with_name('massing-v035')/'runtime-config.json').read_text());views=json.loads((N.ROOT/'scripts/game/new_island_art_views.json').read_text())['views'];views.update(json.loads((H.with_name('cliff-cage-v063')/'native-config.json').read_text())['camera_overrides']);views.update(water_detail=dict(position=[5,180,1.5],target=[0,60,4]));p['review_cameras_local_m']=views;name={'VIEW_WATER':'water_detail','VIEW_BEACH':'beach_to_water','VIEW_OVERHEAD':'lagoon_overhead','VIEW_ARCH':'arch_passage'}[mode];r.update(N.capture_view(p,out,name));r['material']=U.find_object(None,s['component']).get_material(0).get_path_name()
   elif mode in ('SUN_STATIONARY','SUN_MOVABLE'):
    item=next(x for x in json.loads((H/'light-capture.json').read_text())['lights'] if x['label']=='Sun');c=U.find_object(None,item['component']);stationary=mode=='SUN_STATIONARY';assert c.get_editor_property('mobility')==(U.ComponentMobility.MOVABLE if stationary else U.ComponentMobility.STATIONARY);c.modify();c.set_mobility(U.ComponentMobility.STATIONARY if stationary else U.ComponentMobility.MOVABLE);s['after']['actors'][item['actor']]['components'][item['component']]['mobility']=str(c.get_editor_property('mobility'));s['capture_trial']=True;verify();r.update(result='WATER_FIELDS1_TEMPORARY_CAPTURE_LIGHT_MODE',mobility=str(c.get_editor_property('mobility')))
   elif mode=='INSPECT_LIGHT_CAPTURE':
    rows=[]
    for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors():
     for c in a.get_components_by_class(U.LightComponentBase):
      rows.append(dict(actor=a.get_path_name(),label=a.get_actor_label(),component=c.get_path_name(),mobility=str(c.get_editor_property('mobility')),properties={k:R.encode(c.get_editor_property(k)) for k in ['intensity','indirect_lighting_intensity','cast_shadows']}))
    r.update(result='WATER_FIELDS1_LIGHT_CAPTURE_INSPECTED',lights=rows,api={str(t)+'.'+k:getattr(t,k).__doc__ for t in (U.EditorLevelLibrary,U.ReflectionCaptureComponent) for k in dir(t) if any(v in k.lower() for v in ('build_reflection','capture_dirty','recapture','update_capture'))});N.write(H/'light-capture.json',r)
   elif mode=='PREPARE_NoParallax':
    path=DEST+'/M_NoParallax';assert not U.EditorAssetLibrary.does_asset_exist(path);mat=U.EditorAssetLibrary.duplicate_asset(s['parent'],path);assert mat;assert mat.get_editor_property('use_hq_forward_reflections');mat.set_editor_property('use_hq_forward_reflections',False);errors=list(E.recompile_material(mat));assert not errors,errors;assert U.EditorAssetLibrary.save_loaded_asset(mat,False);mi=U.EditorAssetLibrary.duplicate_asset(s['material'],DEST+'/MI_NoParallax');E.set_material_instance_parent(mi,mat);E.update_material_instance(mi);assert U.EditorAssetLibrary.save_loaded_asset(mi,False);verify();r.update(result='WATER_FIELDS1_NO_PARALLAX_COMPARISON_PREPARED',compile_errors=errors)
   elif mode.startswith('PREPARE_'):
    name=mode.removeprefix('PREPARE_');assert name in ('Normal','Depth','Slope','Reflection');path=DEST+'/M_'+name;assert not U.EditorAssetLibrary.does_asset_exist(path);mat=U.EditorAssetLibrary.duplicate_asset(s['parent'],path);assert mat
    zero=scalar(mat,0);one=scalar(mat,1)
    for prop in (U.MaterialProperty.MP_BASE_COLOR,U.MaterialProperty.MP_EMISSIVE_COLOR):assert E.connect_material_property(zero,'',prop)
    assert E.connect_material_property(one,'',U.MaterialProperty.MP_OPACITY);U.find_object(None,mat.get_path_name()+':MaterialExpressionCustom_10').set_editor_property('code','return 1.0;')
    if name!='Reflection':
     mat.set_editor_property('shading_model',U.MaterialShadingModel.MSM_UNLIT)
     code={'Normal':'return float3(N.xy*3+.5,.5);','Slope':'return length(N.xy)*5;','Depth':'return float3(saturate(D.x/1500),saturate(Raw.x/1500),saturate(D.y/15000));'}[name]
     node=E.create_material_expression(mat,U.MaterialExpressionCustom);node.set_editor_property('code',code);node.set_editor_property('output_type',U.CustomMaterialOutputType.CMOT_FLOAT3)
     sources={'Normal':{'N':'MaterialExpressionCustom_17'},'Slope':{'N':'MaterialExpressionCustom_17'},'Depth':{'D':'MaterialExpressionCustom_19','Raw':'MaterialExpressionCustom_3'}}[name];pins=[]
     for k in sources:
      pin=U.CustomInput();pin.set_editor_property('input_name',U.Name(k));pins.append(pin)
     node.set_editor_property('inputs',pins)
     for k,v in sources.items():assert E.connect_material_expressions(U.find_object(None,mat.get_path_name()+':'+v),'',node,k)
     assert E.connect_material_property(node,'',U.MaterialProperty.MP_EMISSIVE_COLOR)
    errors=list(E.recompile_material(mat));assert not errors,errors;assert U.EditorAssetLibrary.save_loaded_asset(mat,False)
    mi=U.EditorAssetLibrary.duplicate_asset(s['material'],DEST+'/MI_'+name);assert mi;E.set_material_instance_parent(mi,mat);E.update_material_instance(mi);assert U.EditorAssetLibrary.save_loaded_asset(mi,False);sig,g=W.graph_proof(N,mat);N.write(out/'graph.json',dict(signature=sig,graph=g));verify();r.update(result='WATER_FIELDS1_DIAGNOSTIC_PREPARED',name=name,compile_errors=errors)
   elif mode.startswith('SELECT_'):
    name=mode.removeprefix('SELECT_');target=s['material'] if name=='BASELINE' else DEST+'/MI_'+name+'.MI_'+name;mi=U.load_asset(target);assert mi;c=U.find_object(None,s['component']);c.modify();c.set_material(0,mi);expected=copy.deepcopy(s['before']);row=expected['actors'][c.get_owner().get_path_name()]['components'][s['component']];row['materials']=[target];row['override_materials']=[target];s['after']=expected;verify();r.update(result='WATER_FIELDS1_DIAGNOSTIC_SELECTED',material=target)
   elif mode.startswith('FLAGS_'):
    flags={'FLAGS_CAPTURE_ONLY':{'ShowFlag.ReflectionEnvironment':2,'ShowFlag.SkyLighting':0,'ShowFlag.Specular':2},'FLAGS_REFLECTION_OFF':{'ShowFlag.ReflectionEnvironment':0},'FLAGS_SKY_OFF':{'ShowFlag.ReflectionEnvironment':0,'ShowFlag.SkyLighting':0},'FLAGS_SPEC_OFF':{'ShowFlag.ReflectionEnvironment':0,'ShowFlag.SkyLighting':0,'ShowFlag.Specular':0},'FLAGS_RESTORE':{'ShowFlag.ReflectionEnvironment':2,'ShowFlag.SkyLighting':2,'ShowFlag.Specular':2}}[mode]
    for k,v in flags.items():U.SystemLibrary.execute_console_command(ed.get_editor_world(),k+' '+str(v))
    r.update(result='WATER_FIELDS1_FLAGS_CHANGED',readback={k:U.SystemLibrary.get_console_variable_string_value(k) for k in flags})
   elif mode=='CLOSE':
    V.C.equal(observe(),s['before'],'Original scene restored');dirty=[p.get_path_name() for p in U.EditorLoadingAndSavingUtils.get_dirty_map_packages()+U.EditorLoadingAndSavingUtils.get_dirty_content_packages()];assert set(dirty)<={N.MAP,N.MAP+'_BuiltData'}
    for k,v in json.loads((H/'inspection.json').read_text())['cvars'].items():
     if k.startswith('ShowFlag.'):assert U.SystemLibrary.get_console_variable_string_value(k)==v,(k,v)
    ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);r.update(result='WATER_FIELDS1_BASELINE_RESTORED_CLOSING',discard_unsaved_map=dirty,saved_map_exact=True);N.write(out/'result.json',r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
   else:raise ValueError(mode)
  N.write(out/'result.json',r);return json.dumps(r)
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
