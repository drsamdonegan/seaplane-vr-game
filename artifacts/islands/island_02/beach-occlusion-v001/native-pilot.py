"""Read current destination ground response before a local contact-occlusion pilot."""
from pathlib import Path
import json,gzip,os,copy,traceback,runpy
H=Path(__file__).parent;P=H.with_name('shore-contact-v002');KEY='_island02_beach_occlusion1';DEST='/Game/SeaplaneVR/Islands/Island02/BeachOcclusion_V1Trial'
def main(N,mode,run_id):
 U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');R=N.module('probe_production_water');V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);observe=lambda:O.observe(U,V);saved=json.loads((P/'saved-manifest.json').read_text());content=N.ROOT/'unreal/SeaplaneVR/Content';s=getattr(U,KEY,None)
 if mode in ('MOTION_STATUS','MOTION_CANCEL'):
  assert s and s.get('motion',{}).get('run_id')==run_id
  if mode=='MOTION_CANCEL' and s['motion']['active']:s['motion']['finish']('Explicit cancellation')
  return json.dumps(s['motion']['record'])
 assert not s or not s.get('motion',{}).get('active')
 out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',mode=mode,pid=os.getpid(),whole_goal_accepted=False)
 def verify():
  assert s and s['pid']==os.getpid();N.clean_world(False);V.C.equal(observe(),s['after'],'Exact current destination world');assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1.umap')==s.get('saved_map_sha',saved['map_sha256']);assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData.uasset')==saved['built_data_sha256']
 def scope():
  expected=copy.deepcopy(s['before']);g=next(g for g in s['groups'] if g['label']=='Island02_Continuous69_Diagnostic');c=U.find_object(None,g['component'])
  for i in (1,3,4):
   material=s['candidates'][g['materials'][i]];assert c.get_material(i).get_path_name()==material
   for key in ('materials','override_materials'):expected['actors'][g['actor']]['components'][g['component']][key][i]=material
  if s.get('stone_enabled'):
   for g in s['groups']:
    if not g['label'].startswith('Island02_Dressing_pebble_'):continue
    assert U.find_object(None,g['component']).get_material(0).get_path_name()==s['stone_material']
    for key in ('materials','override_materials'):expected['actors'][g['actor']]['components'][g['component']][key][0]=s['stone_material']
  V.C.equal(observe(),expected,'Only declared sand and stone material overrides change');return expected
 try:
  if mode=='INSPECT':
   assert not s;N.clean_world();world=observe();V.C.equal(world,json.loads(gzip.decompress((P/'world-candidate.json.gz').read_bytes())),'Current BeachStones01 world');s=dict(pid=os.getpid(),before=world,after=copy.deepcopy(world),camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),groups=[],materials={},selected='Original',saved=False);setattr(U,KEY,s)
   for actor,a in world['actors'].items():
    if a['label']!='Island02_Continuous69_Diagnostic' and not a['label'].startswith(('Island02_Dressing_pebble_','Island02_BeachGrass_')):continue
    for path,c in a['components'].items():
     if not c.get('mesh'):continue
     s['groups'].append(dict(actor=actor,component=path,label=a['label'],mesh=c['mesh'],materials=c['materials'],instances=c.get('instance_count')))
     for src in c['materials']:
      if src in s['materials']:continue
      asset=U.load_asset(src);is_instance=isinstance(asset,U.MaterialInstanceConstant);mat=asset.get_editor_property('parent') if is_instance else asset;sig,graph=W.graph_proof(N,mat);params={}
      if is_instance:
       for kind in ('scalar','vector','texture'):params[kind]={str(n):R.encode(getattr(E,'get_material_instance_'+kind+'_parameter_value')(asset,n)) for n in getattr(E,'get_'+kind+'_parameter_names')(asset)}
      outputs={str(prop):None if E.get_material_property_input_node(mat,prop) is None else E.get_material_property_input_node(mat,prop).get_name() for prop in (U.MaterialProperty.MP_BASE_COLOR,U.MaterialProperty.MP_AMBIENT_OCCLUSION,U.MaterialProperty.MP_NORMAL)}
      s['materials'][src]=dict(parent=mat.get_path_name(),signature=sig,graph=graph,parameters=params,outputs=outputs)
   assert len(s['groups'])==10
   N.write(H/'groups.json',s['groups']);N.write(H/'materials.json',s['materials']);(H/'world-before.json.gz').write_bytes(gzip.compress(json.dumps(world).encode(),mtime=0));verify();r.update(result='BEACH_OCCLUSION_CURRENT_INSPECTED',actors=593,groups=len(s['groups']),material_count=len(s['materials']));N.write(H/'inspection.json',r)
  elif mode=='RECOVER_APPLY':
   assert s and s['selected']=='Original' and not s['saved'];s.update(after=scope(),selected='ContactAO01');verify();r.update(result='BEACH_CONTACT_AO_SCOPE_RECONCILED',overrides=3,resolved_and_override_arrays_exact=True)
  elif mode=='LOAD_SAVED':
   assert not s;N.clean_world();prior=json.loads((H/'saved-candidate.json').read_text());world=observe();V.C.equal(world,json.loads(gzip.decompress((H/'world-candidate.json.gz').read_bytes())),'Exact saved candidate');s=dict(pid=os.getpid(),before=json.loads(gzip.decompress((H/'world-before.json.gz').read_bytes())),after=world,camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),groups=json.loads((H/'groups.json').read_text()),materials=json.loads((H/'materials.json').read_text()),candidates=json.loads((H/'prepared.json').read_text())['materials'],selected='ContactAO01',saved=True,saved_map_sha=prior['map_sha256'],stone_enabled=prior['stone_enabled'],stone_material=prior['stone_material']);setattr(U,KEY,s);verify();scope()
   for path,digest in prior['new_packages'].items():assert N.sha(content/path)==digest,path
   for src,row in s['materials'].items():assert W.graph_proof(N,U.load_asset(row['parent']))[0]==row['signature']
   for row in json.loads((H/'prepared.json').read_text())['proof'].values():assert W.graph_proof(N,U.load_asset(row['parent']))[0]==row['signature']
   stone=json.loads((H/'stone-prepared.json').read_text());assert W.graph_proof(N,U.load_asset(stone['material']))[0]==stone['signature']
   r.update(prior,result='BEACH_CONTACT_AO_FRESH_EDITOR_VERIFIED',pid=os.getpid(),save_pid=prior['pid']);N.write(H/'saved-manifest.json',r)
  else:
   verify()
   if mode=='PREPARE_DIAG':
    row=next(row for src,row in s['materials'].items() if 'MI_ShoreFinish03_' in src);m=U.load_asset(DEST+'/'+U.load_asset(row['parent']).get_name()+'_ContactAO01');assert m;sig,graph=W.graph_proof(N,m);r.update(result='BEACH_AO_PARTIAL_INSPECTED',material=m.get_path_name(),graph=graph,texture_inputs=[str(x) for x in E.get_material_expression_input_names(U.find_object(None,m.get_path_name()+':MaterialExpressionTextureSample_0'))])
   elif mode=='INSPECT_ARTIFACT':
    assets=list(U.EditorAssetLibrary.list_assets(DEST,True,False));t=U.load_asset(DEST+'/T_BeachContactOcclusion02');assert len(assets)==1 and t;source=json.loads((H/'source-manifest.json').read_text());assert Path(t.get_editor_property('asset_import_data').get_first_filename()).resolve()==Path(source['texture']).resolve();assert not t.get_editor_property('srgb') and t.get_editor_property('compression_settings')==U.TextureCompressionSettings.TC_GRAYSCALE;texture_settings={}
    for src,row in s['materials'].items():
     if 'SedimentMosaic' not in src:continue
     for node in row['graph']['nodes']:
      path=node.get('properties',{}).get('texture')
      if path and path not in texture_settings:
       asset=U.load_asset(path);texture_settings[path]={key:str(asset.get_editor_property(key)) for key in ('address_x','address_y','filter','lod_group')}
    s['reuse_texture_verified']=True;r.update(result='EXISTING_SOURCE_TEXTURE_VERIFIED',assets=assets,texture_settings=texture_settings)
   elif mode=='RECOVER_PARTIAL':
    assert s['selected']=='Original';diag=json.loads((out.parent/'aaa41-prepare-diag-1/result.json').read_text());m=U.load_asset(diag['material']);assert m and m.get_path_name().startswith(DEST+'/');V.C.equal(W.graph_proof(N,m)[1],diag['graph'],'Inspected unassigned partial graph only');assert U.EditorAssetLibrary.delete_loaded_asset(m);s['partial_recovered']=True;verify();r['result']='OWN_PARTIAL_GRAPH_REMOVED_TEXTURE_RETAINED'
   elif mode=='PREPARE':r.update(runpy.run_path(str(H/'prepare.py'))['run'](N,s,H,DEST));verify()
   elif mode=='STONE_PREPARE':r.update(runpy.run_path(str(H/'prepare-stone.py'))['run'](N,s,H,DEST));verify()
   elif mode=='STONE_APPLY':
    assert s['selected']=='ContactAO01' and not s.get('stone_enabled')
    for g in s['groups']:
     if g['label'].startswith('Island02_Dressing_pebble_'):
      c=U.find_object(None,g['component']);c.get_owner().modify();c.modify();c.set_material(0,U.load_asset(s['stone_material']))
    s['stone_enabled']=True;s['after']=scope();verify();r.update(result='STONE_CONTACT_SHADING_APPLIED',pebbles=1855,overrides=4)
   elif mode=='APPLY':
    assert s['selected']=='Original';g=next(g for g in s['groups'] if g['label']=='Island02_Continuous69_Diagnostic');c=U.find_object(None,g['component']);c.get_owner().modify();c.modify()
    for i in (1,3,4):c.set_material(i,U.load_asset(s['candidates'][g['materials'][i]]))
    s.update(after=scope(),selected='ContactAO01');verify();r.update(result='BEACH_CONTACT_AO_APPLIED',overrides=3,all_other_fields_exact=True)
   elif mode=='MOTION_START':return runpy.run_path(str(H/'motion.py'))['start'](N,s,out,run_id,observe)
   elif mode=='TIMING_START':
    include_stones=s.get('stone_enabled',False)
    def select(enabled):
     g=next(g for g in s['groups'] if g['label']=='Island02_Continuous69_Diagnostic');c=U.find_object(None,g['component']);c.get_owner().modify();c.modify()
     for i in (1,3,4):c.set_material(i,U.load_asset(s['candidates'][g['materials'][i]] if enabled else g['materials'][i]))
     if include_stones:
      for g in s['groups']:
       if not g['label'].startswith('Island02_Dressing_pebble_'):continue
       c=U.find_object(None,g['component']);c.get_owner().modify();c.modify();c.set_material(0,U.load_asset(s['stone_material'] if enabled else g['materials'][0]))
     s['stone_enabled']=enabled and include_stones
     s.update(after=scope() if enabled else copy.deepcopy(s['before']),selected='ContactAO01' if enabled else 'Original');verify()
    return runpy.run_path(str(H/'perf.py'))['start'](N,s,out,run_id,observe,select,True)
   elif mode=='RESTORE':
    assert not s['saved'];assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);s.update(after=copy.deepcopy(s['before']),selected='Original',stone_enabled=False);verify();N.clean_world();r['result']='BEACH_CONTACT_AO_ORIGINAL_RESTORED'
   elif mode=='SAVE':
    assert s['selected']=='ContactAO01' and not s['saved'];assert json.loads((H/'visual-review.json').read_text())['decision']=='retain_working_revision';scope();mapfile=content/'SeaplaneVR/Maps/L_IslandJourney_V1.umap';backup=H/'JourneyBeforeContactAO.umap.rollback';assert not backup.exists();backup.write_bytes(mapfile.read_bytes());assert N.sha(backup)==saved['map_sha256'];assert level.save_current_level();N.clean_world();source=json.loads((H/'source-manifest.json').read_text());proof=dict(result='BEACH_CONTACT_AO_SAVED_REOPEN_REQUIRED',pid=os.getpid(),map=N.MAP,map_sha256=N.sha(mapfile),prior_map_sha256=saved['map_sha256'],built_data_sha256=saved['built_data_sha256'],source_file=saved['source_file'],source_sha256=saved['source_sha256'],tree_source_sha256=saved['tree_source_sha256'],tree_derivatives=saved['tree_derivatives'],bake_source_file=source['source'],bake_source_sha256=source['sha256'],texture_file=source['texture'],texture_sha256=source['texture_sha256'],actors=593,plants=1162,pebbles=1855,reef_stones=599,material_overrides=7 if s.get('stone_enabled') else 3,stone_enabled=s.get('stone_enabled',False),stone_material=s.get('stone_material'),all_other_observed_fields_exact=True,new_packages={p.relative_to(content).as_posix():N.sha(p) for p in (content/'SeaplaneVR/Islands/Island02/BeachOcclusion_V1Trial').glob('*.uasset')});s.update(saved=True,saved_map_sha=proof['map_sha256']);verify();N.write(H/'saved-candidate.json',proof);(H/'world-candidate.json.gz').write_bytes(gzip.compress(json.dumps(observe()).encode(),mtime=0));r.update(proof)
   elif mode.startswith('VIEW_'):
    p=json.loads((H.with_name('massing-v035')/'runtime-config.json').read_text());views=json.loads((N.ROOT/'scripts/game/new_island_art_views.json').read_text())['views'];views.update(beach_detail=dict(position=[7,225,3.4],target=[-23,234,2]),contact_close=dict(position=[-25,232,2.7],target=[-25,235,2]),beach_to_water=dict(position=[7,239,2.8],target=[0,135,8]),beach_broad=dict(position=[0,207,6],target=[0,237,2]));p['review_cameras_local_m']=views;name={'VIEW_BEACH':'beach_detail','VIEW_CONTACT':'contact_close','VIEW_BACK':'beach_to_water','VIEW_BROAD':'beach_broad','VIEW_OVERHEAD':'lagoon_overhead'}[mode];r.update(N.capture_view(p,out,name));r.update(camera=views[name])
   elif mode=='CLOSE':
    assert s['saved'] or s['selected']=='Original';N.clean_world();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);r.update(result='BEACH_OCCLUSION_CLOSED');N.write(out/'result.json',r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
   else:raise ValueError(mode)
  N.write(out/'result.json',r);return json.dumps(r)
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
