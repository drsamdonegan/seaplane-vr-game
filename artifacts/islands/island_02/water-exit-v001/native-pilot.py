"""Isolated NI-V57-EXIT-01 diagnosis against delivered Exterior04Live."""
from pathlib import Path
import json,gzip,copy,os,traceback,runpy
H=Path(__file__).parent;KEY='_island02_water_exit1';DEST='/Game/SeaplaneVR/Islands/Island02/WaterExit_V1Trial'
def main(N,mode,run_id):
 U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);observe=lambda:O.observe(U,V);s=getattr(U,KEY,None);proof=json.loads((H/'baseline.json').read_text())['saved'];content=N.ROOT/'unreal/SeaplaneVR/Content'
 assert sum(json.loads(p.read_text(encoding='utf-8-sig'))['pid']==os.getpid() for p in (N.ROOT/'gates/mcp').glob('aaa59-water-exit-native-*/editor-process.json'))==1
 if mode in ('MOTION_STATUS','MOTION_CANCEL'):
  assert s and s['motion']['run_id']==run_id
  if mode.endswith('CANCEL') and s['motion']['active']:s['motion']['finish']('Explicit cancellation')
  return json.dumps(s['motion']['record'])
 assert not s or not s.get('motion',{}).get('active')
 out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',pid=os.getpid(),mode=mode,whole_goal_accepted=False)
 def verify():
  N.clean_world(False);V.C.equal(observe(),s['after'],'Only declared sea material binding');assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1.umap')==proof['map_sha256'];assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData.uasset')==proof['built_data_sha256'];assert W.graph_proof(N,U.load_asset(proof['parent']))[0]==proof['signature']
 def select(name):
  path=proof['material'] if name=='Original' else s['controls'][name]['material'];c=U.find_object(None,s['component']);c.get_owner().modify();c.modify();c.set_material(0,U.load_asset(path));wanted=copy.deepcopy(s['before']);row=wanted['actors'][s['actor']]['components'][s['component']];row['materials'][0]=path;row['override_materials'][0]=path;s.update(after=wanted,selected=name);verify()
 try:
  if mode=='INSPECT':
   assert not s;N.clean_world();world=observe();V.C.equal(world,json.loads(gzip.decompress((H/'world-baseline.json.gz').read_bytes())),'Delivered AAA58 world');c=U.find_object(None,W.recipe()['component']);assert c.get_material(0).get_path_name()==proof['material'];s=dict(pid=os.getpid(),before=world,after=world,actor=c.get_owner().get_path_name(),component=c.get_path_name(),camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),selected='Original',controls=json.loads((H/'controls.json').read_text()) if (H/'controls.json').exists() else {});setattr(U,KEY,s);verify();sig,g=W.graph_proof(N,U.load_asset(proof['parent']));N.write(H/'inspection.json',g);r.update(result='WATER_EXIT_INSPECTED',signature=sig,actors=len(world['actors']))
  else:
   assert s;verify()
   if mode.startswith('PREPARE_'):
    name=mode.removeprefix('PREPARE_');assert name in ('InteriorOff','Unprojected','ColumnOptics','EngineOff','RefractionOff','OpaqueOptics','DepthConstant','ExteriorOff','RawDepthConstant','EmissionFlat') and name not in s['controls'];path=DEST+'/M_Exit_'+name;assert not U.EditorAssetLibrary.does_asset_exist(path);m=U.EditorAssetLibrary.duplicate_asset(proof['parent'],path);changed_node='MaterialExpressionCustom_'+{'ColumnOptics':'19','DepthConstant':'19','RawDepthConstant':'3','EngineOff':'29','RefractionOff':'10','OpaqueOptics':'7','ExteriorOff':'30','EmissionFlat':'30'}.get(name,'27');node=U.find_object(None,m.get_path_name()+':'+changed_node);code=node.get_editor_property('code')
    if name=='ColumnOptics':
     needle='float2 stable=float2(min(Old.x,depth),Old.y);';assert code.count(needle)==1;new_code=code.replace(needle,'float2 stable=float2(min(Old.x,depth),min(Old.y,depth/cosine));')
    elif name=='EngineOff':new_code='return 0;'
    elif name=='EmissionFlat':new_code='return float3(.02,.2,.2);'
    elif name in ('DepthConstant','RawDepthConstant'):new_code='return float2(700,2500);'
    elif name in ('RefractionOff','OpaqueOptics'):new_code='return 1;'
    else:new_code='return E;' if name in ('InteriorOff','ExteriorOff') else code.replace('TextureCubeSampleLevel(Cube,CubeSampler,direction,rough*7)','TextureCubeSampleLevel(Cube,CubeSampler,R,rough*7)')
    assert new_code!=code;node.set_editor_property('code',new_code);errors=list(E.recompile_material(m));assert not errors,errors;assert U.EditorAssetLibrary.save_loaded_asset(m,False);mi=U.EditorAssetLibrary.duplicate_asset(proof['material'],DEST+'/MI_Exit_'+name);E.set_material_instance_parent(mi,m);E.update_material_instance(mi);assert U.EditorAssetLibrary.save_loaded_asset(mi,False);sig,g=W.graph_proof(N,m);normalized=json.loads(json.dumps(g).replace(m.get_path_name(),proof['parent']));old=json.loads((H/'inspection.json').read_text());new_by_name={x['node']:x for x in normalized['nodes']}
    for n in old['nodes']:
     nn=copy.deepcopy(new_by_name[n['node']]);nn['properties']['code']=n['properties']['code'] if n['node'].endswith(':'+changed_node) else nn['properties'].get('code')
     if 'code' not in n['properties']:nn['properties'].pop('code',None)
     V.C.equal(n,nn,'Only '+changed_node+' code differs')
    V.C.equal(old['settings'],normalized['settings'],'Settings exact');V.C.equal(old['outputs'],normalized['outputs'],'Outputs exact');textures={}
    for n in E.get_material_expressions(m):
     if isinstance(n,(U.MaterialExpressionTextureObject,U.MaterialExpressionTextureSample)):
      texture=n.get_editor_property('texture');original=U.find_object(None,proof['parent']+':'+n.get_name()).get_editor_property('texture');assert texture==original;textures[n.get_name()]=texture.get_path_name() if texture else None
    s['controls'][name]=dict(material=mi.get_path_name(),parent=m.get_path_name(),signature=sig,graph=g,textures=textures,compile_errors=errors,scope='Only '+changed_node+' code changed; exterior nodes and textures preserved');N.write(H/'controls.json',s['controls']);verify();r.update(result='WATER_EXIT_CONTROL_SAVED',name=name,signature=sig)
   elif mode=='INSPECT_RENDER':
    m=U.load_asset(proof['parent']);values={}
    for key in ('apply_fogging','compute_fog_per_pixel','enable_cloud_fogging','screen_space_reflections','blend_mode','shading_model','translucency_lighting_mode','refraction_method'):
     try:values[key]=str(m.get_editor_property(key))
     except Exception as error:values[key]=dict(unavailable=str(error))
    r.update(result='WATER_EXIT_RENDER_INSPECTED',material=values);N.write(H/'render-settings.json',r)
   elif mode.startswith('SELECT_'):select(mode.removeprefix('SELECT_'));r.update(result='WATER_EXIT_SELECTED',selected=s['selected'])
   elif mode.startswith('MOTION_'):
    key=mode.removeprefix('MOTION_').lower();s['review_config']=json.loads((H/'motion-configs.json').read_text())[key];s['review_name']=key;return runpy.run_path(str(H/'motion.py'))['start'](N,s,out,run_id,observe)
   elif mode=='VIEW_HOME':r.update(W.home_view(N,out));r['selected']=s['selected']
   elif mode.startswith('VIEW_'):
    name=mode.removeprefix('VIEW_').lower();views=dict(exit=dict(position=[0,104,2.6],target=[0,-180,10]),exit_far=dict(position=[0,145,2.6],target=[0,-180,10]),arch=dict(position=[0,-28,2.6],target=[0,115,7]),inner=dict(position=[0,108,2.6],target=[0,237,3.2]));p=json.loads((H.with_name('massing-v035')/'runtime-config.json').read_text());p['review_cameras_local_m']=views;r.update(N.capture_view(p,out,name));r['selected']=s['selected']
   elif mode=='RESTORE':
    assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);s.update(after=copy.deepcopy(s['before']),selected='Original');verify();N.clean_world();r['result']='WATER_EXIT_RESTORED'
   elif mode=='VERIFY_CONTROLS':
    assert s['selected']=='Original';N.clean_world();records={}
    for name,control in s['controls'].items():
     material=U.load_asset(control['parent']);assert W.graph_proof(N,material)[0]==control['signature'];instance=U.load_asset(control['material']);assert instance.get_editor_property('parent')==material
     for path in (control['parent'],control['material']):
      relative=path.split('.')[0].removeprefix('/Game/')+'.uasset';records[relative]=N.sha(content/relative)
    r.update(result='WATER_EXIT_CONTROLS_VERIFIED_UNASSIGNED',controls=len(s['controls']),packages=records,original_world_exact=True);N.write(H/'controls-verified.json',r)
   elif mode=='CLOSE':
    assert s['selected']=='Original';verify();N.clean_world();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);r['result']='WATER_EXIT_CLOSED';N.write(out/'result.json',r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
   else:raise ValueError(mode)
  N.write(out/'result.json',r);return json.dumps(r)
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
