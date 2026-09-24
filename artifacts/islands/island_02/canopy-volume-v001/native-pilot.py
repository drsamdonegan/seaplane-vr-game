"""Bounded canopy material study through serial official Unreal MCP."""
from pathlib import Path
import json,gzip,os,copy,traceback,runpy
H=Path(__file__).parent;P=H.with_name('water-filter-v001');KEY='_island02_canopy_volume1';DEST='/Game/SeaplaneVR/Islands/Island02/CanopyVolume_V1Trial'

def main(N,mode,run_id):
 U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');R=N.module('probe_production_water');V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);observe=lambda:O.observe(U,V);saved=json.loads((P/'saved-manifest.json').read_text());content=N.ROOT/'unreal/SeaplaneVR/Content';s=getattr(U,KEY,None)
 if mode in ('PERF_STATUS','MOTION_STATUS','MOTION_CANCEL'):
  assert s and s.get('motion',{}).get('run_id')==run_id
  if mode.endswith('CANCEL') and s['motion']['active']:s['motion']['finish']('Explicit cancellation')
  return json.dumps(s['motion']['record'])
 assert not s or not s.get('motion',{}).get('active')
 out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',mode=mode,pid=os.getpid(),whole_goal_accepted=False)
 def verify():
  assert s and s['pid']==os.getpid();N.clean_world(False);expected=copy.deepcopy(s['after'])
  if s.get('capture_actor'):expected['actors'][s['capture_actor']]=s['capture_world']
  V.C.equal(observe(),expected,'Only declared canopy/reflection material bindings');assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1.umap')==s.get('saved_map_sha',saved['map_sha256']);assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData.uasset')==saved['built_data_sha256']
 def select(wanted):
  use=wanted if isinstance(wanted,bool) else wanted=='Crown01';mapping=s['candidates'] if use else {};expected=copy.deepcopy(s['after'])
  for group in s['groups']:
   c=U.find_object(None,group['component']);c.get_owner().modify();c.modify();base=s['before']['actors'][group['actor']]['components'][group['component']];row=expected['actors'][group['actor']]['components'][group['component']]
   for slot,src in enumerate(group['materials']):
    if src in s['candidates']:c.set_material(slot,U.load_asset(mapping.get(src,src)))
   row['materials']=[mapping.get(x,x) for x in base['materials']];row['override_materials']=[mapping.get(x,x) if x else x for x in base['override_materials']]
  s.update(after=expected,selected='Crown01' if use else 'Original')
 try:
  if mode=='LOAD_SAVED':
   assert not s;N.clean_world();proof=json.loads((H/'saved-candidate.json').read_text());world=observe();V.C.equal(world,json.loads(gzip.decompress((H/'world-candidate.json.gz').read_bytes())),'Fresh saved canopy world');s=dict(pid=os.getpid(),before=json.loads(gzip.decompress((H/'world-before.json.gz').read_bytes())),after=world,camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),groups=json.loads((H/'groups.json').read_text()),materials=json.loads((H/'materials.json').read_text()),candidates=json.loads((H/'prepared.json').read_text())['materials'],water=json.loads((H/'reflection.json').read_text()),selected='Crown01',saved=True,saved_map_sha=proof['map_sha256']);setattr(U,KEY,s);verify();r.update(runpy.run_path(str(H/'scope-proof.py'))['verify'](N,s,H))
   for path,digest in proof['new_packages'].items():assert N.sha(content/path)==digest,path
   r.update(proof,result='CANOPY_VOLUME_FRESH_EDITOR_VERIFIED',pid=os.getpid(),save_pid=proof['pid']);N.write(H/'saved-manifest.json',r)
  elif mode=='INSPECT':
   assert not s;N.clean_world();world=observe();V.C.equal(world,json.loads(gzip.decompress((P/'world-candidate.json.gz').read_bytes())),'Current CrestWaves world');s=dict(pid=os.getpid(),before=world,after=world,camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),groups=[],materials={},candidates={});setattr(U,KEY,s)
   for key,a in world['actors'].items():
    if not a['label'].startswith('Island02_Canopy_'):continue
    for path,c in a['components'].items():
     if not c.get('instance_count'):continue
     mesh=U.load_asset(c['mesh']);s['groups'].append(dict(actor=key,component=path,label=a['label'],count=c['instance_count'],mesh=c['mesh'],materials=c['materials'],mesh_bounds=R.encode(mesh.get_bounds())))
     for src in c['materials']:
      if src in s['materials'] or 'LookIntegration_V1Trial/M_Leaves' not in src:continue
      m=U.load_asset(src);sig,g=W.graph_proof(N,m);extras={}
      for prop in ('MP_OPACITY_MASK','MP_SUBSURFACE_COLOR','MP_AMBIENT_OCCLUSION'):
       node=E.get_material_property_input_node(m,getattr(U.MaterialProperty,prop));extras[prop]=dict(node=node.get_path_name() if node else None,output=E.get_material_property_input_node_output_name(m,getattr(U.MaterialProperty,prop)))
      s['materials'][src]=dict(signature=sig,graph=g,extras=extras)
   bounds=U.get_default_object(U.MaterialExpressionBounds);typ=bounds.get_editor_property('type');api=dict(bounds_type=R.encode(typ),bounds_enum=[k for k in dir(type(typ)) if k.startswith('MEILB')],bounds_class=U.MaterialExpressionBounds.__doc__,position_class=U.MaterialExpressionPreSkinnedPosition.__doc__,interpolator_class=U.MaterialExpressionVertexInterpolator.__doc__)
   N.write(H/'materials.json',s['materials']);N.write(H/'groups.json',s['groups']);N.write(H/'inspection.json',dict(api=api,pid=os.getpid(),actors=len(world['actors']),groups=len(s['groups']),materials=len(s['materials'])));(H/'world-before.json.gz').write_bytes(gzip.compress(json.dumps(world).encode(),mtime=0));verify();r.update(result='CANOPY_VOLUME_CURRENT_STATE_INSPECTED',actors=len(world['actors']),groups=len(s['groups']),materials=len(s['materials']),api=api)
  else:
   verify()
   if mode=='MOTION_START':return runpy.run_path(str(H/'motion.py'))['start'](N,s,out,run_id,observe)
   elif mode=='PERF_ABAB':
    s['clip']=U.SystemLibrary.get_console_variable_int_value('r.AllowGlobalClipPlane');return runpy.run_path(str(H/'perf.py'))['start'](N,s,out,run_id,observe,select,True)
   elif mode in ('PREPARE_REFLECTION','CAPTURE_REFLECTION','SAVE_REFLECTION'):
    r.update(runpy.run_path(str(H/'reflection.py'))['run'](N,s,mode,H,DEST,observe));verify()
   elif mode=='SCOPE_PROOF':r.update(runpy.run_path(str(H/'scope-proof.py'))['verify'](N,s,H))
   elif mode=='SAVE':
    assert s['selected']=='Crown01' and s.get('water') and not s.get('capture_actor') and not s.get('saved');assert json.loads((H/'visual-review.json').read_text())['decision']=='retain_working_revision';r.update(runpy.run_path(str(H/'scope-proof.py'))['verify'](N,s,H));mapfile=content/'SeaplaneVR/Maps/L_IslandJourney_V1.umap';backup=H/'JourneyBeforeCanopyVolume.umap.rollback';assert not backup.exists();backup.write_bytes(mapfile.read_bytes());assert N.sha(backup)==saved['map_sha256'];assert level.save_current_level();N.clean_world();proof=dict(result='CANOPY_VOLUME_SAVED_REOPEN_REQUIRED',pid=os.getpid(),map=N.MAP,map_sha256=N.sha(mapfile),prior_map_sha256=saved['map_sha256'],built_data_sha256=saved['built_data_sha256'],source_sha256=saved['source_sha256'],source_file=saved['source_file'],tree_source_sha256=saved['tree_source_sha256'],actors=593,plants=1162,pebbles=1855,reef_stones=124,new_packages={p.relative_to(content).as_posix():N.sha(p) for p in (content/'SeaplaneVR/Islands/Island02/CanopyVolume_V1Trial').glob('*.uasset')});s.update(saved=True,saved_map_sha=proof['map_sha256']);verify();N.write(H/'saved-candidate.json',proof);(H/'world-candidate.json.gz').write_bytes(gzip.compress(json.dumps(observe()).encode(),mtime=0));r.update(proof)
   elif mode=='CLEAN_PARTIAL':
    assert not s['candidates'];assert U.EditorAssetLibrary.delete_asset(DEST+'/M_Leaves01_Response01_Crown01');verify();r.update(result='UNASSIGNED_PARTIAL_REMOVED')
   elif mode=='INSPECT_PARTIAL':
    m=U.load_asset(DEST+'/M_Leaves01_Response01_Crown01');r.update(result='PARTIAL_INSPECTED',nodes=[dict(name=n.get_name(),pins=[str(x) for x in E.get_material_expression_input_names(n)]) for n in E.get_material_expressions(m)])
   elif mode in ('PREPARE_FIRST','PREPARE_REMAINING'):
    r.update(runpy.run_path(str(H/'prepare.py'))['run'](N,s,H,DEST,mode=='PREPARE_FIRST'));verify()
   elif mode in ('SELECT_CROWN','SELECT_ORIGINAL'):
    select(mode=='SELECT_CROWN');verify();r.update(result='CANOPY_VOLUME_PREVIEW_SELECTED',selected=s['selected'])
   elif mode=='VIEW_HOME':r.update(W.home_view(N,out))
   elif mode.startswith('VIEW_'):
    p=json.loads((H.with_name('massing-v035')/'runtime-config.json').read_text());views=json.loads((N.ROOT/'scripts/game/new_island_art_views.json').read_text())['views'];views.update(json.loads((H.with_name('cliff-cage-v063')/'native-config.json').read_text())['camera_overrides']);views.update(canopy_detail=dict(position=[77,196,72],target=[65,224,48]),leaf_close=dict(position=[72,198,53],target=[65,204,53]),bowl_waterline=dict(position=[0,145,1.4],target=[0,238,20]));p['review_cameras_local_m']=views;name={'VIEW_AERIAL':'whole_island','VIEW_CANOPY':'canopy_detail','VIEW_LEAF':'leaf_close','VIEW_BOWL':'bowl_waterline'}[mode];r.update(N.capture_view(p,out,name));r.update(selected=s.get('selected','Original'),camera=views[name])
   elif mode=='CLOSE':
    if s.get('saved'):N.clean_world()
    else:V.C.equal(observe(),s['before'],'Original world restored before discard')
    ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);r.update(result='CANOPY_VOLUME_CLOSED');N.write(out/'result.json',r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
   else:raise ValueError(mode)
  N.write(out/'result.json',r);return json.dumps(r)
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
