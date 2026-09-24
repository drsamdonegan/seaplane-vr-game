"""Current-world reference review; all native operations serial through official MCP."""
from pathlib import Path
import json,gzip,os,traceback,copy,runpy
H=Path(__file__).parent;P=H.with_name('grass-coverage-v001');KEY='_island02_look_integration1'
def main(N,mode,run_id):
 U=N.U;V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');W=N.module('new_island_water_native');R=N.module('probe_production_water');E=U.MaterialEditingLibrary
 ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);s=getattr(U,KEY,None);observe=lambda:O.observe(U,V);saved=json.loads((P/'saved-manifest.json').read_text());content=N.ROOT/'unreal/SeaplaneVR/Content';dest='/Game/SeaplaneVR/Islands/Island02/LookIntegration_V1Trial'
 if mode in ('MOTION_STATUS','MOTION_CANCEL'):
  assert s and s.get('motion',{}).get('run_id')==run_id
  if mode.endswith('CANCEL') and s['motion']['active']:s['motion']['finish']('Explicit cancellation')
  return json.dumps(s['motion']['record'])
 assert not s or not s.get('motion',{}).get('active');out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',pid=os.getpid(),mode=mode,whole_goal_accepted=False)
 def verify():
  assert s and s['pid']==os.getpid();N.clean_world(False);expected=copy.deepcopy(s.get('after',s['before']))
  if s.get('capture_actor'):expected['actors'][s['capture_actor']]=s['capture_world']
  V.C.equal(observe(),expected,'Current GrassCoverage01 world plus explicitly selected local material');assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1.umap')==s.get('saved_map_sha',saved['map_sha256']);assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData.uasset')==saved['built_data_sha256']
 try:
  if mode=='LOAD_SAVED':
   assert not s;N.clean_world();proof=json.loads((H/'saved-candidate.json').read_text());world=observe();V.C.equal(world,json.loads(gzip.decompress((H/'world-candidate.json.gz').read_bytes())),'Fresh saved look integration world');s=dict(pid=os.getpid(),before=json.loads(gzip.decompress((H/'world-before.json.gz').read_bytes())),after=world,camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),saved=True,saved_map_sha=proof['map_sha256'],leaves_selected=True,leaf_palette=True,leaf_response=json.loads((H/'leaf-palette-prepared.json').read_text())['materials'],water=json.loads((H/'reflection.json').read_text()));setattr(U,KEY,s);verify();r.update(runpy.run_path(str(H/'scope-proof.py'))['verify'](N,s,H))
   for path,digest in proof['new_packages'].items():assert N.sha(content/path)==digest,path
   r.update(proof,result='LOOK_INTEGRATION_FRESH_EDITOR_VERIFIED',pid=os.getpid(),save_pid=proof['pid']);N.write(H/'saved-manifest.json',r)
  elif mode=='INSPECT':
   assert not s;N.clean_world();world=observe();V.C.equal(world,json.loads(gzip.decompress((P/'world-candidate.json.gz').read_bytes())),'Current saved scene before look integration');s=dict(pid=os.getpid(),before=world,camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view());setattr(U,KEY,s);verify();mats={};groups=[]
   for key,a in world['actors'].items():
    if not a['label'].startswith('Island02_Canopy_'):continue
    for path,c in a['components'].items():
     if not c.get('instance_count'):continue
     groups.append(dict(actor=key,component=path,label=a['label'],count=c['instance_count'],mesh=c['mesh'],materials=c['materials']))
     for material in c['materials']:
      if material in mats:continue
      asset=U.load_asset(material);parent=asset.get_editor_property('parent') if isinstance(asset,U.MaterialInstanceConstant) else asset;sig,graph=W.graph_proof(N,parent);mats[material]=dict(signature=sig,graph=graph)
   water=U.find_object(None,W.recipe()['component']);mat=water.get_material(0);parent=mat.get_editor_property('parent');sig,graph=W.graph_proof(N,parent);N.write(H/'water-graph.json',graph);N.write(H/'canopy-materials.json',mats);N.write(H/'canopy-groups.json',groups);(H/'world-before.json.gz').write_bytes(gzip.compress(json.dumps(world).encode(),mtime=0));r.update(result='LOOK_CURRENT_STATE_INSPECTED',actors=len(world['actors']),canopy=sum(x['count'] for x in groups),canopy_materials=len(mats),water=mat.get_path_name(),water_signature=sig);N.write(H/'inspection.json',r)
  elif mode=='VIEW_HOME':
   verify();r.update(W.home_view(N,out))
  elif mode.startswith('VIEW_'):
   verify();p=json.loads((H.with_name('massing-v035')/'runtime-config.json').read_text());views=json.loads((N.ROOT/'scripts/game/new_island_art_views.json').read_text())['views'];views.update(json.loads((H.with_name('cliff-cage-v063')/'native-config.json').read_text())['camera_overrides']);views.update(canopy_detail=dict(position=[77,196,72],target=[65,224,48]),bowl_waterline=dict(position=[0,145,1.4],target=[0,238,20]),shelf_detail=dict(position=[4,217,2.2],target=[18,226,-.6]),leaf_close=dict(position=[72,198,53],target=[65,204,53]));name={'VIEW_WHOLE':'whole_island','VIEW_OVERHEAD':'lagoon_overhead','VIEW_CANOPY':'canopy_detail','VIEW_BEACH':'beach_to_water','VIEW_WATERLINE':'inner_wall','VIEW_ARCH':'entrance_taxi','VIEW_BOWL':'bowl_waterline','VIEW_SHELF':'shelf_detail','VIEW_LEAF':'leaf_close'}[mode];p['review_cameras_local_m']=views;r.update(N.capture_view(p,out,name));r['camera_definition']=views[name]
  elif mode=='PREPARE_WATER_EXTENT':
   verify();assert not s.get('water_extent');cfg=json.loads((H/'water-extent-config.json').read_text());dest='/Game/SeaplaneVR/Islands/Island02/LookIntegration_V1Trial';assert not U.EditorAssetLibrary.does_asset_exist(dest+'/M_WaterExtent01');source=U.load_asset(cfg['prior_parent']);sig,g0=W.graph_proof(N,source);assert sig==json.loads((H/'inspection.json').read_text())['water_signature'];mat=U.EditorAssetLibrary.duplicate_asset(source.get_path_name(),dest+'/M_WaterExtent01');node=U.find_object(None,mat.get_path_name()+':'+cfg['node']);assert node.get_editor_property('code')==cfg['original_code'];node.set_editor_property('code',cfg['candidate_code']);errors=list(E.recompile_material(mat));assert not errors,errors;assert U.EditorAssetLibrary.save_loaded_asset(mat,False)
   mi=U.EditorAssetLibrary.duplicate_asset(cfg['prior_material'],dest+'/MI_WaterExtent01');assert mi;E.set_material_instance_parent(mi,mat);E.update_material_instance(mi);assert U.EditorAssetLibrary.save_loaded_asset(mi,False);sig,g1=W.graph_proof(N,mat)
   normalized=json.loads(json.dumps(g1).replace(mat.get_path_name(),source.get_path_name()).replace(json.dumps(cfg['candidate_code'])[1:-1],json.dumps(cfg['original_code'])[1:-1]));V.C.equal(normalized,g0,'Water extent graph differs only in one declared code string');s['water_extent']=mi.get_path_name();N.write(H/'water-extent-prepared.json',dict(material=s['water_extent'],signature=sig,config=cfg));r.update(result='LOOK_WATER_EXTENT_PREPARED_UNASSIGNED',material=s['water_extent']);verify()
  elif mode in ('SELECT_EXTENT','SELECT_ORIGINAL'):
   verify();assert s.get('water_extent');water=U.find_object(None,W.recipe()['component']);cfg=json.loads((H/'water-extent-config.json').read_text());path=s['water_extent'] if mode=='SELECT_EXTENT' else cfg['prior_material'];water.get_owner().modify();water.modify();water.set_material(0,U.load_asset(path));expected=copy.deepcopy(s.get('after',s['before']));row=expected['actors'][water.get_owner().get_path_name()]['components'][water.get_path_name()];row['materials']=row['override_materials']=[path];s['after']=expected;verify();r.update(result='LOOK_WATER_MATERIAL_SELECTED',material=path)
  elif mode=='PREPARE_CLEAR_WATER':
   verify();assert not s.get('clear_water');dest='/Game/SeaplaneVR/Islands/Island02/LookIntegration_V1Trial';cfg=json.loads((H/'clear-water-config.json').read_text());original=U.load_asset(cfg['prior_parent']);assert not U.EditorAssetLibrary.does_asset_exist(dest+'/M_ClearWater01');mat=U.EditorAssetLibrary.duplicate_asset(original.get_path_name(),dest+'/M_ClearWater01');node=U.find_object(None,mat.get_path_name()+':MaterialExpressionCustom_5');assert node.get_editor_property('code')==cfg['original_code'];inputs=list(node.get_editor_property('inputs'));inp=U.CustomInput();inp.set_editor_property('input_name','P');inputs.append(inp);node.set_editor_property('inputs',inputs);position=U.find_object(None,mat.get_path_name()+':MaterialExpressionWorldPosition_5');assert E.connect_material_expressions(position,'XYZ',node,'P');node.set_editor_property('code',cfg['candidate_code']);errors=list(E.recompile_material(mat));assert not errors,errors;assert U.EditorAssetLibrary.save_loaded_asset(mat,False);mi=U.EditorAssetLibrary.duplicate_asset(cfg['prior_material'],dest+'/MI_ClearWater01');E.set_material_instance_parent(mi,mat);E.update_material_instance(mi);assert U.EditorAssetLibrary.save_loaded_asset(mi,False);s['clear_water']=mi.get_path_name();sig,graph=W.graph_proof(N,mat);N.write(H/'clear-water-prepared.json',dict(material=s['clear_water'],parent=mat.get_path_name(),signature=sig,graph=graph,config=cfg));verify();r.update(result='LOOK_CLEAR_WATER_PREPARED_UNASSIGNED',material=s['clear_water'])
  elif mode=='SELECT_CLEAR_WATER':
   verify();assert s.get('clear_water');water=U.find_object(None,W.recipe()['component']);water.get_owner().modify();water.modify();water.set_material(0,U.load_asset(s['clear_water']));expected=copy.deepcopy(s.get('after',s['before']));row=expected['actors'][water.get_owner().get_path_name()]['components'][water.get_path_name()];row['materials']=row['override_materials']=[s['clear_water']];s['after']=expected;verify();r.update(result='LOOK_CLEAR_WATER_SELECTED',material=s['clear_water'])
  elif mode=='PREPARE_LEAF_RESPONSE':
   verify();assert not s.get('leaf_response');mapping={};proof={};cfg=json.loads((H/'leaf-response-config.json').read_text());materials=json.loads((H/'canopy-materials.json').read_text());dest='/Game/SeaplaneVR/Islands/Island02/LookIntegration_V1Trial'
   for src,entry in cfg['materials'].items():
    original=U.load_asset(src);sig,g0=W.graph_proof(N,original);assert sig==materials[src]['signature'];path=dest+'/'+original.get_name()+'_Response01';assert not U.EditorAssetLibrary.does_asset_exist(path);mat=U.EditorAssetLibrary.duplicate_asset(src,path);node=U.find_object(None,mat.get_path_name()+':'+entry['node']);assert abs(node.get_editor_property('const_b')-entry['before'])<1e-7;node.set_editor_property('const_b',cfg['subsurface_scale']);errors=list(E.recompile_material(mat));assert not errors,errors;assert U.EditorAssetLibrary.save_loaded_asset(mat,False);sig,g1=W.graph_proof(N,mat);normalized=json.loads(json.dumps(g1).replace(mat.get_path_name(),src))
    for row in normalized['nodes']:
     if row['node']==src+':'+entry['node']:row['properties']['const_b']=entry['before']
    V.C.equal(normalized,g0,'Only declared leaf transmission response changed');mapping[src]=mat.get_path_name();proof[src]=dict(candidate=mat.get_path_name(),signature=sig,graph=g1)
   s['leaf_response']=mapping;N.write(H/'leaf-response-prepared.json',dict(materials=mapping,proof=proof,config=cfg));verify();r.update(result='LOOK_LEAF_RESPONSE_PREPARED_UNASSIGNED',materials=len(mapping))
  elif mode=='REVISE_LEAF_PALETTE':
   verify();assert s.get('leaf_response') and not s.get('leaves_selected');cfg=json.loads((H/'leaf-palette-config.json').read_text());materials=json.loads((H/'canopy-materials.json').read_text());proof={}
   for src,entry in cfg['materials'].items():
    mat=U.load_asset(s['leaf_response'][src]);scale=U.find_object(None,mat.get_path_name()+':'+entry['transmission_node']);scale.set_editor_property('const_b',entry['original_transmission']);node=U.find_object(None,mat.get_path_name()+':'+entry['colour_node']);assert R.encode(node.get_editor_property('constant'))==entry['before'];node.set_editor_property('constant',U.LinearColor(*entry['after']));errors=list(E.recompile_material(mat));assert not errors,errors;assert U.EditorAssetLibrary.save_loaded_asset(mat,False);sig,g1=W.graph_proof(N,mat);normalized=json.loads(json.dumps(g1).replace(mat.get_path_name(),src))
    for row in normalized['nodes']:
     if row['node']==src+':'+entry['colour_node']:row['properties']['constant']=entry['before']
    V.C.equal(normalized,materials[src]['graph'],'Only declared leaf pigment colour changes; transmission restored');proof[src]=dict(candidate=mat.get_path_name(),signature=sig,graph=g1)
   s['leaf_palette']=True;N.write(H/'leaf-palette-prepared.json',dict(materials=s['leaf_response'],proof=proof,config=cfg));verify();r.update(result='LOOK_LEAF_PALETTE_PREPARED_UNASSIGNED',materials=len(proof))
  elif mode in ('SELECT_LEAF_RESPONSE','SELECT_LEAF_ORIGINAL'):
   verify();assert s.get('leaf_response');mapping=s['leaf_response'] if mode=='SELECT_LEAF_RESPONSE' else {};expected=copy.deepcopy(s.get('after',s['before']));groups=json.loads((H/'canopy-groups.json').read_text())
   for group in groups:
    c=U.find_object(None,group['component']);c.get_owner().modify();c.modify();base=s['before']['actors'][group['actor']]['components'][group['component']];row=expected['actors'][group['actor']]['components'][group['component']]
    for slot,src in enumerate(group['materials']):
     if src in s['leaf_response']:c.set_material(slot,U.load_asset(mapping.get(src,src)))
    row['materials']=[mapping.get(x,x) for x in base['materials']];row['override_materials']=[mapping.get(x,x) if x else x for x in base['override_materials']]
   s['after']=expected;s['leaves_selected']=bool(mapping);verify();r.update(result='LOOK_LEAF_RESPONSE_SELECTED',candidate=bool(mapping))
  elif mode in ('PREPARE_REFLECTION','CAPTURE_REFLECTION','SAVE_REFLECTION'):
   verify();r.update(runpy.run_path(str(H/'reflection.py'))['run'](N,s,mode,H,dest,observe));verify()
  elif mode=='MOTION_START':
   verify();return runpy.run_path(str(H/'motion.py'))['start'](N,s,out,run_id,observe)
  elif mode=='SCOPE_PROOF':
   verify();r.update(runpy.run_path(str(H/'scope-proof.py'))['verify'](N,s,H))
  elif mode=='SAVE':
   verify();assert s.get('water') and s['leaves_selected'] and s.get('leaf_palette') and not s.get('saved') and not s.get('capture_actor');assert json.loads((H/'visual-review.json').read_text())['decision']=='retain_working_revision';r.update(runpy.run_path(str(H/'scope-proof.py'))['verify'](N,s,H));mapfile=content/'SeaplaneVR/Maps/L_IslandJourney_V1.umap';backup=H/'JourneyBeforeLookIntegration.umap.rollback';assert not backup.exists();backup.write_bytes(mapfile.read_bytes());assert N.sha(backup)==saved['map_sha256'];water=U.find_object(None,s['water']['component']);water.get_owner().modify();water.modify();assert level.save_current_level();N.clean_world();proof=dict(result='LOOK_INTEGRATION_SAVED_REOPEN_REQUIRED',pid=os.getpid(),map=N.MAP,map_sha256=N.sha(mapfile),prior_map_sha256=saved['map_sha256'],built_data_sha256=saved['built_data_sha256'],source_sha256=saved['source_sha256'],source_file=saved['source_file'],tree_source_sha256=saved['tree_source_sha256'],actors=589,plants=1162,pebbles=1855,new_packages={p.relative_to(content).as_posix():N.sha(p) for p in (content/'SeaplaneVR/Islands/Island02/LookIntegration_V1Trial').glob('*.uasset')});s.update(saved=True,saved_map_sha=proof['map_sha256']);verify();N.write(H/'saved-candidate.json',proof);(H/'world-candidate.json.gz').write_bytes(gzip.compress(json.dumps(observe()).encode(),mtime=0));r.update(proof)
  elif mode=='CLOSE':
   verify();assert not s.get('capture_actor')
   if s.get('saved'):N.clean_world()
   else:V.C.equal(observe(),s['before'],'Original scene restored before close')
   ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);r['result']='LOOK_REVIEW_CLOSED';N.write(out/'result.json',r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
  else:raise ValueError(mode)
  N.write(out/'result.json',r);return json.dumps(r)
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
