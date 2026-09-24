"""Serial diagnostic material/visibility comparisons; never save the production map."""
from pathlib import Path
import json,gzip,re,copy,os,math,traceback,runpy
H=Path(__file__).parent;P=H.with_name('arch-delivery-v001');Q=H.with_name('water-normal-diagnosis-v001');KEY='_island02_arch_transmission1'
DEST='/Game/SeaplaneVR/Islands/Island02/ArchTransmission_V1Trial'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def norm(v):return json.loads(re.sub(r'0x[0-9A-Fa-f]+','ADDR',json.dumps(v)))
def main(N,mode,run_id):
 U=N.U;V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');W=N.module('new_island_water_native');E=U.MaterialEditingLibrary
 ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);observe=lambda:norm(O.observe(U,V));s=getattr(U,KEY,None)
 assert os.getpid() in {read(p)['pid'] for p in (N.ROOT/'gates/mcp').glob('aaa172-arch-transmission-native-*/editor-process.json')}
 for group in ('COST','MOTION'):
  if mode in (group+'_STATUS',group+'_CANCEL'):
   task=s[group.lower()];assert task['run_id']==run_id
   if mode.endswith('_CANCEL') and task['active']:task['finish']('Explicit cancellation')
   return json.dumps(task['record'])
  assert not s or not s.get(group.lower(),{}).get('active')
 out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',mode=mode,pid=os.getpid(),whole_goal_accepted=False)
 saved=read(P/'production-manifest.json');original=read(Q/'WaterFacet01.json');cases=read(H/'cases.json')
 def verify():
  N.clean_world(False);V.C.equal(observe(),s['after'],'Only declared diagnostic world changes')
  for file,key in [('L_IslandJourney_V1.umap','map_sha256'),('L_IslandJourney_V1_BuiltData.uasset','built_data_sha256')]:assert N.sha(N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps'/file)==saved[key]
  for p,d in saved['packages'].items():assert N.sha(N.ROOT/p)==d,p
 def restore():
  assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);s.update(after=copy.deepcopy(s['before']),selected='Original');N.clean_world()
 try:
  if mode=='OPEN':
   assert not s;N.clean_world();actual=observe();V.C.equal(actual,norm(json.loads(gzip.decompress((P/'production-world.json.gz').read_bytes()))),'Fresh canonical625world')
   targets={}
   for key,label in [('water','GEN_Sea'),('deep','GEN_DeepOcean'),('apron','Island02_EntranceApron01')]:
    a=next(a for a in actual['actors'].values() if a['label']==label);cp=next(k for k,c in a['components'].items() if c.get('mesh'));targets[key]=cp;assert a['components'][cp]['visible']
   c=U.find_object(None,targets['water']);mi=c.get_material(0);assert mi.get_path_name()==saved['water'];sig,graph=W.graph_proof(N,mi.get_editor_property('parent'));assert sig==saved['water_graph_signature'];V.C.equal(graph,original['graph'],'Current WaterFacet graph')
   s=dict(pid=os.getpid(),before=actual,after=copy.deepcopy(actual),camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),targets=targets,component=targets['water'],selected='Original');setattr(U,KEY,s)
   mat=mi.get_editor_property('parent');bindings={};textures={};flags={}
   for node in E.get_material_expressions(mat):
    if node.get_class().get_name().startswith(('MaterialExpressionTextureObject','MaterialExpressionTextureSample')):
     t=node.get_editor_property('texture');bindings[node.get_name()]=t.get_path_name() if t else None
     if t and t.get_class().get_name()=='TextureCube':
      row=dict(path=t.get_path_name(),properties={})
      for prop in ('srgb','compression_settings','mip_gen_settings','filter','lod_bias','lod_group','never_stream'):
       try:row['properties'][prop]=str(t.get_editor_property(prop))
       except Exception as exc:row['properties'][prop]=str(exc)
      try:row['import_files']=list(t.get_editor_property('asset_import_data').extract_filenames())
      except Exception as exc:row['import_files_error']=str(exc)
      textures[node.get_name()]=row
   V.C.equal(bindings,original['texture_bindings'],'All current explicit texture bindings')
   for prop in ('screen_space_reflections','use_hq_forward_reflections','use_planar_forward_reflections'):
    flags[prop]=str(mat.get_editor_property(prop))
   r.update(result='CURRENT_SHORE_EDGE_DIAGNOSTIC_OPENED',targets=targets,signature=sig,actors=len(actual['actors']),texture_bindings=bindings,cubes=textures,reflection_flags=flags);N.write(H/('native-inspection-'+str(os.getpid())+'.json'),r)
  else:
   assert s and s['pid']==os.getpid();verify()
   if mode=='COST':
    assert s['selected']=='Original';return runpy.run_path(str(H/'cost.py'))['start'](N,s,out,run_id,observe)
   elif mode=='MOTION_START':
    assert s['selected']=='CoherentVolume01';s['motion_kind']='arch';return runpy.run_path(str(H/'motion.py'))['start'](N,s,out,run_id,observe)
   elif mode.startswith('PREPARE_'):
    name=mode.removeprefix('PREPARE_');assert name in cases;assert s['selected']=='Original';assert not (H/(name+'.json')).exists();assert not U.EditorAssetLibrary.does_asset_exist(DEST+'/M_'+name)
    mat=U.EditorAssetLibrary.duplicate_asset(original['parent'],DEST+'/M_'+name);assert mat
    nodes={n.get_name():n for n in E.get_material_expressions(mat)}
    changes=cases[name]['changes']
    expected=json.loads(json.dumps(original['graph']).replace(original['parent'],mat.get_path_name()))
    for key,code in changes.items():
     nodes[key].set_editor_property('code',code)
     for row in expected['nodes']:
      if row['node']==nodes[key].get_path_name():row['properties']['code']=code
    for link in cases[name].get('new_inputs',[]):
     target=nodes[link['target']];source=nodes[link['source']];inputs=list(target.get_editor_property('inputs'));entry=U.CustomInput();entry.set_editor_property('input_name',U.Name(link['pin']));inputs.append(entry);target.set_editor_property('inputs',inputs)
     assert E.connect_material_expressions(source,link['output'],target,link['pin'])
     row=next(row for row in expected['nodes'] if row['node']==target.get_path_name());row['input_pin_names'].append(link['pin']);row['input_nodes_in_native_order'].append(source.get_path_name());row['input_source_outputs'].append(dict(node=source.get_path_name(),output=link['output'],status='NATIVE_HELPER_RETURN'))
    sig,graph=W.graph_proof(N,mat);V.C.equal(graph,expected,'Only named custom expressions and declared inputs change')
    bindings={}
    for key,n in nodes.items():
     if n.get_class().get_name().startswith(('MaterialExpressionTextureObject','MaterialExpressionTextureSample')):
      t=n.get_editor_property('texture');bindings[key]=t.get_path_name() if t else None
    V.C.equal(bindings,original['texture_bindings'],'All11explicit texture fields')
    errors=list(E.recompile_material(mat));assert not errors,errors;assert U.EditorAssetLibrary.save_loaded_asset(mat,False)
    mi=U.EditorAssetLibrary.duplicate_asset(original['material'],DEST+'/MI_'+name);assert mi;E.set_material_instance_parent(mi,mat);E.update_material_instance(mi);assert U.EditorAssetLibrary.save_loaded_asset(mi,False)
    params={key:[v.export_text() for v in mi.get_editor_property(key)] for key in ('scalar_parameter_values','vector_parameter_values','texture_parameter_values')};V.C.equal(params,original['instance_parameters'],'Instance values unchanged')
    files={}
    for a in (mat,mi):
     p=N.ROOT/'unreal/SeaplaneVR/Content'/(a.get_path_name().split('.')[0][6:]+'.uasset');files[p.relative_to(N.ROOT).as_posix()]=N.sha(p)
    record=dict(result='DIAGNOSTIC_MATERIAL_SAVED_UNASSIGNED',material=mi.get_path_name(),parent=mat.get_path_name(),signature=sig,graph=graph,changes=changes,compile_errors=errors,texture_bindings=bindings,instance_parameters=params,packages=files,production_accepted=False,scope=cases[name]['scope'],new_inputs=cases[name].get('new_inputs',[]))
    N.write(H/(name+'.json'),record);r.update({k:v for k,v in record.items() if k not in ('graph','texture_bindings','instance_parameters')})
   elif mode.startswith('SELECT_'):
    name=mode.removeprefix('SELECT_');assert s['selected']=='Original';assert name in cases
    if name in ('WaterHidden','ApronHidden'):
     for cp in [s['targets'][key] for key in (('water','deep') if name=='WaterHidden' else ('apron',))]:
      c=U.find_object(None,cp);c.set_visibility(False,False);row=s['after']['actors'][c.get_owner().get_path_name()]['components'][cp];row['visible']=False;row['observable_render_eligible']=False
    else:
     q=read(H/(name+'.json'));mat=U.load_asset(q['material']);assert W.graph_proof(N,U.load_asset(q['parent']))[0]==q['signature']
     for p,d in q['packages'].items():assert N.sha(N.ROOT/p)==d
     V.C.equal(W.graph_proof(N,U.load_asset(q['parent']))[1],q['graph'],'Fresh complete candidate graph')
     loaded=U.load_asset(q['parent']);bn={}
     for node in E.get_material_expressions(loaded):
      if node.get_class().get_name().startswith(('MaterialExpressionTextureObject','MaterialExpressionTextureSample')):
       tex=node.get_editor_property('texture');bn[node.get_name()]=tex.get_path_name() if tex else None
     V.C.equal(bn,q['texture_bindings'],'Fresh explicit texture fields')
     for key,value in q['instance_parameters'].items():V.C.equal([v.export_text() for v in mat.get_editor_property(key)],value,'Fresh instance '+key)
     source=U.load_asset(original['parent']);candidate_flags={}
     for prop in ('screen_space_reflections','use_hq_forward_reflections','use_planar_forward_reflections'):
      assert loaded.get_editor_property(prop)==source.get_editor_property(prop);candidate_flags[prop]=str(loaded.get_editor_property(prop))
     source_nodes={n.get_name():n for n in E.get_material_expressions(source)}
     for node in E.get_material_expressions(loaded):
      if node.get_class().get_name()=='MaterialExpressionTransform':
       for prop in ('transform_source_type','transform_type'):assert node.get_editor_property(prop)==source_nodes[node.get_name()].get_editor_property(prop)
     N.write(out/'fresh-candidate.json',dict(result='FRESH_GRAPH_TEXTURES_PARAMETERS_TRANSFORMS_FLAGS_EXACT',signature=q['signature'],texture_bindings=bn,flags=candidate_flags,packages=q['packages']))
     c=U.find_object(None,s['targets']['water']);c.set_material(0,mat);row=s['after']['actors'][c.get_owner().get_path_name()]['components'][c.get_path_name()];row['materials'][0]=mat.get_path_name();row['override_materials'][0]=mat.get_path_name()
    s['selected']=name;r.update(result='DIAGNOSTIC_SELECTED',selected=name)
   elif mode=='RESTORE':restore();r['result']='CANONICAL_RELOADED'
   elif mode.startswith('POSE_'):
    cfg=read(H.with_name('massing-v035')/'runtime-config.json');v=read(H/'views.json')[mode.removeprefix('POSE_').lower()];pos=N.local_world(cfg,v['position']);d=N.local_world(cfg,v['target'])-pos;rot=U.Rotator(pitch=math.degrees(math.atan2(d.z,math.hypot(d.x,d.y))),yaw=math.degrees(math.atan2(d.y,d.x)),roll=0);ed.set_level_viewport_camera_info(pos,rot);level.editor_set_game_view(True);level.editor_invalidate_viewports();r.update(result='POSE_SET_NO_CAPTURE',camera_cm=N.xyz(pos),rotation_deg=[rot.pitch,rot.yaw,rot.roll],selected=s['selected'])
   elif mode=='CLOSE':
    restore();verify();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);r['result']='SHORE_EDGE_CANONICAL_RESTORED_CLOSED';N.write(out/'result.json',r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
   else:raise ValueError(mode)
  verify();N.write(out/'result.json',r);return json.dumps(r)
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
