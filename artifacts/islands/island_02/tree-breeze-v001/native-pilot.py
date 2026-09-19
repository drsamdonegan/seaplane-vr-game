"""Small serial material-only breeze pilot; original root deformation is additive."""
from pathlib import Path
import os,json,gzip,copy,traceback,runpy
H=Path(__file__).parent;P=H.with_name('sediment-mosaic-v001');KEY='_island02_tree_breeze1';DEST='/Game/SeaplaneVR/Islands/Island02/TreeBreeze_V1Trial'

def main(N,mode,run_id):
 U=N.U;E=U.MaterialEditingLibrary;V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');W=N.module('new_island_water_native');ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);observe=lambda:O.observe(U,V);s=getattr(U,KEY,None);saved=json.loads((P/'saved-manifest.json').read_text());content=N.ROOT/'unreal/SeaplaneVR/Content'
 if mode in ('MOTION_STATUS','MOTION_CANCEL'):
  assert s and s.get('motion',{}).get('run_id')==run_id
  if mode.endswith('CANCEL') and s['motion']['active']:s['motion']['finish']('Explicit cancellation')
  return json.dumps(s['motion']['record'])
 assert not s or not s.get('motion',{}).get('active')
 out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',mode=mode,pid=os.getpid(),whole_goal_accepted=False)
 def verify():
  N.clean_world(False);V.C.equal(observe(),s['after'],'Declared breeze material overrides only');assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1.umap')==s.get('saved_map_sha',saved['map_sha256']);assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData.uasset')==saved['built_data_sha256']
 def select(value):
  use=value is True or value=='Breeze';expected=copy.deepcopy(s['before']);mapping=s['candidates'] if use else {}
  for g in s.get('target_groups',[s['pilot']]):
   c=U.find_object(None,g['component']);row=expected['actors'][g['actor']]['components'][g['component']]
   for i,path in enumerate(g['materials']):c.get_owner().modify();c.modify();c.set_material(i,U.load_asset(mapping.get(path,path)))
   row['materials']=[mapping.get(x,x) for x in row['materials']];row['override_materials']=[mapping.get(x,x) for x in row['override_materials']]
  s.update(after=expected,selected='Breeze' if use else 'Original');verify()

 try:
  if mode=='LOAD_SAVED':
   assert not s;N.clean_world();proof=json.loads((H/'saved-candidate.json').read_text());world=observe();V.C.equal(world,json.loads(gzip.decompress((H/'world-candidate.json.gz').read_bytes())),'Fresh saved breeze world');groups=json.loads((H/'groups.json').read_text());s=dict(pid=os.getpid(),before=json.loads(gzip.decompress((H/'world-before.json.gz').read_bytes())),after=world,camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),groups=groups,target_groups=groups,pilot=next(g for g in groups if 'Crown_A01.' in g['mesh']),materials=json.loads((H/'materials-all.json').read_text()),candidates=json.loads((H/'prepared.json').read_text())['materials'],selected='Breeze',saved=True,saved_map_sha=proof['map_sha256']);setattr(U,KEY,s);verify();r.update(runpy.run_path(str(H/'rollout.py'))['proof'](N,s,H))
   for path,digest in proof['new_packages'].items():assert N.sha(content/path)==digest,path
   proof={k:proof[k] for k in ('map','map_sha256','prior_map_sha256','built_data_sha256','source_file','source_sha256','tree_source_sha256','tree_derivatives','new_packages','actors','plants','pebbles','reef_stones','pid')};proof.update(result='TREE_BREEZE_FRESH_EDITOR_VERIFIED',save_pid=proof['pid'],pid=os.getpid(),canopy_groups=21,breeze_materials=22,material_bindings=81,whole_goal_accepted=False);N.write(H/'saved-manifest.json',proof);r.update(result=proof['result'],materials=len(s['candidates']),actors=593)
  elif mode=='INSPECT':
   assert not s;N.clean_world();world=observe();V.C.equal(world,json.loads(gzip.decompress((P/'world-candidate.json.gz').read_bytes())),'Exact saved Sediment03 world');groups=json.loads((H.with_name('foliage-transition-v001')/'groups.json').read_text());g=next(g for g in groups if 'Crown_A01.' in g['mesh']);s=dict(pid=os.getpid(),before=world,after=copy.deepcopy(world),camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),groups=groups,pilot=g,materials={},candidates={},selected='Original');setattr(U,KEY,s)
   for src in g['materials']:
    mat=U.load_asset(src);sig,graph=W.graph_proof(N,mat);extras={}
    for prop in ('max_world_position_offset_displacement','world_position_offset_disable_distance','enable_pixel_animation','dithered_lod_transition','used_with_instanced_static_meshes'):
     try:extras[prop]=str(mat.get_editor_property(prop))
     except Exception:pass
    outputs={}
    for name in ('MP_OPACITY_MASK','MP_AMBIENT_OCCLUSION','MP_SUBSURFACE_COLOR'):
     prop=getattr(U.MaterialProperty,name);node=E.get_material_property_input_node(mat,prop);outputs[name]=dict(node=node.get_path_name() if node else None,output=E.get_material_property_input_node_output_name(mat,prop))
    s['materials'][src]=dict(signature=sig,graph=graph,extras=extras,extra_outputs=outputs)
   c=U.find_object(None,g['component']);r.update(result='TREE_BREEZE_INSPECTED',actors=len(world['actors']),pilot_instances=c.get_instance_count(),component={k:str(c.get_editor_property(k)) for k in ('bounds_scale','evaluate_world_position_offset','world_position_offset_disable_distance','num_custom_data_floats')},materials=s['materials']);N.write(H/'inspection.json',r);N.write(H/'groups.json',groups);N.write(H/'materials.json',s['materials']);(H/'world-before.json.gz').write_bytes(gzip.compress(json.dumps(world).encode(),mtime=0));verify()
  elif mode=='PREPARE_UNIFORM_RECOVER':
   assert s['selected']=='Original' and not s['candidates'];r.update(runpy.run_path(str(H/'prepare-uniform.py'))['run'](N,s,H,DEST));verify()
  elif mode=='INSPECT_PARTIAL':
   m=U.load_asset(DEST+'/M_Root04_Breeze02');r.update(result='PARTIAL_INSPECTED',path=m.get_path_name(),nodes=[dict(name=n.get_name(),cls=n.get_class().get_name(),pins=[str(x) for x in E.get_material_expression_input_names(n)]) for n in E.get_material_expressions(m)],references=list(U.EditorAssetLibrary.find_package_referencers_for_asset(m.get_path_name(),True)))
  else:
   assert s and s['pid']==os.getpid();verify()
   if mode=='INSPECT_ROLLOUT':r.update(runpy.run_path(str(H/'rollout.py'))['inspect'](N,s,H));verify()
   elif mode=='PREPARE_ROLLOUT':r.update(runpy.run_path(str(H/'prepare-uniform.py'))['run'](N,s,H,DEST));verify()
   elif mode=='SAVE':r.update(runpy.run_path(str(H/'save.py'))['run'](N,s,H,content,observe));verify()
   elif mode=='SCOPE_PROOF':r.update(runpy.run_path(str(H/'rollout.py'))['proof'](N,s,H));verify()
   elif mode=='PREPARE':r.update(runpy.run_path(str(H/'prepare.py'))['run'](N,s,H,DEST));verify()
   elif mode=='PREPARE_UNIFORM':
    assert s['selected']=='Original';s['candidates']={};r.update(runpy.run_path(str(H/'prepare-uniform.py'))['run'](N,s,H,DEST));verify()
   elif mode in ('SELECT_BREEZE','SELECT_ORIGINAL'):select(mode=='SELECT_BREEZE');r.update(result='TREE_BREEZE_SELECTED',selected=s['selected'])
   elif mode=='TIMING_START':return runpy.run_path(str(H/'perf.py'))['start'](N,s,out,run_id,observe,select,True)
   elif mode=='MOTION_START':return runpy.run_path(str(H/'motion.py'))['start'](N,s,out,run_id,observe)
   elif mode.startswith('VIEW_'):
    p=json.loads((H.with_name('massing-v035')/'runtime-config.json').read_text());views=json.loads((H.with_name('foliage-transition-v001')/'pilot-views.json').read_text());views.update(canopy_detail=dict(position=[77,196,72],target=[65,224,48]),bowl_waterline=dict(position=[0,145,1.4],target=[0,238,20]));name={'VIEW_NEAR':'pilot_near','VIEW_MID':'pilot_mid','VIEW_CLOSE':'pilot_close','VIEW_CANOPY':'canopy_detail','VIEW_BOWL':'bowl_waterline'}[mode];p['review_cameras_local_m']=views;r.update(N.capture_view(p,out,name));r.update(selected=s['selected'],camera=views[name])
   elif mode in ('RESTORE','CLOSE'):
    if not s.get('saved'):
     assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);s.update(after=copy.deepcopy(s['before']),selected='Original')
    verify();N.clean_world();r.update(result='TREE_BREEZE_WORLD_VERIFIED')
    if mode=='CLOSE':
     ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);r['result']='TREE_BREEZE_CLOSED';N.write(out/'result.json',r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
   else:raise ValueError(mode)
  N.write(out/'result.json',r);return json.dumps({k:v for k,v in r.items() if k!='materials'})
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
