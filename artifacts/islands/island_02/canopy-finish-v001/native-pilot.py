"""Serial, destination-only canopy inspection and bounded candidate work."""
from pathlib import Path
import json,gzip,copy,os,traceback,runpy
H=Path(__file__).parent;KEY='_island02_canopy_finish1';DEST='/Game/SeaplaneVR/Islands/Island02/CanopyFinish_V1Trial'

def main(N,mode,run_id):
 U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem)
 observe=lambda:O.observe(U,V);saved=json.loads((H/'baseline.json').read_text())['saved'];content=N.ROOT/'unreal/SeaplaneVR/Content';s=getattr(U,KEY,None)
 owners=[json.loads(p.read_text(encoding='utf-8-sig')) for p in (N.ROOT/'gates/mcp').glob('aaa52-canopy-finish-*/editor-process.json')];assert sum(o['pid']==os.getpid() for o in owners)==1
 if mode in ('MOTION_STATUS','MOTION_CANCEL'):
  assert s and s.get('motion',{}).get('run_id')==run_id
  if mode.endswith('CANCEL') and s['motion']['active']:s['motion']['finish']('Explicit cancellation')
  return json.dumps(s['motion']['record'])
 assert not s or not s.get('motion',{}).get('active')
 out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',pid=os.getpid(),mode=mode,whole_goal_accepted=False)
 def verify():
  N.clean_world(False);V.C.equal(observe(),s['after'],'Declared canopy diagnostic state only')
  assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1.umap')==s.get('saved_map_sha',saved['map_sha256']);assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData.uasset')==saved['built_data_sha256']
  for a,b in [('parent','signature'),('sky_parent','sky_signature'),('beach_parent','beach_signature')]:assert W.graph_proof(N,U.load_asset(saved[a]))[0]==saved[b]
 def select(value):
  mapping=s['candidates'] if value is True or value=='Surface01' else {};assert not mapping or len(mapping)==5;expected=copy.deepcopy(s['before'])
  for g in s['groups']:
   c=U.find_object(None,g['component']);row=expected['actors'][g['actor']]['components'][g['component']]
   for i,path in enumerate(g['materials']):
    if path in s['candidates']:c.get_owner().modify();c.modify();c.set_material(i,U.load_asset(mapping.get(path,path)))
   for key in ('materials','override_materials'):row[key]=[mapping.get(x,x) for x in row[key]]
  s.update(after=expected,selected='Surface01' if mapping else 'Original');verify()
 try:
  if mode=='LOAD_SAVED':
   assert not s;N.clean_world();proof=json.loads((H/'saved-candidate.json').read_text());assert proof['pid']!=os.getpid();world=observe();V.C.equal(world,json.loads(gzip.decompress((H/'world-candidate.json.gz').read_bytes())),'Fresh saved CanopySurface01 world');s=dict(pid=os.getpid(),before=json.loads(gzip.decompress((H/'world-before.json.gz').read_bytes())),after=world,camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),view_mode=U.AutomationLibrary.get_editor_active_viewport_view_mode(),groups=json.loads((H/'groups.json').read_text()),materials=json.loads((H/'materials.json').read_text()),candidates=json.loads((H/'prepared.json').read_text())['materials'],selected='Surface01',saved=True,saved_map_sha=proof['map_sha256']);setattr(U,KEY,s);verify();runpy.run_path(str(H/'scope.py'))['run'](N,s,H,observe)
   for path,digest in proof['new_packages'].items():assert N.sha(content/path)==digest,path
   proof.update(result='CANOPY_SURFACE_FRESH_EDITOR_VERIFIED',save_pid=proof['pid'],pid=os.getpid(),mode=mode);N.write(H/'saved-manifest.json',proof);r.update(result=proof['result'],map_sha256=proof['map_sha256'],materials=5)
  elif mode=='INSPECT':
   assert not s;N.clean_world();world=observe();V.C.equal(world,json.loads(gzip.decompress((H/'world-baseline.json.gz').read_bytes())),'Exact saved AAA51 world')
   groups=json.loads((H.with_name('tree-breeze-v001')/'groups.json').read_text());s=dict(pid=os.getpid(),before=world,after=copy.deepcopy(world),camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),view_mode=U.AutomationLibrary.get_editor_active_viewport_view_mode(),selected='Original',groups=groups,materials={},candidates={});setattr(U,KEY,s)
   for g in groups:
    c=U.find_object(None,g['component']);g['mesh']=c.static_mesh.get_path_name();g['materials']=[c.get_material(i).get_path_name() for i in range(c.get_num_materials())];assert c.get_instance_count()==g['count']
    g['settings']={k:str(c.get_editor_property(k)) for k in ('bounds_scale','evaluate_world_position_offset','world_position_offset_disable_distance','num_custom_data_floats','cast_shadow')}
    for src in g['materials']:
     if src in s['materials']:continue
     mat=U.load_asset(src);sig,graph=W.graph_proof(N,mat);extras={}
     for prop in ('max_world_position_offset_displacement','dithered_lod_transition','used_with_instanced_static_meshes','shading_model','two_sided','tangent_space_normal'):extras[prop]=str(mat.get_editor_property(prop))
     outputs={}
     for name in ('MP_OPACITY_MASK','MP_AMBIENT_OCCLUSION','MP_SUBSURFACE_COLOR'):
      prop=getattr(U.MaterialProperty,name);n=E.get_material_property_input_node(mat,prop);outputs[name]=dict(node=n.get_path_name() if n else None,output=E.get_material_property_input_node_output_name(mat,prop))
     textures={n.get_name():n.get_editor_property('texture').get_path_name() for n in E.get_material_expressions(mat) if isinstance(n,(U.MaterialExpressionTextureObject,U.MaterialExpressionTextureSample)) and n.get_editor_property('texture')}
     s['materials'][src]=dict(signature=sig,graph=graph,extras=extras,extra_outputs=outputs,textures=textures)
   N.write(H/'groups.json',groups);N.write(H/'materials.json',s['materials']);(H/'world-before.json.gz').write_bytes(gzip.compress(json.dumps(world).encode(),mtime=0));verify();r.update(result='CANOPY_FINISH_INSPECTED',actors=len(world['actors']),groups=len(groups),plants=sum(g['count'] for g in groups),materials=len(s['materials']))
  else:
   assert s and s['pid']==os.getpid();verify()
   if mode=='SAVE':
    assert s['selected']=='Surface01' and not s.get('saved');assert json.loads((H/'visual-review.json').read_text())['decision']=='retain_working_revision';runpy.run_path(str(H/'scope.py'))['run'](N,s,H,observe);file=content/'SeaplaneVR/Maps/L_IslandJourney_V1.umap';backup=H/'JourneyBeforeCanopySurface.umap.rollback';assert not backup.exists();backup.write_bytes(file.read_bytes());assert N.sha(backup)==saved['map_sha256'];assert level.save_current_level();N.clean_world();proof=copy.deepcopy(saved)
    for key in ('save_pid','terrain_mesh_bindings','water_material_bindings','stone_heights_changed','unassigned_fbx_placeholder_materials','receipt_recovery','material_bindings'):proof.pop(key,None)
    proof.update(result='CANOPY_SURFACE_SAVED_REOPEN_REQUIRED',pid=os.getpid(),mode=mode,map_sha256=N.sha(file),prior_map_sha256=saved['map_sha256'],near_leaf_materials=5,near_leaf_bindings=18,new_packages={p.relative_to(content).as_posix():N.sha(p) for p in (content/'SeaplaneVR/Islands/Island02/CanopyFinish_V1Trial').glob('*.uasset')});assert len(proof['new_packages'])==5;s.update(saved=True,saved_map_sha=proof['map_sha256']);verify();N.write(H/'saved-candidate.json',proof);(H/'world-candidate.json.gz').write_bytes(gzip.compress(json.dumps(observe()).encode(),mtime=0));r.update(result=proof['result'],map_sha256=proof['map_sha256'])
   elif mode=='SCOPE_PROOF':r.update(runpy.run_path(str(H/'scope.py'))['run'](N,s,H,observe));verify()
   elif mode=='MOTION_START':return runpy.run_path(str(H/'motion.py'))['start'](N,s,out,run_id,observe)
   elif mode=='TIMING_START':return runpy.run_path(str(H/'perf.py'))['start'](N,s,out,run_id,observe,select,True)
   elif mode=='PREPARE':
    assert s['selected']=='Original';r.update(runpy.run_path(str(H/'prepare.py'))['run'](N,s,H,DEST));verify()
   elif mode in ('SELECT_CANDIDATE','SELECT_ORIGINAL'):
    select(mode=='SELECT_CANDIDATE');r.update(result='CANOPY_SURFACE_SELECTED',selected=s['selected'],bindings=18)
   elif mode=='INSPECT_TEXTURES':
    textures={}
    for m in s['materials'].values():
     for path in m['textures'].values():
      if path in textures:continue
      t=U.load_asset(path);data=t.get_editor_property('asset_import_data');textures[path]=dict(source_files=list(data.extract_filenames()),size=[t.blueprint_get_size_x(),t.blueprint_get_size_y()],settings={k:str(t.get_editor_property(k)) for k in ('srgb','compression_settings','filter','mip_gen_settings','lod_bias','max_texture_size','flip_green_channel','do_scale_mips_for_alpha_coverage','alpha_coverage_thresholds')})
    N.write(H/'textures.json',textures);r.update(result='CANOPY_TEXTURES_INSPECTED',textures=len(textures))
   elif mode.startswith('VIEW_'):
    views=json.loads((N.ROOT/'scripts/game/new_island_art_views.json').read_text())['views'];views.update(json.loads((H.with_name('foliage-transition-v001')/'pilot-views.json').read_text()));views.update(canopy_detail=dict(position=[77,196,72],target=[65,224,48]),bowl_waterline=dict(position=[0,145,1.4],target=[0,238,20]));name={'VIEW_CLOSE':'pilot_close','VIEW_MID':'pilot_mid','VIEW_CANOPY':'canopy_detail','VIEW_BOWL':'bowl_waterline','VIEW_BEACH':'beach_to_water','VIEW_AERIAL':'whole_island'}[mode];p=json.loads((H.with_name('massing-v035')/'runtime-config.json').read_text());p['review_cameras_local_m']=views;r.update(N.capture_view(p,out,name));r.update(selected=s['selected'],camera=views[name])
   elif mode in ('UNLIT','LIT'):
    U.AutomationLibrary.set_editor_active_viewport_view_mode(U.ViewModeIndex.VMI_UNLIT if mode=='UNLIT' else s['view_mode']);r.update(result='VIEW_MODE_SELECTED')
   elif mode=='CLOSE':
    assert s['selected']=='Original' or s.get('saved');U.AutomationLibrary.set_editor_active_viewport_view_mode(s['view_mode']);verify();N.clean_world();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);r['result']='CANOPY_FINISH_CLOSED';N.write(out/'result.json',r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
   else:raise ValueError(mode)
  N.write(out/'result.json',r);return json.dumps(r)
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
