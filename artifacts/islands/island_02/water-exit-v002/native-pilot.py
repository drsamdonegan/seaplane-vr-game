"""Isolated NI-V57-EXIT-01 diagnosis against delivered Exterior04Live."""
from pathlib import Path
import json,gzip,copy,os,traceback,runpy
H=Path(__file__).parent;KEY='_island02_water_exit2';DEST='/Game/SeaplaneVR/Islands/Island02/WaterExit_V2Trial'
def main(N,mode,run_id):
 U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);observe=lambda:O.observe(U,V);s=getattr(U,KEY,None);proof=json.loads((H/'baseline.json').read_text())['saved'];content=N.ROOT/'unreal/SeaplaneVR/Content'
 assert sum(json.loads(p.read_text(encoding='utf-8-sig'))['pid']==os.getpid() for p in (N.ROOT/'gates/mcp').glob('aaa60-water-exit-native-*/editor-process.json'))==1
 if mode in ('MOTION_STATUS','MOTION_CANCEL'):
  assert s and s['motion']['run_id']==run_id
  if mode.endswith('CANCEL') and s['motion']['active']:s['motion']['finish']('Explicit cancellation')
  return json.dumps(s['motion']['record'])
 assert not s or not s.get('motion',{}).get('active')
 out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',pid=os.getpid(),mode=mode,whole_goal_accepted=False)
 def verify():
  N.clean_world(False);V.C.equal(observe(),s['after'],'Only declared sea material binding');assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1.umap')==proof['map_sha256'];assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData.uasset')==proof['built_data_sha256'];assert W.graph_proof(N,U.load_asset(proof['parent']))[0]==proof['signature']
 def select(name):
  assert not s.get('water_hidden')
  path=proof['material'] if name=='Original' else s['controls'][name]['material'];c=U.find_object(None,s['component']);c.get_owner().modify();c.modify();c.set_material(0,U.load_asset(path));wanted=copy.deepcopy(s['before']);row=wanted['actors'][s['actor']]['components'][s['component']];row['materials'][0]=path;row['override_materials'][0]=path;s.update(after=wanted,selected=name);verify()
 try:
  if mode=='INSPECT':
   assert not s;N.clean_world();world=observe();V.C.equal(world,json.loads(gzip.decompress((H/'world-baseline.json.gz').read_bytes())),'Delivered AAA58 world');c=U.find_object(None,W.recipe()['component']);assert c.get_material(0).get_path_name()==proof['material'];s=dict(pid=os.getpid(),before=world,after=world,actor=c.get_owner().get_path_name(),component=c.get_path_name(),camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),selected='Original',controls=json.loads((H/'controls.json').read_text()) if (H/'controls.json').exists() else {});setattr(U,KEY,s);verify();sig,g=W.graph_proof(N,U.load_asset(proof['parent']));N.write(H/'inspection.json',g);r.update(result='WATER_EXIT_INSPECTED',signature=sig,actors=len(world['actors']))
  else:
   assert s;verify()
   if mode.startswith('PREPARE_') or mode=='RECOVER_FlatOpaque':
    name=mode.split('_',1)[1];assert name in ('FlatUnlit','FlatOpaque','UnlitWater','BlackBase','FlatNormal','OpaqueEmission','NoFog','NoDistortionPass','OpaqueUnprojected','ProbeRawDepth','ProbeColumnDepth','ProbeOpacity','ProbeEmission','AtlasOptics01','AtlasOpaque','AtlasOptics02','AtlasOptics03','AtlasOptics04','AtlasOptics05','AtlasOptics06') and name not in s['controls'];path=DEST+'/M_Exit_'+name
    if mode=='RECOVER_FlatOpaque':
     m=U.load_asset(path);assert m;N.write(out/'failed-graph.json',W.graph_proof(N,m)[1]);assert m.get_editor_property('blend_mode')==U.BlendMode.BLEND_OPAQUE
    else:
     assert not U.EditorAssetLibrary.does_asset_exist(path);m=U.EditorAssetLibrary.duplicate_asset(proof['parent'],path)
    changes={'7':'return 1;','10':'return 1;','17':'return float3(0,0,1);','23':'return float3(0,0,0);','29':'return 0;','30':'return float3(.02,.2,.2);'};settings=dict(shading_model=U.MaterialShadingModel.MSM_UNLIT)
    if name=='UnlitWater':changes={}
    if name=='BlackBase':changes={'23':'return float3(0,0,0);'};settings={}
    if name=='FlatNormal':changes={'17':'return float3(0,0,1);'};settings={}
    if name=='OpaqueEmission':changes={'7':'return 1;','30':'return float3(.02,.2,.2);'};settings={}
    if name=='NoFog':
     assert U.load_asset(proof['parent']).get_editor_property('bUseTranslucencyVertexFog')==True;changes={};settings={'bUseTranslucencyVertexFog':False}
    if name=='NoDistortionPass':changes={};settings={'refraction_method':U.RefractionMode.RM_NONE}
    if name=='OpaqueUnprojected':
     original=U.find_object(None,m.get_path_name()+':MaterialExpressionCustom_27').get_editor_property('code');changes={'7':'return 1;','27':original.replace('TextureCubeSampleLevel(Cube,CubeSampler,direction,rough*7)','TextureCubeSampleLevel(Cube,CubeSampler,R,rough*7)')};settings={}
    probe_source=None
    if name.startswith('Probe'):
     probe_source={'ProbeRawDepth':'3','ProbeColumnDepth':'19','ProbeOpacity':'22','ProbeEmission':'27'}[name];code='return saturate(E.x/5000).xxx;' if 'Depth' in name else 'return E;';changes={'7':'return 1;','30':code};settings=dict(shading_model=U.MaterialShadingModel.MSM_UNLIT,refraction_method=U.RefractionMode.RM_NONE)
    if name=='FlatOpaque':settings['blend_mode']=U.BlendMode.BLEND_OPAQUE;changes['9']='return .13;'
    if name in ('AtlasOptics01','AtlasOpaque','AtlasOptics02','AtlasOptics03','AtlasOptics04','AtlasOptics05','AtlasOptics06'):
     changes={'3':'float delta=max(Scene-Pixel,0);float ray=delta*distance(Eye,P)/max(Pixel,1);float vertical=delta*abs(Eye.z-P.z)/max(Pixel,1);float2 raw=float2(clamp(vertical,0,100000),clamp(ray,0,100000));float edge=min(min(UV.x,UV.y),min(1-UV.x,1-UV.y));float depth=max(B*B*5000,0);float cosine=max(abs(normalize(Eye-P).z),0.12);return lerp(raw,float2(depth,depth/cosine),smoothstep(0,0.02,edge));'};settings={}
    if name=='AtlasOpaque':changes['7']='return 1;'
    if name in ('AtlasOptics02','AtlasOptics03','AtlasOptics04','AtlasOptics05','AtlasOptics06'):
     changes['22']='float edge=min(min(UV.x,UV.y),min(1-UV.x,1-UV.y));float mask=smoothstep(0,0.02,edge);float depth=lerp(Raw.x,max(Bed*Bed*5000,0),mask);float extinction=max(smoothstep(1800,3200,depth),smoothstep(1800,4200,Raw.y));return lerp(A,1,extinction*mask);'
    if name in ('AtlasOptics03','AtlasOptics04','AtlasOptics05','AtlasOptics06'):changes['22']=changes['22'].replace('smoothstep(1800,4200,Raw.y)','smoothstep(800,1800,Raw.y)')
    if name in ('AtlasOptics04','AtlasOptics05','AtlasOptics06'):
     changes['3']=changes['3'].replace('smoothstep(0,0.02,edge));','smoothstep(0,0.02,edge)*smoothstep(20,150,raw.x));')
     changes['22']=changes['22'].replace('smoothstep(800,1800,Raw.y)','smoothstep(800,1800,Raw.y)*smoothstep(150,350,Raw.x)')
    if name in ('AtlasOptics05','AtlasOptics06'):
     coverage='float2 local=UV*50000+float2(-25000,-8000);float inside=1-smoothstep(.85,1.1,length((local-float2(0,16116))/float2(9000,8500)));float passage=(1-smoothstep(1200,2800,abs(local.x)))*smoothstep(-2000,1000,local.y)*(1-smoothstep(11000,14000,local.y));float coverage=max(inside,passage);'
     changes['3']=coverage+changes['3'].replace('smoothstep(0,0.02,edge)*','smoothstep(0,0.02,edge)*coverage*')
     changes['22']=coverage+changes['22'].replace('float mask=smoothstep(0,0.02,edge);','float mask=smoothstep(0,0.02,edge);').replace('smoothstep(800,1800,Raw.y)*','coverage*smoothstep(800,1800,Raw.y)*')
    if name=='AtlasOptics06':
     local_coverage=coverage.replace('float2 local=UV*50000+float2(-25000,-8000);','float2 d=P.xy-float2(234000,312000);float2 local=float2(.8*d.x-.6*d.y,.6*d.x+.8*d.y);')
     original=U.find_object(None,m.get_path_name()+':MaterialExpressionCustom_24').get_editor_property('code')
     changes['24']=local_coverage+original.replace('C*.85*volume','C*lerp(.85,.50,coverage*smoothstep(800,1800,D.y)*smoothstep(150,350,D.x))*volume')
    for key,value in settings.items():m.set_editor_property(key,value)
    for suffix,new_code in changes.items():
     changed=U.find_object(None,m.get_path_name()+':MaterialExpressionCustom_'+suffix);changed.set_editor_property('code',new_code)
     if name=='FlatOpaque':changed.set_editor_property('inputs',[])
    if probe_source:
     target=U.find_object(None,m.get_path_name()+':MaterialExpressionCustom_30');pin=U.CustomInput();pin.set_editor_property('input_name',U.Name('E'));target.set_editor_property('inputs',[pin]);assert E.connect_material_expressions(U.find_object(None,m.get_path_name()+':MaterialExpressionCustom_'+probe_source),'',target,'E')
    if name in ('AtlasOptics01','AtlasOpaque','AtlasOptics02','AtlasOptics03','AtlasOptics04','AtlasOptics05','AtlasOptics06'):
     target=U.find_object(None,m.get_path_name()+':MaterialExpressionCustom_3');inputs=list(target.get_editor_property('inputs'))
     for pin_name in ('B','UV'):
      pin=U.CustomInput();pin.set_editor_property('input_name',U.Name(pin_name));inputs.append(pin)
     target.set_editor_property('inputs',inputs)
     assert E.connect_material_expressions(U.find_object(None,m.get_path_name()+':MaterialExpressionTextureSample_1'),'R',target,'B')
     assert E.connect_material_expressions(U.find_object(None,m.get_path_name()+':MaterialExpressionCustom_18'),'',target,'UV')
    errors=list(E.recompile_material(m));assert not errors,errors;assert U.EditorAssetLibrary.save_loaded_asset(m,False);mi=U.EditorAssetLibrary.duplicate_asset(proof['material'],DEST+'/MI_Exit_'+name);E.set_material_instance_parent(mi,m);E.update_material_instance(mi);assert U.EditorAssetLibrary.save_loaded_asset(mi,False);sig,g=W.graph_proof(N,m);normalized=json.loads(json.dumps(g).replace(m.get_path_name(),proof['parent']));old=json.loads((H/'inspection.json').read_text());new_by_name={x['node']:x for x in normalized['nodes']}
    for n in old['nodes']:
     nn=copy.deepcopy(new_by_name[n['node']]);nn['properties']['code']=n['properties']['code'] if n['node'].split(':')[-1] in ['MaterialExpressionCustom_'+i for i in changes] else nn['properties'].get('code')
     if 'code' not in n['properties']:nn['properties'].pop('code',None)
     if name=='FlatOpaque' and n['node'].split(':')[-1] in ['MaterialExpressionCustom_'+i for i in changes]:
      for key in ('input_pin_names','input_nodes_in_native_order','input_source_outputs'):assert nn[key]==[];nn[key]=n[key]
     if probe_source and n['node'].endswith(':MaterialExpressionCustom_30'):
      assert nn['input_pin_names']==['E'];assert nn['input_nodes_in_native_order']==[proof['parent']+':MaterialExpressionCustom_'+probe_source]
      for key in ('input_pin_names','input_nodes_in_native_order','input_source_outputs'):nn[key]=n[key]
     if name in ('AtlasOptics01','AtlasOpaque','AtlasOptics02','AtlasOptics03','AtlasOptics04','AtlasOptics05','AtlasOptics06') and n['node'].endswith(':MaterialExpressionCustom_3'):
      assert nn['input_pin_names']==n['input_pin_names']+['B','UV']
      assert nn['input_nodes_in_native_order']==n['input_nodes_in_native_order']+[proof['parent']+':MaterialExpressionTextureSample_1',proof['parent']+':MaterialExpressionCustom_18']
      assert nn['input_source_outputs'][-2:]==[dict(node=proof['parent']+':MaterialExpressionTextureSample_1',output='R',status='NATIVE_HELPER_RETURN'),dict(node=proof['parent']+':MaterialExpressionCustom_18',output='',status='NATIVE_HELPER_RETURN')]
      for key in ('input_pin_names','input_nodes_in_native_order','input_source_outputs'):
       assert nn[key][:-2]==n[key];nn[key]=n[key]
     V.C.equal(n,nn,'Only enumerated output code differs')
    for key,value in settings.items():
     assert m.get_editor_property(key)==value
     if key in normalized['settings']:assert normalized['settings'][key]==str(value);normalized['settings'][key]=old['settings'][key]
    V.C.equal(old['settings'],normalized['settings'],'Only declared settings differ');V.C.equal(old['outputs'],normalized['outputs'],'Outputs exact');textures={}
    for n in E.get_material_expressions(m):
     if isinstance(n,(U.MaterialExpressionTextureObject,U.MaterialExpressionTextureSample)):
      texture=n.get_editor_property('texture');original=U.find_object(None,proof['parent']+':'+n.get_name()).get_editor_property('texture');assert texture==original;textures[n.get_name()]=texture.get_path_name() if texture else None
    scope='Only enumerated code/settings changed; textures preserved.'
    if name=='FlatOpaque':scope+=' Changed output-node inputs cleared.'
    elif probe_source:scope+=' Custom30 E input replaced by Custom'+probe_source+'.'
    elif name in ('AtlasOptics01','AtlasOpaque','AtlasOptics02','AtlasOptics03','AtlasOptics04','AtlasOptics05','AtlasOptics06'):scope+=' Custom3 adds bathymetry R and local UV inputs; all other connections preserved.'
    else:scope+=' All graph connections preserved.'
    s['controls'][name]=dict(material=mi.get_path_name(),parent=m.get_path_name(),signature=sig,graph=g,textures=textures,compile_errors=errors,changes=changes,settings={k:str(v) for k,v in settings.items()},scope=scope);N.write(H/'controls.json',s['controls']);verify();r.update(result='WATER_EXIT_CONTROL_SAVED',name=name,signature=sig)
   elif mode=='INSPECT_RENDER':
    m=U.load_asset(proof['parent']);values={}
    for key in ('bUseTranslucencyVertexFog','bComputeFogPerPixel','bApplyCloudFogging','bContactShadows','screen_space_reflections','blend_mode','shading_model','translucency_lighting_mode','refraction_method'):
     try:values[key]=str(m.get_editor_property(key))
     except Exception as error:values[key]=dict(unavailable=str(error))
    r.update(result='WATER_EXIT_RENDER_INSPECTED',material=values,fog_attributes=[name for name in dir(m) if 'fog' in name.lower()]);N.write(H/'render-settings.json',r)
   elif mode in ('HIDE_WATER','SHOW_WATER'):
    assert s['selected']=='Original';hidden=mode=='HIDE_WATER';c=U.find_object(None,s['component']);c.set_visibility(not hidden);s['water_hidden']=hidden;s['after']=copy.deepcopy(s['before']);row=s['after']['actors'][s['actor']]['components'][s['component']];row['visible']=not hidden;row['observable_render_eligible']=not hidden;verify();r.update(result='WATER_VISIBILITY_DIAGNOSTIC',hidden=hidden)
   elif mode.startswith('SELECT_'):select(mode.removeprefix('SELECT_'));r.update(result='WATER_EXIT_SELECTED',selected=s['selected'])
   elif mode.startswith('MOTION_'):
    key=mode.removeprefix('MOTION_').lower();s['review_config']=json.loads((H/'motion-configs.json').read_text())[key];s['review_name']=key;return runpy.run_path(str(H/'motion.py'))['start'](N,s,out,run_id,observe)
   elif mode=='VIEW_HOME':r.update(W.home_view(N,out));r['selected']=s['selected']
   elif mode.startswith('VIEW_'):
    name=mode.removeprefix('VIEW_').lower();views=dict(shore_close=dict(position=[12,236,4],target=[10,222,-1]),aerial=dict(position=[0,345,125],target=[0,165,20]),oblique=dict(position=[95,5,65],target=[0,85,0]),shallows=dict(position=[8,215,3],target=[0,201,-1]),exit=dict(position=[0,104,2.6],target=[0,-180,10]),exit_far=dict(position=[0,145,2.6],target=[0,-180,10]),arch=dict(position=[0,-28,2.6],target=[0,115,7]),inner=dict(position=[0,108,2.6],target=[0,237,3.2]),bed=dict(position=[0,92,-2],target=[0,10,-15]));p=json.loads((H.with_name('massing-v035')/'runtime-config.json').read_text());p['review_cameras_local_m']=views;r.update(N.capture_view(p,out,name));r['selected']=s['selected'];r['water_hidden']=s.get('water_hidden',False)
   elif mode=='RESTORE':
    assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);s.update(after=copy.deepcopy(s['before']),selected='Original',water_hidden=False);verify();N.clean_world();r['result']='WATER_EXIT_RESTORED'
   elif mode=='VERIFY_CONTROLS':
    assert s['selected']=='Original';N.clean_world();records={}
    for name,control in s['controls'].items():
     material=U.load_asset(control['parent']);assert W.graph_proof(N,material)[0]==control['signature'];instance=U.load_asset(control['material']);assert instance.get_editor_property('parent')==material
     for key,value in control['settings'].items():assert str(material.get_editor_property(key))==value
     control['kind']='art_candidate' if name.startswith('AtlasOptics') else 'diagnostic_control'
     scope='Only enumerated code/settings changed; textures preserved.'
     if name=='FlatOpaque':scope+=' Changed output-node inputs cleared.'
     elif name.startswith('Probe'):
      source={'ProbeRawDepth':'3','ProbeColumnDepth':'19','ProbeOpacity':'22','ProbeEmission':'27'}[name];control['probe_source']=source;scope+=' Custom30 E input replaced by Custom'+source+'.'
     elif name.startswith('Atlas'):scope+=' Custom3 adds bathymetry R and local UV inputs; all other connections preserved.'
     else:scope+=' All graph connections preserved.'
     control['scope']=scope
     for path in (control['parent'],control['material']):
      relative=path.split('.')[0].removeprefix('/Game/')+'.uasset';records[relative]=N.sha(content/relative)
    N.write(H/'controls.json',s['controls']);r.update(result='WATER_EXIT_CONTROLS_VERIFIED_UNASSIGNED',controls=len(s['controls']),packages=records,original_world_exact=True);N.write(H/'controls-verified.json',r)
   elif mode=='CLOSE':
    assert s['selected']=='Original';verify();N.clean_world();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);r['result']='WATER_EXIT_CLOSED';N.write(out/'result.json',r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
   else:raise ValueError(mode)
  N.write(out/'result.json',r);return json.dumps(r)
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
