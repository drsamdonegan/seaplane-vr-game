"""Localized reflected cliff caustics; serial native material authoring and review."""
from pathlib import Path
import json,gzip,re,os,copy,traceback,runpy
H=Path(__file__).parent;P=H.with_name('lagoon-load-v001');KEY='_island02_reflected_caustics1'
DEST='/Game/SeaplaneVR/Islands/Island02/ReflectedCaustics_V1Trial'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def norm(w):return json.loads(re.sub(r'0x[0-9A-Fa-f]+','ADDR',json.dumps(w)))
def main(N,mode,run_id):
 U=N.U;E=U.MaterialEditingLibrary;V=N.module('make_navigation_scene');W=N.module('new_island_water_native');O=N.module('assign_production_cockpit');observe=lambda:norm(O.observe(U,V));ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);s=getattr(U,KEY,None);light=runpy.run_path(str(H.with_name('lagoon-water-v001')/'caustic-study.py'))['light_state']
 assert read(N.ROOT/'gates/mcp/aaa95-reflected-caustics-1/editor-process.json')['pid']==os.getpid()
 if mode in ('MOTION_STATUS','MOTION_CANCEL'):
  assert s and s.get('motion');motion=s['motion']
  if mode=='MOTION_CANCEL' and motion['active']:motion['finish']('Requested cancellation')
  return json.dumps(motion['record'])
 assert not s or not s.get('motion',{}).get('active')
 out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',mode=mode,pid=os.getpid(),whole_goal_accepted=False)
 def params(mi):
  R=N.module('probe_production_water');return {kind:{str(n):R.encode(getattr(E,'get_material_instance_'+kind+'_parameter_value')(mi,n)) for n in getattr(E,'get_'+kind+'_parameter_names')(mi)} for kind in ('scalar','vector','texture')}
 def verify():
  N.clean_world(False);V.C.equal(observe(),s['after'],'Only declared limestone material substitution');V.C.equal(light(U,s['sun_component']),s['sun_before'],'Sun and existing underwater caustics exact');assert N.sha(N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap')==s.get('map_sha',read(P/'production-manifest.json')['map_sha256']);assert N.sha(N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData.uasset')==read(P/'production-manifest.json')['built_data_sha256'];assert not U.EditorLoadingAndSavingUtils.get_dirty_content_packages()
 def select(candidate):
  path=read(H/'candidate.json')['material'] if candidate else s['original'];c=U.find_object(None,s['target']);c.set_material(0,U.load_asset(path));row=s['after']['actors'][c.get_owner().get_path_name()]['components'][s['target']]
  for key in ('materials','override_materials'):row[key][0]=path
  s['selected']=candidate;verify()
 try:
  if mode in ('OPEN','OPEN_PRODUCTION'):
   assert not s;N.clean_world();saved=read((H if mode=='OPEN_PRODUCTION' else P)/'production-manifest.json');w=observe();V.C.equal(w,norm(json.loads(gzip.decompress(((H if mode=='OPEN_PRODUCTION' else P)/'production-world.json.gz').read_bytes()))),'Fresh625actor saved production exact');a=next(a for a in w['actors'].values() if a['label']=='Island02_Continuous69_Diagnostic');cp=next(k for k,c in a['components'].items() if c.get('mesh'));mi=U.find_object(None,cp).get_material(0);sun=next(a for a in w['actors'].values() if a['label']=='Sun');sc=next(k for k,c in sun['components'].items() if c['class'].endswith('.DirectionalLightComponent'));s=dict(pid=os.getpid(),before=w,after=copy.deepcopy(w),camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),target=cp,original=mi.get_path_name(),selected=mode=='OPEN_PRODUCTION',saved=mode=='OPEN_PRODUCTION',map_sha=saved['map_sha256'],sun_component=sc,sun_before=light(U,sc));setattr(U,KEY,s)
   # Water must be shader-ready before any comparison; no asset mutation.
   water=read(P/'candidate.json')
   for path in (water['parent'],water['material']):E.get_statistics(U.load_asset(path))
   if mode=='OPEN':
    parent=mi.get_editor_property('parent');signature,graph=W.graph_proof(N,parent);atlas=U.load_asset(read(H/'recipe.json')['atlas']);assert isinstance(atlas,U.Texture2D);textures={n.get_name():n.get_editor_property('texture').get_path_name() for n in E.get_material_expressions(parent) if isinstance(n,(U.MaterialExpressionTextureObject,U.MaterialExpressionTextureSample)) and n.get_editor_property('texture')};record=dict(component=cp,material=mi.get_path_name(),parent=parent.get_path_name(),signature=signature,graph=graph,parameters=params(mi),textures=textures,atlas=dict(path=atlas.get_path_name(),dimensions=[atlas.blueprint_get_size_x(),atlas.blueprint_get_size_y()],srgb=atlas.get_editor_property('srgb')),sun=s['sun_before']);N.write(H/'inspection.json',record);assert graph['outputs']['MP_EMISSIVE_COLOR']['node'] is None
   else:
    m=read(H/'candidate.json')
    for path in (m['parent'],m['material']):E.get_statistics(U.load_asset(path))
    N.write(H/'fresh-production.json',dict(result='REFLECTED_CAUSTICS_FRESH_PRODUCTION_VERIFIED',pid=os.getpid(),map_sha256=s['map_sha']))
   r.update(result='REFLECTED_CAUSTICS_WORLD_INSPECTED',actors=625,component=cp,material=mi.get_path_name())
  else:
   assert s and s['pid']==os.getpid();verify()
   if mode in ('PREPARE','PREPARE_V2'):
    revision='02' if mode=='PREPARE_V2' else '01';assert not s['selected'];assert not U.EditorAssetLibrary.does_asset_exist(DEST+'/M_ReflectedCaustics'+revision);old=read(H/'inspection.json');cfg=read(H/'recipe.json');source=U.load_asset(old['parent']);assert W.graph_proof(N,source)[0]==old['signature'];parent=U.EditorAssetLibrary.duplicate_asset(old['parent'],DEST+'/M_ReflectedCaustics'+revision);assert parent;G=N.module('build_forest_floor_materials').Graph;g=G(parent);nodes={n.get_name():n for n in E.get_material_expressions(parent)};base=nodes[old['graph']['outputs']['MP_BASE_COLOR']['node'].rsplit(':',1)[1]]
    def v2(values):return g.node('Constant2Vector',r=values[0],g=values[1])
    inputs=dict(T=g.node('TextureObject',texture=U.load_asset(cfg['atlas']),sampler_type=U.MaterialSamplerType.SAMPLERTYPE_MASKS),P=g.node('WorldPosition'),N=g.node('VertexNormalWS'),Camera=g.node('CameraPositionWS'),Time=g.node('Time'),Base=base,Centre=v2(cfg['centre_cm']),Radius=v2(cfg['radius_fade_cm']),Rise=v2(cfg['height_rise_cm']),Height=v2(cfg['height_fade_cm']),ViewFade=v2(cfg['view_fade_cm']),Tile=v2([cfg['horizontal_tile_cm'],cfg['vertical_tile_cm']]),Period=g.node('Constant',r=cfg['period_seconds']),Strength=g.node('ScalarParameter',parameter_name='ReflectedCausticStrength',default_value=cfg['strength']),Colour=g.node('Constant3Vector',constant=U.LinearColor(*cfg['colour'],1)))
    output=g.custom('Localized flowing light reflected from lagoon water',(H/'reflection.hlsl').read_text(encoding='utf-8'),inputs,3);g.out(output,'EMISSIVE_COLOR');signature,graph=W.graph_proof(N,parent);expected=json.loads(json.dumps(old['graph']).replace(old['parent'],parent.get_path_name()));old_nodes={n['node']:n for n in expected['nodes']};actual_old={n['node']:n for n in graph['nodes'] if n['node'] in old_nodes};V.C.equal(actual_old,old_nodes,'All existing limestone nodes exact');V.C.equal(graph['settings'],expected['settings'],'Material settings exact')
    for name,connection in expected['outputs'].items():
     if name!='MP_EMISSIVE_COLOR':V.C.equal(graph['outputs'][name],connection,'Preserved '+name)
    errors=E.recompile_material(parent);assert errors is not None and not list(errors),str(errors);assert U.EditorAssetLibrary.save_loaded_asset(parent,False);mi=U.EditorAssetLibrary.duplicate_asset(old['material'],DEST+'/MI_ReflectedCaustics'+revision);assert mi;E.set_material_instance_parent(mi,parent);E.update_material_instance(mi);assert U.EditorAssetLibrary.save_loaded_asset(mi,False);statistics={}
    for asset in (parent,mi):
     stats=E.get_statistics(asset);statistics[asset.get_path_name()]={k:int(stats.get_editor_property(k)) for k in ('num_pixel_shader_instructions','num_vertex_shader_instructions','num_samplers')}
    current=params(mi)
    for kind,values in old['parameters'].items():
     for name,value in values.items():V.C.equal(current[kind][name],value,'Inherited '+name)
    packages=[dict(path=p.relative_to(N.ROOT).as_posix(),sha256=N.sha(p)) for p in (N.ROOT/'unreal/SeaplaneVR/Content'/DEST[6:]).glob('*.uasset')];record=dict(parent=parent.get_path_name(),material=mi.get_path_name(),signature=signature,graph=graph,parameters=current,packages=packages,compile_errors=list(errors),statistics=statistics,recipe=cfg,source_signature=old['signature']);N.write(H/'candidate.json',record);r.update(result='REFLECTED_CAUSTICS_PREPARED',statistics=statistics)
   elif mode=='VERIFY_ASSETS':
    m=read(H/'candidate.json');parent=U.load_asset(m['parent']);mi=U.load_asset(m['material']);signature,graph=W.graph_proof(N,parent);assert signature==m['signature'];V.C.equal(graph,m['graph'],'Saved reflected caustic graph exact');V.C.equal(params(mi),m['parameters'],'Saved reflected caustic parameters exact');assert mi.get_editor_property('parent')==parent;old=read(H/'inspection.json');assert W.graph_proof(N,U.load_asset(old['parent']))[0]==old['signature']
    for row in m['packages']:assert N.sha(N.ROOT/row['path'])==row['sha256'],row['path']
    for asset in (parent,mi):E.get_statistics(asset)
    r.update(result='REFLECTED_CAUSTICS_ASSETS_VERIFIED',signature=signature,packages=m['packages']);N.write(H/('asset-verification-'+str(os.getpid())+'.json'),r)
   elif mode in ('SELECT_CANDIDATE','SELECT_ORIGINAL'):select(mode=='SELECT_CANDIDATE');r.update(result='REFLECTED_CAUSTICS_SELECTED',candidate=s['selected'])
   elif mode.startswith('VIEW_'):
    name=mode.removeprefix('VIEW_').lower();p=read(H.with_name('massing-v035')/'runtime-config.json');p['review_cameras_local_m']=read(H/'views.json');r.update(N.capture_view(p,out,name));r['candidate']=s['selected']
   elif mode.startswith('MOTION_START_'):
    s['motion_kind']=mode.removeprefix('MOTION_START_').lower();return runpy.run_path(str(H/'motion.py'))['start'](N,s,out,run_id,observe)
   elif mode=='PERF_START':return runpy.run_path(str(H/'perf.py'))['start'](N,s,out,run_id,observe,select,True)
   elif mode=='PROMOTE_IN_PLACE':
    assert s['selected'] and not s.get('saved') and not (H/'production-manifest.json').exists();assert read(H/'visual-review.json')['decision']=='retain_for_production';file=N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap';backup=H/'JourneyBeforeReflectedCaustics.umap.rollback';assert not backup.exists();backup.write_bytes(file.read_bytes());assert N.sha(backup)==read(P/'production-manifest.json')['map_sha256'];c=U.find_object(None,s['target']);c.get_owner().modify();c.modify();c.set_material(0,U.load_asset(read(H/'candidate.json')['material']));assert level.save_current_level();s.update(saved=True,map_sha=N.sha(file));assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);verify();N.clean_world();(H/'production-world.json.gz').write_bytes(gzip.compress(json.dumps(observe()).encode(),mtime=0));r.update(result='REFLECTED_CAUSTICS_PRODUCTION_SAVED_REOPENED',map=N.MAP,map_sha256=s['map_sha'],built_data=N.MAP+'_BuiltData',built_data_sha256=read(P/'production-manifest.json')['built_data_sha256'],actors=625,component=s['target'],material=read(H/'candidate.json')['material'],original_material=s['original'],sun=s['sun_before'],package_pending=True);N.write(H/'production-manifest.json',r)
   elif mode=='CLOSE':
    if s['selected'] and not s.get('saved'):select(False)
    assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);verify();N.clean_world();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);r['result']='REFLECTED_CAUSTICS_CLOSED';N.write(out/'result.json',r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
   else:raise ValueError(mode)
  verify();N.write(out/'result.json',r);return json.dumps(r)
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
