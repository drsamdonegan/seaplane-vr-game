"""Isolated water-band controls. Main map is never saved by this diagnostic helper."""
from pathlib import Path
import json,gzip,copy,os,traceback,runpy
H=Path(__file__).parent;KEY='_island02_water_band1';DEST='/Game/SeaplaneVR/Islands/Island02/WaterBand_V1Trial'
def main(N,mode,run_id):
 U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);observe=lambda:O.observe(U,V);s=getattr(U,KEY,None);proof=json.loads((H/'baseline.json').read_text())['saved'];content=N.ROOT/'unreal/SeaplaneVR/Content'
 assert sum(json.loads(p.read_text(encoding='utf-8-sig'))['pid']==os.getpid() for p in (N.ROOT/'gates/mcp').glob('aaa57-water-band-native-*/editor-process.json'))==1
 if mode in ('MOTION_STATUS','MOTION_CANCEL'):
  assert s and s['motion']['run_id']==run_id
  if mode.endswith('CANCEL') and s['motion']['active']:s['motion']['finish']('Explicit cancellation')
  return json.dumps(s['motion']['record'])
 assert not s or not s.get('motion',{}).get('active')
 out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',pid=os.getpid(),mode=mode,whole_goal_accepted=False)
 def verify():
  N.clean_world(False);wanted=copy.deepcopy(s['after'])
  if s.get('capture_actor'):wanted['actors'][s['capture_actor']]=s['capture_world']
  V.C.equal(observe(),wanted,'Only declared water binding and temporary capture');assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1.umap')==proof['map_sha256'];assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData.uasset')==proof['built_data_sha256'];assert W.graph_proof(N,U.load_asset(proof['parent']))[0]==proof['signature']
 def select(name):
  path=s['material'] if name=='Original' else s['controls'][name]['material'];c=U.find_object(None,s['component']);c.get_owner().modify();c.modify();c.set_material(0,U.load_asset(path));wanted=copy.deepcopy(s['before']);row=wanted['actors'][s['actor']]['components'][s['component']];row['materials'][0]=path;row['override_materials'][0]=path;s.update(after=wanted,selected=name);verify()
 try:
  if mode=='INSPECT':
   assert not s;N.clean_world();world=observe();V.C.equal(world,json.loads(gzip.decompress((H/'world-baseline.json.gz').read_bytes())),'AAA55 current scene');c=U.find_object(None,W.recipe()['component']);mi=c.get_material(0);assert mi.get_path_name()==proof['material'];m=mi.get_editor_property('parent');sig,g=W.graph_proof(N,m);assert sig==proof['signature'];s=dict(pid=os.getpid(),before=world,after=world,actor=c.get_owner().get_path_name(),component=c.get_path_name(),material=mi.get_path_name(),camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),selected='Original',controls=json.loads((H/'controls.json').read_text()) if (H/'controls.json').exists() else {});setattr(U,KEY,s);verify();N.write(H/'inspection.json',g);r.update(result='WATER_BAND_INSPECTED',actors=len(world['actors']),signature=sig)
  else:
   assert s
   if mode=='RECOVER_PARTIAL':
    assert s['selected']=='Original' and 'Exterior' not in s['controls'];asset=U.find_object(None,DEST+'/M_Band_Exterior.M_Band_Exterior');assert asset;assert not (content/'SeaplaneVR/Islands/Island02/WaterBand_V1Trial/M_Band_Exterior.uasset').exists();N.write(H/'incomplete-exterior-inspected.json',W.graph_proof(N,asset)[1]);assert U.EditorAssetLibrary.delete_loaded_asset(asset);verify();r['result']='INCOMPLETE_UNASSIGNED_PROTOTYPE_REMOVED';N.write(out/'result.json',r);return json.dumps(r)
   verify()
   if mode.startswith('CAP_'):r.update(runpy.run_path(str(H/'exterior.py'))['capture'](N,s,mode,H,DEST,observe));verify()
   elif mode.startswith('PREPARE_'):
    name=mode.removeprefix('PREPARE_');assert name in ('Frozen','FoamOff','ColumnNormals','NoRefraction','NoEngineSpecular','Exterior','Exterior02','Exterior03','Exterior03Live','Exterior04Live') and name not in s['controls'];path=DEST+'/M_Band_'+name;assert not U.EditorAssetLibrary.does_asset_exist(path);m=U.EditorAssetLibrary.duplicate_asset(proof['parent'],path);sig,g=W.graph_proof(N,m);times={n['node'] for n in g['nodes'] if n['class']=='MaterialExpressionTime'};constant=E.create_material_expression(m,U.MaterialExpressionConstant);constant.set_editor_property('r',42);bindings=[]
    for row in g['nodes']:
     for pin,src in zip(row['input_pin_names'],row['input_nodes_in_native_order']):
      if src in times and not name.endswith('Live'):assert E.connect_material_expressions(constant,'',U.find_object(None,row['node']),pin);bindings.append([row['node'],pin])
    assert len(bindings)==(0 if name.endswith('Live') else 7)
    node=lambda i:U.find_object(None,m.get_path_name()+':MaterialExpressionCustom_'+str(i))
    if name=='FoamOff':
     n=node(6);code=n.get_editor_property('code');n.set_editor_property('code','float local=1-smoothstep(24000,32000,length(P.xy-float2(243669.6,324892.8)));if(local>=1)return 0;\n'+code)
    elif name=='ColumnNormals':
     n=E.create_material_expression(m,U.MaterialExpressionCustom);n.set_editor_property('description','Diagnostic atlas column for normals only');n.set_editor_property('output_type',U.CustomMaterialOutputType.CMOT_FLOAT2);inputs=[]
     for pin in ('Raw','UV','Bed'):
      ci=U.CustomInput();ci.set_editor_property('input_name',pin);inputs.append(ci)
     n.set_editor_property('inputs',inputs);n.set_editor_property('code','float edge=min(min(UV.x,UV.y),min(1-UV.x,1-UV.y));float mask=smoothstep(0,.02,edge);return lerp(Raw,float2(max(Bed*Bed*5000,0),Raw.y),mask);');assert E.connect_material_expressions(node(3),'',n,'Raw');assert E.connect_material_expressions(node(18),'',n,'UV');bed=U.find_object(None,m.get_path_name()+':MaterialExpressionTextureSample_1');assert E.connect_material_expressions(bed,'R',n,'Bed')
     for i in (14,17):assert E.connect_material_expressions(n,'',node(i),'D')
    elif name=='NoRefraction':node(10).set_editor_property('code','return 1;')
    elif name=='NoEngineSpecular':node(26).set_editor_property('code','return 0;')
    elif name.startswith('Exterior'):r['exterior_nodes']=runpy.run_path(str(H/'exterior.py'))['material'](N,m,H,4 if name.startswith('Exterior04') else 3 if name.startswith('Exterior03') else 2 if name=='Exterior02' else 1)
    errors=list(E.recompile_material(m));assert not errors,errors;assert U.EditorAssetLibrary.save_loaded_asset(m,False);mi=U.EditorAssetLibrary.duplicate_asset(s['material'],DEST+'/MI_Band_'+name);E.set_material_instance_parent(mi,m);E.update_material_instance(mi);assert U.EditorAssetLibrary.save_loaded_asset(mi,False);sig,after=W.graph_proof(N,m);textures={n.get_name():n.get_editor_property('texture').get_path_name() for n in E.get_material_expressions(m) if isinstance(n,U.MaterialExpressionTextureObject) and n.get_editor_property('texture')};s['controls'][name]=dict(material=mi.get_path_name(),parent=m.get_path_name(),signature=sig,graph=after,fixed_time_seconds=42,fixed_bindings=bindings,texture_objects=textures,compile_errors=errors);N.write(H/'controls.json',s['controls']);verify();r.update(result='WATER_BAND_CONTROL_SAVED',name=name,material=mi.get_path_name())
   elif mode.startswith('MOTION_'):
    key=mode.removeprefix('MOTION_').lower();s['review_config']=json.loads((H/'motion-configs.json').read_text())[key];s['review_name']=key;return runpy.run_path(str(H/'motion.py'))['start'](N,s,out,run_id,observe)
   elif mode.startswith('SELECT_'):select(mode.removeprefix('SELECT_'));r.update(result='WATER_BAND_SELECTED',selected=s['selected'])
   elif mode=='SCOPE_LIVE04':
    candidate=s['controls']['Exterior04Live'];m=U.load_asset(candidate['parent']);sig,new=W.graph_proof(N,m);old=W.graph_proof(N,U.load_asset(proof['parent']))[1];normalized=json.loads(json.dumps(new).replace(candidate['parent'],proof['parent']));byname={n['node']:n for n in normalized['nodes']}
    for n in old['nodes']:V.C.equal(n,byname[n['node']],'All enumerated original node fields exact')
    V.C.equal(old['settings'],normalized['settings'],'Material settings exact')
    for k,v in old['outputs'].items():
     if k not in ('MP_SPECULAR','MP_EMISSIVE_COLOR'):V.C.equal(v,normalized['outputs'][k],'Original material output exact '+k)
    original=U.load_asset(s['material']);mi=U.load_asset(candidate['material']);P=N.module('probe_production_water')
    for kind in ('scalar','vector','texture'):
     for name in getattr(E,'get_'+kind+'_parameter_names')(original):V.C.equal(P.encode(getattr(E,'get_material_instance_'+kind+'_parameter_value')(original,name)),P.encode(getattr(E,'get_material_instance_'+kind+'_parameter_value')(mi,name)),'Instance parameter '+str(name))
    for n in E.get_material_expressions(U.load_asset(proof['parent'])):
     if isinstance(n,(U.MaterialExpressionTextureObject,U.MaterialExpressionTextureSample)):
      a=n.get_editor_property('texture');b=U.find_object(None,m.get_path_name()+':'+n.get_name()).get_editor_property('texture');assert a==b
    for key in ('Exterior03Live','Exterior04Live'):
     s['controls'][key]['fixed_time_seconds']=None;assert s['controls'][key]['fixed_bindings']==[]
    N.write(H/'controls.json',s['controls']);r.update(result='LIVE04_ENUMERATED_SCOPE_PASS',signature=sig,original_nodes_exact=len(old['nodes']),new_nodes=len(new['nodes'])-len(old['nodes']),original_texture_objects_and_parameters_exact=True,only_output_changes=['MP_SPECULAR','MP_EMISSIVE_COLOR'],scope='Enumerated graph proof plus explicit original texture pointers and instance parameter values; not an exhaustive hidden-engine-property audit',material=candidate['material'],source_cycles=0,exterior_candidates=4);N.write(H/'live04-scope.json',r)
   elif mode=='TRACE_COAST':
    probe=N.module('probe_journey_spawn');layout=json.loads((H.with_name('massing-v035')/'runtime-config.json').read_text());rows=[]
    for x in (-100,-70,-45,0,45,70,100):
     for z in (1,10,20,40,60):
      a=N.local_world(layout,[x,-120,z]);b=N.local_world(layout,[x,150,z]);hit=probe.hit_record(U,U.SystemLibrary.line_trace_single_by_profile(ed.get_editor_world(),a,b,U.Name('PhysicsActor'),True,[],U.DrawDebugTrace.NONE,False));rows.append(dict(x=x,z=z,hit=hit))
    N.write(H/'coast-traces.json',rows);r.update(result='COAST_TRACED',samples=len(rows))
   elif mode.startswith('VIEW_'):
    name=mode.removeprefix('VIEW_').lower();views=dict(outer=dict(position=[-70,-75,10],target=[-40,38,0]),arch=dict(position=[0,-28,2.6],target=[0,115,7]),inner=dict(position=[0,108,2.6],target=[0,237,3.2]),aerial=dict(position=[0,345,125],target=[0,165,20]));p=json.loads((H.with_name('massing-v035')/'runtime-config.json').read_text());p['review_cameras_local_m']=views;r.update(N.capture_view(p,out,name));r['selected']=s['selected']
   elif mode=='RESTORE':
    assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);s.update(after=copy.deepcopy(s['before']),selected='Original');verify();N.clean_world();r['result']='WATER_BAND_RESTORED'
   elif mode=='CLOSE':
    assert s['selected']=='Original';verify();N.clean_world();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);r['result']='WATER_BAND_CLOSED';N.write(out/'result.json',r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
   else:raise ValueError(mode)
  N.write(out/'result.json',r);return json.dumps(r)
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
