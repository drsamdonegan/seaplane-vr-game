"""Serial official MCP isolation of the current lagoon radiance terms."""
from pathlib import Path
import json,gzip,os,copy,traceback,runpy
H=Path(__file__).parent;P=H.with_name('beach-occlusion-v001');KEY='_island02_water_radiance1';DEST='/Game/SeaplaneVR/Islands/Island02/WaterRadiance_V1Trial'

def main(N,mode,run_id):
 owner=json.loads((N.ROOT/'gates/mcp/aaa42-water-radiance-native-1/editor-process.json').read_text(encoding='utf-8-sig'))
 assert owner['pid']==os.getpid(),'This stage must own its editor; never borrow another task session'
 U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');R=N.module('probe_production_water');ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);observe=lambda:O.observe(U,V);s=getattr(U,KEY,None);proof=json.loads((P/'saved-manifest.json').read_text());content=N.ROOT/'unreal/SeaplaneVR/Content'
 out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',mode=mode,pid=os.getpid(),whole_goal_accepted=False)
 def verify():
  N.clean_world(False);V.C.equal(observe(),s['after'],'Only declared water binding');assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1.umap')==proof['map_sha256'];assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData.uasset')==proof['built_data_sha256'];assert W.graph_proof(N,U.load_asset(s['parent']))[0]==s['signature']
 try:
  if mode=='READ_CURRENT':
   assert not s;N.clean_world();world=observe();(H/'world-after-combat.json.gz').write_bytes(gzip.compress(json.dumps(world).encode(),mtime=0));r.update(result='CURRENT_COMBAT_WORLD_READ_ONLY',actors=len(world['actors']))
  elif mode=='INSPECT':
   assert not s;N.clean_world();world=observe();expected=json.loads(gzip.decompress((P/'world-candidate.json.gz').read_bytes()));diffs=json.loads((H/'combat-world-differences.json').read_text());assert len(diffs)==1
   d=diffs[0];assert d['path']==['actors',N.MAP+'.L_IslandJourney_V1:PersistentLevel.BP_S21_JourneyFixture_C_0','components',N.MAP+'.L_IslandJourney_V1:PersistentLevel.BP_S21_JourneyFixture_C_0.Guns'] and d['added']['class']=='/Script/SeaplaneVR.SeaplaneGunsComponent'
   expected['actors'][d['path'][1]]['components'][d['path'][3]]=d['added'];V.C.equal(world,expected,'Saved BeachContactAO01 world plus delivered Guns component');c=U.load_object(None,W.recipe()['component']);mi=c.get_material(0);parent=mi.get_editor_property('parent');sig,graph=W.graph_proof(N,parent)
   s=dict(pid=os.getpid(),before=world,after=copy.deepcopy(world),component=c.get_path_name(),material=mi.get_path_name(),parent=parent.get_path_name(),graph=graph,signature=sig,selected='Original',camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view());setattr(U,KEY,s);verify()
   props={}
   for k in ['use_hq_forward_reflections','use_planar_forward_reflections','screen_space_reflections','translucency_lighting_mode','blend_mode','shading_model','bUseTranslucencyVertexFog','bComputeFogPerPixel','bApplyCloudFogging']:
    try:props[k]=R.encode(parent.get_editor_property(k))
    except Exception as e:props[k]=str(e)
   params={kind:{str(n):R.encode(getattr(E,'get_material_instance_'+kind+'_parameter_value')(mi,n)) for n in getattr(E,'get_'+kind+'_parameter_names')(mi)} for kind in ('scalar','vector','texture')}
   N.write(H/'inspection.json',dict(material=s['material'],parent=s['parent'],signature=sig,graph=graph,parameters=params,properties=props));(H/'world-before.json.gz').write_bytes(gzip.compress(json.dumps(world).encode(),mtime=0));r.update(result='CURRENT_WATER_RADIANCE_INSPECTED',actors=593,material=s['material'],signature=sig,properties=props)
  else:
   assert s and s['pid']==os.getpid();verify()
   if mode=='FOG_PROPERTIES':
    mat=U.load_asset(s['parent']);values={k:R.encode(mat.get_editor_property(k)) for k in ('bUseTranslucencyVertexFog','bComputeFogPerPixel','bApplyCloudFogging')};s['fog_properties']=values;r.update(result='NATIVE_FOG_PROPERTIES_INSPECTED',values=values);N.write(H/'fog-properties.json',r)
   elif mode.startswith('PREPARE_'):
    name=mode.removeprefix('PREPARE_');assert name in ('FrozenOriginal','ManualOnly','OpaqueFull','NoSurfaceFog','VarianceRays','RippleEnergy');path=DEST+'/M_'+name;assert not U.EditorAssetLibrary.does_asset_exist(path);mat=U.EditorAssetLibrary.duplicate_asset(s['parent'],path);assert mat
    node=lambda n:U.find_object(None,mat.get_path_name()+':'+n)
    sig,graph=W.graph_proof(N,mat);times={n['node'] for n in graph['nodes'] if n['class']=='MaterialExpressionTime'};constant=E.create_material_expression(mat,U.MaterialExpressionConstant);constant.set_editor_property('r',42);bindings=[]
    for n in graph['nodes']:
     for pin,src in zip(n['input_pin_names'],n['input_nodes_in_native_order']):
      if src in times:assert E.connect_material_expressions(constant,'',U.find_object(None,n['node']),pin);bindings.append([n['node'],pin,src])
    assert len(bindings)==7
    if name in ('ManualOnly','NoSurfaceFog'):assert isinstance(U.load_asset(s['parent']).get_editor_property('bUseTranslucencyVertexFog'),bool)
    if name=='ManualOnly':
     mat.set_editor_property('shading_model',U.MaterialShadingModel.MSM_UNLIT);mat.set_editor_property('bUseTranslucencyVertexFog',False)
     subtract=E.create_material_expression(mat,U.MaterialExpressionSubtract)
     assert E.connect_material_expressions(node('MaterialExpressionCustom_27'),'',subtract,'A');assert E.connect_material_expressions(node('MaterialExpressionCustom_24'),'',subtract,'B');assert E.connect_material_property(subtract,'',U.MaterialProperty.MP_EMISSIVE_COLOR)
    if name in ('ManualOnly','OpaqueFull'):
     one=E.create_material_expression(mat,U.MaterialExpressionConstant);one.set_editor_property('r',1)
     for prop in (U.MaterialProperty.MP_OPACITY,U.MaterialProperty.MP_REFRACTION):assert E.connect_material_property(one,'',prop)
    if name=='NoSurfaceFog':mat.set_editor_property('bUseTranslucencyVertexFog',False)
    if name=='VarianceRays':
     n=node('MaterialExpressionCustom_27');n.set_editor_property('code',runpy.run_path(str(H/'variance-rays.py'))['patch'](n.get_editor_property('code')))
    if name=='RippleEnergy':
     n=node('MaterialExpressionCustom_14');code=n.get_editor_property('code');assert code.count('g*1.5*smoothstep')==1;n.set_editor_property('code',code.replace('g*1.5*smoothstep','g*2.4*smoothstep'))
    errors=list(E.recompile_material(mat));assert not errors,errors;assert U.EditorAssetLibrary.save_loaded_asset(mat,False);mi=U.EditorAssetLibrary.duplicate_asset(s['material'],DEST+'/MI_'+name);assert mi;E.set_material_instance_parent(mi,mat);E.update_material_instance(mi);assert U.EditorAssetLibrary.save_loaded_asset(mi,False);sig,graph=W.graph_proof(N,mat);r.update(result='RADIANCE_CONTROL_SAVED_UNASSIGNED',name=name,material=mi.get_path_name(),parent=mat.get_path_name(),signature=sig,compile_errors=errors,fixed_time_seconds=42,fixed_time_bindings=bindings);N.write(H/(name+'-prepared.json'),dict(r,graph=graph));verify()
   elif mode.startswith('SELECT_'):
    name=mode.removeprefix('SELECT_');target=s['material'] if name=='Original' else DEST+'/MI_'+name;mi=U.load_asset(target);assert mi;c=U.find_object(None,s['component']);c.get_owner().modify();c.modify();c.set_material(0,mi);expected=copy.deepcopy(s['before']);row=expected['actors'][c.get_owner().get_path_name()]['components'][s['component']];row['materials']=row['override_materials']=[mi.get_path_name()];s.update(after=expected,selected=name);verify();r.update(result='RADIANCE_CONTROL_SELECTED',material=mi.get_path_name())
   elif mode=='VIEW_GRASS':
    p=json.loads((H.with_name('massing-v035')/'runtime-config.json').read_text());p['review_cameras_local_m']={'grass_mid':dict(position=[-18,225,3.1],target=[-25,234,1.6])};r.update(N.capture_view(p,out,'grass_mid'));r['selected']=s['selected']
   elif mode.startswith('VIEW_'):
    p=json.loads((H.with_name('massing-v035')/'runtime-config.json').read_text());views=json.loads((N.ROOT/'scripts/game/new_island_art_views.json').read_text())['views'];views.update(water_detail=dict(position=[5,180,1.5],target=[0,60,4]),beach_to_water=dict(position=[7,239,2.8],target=[0,135,8]),bowl_waterline=dict(position=[0,145,1.4],target=[0,238,20]));p['review_cameras_local_m']=views;name={'VIEW_WATER':'water_detail','VIEW_BACK':'beach_to_water','VIEW_BOWL':'bowl_waterline','VIEW_OVERHEAD':'lagoon_overhead'}[mode];r.update(N.capture_view(p,out,name));r.update(selected=s['selected'],camera=views[name])
   elif mode=='RESTORE':
    assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);s.update(after=copy.deepcopy(s['before']),selected='Original');verify();N.clean_world();r.update(result='RADIANCE_ORIGINAL_RESTORED',actors=593,map_sha256=proof['map_sha256'])
   elif mode=='CLOSE':
    assert s['selected']=='Original';N.clean_world();verify();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);r.update(result='RADIANCE_EDITOR_CLOSED',saved_map_exact=True);N.write(out/'result.json',r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
   else:raise ValueError(mode)
  N.write(out/'result.json',r);return json.dumps(r)
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
