"""Water-only local cubemap authoring through serial official Unreal MCP."""
from pathlib import Path
import json,gzip,copy,os,traceback,runpy
H=Path(__file__).parent;P=H.with_name('crown-lod-v001');KEY='_island02_water_bake1';DEST='/Game/SeaplaneVR/Islands/Island02/WaterBake_V1Trial'

def main(N,mode,run_id):
 U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');R=N.module('probe_production_water');V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');actors=U.get_editor_subsystem(U.EditorActorSubsystem);ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);content=N.ROOT/'unreal/SeaplaneVR/Content';record=json.loads((P/'saved-manifest.json').read_text());observe=lambda:O.observe(U,V);s=getattr(U,KEY,None)
 def verify():
  assert s and s['pid']==os.getpid() and not level.is_in_play_in_editor();expected=copy.deepcopy(s['before'])
  if s.get('actor'):expected['actors'][s['actor']]=s['capture_world']
  if s.get('selected'):
   c=U.find_object(None,s['component']);row=expected['actors'][c.get_owner().get_path_name()]['components'][s['component']];row['materials']=row['override_materials']=[s['candidate']]
  V.C.equal(observe(),expected,'Only declared local water binding');proof=json.loads((H/'saved-candidate.json').read_text()) if s.get('saved') else record;assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1.umap')==proof['map_sha256'];assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData.uasset')==record['built_data_sha256'];assert not U.EditorLoadingAndSavingUtils.get_dirty_content_packages()
 if mode in ('PERF_STATUS','MOTION_STATUS','MOTION_CANCEL'):
  assert s and s.get('motion',{}).get('run_id')==run_id
  if mode=='MOTION_CANCEL' and s['motion']['active']:s['motion']['finish']('Explicit cancellation')
  return json.dumps(s['motion']['record'])
 assert not s or not s.get('motion',{}).get('active')
 out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',mode=mode,pid=os.getpid(),whole_goal_accepted=False)
 try:
  if mode=='INSPECT':
   N.clean_world();assert not s;world=observe();V.C.equal(world,json.loads(gzip.decompress((P/'world-candidate.json.gz').read_bytes())),'Original CrownLOD world');c=U.load_object(None,W.recipe()['component']);mi=c.get_material(0);mat=mi.get_editor_property('parent');sig,graph=W.graph_proof(N,mat);assert sig=='5aadadf1d42fc79646973165f432daa522088a76f0f593a436c3a9b1809434b2'
   s=dict(pid=os.getpid(),before=world,component=c.get_path_name(),material=mi.get_path_name(),parent=mat.get_path_name(),camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),selected=False);setattr(U,KEY,s);verify();s['clip']=U.SystemLibrary.get_console_variable_int_value('r.AllowGlobalClipPlane');assert s['clip']==0
   specs={U.SceneCaptureComponentCube:['capture_source','capture_every_frame','capture_on_movement','texture_target','capture_rotation','max_view_distance_override','lod_distance_factor','show_flag_settings'],U.TextureRenderTargetCube:['size_x','hdr','auto_generate_mips','srgb','target_gamma'],U.TextureRenderTargetCubeFactoryNew:['width','format']}
   fields={}
   for cls,keys in specs.items():
    obj=U.get_default_object(cls);fields[cls.__name__]={}
    for k in keys:
     try:fields[cls.__name__][k]=R.encode(obj.get_editor_property(k))
     except Exception as exc:fields[cls.__name__][k]=dict(unavailable=str(exc))
   r.update(result='WATER_BAKE1_INSPECTED',actors=len(world['actors']),signature=sig,component_transform=R.encode(c.get_world_transform()),fields=fields,api=dict(create_cube=U.RenderingLibrary.render_target_create_static_texture_cube_editor_only.__doc__,capture=U.SceneCaptureComponentCube.capture_scene.__doc__),clip=s['clip']);N.write(H/'inspection.json',dict(r,graph=graph));(H/'world-before.json.gz').write_bytes(gzip.compress(json.dumps(world).encode()))
  elif mode=='LOAD_SAVED':
   N.clean_world();assert not s;proof=json.loads((H/'saved-candidate.json').read_text());world=observe();V.C.equal(world,json.loads(gzip.decompress((H/'world-candidate.json.gz').read_bytes())),'Fresh saved water world');s=dict(pid=os.getpid(),before=json.loads(gzip.decompress((H/'world-before.json.gz').read_bytes())),component=W.recipe()['component'],material=json.loads((H/'inspection.json').read_text())['graph']['material'].replace('/M_BeachProfile02_Water.','/MI_BeachProfile02_Water.').replace('.M_BeachProfile02_Water','.MI_BeachProfile02_Water'),parent=json.loads((H/'inspection.json').read_text())['graph']['material'],camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),selected=True,candidate=DEST+'/MI_WaterBake01.MI_WaterBake01',saved=True);setattr(U,KEY,s);verify();r.update(runpy.run_path(str(H/'scope-proof.py'))['verify'](N,s,H,P))
   for path,digest in proof['new_packages'].items():assert N.sha(content/path)==digest
   r.update(proof,result='WATER_BAKE1_FRESH_EDITOR_VERIFIED',mode=mode,pid=os.getpid(),save_pid=proof['pid']);N.write(H/'saved-manifest.json',r)
  else:
   verify()
   if mode=='VIEW_HOME':r.update(W.home_view(N,out))
   elif mode=='PREPARE_CAPTURE':
    assert not s.get('actor') and not U.EditorAssetLibrary.list_assets(DEST,True,False)
    rt=U.AssetToolsHelpers.get_asset_tools().create_asset('RT_LagoonBake01',DEST,U.TextureRenderTargetCube,U.TextureRenderTargetCubeFactoryNew());assert rt;rt.set_editor_property('size_x',1024);rt.set_editor_property('hdr',True);rt.set_editor_property('srgb',False);assert U.EditorAssetLibrary.save_loaded_asset(rt,False);s['rt']=rt.get_path_name()
    a=actors.spawn_actor_from_class(U.SceneCaptureCube,U.Vector(243669.6,324892.8,100),U.Rotator(pitch=0,yaw=0,roll=0));assert a;a.set_actor_label('Island02_WaterBake_OfflineCapture');c=a.get_component_by_class(U.SceneCaptureComponentCube);assert c
    c.set_editor_property('capture_every_frame',False);c.set_editor_property('capture_on_movement',False);c.set_editor_property('capture_rotation',False);c.set_editor_property('max_view_distance_override',60000.0);c.set_editor_property('lod_distance_factor',1.0);c.hide_component(U.find_object(None,s['component']));c.set_editor_property('texture_target',rt);s['actor']=a.get_path_name();s['capture_component']=c.get_path_name();s['capture_world']=observe()['actors'][s['actor']];verify();r.update(result='WATER_BAKE1_CAPTURE_PREPARED_DISABLED',actor=s['actor'],component=s['capture_component'],target=s['rt'],position=N.xyz(a.get_actor_location()),properties={k:R.encode(c.get_editor_property(k)) for k in ['capture_source','capture_every_frame','capture_on_movement','texture_target','capture_rotation','max_view_distance_override','lod_distance_factor']});N.write(H/'capture-recipe.json',r)
   elif mode=='CAPTURE':
    assert s.get('actor') and not s.get('captured');c=U.find_object(None,s['capture_component']);assert not c.get_editor_property('capture_every_frame') and not c.get_editor_property('capture_on_movement');c.capture_scene();s['captured']=True;verify();r.update(result='WATER_BAKE1_SINGLE_CAPTURE_REQUESTED',target=s['rt'])
   elif mode=='SAVE_CUBE':
    assert s.get('captured') and not s.get('cube');rt=U.load_asset(s['rt']);cube=U.RenderingLibrary.render_target_create_static_texture_cube_editor_only(rt,DEST+'/T_LagoonReflection01',U.TextureCompressionSettings.TC_HDR_COMPRESSED,U.TextureMipGenSettings.TMGS_SIMPLE_AVERAGE);assert cube;assert cube.get_path_name()==DEST+'/T_LagoonReflection01.T_LagoonReflection01';assert not cube.get_editor_property('srgb');assert U.EditorAssetLibrary.save_loaded_asset(cube,False);s['cube']=cube.get_path_name();a=U.find_object(None,s['actor']);assert actors.destroy_actor(a);s.pop('actor');s.pop('capture_world');verify();r.update(result='WATER_BAKE1_CUBE_SAVED_CAPTURE_REMOVED',cube=s['cube'],properties={k:R.encode(cube.get_editor_property(k)) for k in ['srgb','compression_settings','mip_gen_settings','never_stream']});N.write(H/'cube-saved.json',r)
   elif mode=='PREPARE_MATERIAL':
    assert s.get('cube') and not s.get('actor');helper=H/'prepare-material.py';(out/'executed-material.py').write_bytes(helper.read_bytes());r.update(runpy.run_path(str(helper))['prepare'](N,s,DEST,out));verify()
   elif mode in ('SELECT_BASELINE','SELECT_CANDIDATE'):
    assert s.get('candidate') and not s.get('actor');wanted=mode=='SELECT_CANDIDATE';c=U.find_object(None,s['component']);c.set_material(0,U.load_asset(s['candidate'] if wanted else s['material']));s['selected']=wanted;verify();r.update(result='WATER_BAKE1_PREVIEW_SELECTED',selected=wanted)
   elif mode=='PERF_ABAB':
    assert not s.get('actor');helper=H/'perf.py';(out/'executed-perf.py').write_bytes(helper.read_bytes())
    def select(wanted):
     U.find_object(None,s['component']).set_material(0,U.load_asset(s['candidate'] if wanted else s['material']));s['selected']=wanted
    return runpy.run_path(str(helper))['start'](N,s,out,run_id,observe,select,True)
   elif mode=='MOTION_START':
    assert not s.get('actor');helper=H/'motion.py';(out/'executed-motion.py').write_bytes(helper.read_bytes());return runpy.run_path(str(helper))['start'](N,s,out,run_id,observe)
   elif mode.startswith('VIEW_'):
    p=json.loads((H.with_name('massing-v035')/'runtime-config.json').read_text());views=json.loads((N.ROOT/'scripts/game/new_island_art_views.json').read_text())['views'];views.update(json.loads((H.with_name('cliff-cage-v063')/'native-config.json').read_text())['camera_overrides']);views.update(water_detail=dict(position=[5,180,1.5],target=[0,60,4]));p['review_cameras_local_m']=views;name={'VIEW_WATER':'water_detail','VIEW_BEACH':'beach_to_water','VIEW_OVERHEAD':'lagoon_overhead','VIEW_ARCH':'arch_passage'}[mode];r.update(N.capture_view(p,out,name));r['selected']=s['selected']
   elif mode=='SCOPE_PROOF':r.update(runpy.run_path(str(H/'scope-proof.py'))['verify'](N,s,H,P))
   elif mode=='SAVE':
    assert s.get('selected') and not s.get('saved') and not s.get('actor');r.update(runpy.run_path(str(H/'scope-proof.py'))['verify'](N,s,H,P));mapfile=content/'SeaplaneVR/Maps/L_IslandJourney_V1.umap';backup=H/'JourneyBeforeWaterBake.umap.rollback';assert not backup.exists();backup.write_bytes(mapfile.read_bytes());assert N.sha(backup)==record['map_sha256'];assert {p.get_path_name() for p in U.EditorLoadingAndSavingUtils.get_dirty_map_packages()}=={N.MAP};assert level.save_current_level();N.clean_world();r.update(result='WATER_BAKE1_SAVED_REOPEN_REQUIRED',map_sha256=N.sha(mapfile),built_data_sha256=N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData.uasset'),prior_map_sha256=record['map_sha256'],source_sha256=record['source_sha256'],tree_source_sha256=record['tree_source_sha256'],new_packages={p.relative_to(content).as_posix():N.sha(p) for p in (content/'SeaplaneVR/Islands/Island02/WaterBake_V1Trial').glob('*.uasset')},actors=584,plants=1162);N.write(H/'saved-candidate.json',r);s['saved']=True;verify();(H/'world-candidate.json.gz').write_bytes(gzip.compress(json.dumps(observe()).encode(),mtime=0))
   elif mode=='CLOSE':
    assert not s.get('actor');dirty=[p.get_path_name() for p in U.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
    if s.get('saved'):N.clean_world()
    else:assert not s.get('selected');V.C.equal(observe(),s['before'],'Original world');assert set(dirty)<={N.MAP}
    ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);r.update(result='WATER_BAKE1_CLOSE_REQUESTED',saved=bool(s.get('saved')),discard_map_preview=dirty);N.write(out/'result.json',r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
   else:raise ValueError(mode)
  N.write(out/'result.json',r);return json.dumps(r)
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
