"""Serial official MCP study of current lagoon shading; no production save in this pilot."""
from pathlib import Path
import json,gzip,os,copy,traceback,runpy
H=Path(__file__).parent;P=H.with_name('twig-continuity-v001');KEY='_island02_water_continuity1';DEST='/Game/SeaplaneVR/Islands/Island02/WaterContinuity_V1Trial'
def main(N,mode,run_id):
 U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');R=N.module('probe_production_water');ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);observe=lambda:O.observe(U,V);s=getattr(U,KEY,None);proof=json.loads((P/'saved-manifest.json').read_text());content=N.ROOT/'unreal/SeaplaneVR/Content'
 out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',mode=mode,pid=os.getpid(),whole_goal_accepted=False)
 def verify():
  N.clean_world(False);V.C.equal(observe(),s['after'],'Only declared water material binding');assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1.umap')==proof['map_sha256'];assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData.uasset')==proof['built_data_sha256']
 try:
  if mode in ('INSPECT','LOAD_RESTORED'):
   assert not s;N.clean_world();world=observe();V.C.equal(world,json.loads(gzip.decompress((P/'world-candidate.json.gz').read_bytes())),'Saved TwigContinuity world');c=U.load_object(None,W.recipe()['component']);mi=c.get_material(0);parent=mi.get_editor_property('parent');sig,graph=W.graph_proof(N,parent)
   s=dict(pid=os.getpid(),before=world,after=copy.deepcopy(world),component=c.get_path_name(),material=mi.get_path_name(),parent=parent.get_path_name(),graph=graph,signature=sig,selected='Original',camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view());setattr(U,KEY,s);verify()
   props={k:R.encode(parent.get_editor_property(k)) for k in ['use_hq_forward_reflections','use_planar_forward_reflections','screen_space_reflections','translucency_lighting_mode','blend_mode','shading_model','translucency_directional_lighting_intensity']};params={kind:{str(n):R.encode(getattr(E,'get_material_instance_'+kind+'_parameter_value')(mi,n)) for n in getattr(E,'get_'+kind+'_parameter_names')(mi)} for kind in ('scalar','vector','texture')}
   inspection=dict(material=s['material'],parent=s['parent'],signature=sig,graph=graph,parameters=params,properties=props)
   if mode=='INSPECT':N.write(H/'inspection.json',inspection);(H/'world-before.json.gz').write_bytes(gzip.compress(json.dumps(world).encode(),mtime=0))
   else:V.C.equal(inspection,json.loads((H/'inspection.json').read_text()),'Fresh original water graph, parameters and fog/render settings');V.C.equal(world,json.loads(gzip.decompress((H/'world-before.json.gz').read_bytes())),'Fresh exact restored world')
   r.update(result='WATER_CONTINUITY_INSPECTED' if mode=='INSPECT' else 'WATER_CONTINUITY_FRESH_RESTORATION_LOADED',actors=593,material=s['material'],signature=sig)
  else:
   assert s and s['pid']==os.getpid();verify()
   if mode=='INSPECT_ATMOSPHERE':
    cv={k:U.SystemLibrary.get_console_variable_int_value(k) for k in ('ShowFlag.Fog','ShowFlag.SkyAtmosphere')};s['atmosphere_cvars']=cv;r.update(result='ATMOSPHERE_INSPECTED',cvars=cv,actors={p:a for p,a in s['before']['actors'].items() if any(k in a['class'] for k in ('Fog','SkyAtmosphere'))});N.write(H/'atmosphere-baseline.json',r)
   elif mode in ('FOG_OFF','FOG_RESTORE'):
    assert s.get('atmosphere_cvars');v=0 if mode=='FOG_OFF' else s['atmosphere_cvars']['ShowFlag.Fog'];U.SystemLibrary.execute_console_command(ed.get_editor_world(),'ShowFlag.Fog '+str(v));r.update(result='FOG_SHOWFLAG_SET',value=U.SystemLibrary.get_console_variable_int_value('ShowFlag.Fog'))
   elif mode=='INSPECT_BACKING':
    a=next(a for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors() if a.get_actor_label()=='GEN_DeepOcean');c=a.static_mesh_component;mi=c.get_material(0);parent=mi.get_editor_property('parent');sig,graph=W.graph_proof(N,parent);params={kind:{str(n):R.encode(getattr(E,'get_material_instance_'+kind+'_parameter_value')(mi,n)) for n in getattr(E,'get_'+kind+'_parameter_names')(mi)} for kind in ('scalar','vector','texture')};r.update(result='DEEP_BACKING_INSPECTED',component=c.get_path_name(),material=mi.get_path_name(),parent=parent.get_path_name(),signature=sig,parameters=params);N.write(H/'backing-inspection.json',dict(r,graph=graph))
   elif mode.startswith('PREPARE_BACKING_'):
    name=mode.removeprefix('PREPARE_BACKING_');assert name in ('Matte','Normal');b=json.loads((H/'backing-inspection.json').read_text());path=DEST+'/M_Backing'+name+'01';assert not U.EditorAssetLibrary.does_asset_exist(path);mat=U.EditorAssetLibrary.duplicate_asset(b['parent'],path);node=E.create_material_expression(mat,U.MaterialExpressionCustom);node.set_editor_property('output_type',U.CustomMaterialOutputType.CMOT_FLOAT1 if name=='Matte' else U.CustomMaterialOutputType.CMOT_FLOAT3);entries=[]
    for k in ('Old','P','Eye'):
     entry=U.CustomInput();entry.set_editor_property('input_name',U.Name(k));entries.append(entry)
    node.set_editor_property('inputs',entries);node.set_editor_property('code','float t=saturate(Eye.z/max(Eye.z-P.z,.001));float2 surface=lerp(Eye.xy,P.xy,t);float region=(1-smoothstep(24000,32000,length(surface-float2(243669.6,324892.8))))*step(.001,Eye.z);'+('return Old*(1-region);' if name=='Matte' else 'return lerp(Old,float3(0,0,1),region);'));eye=E.create_material_expression(mat,U.MaterialExpressionCameraPositionWS)
    for src,pin in ((U.find_object(None,mat.get_path_name()+':'+('MaterialExpressionScalarParameter_12' if name=='Matte' else 'MaterialExpressionMultiply_8')),'Old'),(U.find_object(None,mat.get_path_name()+':MaterialExpressionWorldPosition_0'),'P'),(eye,'Eye')):assert E.connect_material_expressions(src,'',node,pin)
    assert E.connect_material_property(node,'',U.MaterialProperty.MP_SPECULAR if name=='Matte' else U.MaterialProperty.MP_NORMAL);errors=list(E.recompile_material(mat));assert not errors,errors;assert U.EditorAssetLibrary.save_loaded_asset(mat,False);mi=U.EditorAssetLibrary.duplicate_asset(b['material'],DEST+'/MI_Backing'+name+'01');E.set_material_instance_parent(mi,mat);E.update_material_instance(mi);assert U.EditorAssetLibrary.save_loaded_asset(mi,False);sig,graph=W.graph_proof(N,mat);r.update(result='BACKING_CANDIDATE_PREPARED_UNASSIGNED',material=mi.get_path_name(),signature=sig,compile_errors=errors);N.write(H/('Backing'+name+'01-prepared.json'),dict(r,graph=graph));verify()
   elif mode.startswith('SELECT_BACKING_'):
    name=mode.removeprefix('SELECT_BACKING_');b=json.loads((H/'backing-inspection.json').read_text());c=U.find_object(None,b['component']);mat=U.load_asset(DEST+'/MI_Backing'+name+'01');assert mat;c.get_owner().modify();c.modify();c.set_material(0,mat);row=s['after']['actors'][c.get_owner().get_path_name()]['components'][b['component']];row['materials']=row['override_materials']=[mat.get_path_name()];verify();r.update(result='BACKING_CANDIDATE_SELECTED',material=mat.get_path_name())
   elif mode in ('BACKING_GREEN','BACKING_RESTORE'):
    b=json.loads((H/'backing-inspection.json').read_text());c=U.find_object(None,b['component']);path=DEST+'/M_BackingMarker'
    if mode=='BACKING_GREEN':
     assert not U.EditorAssetLibrary.does_asset_exist(path);mat=U.EditorAssetLibrary.duplicate_asset(b['parent'],path);mat.set_editor_property('shading_model',U.MaterialShadingModel.MSM_UNLIT);node=E.create_material_expression(mat,U.MaterialExpressionConstant3Vector);node.set_editor_property('constant',U.LinearColor(0,.5,0,1));assert E.connect_material_property(node,'',U.MaterialProperty.MP_EMISSIVE_COLOR);assert not list(E.recompile_material(mat));assert U.EditorAssetLibrary.save_loaded_asset(mat,False)
    else:mat=U.load_asset(b['material'])
    c.get_owner().modify();c.modify();c.set_material(0,mat);row=s['after']['actors'][c.get_owner().get_path_name()]['components'][b['component']];row['materials']=row['override_materials']=[mat.get_path_name()];verify();r.update(result='BACKING_DIAGNOSTIC_ASSIGNED',material=mat.get_path_name())
   elif mode=='VIEW_HOME':r.update(W.home_view(N,out))
   elif mode.startswith('VIEW_'):
    p=json.loads((H.with_name('massing-v035')/'runtime-config.json').read_text());views=json.loads((N.ROOT/'scripts/game/new_island_art_views.json').read_text())['views'];views.update(json.loads((H.with_name('cliff-cage-v063')/'native-config.json').read_text())['camera_overrides']);views.update(water_detail=dict(position=[5,180,1.5],target=[0,60,4]),bowl_waterline=dict(position=[0,145,1.4],target=[0,238,20]),shelf_detail=dict(position=[30,208,3.2],target=[37,217,-1]));p['review_cameras_local_m']=views;name={'VIEW_WATER':'water_detail','VIEW_BEACH':'beach_to_water','VIEW_ARCH':'arch_passage','VIEW_BOWL':'bowl_waterline','VIEW_OVERHEAD':'lagoon_overhead','VIEW_SHELF':'shelf_detail'}[mode];r.update(N.capture_view(p,out,name));r.update(selected=s['selected'],camera=views[name])
   elif mode.startswith('PREPARE_'):
    name=mode.removeprefix('PREPARE_');assert name in ('DepthCoherence01','Transmission','WaveEnergy01','FlatCoverage','UnlitOptics','LocalNoBuiltin','CoherentOptics','FieldCoverage','CoherentOpaqueOptics','SurfaceContinuity01','CoherentNoRefraction','LongCrests01','LagoonOptics02','FrozenOriginal','FrozenOptics','FrozenLong');path=DEST+'/M_'+name;assert not U.EditorAssetLibrary.does_asset_exist(path);source=DEST+'/M_DepthCoherence01' if name in ('CoherentOptics','FieldCoverage','CoherentOpaqueOptics','SurfaceContinuity01','CoherentNoRefraction') else s['parent'];source=DEST+'/M_LagoonOptics02' if name=='FrozenOptics' else DEST+'/M_LongCrests01' if name=='FrozenLong' else source;mat=U.EditorAssetLibrary.duplicate_asset(source,path);assert mat
    if name.startswith('Frozen'):
     sig,graph=W.graph_proof(N,mat);times={n['node'] for n in graph['nodes'] if n['class']=='MaterialExpressionTime'};constant=E.create_material_expression(mat,U.MaterialExpressionConstant);constant.set_editor_property('r',42);bindings=[]
     for n in graph['nodes']:
      for pin,src in zip(n['input_pin_names'],n['input_nodes_in_native_order']):
       if src in times:assert E.connect_material_expressions(constant,'',U.find_object(None,n['node']),pin);bindings.append([n['node'],pin,src])
     assert bindings;r.update(fixed_material_time_seconds=42,fixed_time_bindings=bindings)
    elif name=='DepthCoherence01':
     depth=U.find_object(None,mat.get_path_name()+':MaterialExpressionCustom_19');old=depth.get_editor_property('code');assert 'float2(min(Old.x,depth),Old.y)' in old;depth.set_editor_property('code',old.replace('float2(min(Old.x,depth),Old.y)','float2(depth,min(Old.y,depth/cosine))'))
     for index,pin in ((6,'D'),(10,'D'),(14,'D'),(17,'D'),(22,'Raw'),(24,'D')):assert E.connect_material_expressions(depth,'',U.find_object(None,mat.get_path_name()+':MaterialExpressionCustom_'+str(index)),pin)
    elif name=='LongCrests01':
     node=U.find_object(None,mat.get_path_name()+':MaterialExpressionCustom_14');code=node.get_editor_property('code');needle=' localN=normalize(';assert code.count(needle)==1;node.set_editor_property('code',code.replace(needle,' g+=waves.gradient(q,T,float2(.8,-.6),810,.022,45,3.9);\n g+=waves.gradient(q,T,float2(.342,.9397),510,.020,39,6.4);\n g+=waves.gradient(q,T,float2(-.7071,.7071),330,.018,33,9.1);\n'+needle))
    elif name=='WaveEnergy01':
     node=U.find_object(None,mat.get_path_name()+':MaterialExpressionCustom_27');node.set_editor_property('code',runpy.run_path(str(H/'wave-energy-code.py'))['patch'](node.get_editor_property('code')))
    elif name in ('UnlitOptics','CoherentOptics','CoherentOpaqueOptics','CoherentNoRefraction'):
     mat.set_editor_property('shading_model',U.MaterialShadingModel.MSM_UNLIT);assert E.connect_material_property(U.find_object(None,mat.get_path_name()+':MaterialExpressionCustom_24'),'',U.MaterialProperty.MP_EMISSIVE_COLOR)
     if name=='CoherentOpaqueOptics':
      one=E.create_material_expression(mat,U.MaterialExpressionConstant);one.set_editor_property('r',1)
      for prop in (U.MaterialProperty.MP_OPACITY,U.MaterialProperty.MP_REFRACTION):assert E.connect_material_property(one,'',prop)
     if name=='CoherentNoRefraction':
      node=U.find_object(None,mat.get_path_name()+':MaterialExpressionCustom_10');node.set_editor_property('code','return 1.0;')
    elif name in ('SurfaceContinuity01','LagoonOptics02'):
     if name=='LagoonOptics02':
      depth=U.find_object(None,mat.get_path_name()+':MaterialExpressionCustom_19');old=depth.get_editor_property('code');assert 'float2(min(Old.x,depth),Old.y)' in old;depth.set_editor_property('code',old.replace('float2(min(Old.x,depth),Old.y)','float2(depth,min(Old.y,depth/cosine))'));assert E.connect_material_expressions(depth,'',U.find_object(None,mat.get_path_name()+':MaterialExpressionCustom_24'),'D')
      local=E.create_material_expression(mat,U.MaterialExpressionCustom);local.set_editor_property('output_type',U.CustomMaterialOutputType.CMOT_FLOAT2);entries=[]
      for k in ('Raw','D','P'):
       entry=U.CustomInput();entry.set_editor_property('input_name',U.Name(k));entries.append(entry)
      local.set_editor_property('inputs',entries);local.set_editor_property('code','float region=1-smoothstep(24000,32000,length(P.xy-float2(243669.6,324892.8)));return lerp(Raw,D,region);')
      for src,pin in (('MaterialExpressionCustom_3','Raw'),('MaterialExpressionCustom_19','D'),('MaterialExpressionWorldPosition_5','P')):assert E.connect_material_expressions(U.find_object(None,mat.get_path_name()+':'+src),'',local,pin)
      assert E.connect_material_expressions(local,'',U.find_object(None,mat.get_path_name()+':MaterialExpressionCustom_14'),'D')
     node=U.find_object(None,mat.get_path_name()+':MaterialExpressionCustom_22');entries=list(node.get_editor_property('inputs'))
     for k in ('P','Eye','N'):
      entry=U.CustomInput();entry.set_editor_property('input_name',U.Name(k));entries.append(entry)
     node.set_editor_property('inputs',entries)
     for src,pin in (('MaterialExpressionWorldPosition_5','P'),('MaterialExpressionCameraPositionWS_2','Eye'),('MaterialExpressionTransform_0','N')):assert E.connect_material_expressions(U.find_object(None,mat.get_path_name()+':'+src),'',node,pin)
     node.set_editor_property('code','float edge=min(min(UV.x,UV.y),min(1-UV.x,1-UV.y));float old=lerp(A,1,smoothstep(1800,3200,Raw.x)*smoothstep(0,.02,edge));float region=1-smoothstep(24000,32000,length(P.xy-float2(243669.6,324892.8)));float NoV=saturate(dot(normalize(N),normalize(Eye-P)));float fresnel=.02037+.97963*pow(1-NoV,5);return lerp(old,1-(1-old)*(1-fresnel),region);')
    elif name=='LocalNoBuiltin':
     node=U.find_object(None,mat.get_path_name()+':MaterialExpressionCustom_26');entries=list(node.get_editor_property('inputs'));entry=U.CustomInput();entry.set_editor_property('input_name',U.Name('P'));entries.append(entry);node.set_editor_property('inputs',entries);assert E.connect_material_expressions(U.find_object(None,mat.get_path_name()+':MaterialExpressionWorldPosition_5'),'',node,'P');node.set_editor_property('code','float region=1-smoothstep(24000,32000,length(P.xy-float2(243669.6,324892.8)));return S*(1-M)*(1-region);')
    elif name in ('FlatCoverage','FieldCoverage'):
     mat.set_editor_property('shading_model',U.MaterialShadingModel.MSM_UNLIT);one=E.create_material_expression(mat,U.MaterialExpressionConstant);one.set_editor_property('r',1);zero=E.create_material_expression(mat,U.MaterialExpressionConstant);zero.set_editor_property('r',0);color=E.create_material_expression(mat,U.MaterialExpressionConstant3Vector);color.set_editor_property('constant',U.LinearColor(.05,.2,.1,1))
     for node,prop in ((one,U.MaterialProperty.MP_OPACITY),(one,U.MaterialProperty.MP_REFRACTION),(zero,U.MaterialProperty.MP_BASE_COLOR),(zero,U.MaterialProperty.MP_SPECULAR),(color,U.MaterialProperty.MP_EMISSIVE_COLOR)):assert E.connect_material_property(node,'',prop)
     if name=='FieldCoverage':
      node=E.create_material_expression(mat,U.MaterialExpressionCustom);node.set_editor_property('output_type',U.CustomMaterialOutputType.CMOT_FLOAT3);entries=[]
      for k in ('D','Raw'):
       entry=U.CustomInput();entry.set_editor_property('input_name',U.Name(k));entries.append(entry)
      node.set_editor_property('inputs',entries);node.set_editor_property('code','return saturate(float3(D.x/2000,D.y/8000,Raw.x/2000));')
      for src,pin in ((19,'D'),(3,'Raw')):assert E.connect_material_expressions(U.find_object(None,mat.get_path_name()+':MaterialExpressionCustom_'+str(src)),'',node,pin)
      assert E.connect_material_property(node,'',U.MaterialProperty.MP_EMISSIVE_COLOR)
    else:
     mat.set_editor_property('shading_model',U.MaterialShadingModel.MSM_UNLIT);zero=E.create_material_expression(mat,U.MaterialExpressionConstant);zero.set_editor_property('r',0)
     for prop in (U.MaterialProperty.MP_BASE_COLOR,U.MaterialProperty.MP_EMISSIVE_COLOR,U.MaterialProperty.MP_SPECULAR):assert E.connect_material_property(zero,'',prop)
    errors=list(E.recompile_material(mat));assert not errors,errors;assert U.EditorAssetLibrary.save_loaded_asset(mat,False);mi=U.EditorAssetLibrary.duplicate_asset(s['material'],DEST+'/MI_'+name);assert mi;E.set_material_instance_parent(mi,mat);E.update_material_instance(mi);assert U.EditorAssetLibrary.save_loaded_asset(mi,False);sig,graph=W.graph_proof(N,mat);r.update(result='WATER_CONTINUITY_PREPARED_UNASSIGNED',name=name,material=mi.get_path_name(),parent=mat.get_path_name(),signature=sig,compile_errors=errors);N.write(H/(name+'-prepared.json'),dict(r,graph=graph));verify()
   elif mode.startswith('SELECT_'):
    name=mode.removeprefix('SELECT_');target=s['material'] if name=='Original' else DEST+'/MI_'+name+'.MI_'+name;mi=U.load_asset(target);assert mi;c=U.find_object(None,s['component']);c.get_owner().modify();c.modify();c.set_material(0,mi);expected=copy.deepcopy(s['before']);row=expected['actors'][c.get_owner().get_path_name()]['components'][s['component']];row['materials']=[mi.get_path_name()];row['override_materials']=[mi.get_path_name()];s.update(after=expected,selected=name);verify();r.update(result='WATER_CONTINUITY_SELECTED',material=mi.get_path_name())
   elif mode=='VERIFY_RESTORATION':
    assert s['selected']=='Original';V.C.equal(observe(),s['before'],'Complete saved production scene restored');assert W.graph_proof(N,U.load_asset(s['parent']))[0]==s['signature'];b=json.loads((H/'backing-inspection.json').read_text());c=U.find_object(None,b['component']);assert c.get_material(0).get_path_name()==b['material'];assert W.graph_proof(N,U.load_asset(b['parent']))[0]==b['signature'];cv=s.get('atmosphere_cvars',json.loads((H/'atmosphere-baseline.json').read_text())['cvars'])
    for k,v in cv.items():assert U.SystemLibrary.get_console_variable_int_value(k)==v,(k,v)
    checked=[]
    for p in sorted(H.glob('*-prepared.json')):
     pr=json.loads(p.read_text());parent=pr['graph']['material'];assert W.graph_proof(N,U.load_asset(parent))[0]==pr['signature'],parent;assert U.load_asset(pr['material']).get_editor_property('parent').get_path_name()==parent;checked.append(parent)
    N.clean_world();r.update(result='WATER_CONTINUITY_RESTORATION_VERIFIED',actors=593,plants=1162,scene_exact=True,original_surface_and_backing_graphs_exact=True,cvars=cv,unassigned_trial_parents_verified=checked,map_sha256=proof['map_sha256'],built_data_sha256=proof['built_data_sha256']);N.write(H/('restoration-'+str(os.getpid())+'.json'),r)
   elif mode=='RESTORE':
    assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);s.update(after=copy.deepcopy(s['before']),selected='Original');verify();N.clean_world();r.update(result='WATER_CONTINUITY_ORIGINAL_RESTORED')
   elif mode=='CLOSE':
    assert s['selected']=='Original';assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);verify();N.clean_world();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);r.update(result='WATER_CONTINUITY_CLOSED',saved_map_exact=True);N.write(out/'result.json',r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
   else:raise ValueError(mode)
  N.write(out/'result.json',r);return json.dumps(r)
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
