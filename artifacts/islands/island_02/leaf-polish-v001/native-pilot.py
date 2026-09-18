"""Scoped leaf filtering/LOD study via serial official Unreal MCP."""
from pathlib import Path
import json,gzip,os,copy,traceback,runpy
H=Path(__file__).parent;P=H.with_name('shore-finish-v001');KEY='_island02_leaf_polish1'
DEST='/Game/SeaplaneVR/Islands/Island02/LeafPolish_V1Trial'

def main(N,mode,run_id):
 U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');R=N.module('probe_production_water');V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');F=N.module('place_foliage_rollout');observe=lambda:O.observe(U,V)
 ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);content=N.ROOT/'unreal/SeaplaneVR/Content';record=json.loads((P/'saved-manifest.json').read_text());s=getattr(U,KEY,None)
 def extras():
  fields=dict(lights={},canopy={});expected=json.loads((P/'surface-fields-verified.json').read_text())
  for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors():
   for c in a.get_components_by_class(U.LightComponentBase):
    key=a.get_actor_label()+'/'+c.get_name();fields['lights'][key]={k:R.encode(c.get_editor_property(k)) for k in expected['lights'][key]}
   if a.get_actor_label().startswith('Island02_Canopy_'):
    c=F.live_hism(a);fields['canopy'][a.get_actor_label()]=dict(custom=list(c.get_editor_property('per_instance_sm_custom_data')),floats=c.get_editor_property('num_custom_data_floats'),lod=c.get_lod_distance_scale(),velocity=c.get_editor_property('world_position_offset_writes_velocity'),count=c.get_instance_count())
  mi=U.load_asset('/Game/SeaplaneVR/Islands/Island02/ShoreFinish_V1Trial/MI_ShoreFinish03');fields['beach']={str(n):E.get_material_instance_scalar_parameter_value(mi,n) for n in E.get_scalar_parameter_names(mi)}
  return fields
 def verify():
  assert s and s['pid']==os.getpid() and not level.is_in_play_in_editor();V.C.equal(observe(),s['after'],'Leaf study whole world');V.C.equal(extras(),s['extras'],'Leaf study protected extras');assert not U.EditorLoadingAndSavingUtils.get_dirty_content_packages()
  assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1.umap')==s.get('saved_map_sha',record['map_sha256']);assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData.uasset')==record['built_data_sha256']
 if mode in ('PERF_STATUS','PERF_CANCEL','MOTION_STATUS','MOTION_CANCEL'):
  assert s and s.get('motion',{}).get('run_id')==run_id
  if mode.endswith('_CANCEL') and s['motion']['active']:s['motion']['finish']('Explicit cancellation')
  return json.dumps(s['motion']['record'])
 assert not s or not s.get('motion',{}).get('active')
 out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',mode=mode,pid=os.getpid(),whole_goal_accepted=False)
 try:
  if mode=='INSPECT':
   N.clean_world();assert not s;world=observe();V.C.equal(world,json.loads(gzip.decompress((P/'world-candidate.json.gz').read_bytes())),'Current ShoreFinish world');fields=extras();V.C.equal(fields,json.loads((P/'surface-fields-verified.json').read_text()),'Current protected fields');s=dict(pid=os.getpid(),before=world,after=world,extras=fields,camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),applied=False);setattr(U,KEY,s);verify()
   rows=[];materials={};textures={};sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem)
   for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors():
    if not a.get_actor_label().startswith('Island02_Canopy_'):continue
    c=F.live_hism(a);mesh=c.static_mesh;rows.append(dict(actor=a.get_path_name(),label=a.get_actor_label(),component=c.get_path_name(),count=c.get_instance_count(),mesh=mesh.get_path_name(),triangles=[mesh.get_num_triangles(i) for i in range(mesh.get_num_lods())],screens=list(sub.get_lod_screen_sizes(mesh)),lod=c.get_lod_distance_scale(),materials=[m.get_path_name() for m in c.get_materials()],properties={k:R.encode(c.get_editor_property(k)) for k in ('cast_shadow','cast_dynamic_shadow','cast_static_shadow','instance_start_cull_distance','instance_end_cull_distance','forced_lod_model','min_lod','bounds_scale')}))
    for m in c.get_materials():
     if 'M_Leaves' not in m.get_name() or m.get_path_name() in materials:continue
     sig,graph=W.graph_proof(N,m);materials[m.get_path_name()]=dict(signature=sig,graph=graph,extra={p:R.encode(m.get_editor_property(p)) for p in ('opacity_mask_clip_value','two_sided','shading_model')},outputs={p:dict(node=R.encode(E.get_material_property_input_node(m,getattr(U.MaterialProperty,p))),output=E.get_material_property_input_node_output_name(m,getattr(U.MaterialProperty,p))) for p in ('MP_OPACITY_MASK','MP_SUBSURFACE_COLOR')})
     for t in E.get_used_textures(m):
      if t.get_path_name() in textures:continue
      props={}
      for k in ('srgb','compression_settings','filter','mip_gen_settings','lod_bias','lod_group','max_texture_size','never_stream','do_scale_mips_for_alpha_coverage','alpha_coverage_thresholds','adjust_brightness','adjust_brightness_curve','adjust_saturation','flip_green_channel'):
       try:props[k]=R.encode(t.get_editor_property(k))
       except Exception as exc:props[k]=str(exc)
      textures[t.get_path_name()]=dict(size=[t.blueprint_get_size_x(),t.blueprint_get_size_y()],properties=props)
   s['rows']=rows;s['materials']=materials;s['textures']=textures;N.write(H/'inspection.json',dict(rows=rows,materials=materials,textures=textures));(H/'world-before.json.gz').write_bytes(gzip.compress(json.dumps(world).encode()));N.write(H/'extras-before.json',fields);r.update(result='LEAF_POLISH1_INSPECTED',groups=len(rows),instances=sum(x['count'] for x in rows),leaf_materials=len(materials),textures=textures)
  elif mode=='LOAD_SAVED':
   N.clean_world();assert not s;proof=json.loads((H/'saved-candidate.json').read_text());world=observe();V.C.equal(world,json.loads(gzip.decompress((H/'world-candidate.json.gz').read_bytes())),'Fresh saved leaf world');inspection=json.loads((H/'inspection.json').read_text());coverage=json.loads((H/'coverage-proof.json').read_text());s=dict(pid=os.getpid(),before=json.loads(gzip.decompress((H/'world-before.json.gz').read_bytes())),after=world,extras=json.loads((H/'extras-before.json').read_text()),camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),applied=True,saved=True,saved_map_sha=proof['map_sha256'],rows=inspection['rows'],materials=inspection['materials'],textures=inspection['textures'],candidate=coverage['materials']);setattr(U,KEY,s);verify()
   for path,digest in proof['new_packages'].items():assert N.sha(content/path)==digest,path
   for path,row in coverage['graphs'].items():assert W.graph_proof(N,U.load_asset(path))[0]==row['signature'],path
   textures={}
   for src,path in coverage['textures'].items():
    t=U.load_asset(path);assert t.get_editor_property('do_scale_mips_for_alpha_coverage');threshold=R.encode(t.get_editor_property('alpha_coverage_thresholds'));assert threshold==([.6665,0,0,0] if 'Leaves_Alpha' in src else [0,0,0,.6665]);textures[path]=threshold
   for src,row in s['materials'].items():assert W.graph_proof(N,U.load_asset(src))[0]==row['signature'],src
   r.update(proof,result='LEAF_POLISH1_FRESH_EDITOR_VERIFIED',mode=mode,pid=os.getpid(),save_pid=proof['pid'],textures=textures,plants=sum(x['count'] for x in s['rows']));N.write(H/'saved-manifest.json',r);N.write(H/'surface-fields-verified.json',extras());(H/'world-reopened.json.gz').write_bytes(gzip.compress(json.dumps(world).encode()))
  elif mode=='RECOVER_PREPARE':
   assert s and not s['applied'];V.C.equal(observe(),s['before'],'Failed prepare did not change world');dirty=[p.get_path_name() for p in U.EditorLoadingAndSavingUtils.get_dirty_content_packages()];assert dirty==[DEST+'/M_Leaves01'],dirty;assert not (content/(DEST[6:]+'/M_Leaves01.uasset')).exists();N.write(out/'inspected-owned-unsaved.json',dict(dirty=dirty,world_unchanged=True));assert U.EditorAssetLibrary.delete_asset(DEST+'/M_Leaves01');verify();r.update(result='OWNED_UNSAVED_DUPLICATE_REMOVED')
  else:
   verify()
   if mode.startswith('VIEW_'):
    p=json.loads((H.with_name('massing-v035')/'runtime-config.json').read_text());views=json.loads((N.ROOT/'scripts/game/new_island_art_views.json').read_text())['views'];views.update(json.loads((H.with_name('cliff-cage-v063')/'native-config.json').read_text())['camera_overrides']);views['canopy_detail']=dict(position=[77,196,72],target=[65,224,48]);p['review_cameras_local_m']=views;name={'VIEW_CANOPY':'canopy_detail','VIEW_WHOLE':'whole_island','VIEW_BEACH':'beach_to_water','VIEW_OVERHEAD':'lagoon_overhead'}[mode];r.update(N.capture_view(p,out,name));r['view_definition']=views[name]
   elif mode=='PERF_START':
    assert s['applied'];helper=H/'perf.py';(out/'executed-perf.py').write_bytes(helper.read_bytes());return runpy.run_path(str(helper))['start'](N,s,out,run_id,observe)
   elif mode=='MOTION_START':
    helper=H/'motion.py';(out/'executed-motion.py').write_bytes(helper.read_bytes());return runpy.run_path(str(helper))['start'](N,s,out,run_id,observe)
   elif mode=='PREPARE_COVERAGE':
    assert not s['applied'];texture_map={};material_map={};proof={}
    for src,info in s['materials'].items():
     m=U.load_asset(src);old_mask=E.get_material_property_input_node(m,U.MaterialProperty.MP_OPACITY_MASK);channel=E.get_material_property_input_node_output_name(m,U.MaterialProperty.MP_OPACITY_MASK);tex=old_mask.get_editor_property('texture');clip=m.get_editor_property('opacity_mask_clip_value');assert channel in ('R','A')
     key=tex.get_path_name()
     if key not in texture_map:
      path=DEST+'/T_LeafMask'+str(len(texture_map)+1).zfill(2)
      if U.EditorAssetLibrary.does_asset_exist(path):
       assert path==DEST+'/T_LeafMask01';newtex=U.load_asset(path);assert newtex.get_editor_property('do_scale_mips_for_alpha_coverage');assert abs(newtex.get_editor_property('alpha_coverage_thresholds').x-clip)<1e-6
      else:
       newtex=U.EditorAssetLibrary.duplicate_asset(key,path);assert newtex;newtex.set_editor_property('do_scale_mips_for_alpha_coverage',True);newtex.set_editor_property('alpha_coverage_thresholds',U.Vector4(clip,0,0,0) if channel=='R' else U.Vector4(0,0,0,clip));assert U.EditorAssetLibrary.save_loaded_asset(newtex,False)
      texture_map[key]=newtex.get_path_name()
     path=DEST+'/'+m.get_name();assert not U.EditorAssetLibrary.does_asset_exist(path);newmat=U.EditorAssetLibrary.duplicate_asset(src,path);assert newmat
     # Replace all samples of the duplicated image to keep its colour/alpha coherent.
     for node in E.get_material_expressions(newmat):
      if isinstance(node,U.MaterialExpressionTextureSample):
       t=node.get_editor_property('texture')
       if t and t.get_path_name() in texture_map:node.set_editor_property('texture',U.load_asset(texture_map[t.get_path_name()]))
     errors=list(E.recompile_material(newmat));assert not errors,errors;assert U.EditorAssetLibrary.save_loaded_asset(newmat,False);material_map[src]=newmat.get_path_name();sig,graph=W.graph_proof(N,newmat);proof[newmat.get_path_name()]=dict(signature=sig,graph=graph,compile_errors=errors)
    s['candidate']=material_map;N.write(H/'coverage-proof.json',dict(textures=texture_map,materials=material_map,graphs=proof));verify();r.update(result='LEAF_POLISH1_COVERAGE_PREPARED',textures=texture_map,materials=material_map)
   elif mode=='REFINE_COVERAGE':
    assert s['applied'];proof=json.loads((H/'coverage-proof.json').read_text());threshold=(1+.333)/2
    rows=[]
    for src,target in proof['textures'].items():
     t=U.load_asset(target);previous=R.encode(t.get_editor_property('alpha_coverage_thresholds'));red='Leaves_Alpha' in src;t.set_editor_property('alpha_coverage_thresholds',U.Vector4(threshold,0,0,0) if red else U.Vector4(0,0,0,threshold));assert U.EditorAssetLibrary.save_loaded_asset(t,False);rows.append(dict(texture=target,previous=previous,current=R.encode(t.get_editor_property('alpha_coverage_thresholds'))))
    verify();r.update(result='LEAF_POLISH1_MSAA_COVERAGE_REFINED',threshold=threshold,textures=rows);N.write(H/'coverage-msaa.json',r)
   elif mode in ('SELECT_CANDIDATE','SELECT_BASELINE'):
    mapping=s['candidate'] if mode=='SELECT_CANDIDATE' else {};expected=copy.deepcopy(s['before'])
    for row in s['rows']:
     c=U.find_object(None,row['component']);c.modify();item=expected['actors'][row['actor']]['components'][row['component']]
     for slot,m in enumerate(row['materials']):
      if m in s['materials']:c.set_material(slot,U.load_asset(mapping.get(m,m)))
     item['materials']=[mapping.get(m,m) for m in item['materials']];item['override_materials']=[mapping.get(m,m) if m else m for m in item['override_materials']]
    s.update(after=expected,applied=bool(mapping));verify();r.update(result='LEAF_POLISH1_SELECTED',candidate=s['applied'])
   elif mode=='SAVE':
    assert s['applied'] and not s.get('saved');assert N.sha(H/'JourneyBeforeLeafPolish.umap.rollback')==record['map_sha256'];assert {p.get_path_name() for p in U.EditorLoadingAndSavingUtils.get_dirty_map_packages()}=={N.MAP};assert level.save_current_level();s.update(saved=True,saved_map_sha=N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1.umap'));N.clean_world();verify();packages={p.relative_to(content).as_posix():N.sha(p) for p in (content/DEST[6:]).glob('*.uasset')};assert len(packages)==13
    r.update(result='LEAF_POLISH1_SAVED_REOPEN_REQUIRED',map=N.MAP,map_sha256=s['saved_map_sha'],built_data=N.MAP+'_BuiltData',built_data_sha256=record['built_data_sha256'],prior_map_sha256=record['map_sha256'],source_sha256=record['source_sha256'],new_packages=packages,actors=len(s['after']['actors']),plants=sum(x['count'] for x in s['rows']));N.write(H/'saved-candidate.json',r);(H/'world-candidate.json.gz').write_bytes(gzip.compress(json.dumps(observe()).encode()));N.write(H/'surface-fields-verified.json',extras())
   elif mode=='CLOSE_SAVED':
    assert s.get('saved');N.clean_world();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);setattr(U,KEY,None);r.update(result='LEAF_POLISH1_SAVED_EDITOR_CLOSED');N.write(out/'result.json',r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
   else:raise ValueError(mode)
  N.write(out/'result.json',r);return json.dumps(r)
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
