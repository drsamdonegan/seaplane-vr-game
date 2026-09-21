"""Serial local lagoon surface study; no production save operation."""
from pathlib import Path
import json,gzip,re,os,copy,traceback,runpy
H=Path(__file__).parent;P=H.with_name('woodland-delivery-v001');KEY='_island02_lagoon_surface1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def norm(w):return json.loads(re.sub(r'0x[0-9A-Fa-f]+','ADDR',json.dumps(w)))
def main(N,mode,run_id):
 U=N.U;V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);observe=lambda:norm(O.observe(U,V));s=getattr(U,KEY,None)
 assert read(N.ROOT/'gates/mcp/aaa93-lagoon-surface-1/editor-process.json')['pid']==os.getpid()
 if mode in ('TIMING_STATUS','MOTION_STATUS','MOTION_CANCEL'):
  assert s and s.get('motion');m=s['motion']
  if mode=='MOTION_CANCEL' and m['active']:m['finish']('Requested cancellation')
  return json.dumps(m['record'])
 assert not s or not s.get('motion',{}).get('active')
 out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',mode=mode,pid=os.getpid(),whole_goal_accepted=False)
 def verify():
  N.clean_world(False);V.C.equal(observe(),s['after'],'Only declared sea material substitution');assert N.sha(N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap')==read(P/'production-manifest.json')['map_sha256'];assert N.sha(N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData.uasset')==read(P/'production-manifest.json')['built_data_sha256']
 def select(candidate):
  path=read(H/'candidate.json')['material'] if candidate else s['original'];c=U.find_object(None,s['target']);c.set_material(0,U.load_asset(path));row=s['after']['actors'][c.get_owner().get_path_name()]['components'][s['target']]
  for key in ('materials','override_materials'):row[key]=[path]
  s['selected']=candidate;verify()
 try:
  if mode=='OPEN':
   assert not s;N.clean_world();w=observe();V.C.equal(w,norm(json.loads(gzip.decompress((P/'production-world.json.gz').read_bytes()))),'Current625actor production exact');a=next(a for a in w['actors'].values() if a['label']=='GEN_Sea');cp=next(k for k,c in a['components'].items() if c.get('mesh'));mi=U.find_object(None,cp).get_material(0);mat=mi.get_editor_property('parent');base=read(H.with_name('coherent-offshore-v001')/'fields-manifest.json')['candidates']['CoastalEnvelope20'];assert mi.get_path_name()==base['material'];sig,graph=W.graph_proof(N,mat);assert sig==base['signature'];V.C.equal(graph,base['graph'],'Accepted water graph exact');s=dict(pid=os.getpid(),before=w,after=copy.deepcopy(w),camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),target=cp,original=mi.get_path_name(),selected=False);setattr(U,KEY,s);r.update(result='LAGOON_SURFACE_BASELINE_INSPECTED',actors=625,component=cp,material=mi.get_path_name(),parent=mat.get_path_name(),signature=sig);N.write(H/'native-inspection.json',r)
  else:
   assert s and s['pid']==os.getpid();verify()
   if mode=='PREPARE':r.update(runpy.run_path(str(H/'prepare.py'))['prepare'](N))
   elif mode in ('SELECT_CANDIDATE','SELECT_ORIGINAL'):select(mode=='SELECT_CANDIDATE');r.update(result='LAGOON_SURFACE_SELECTED',candidate=s['selected'])
   elif mode=='RECOMPILE_PREVIEW':
    assert s['selected'];m=read(H/'candidate.json');mat=U.load_asset(m['parent']);errors=list(E.recompile_material(mat));assert not errors,errors;E.update_material_instance(U.load_asset(m['material']));r.update(result='LAGOON_SURFACE_PREVIEW_RECOMPILED',errors=errors,content_dirty=[p.get_path_name() for p in U.EditorLoadingAndSavingUtils.get_dirty_content_packages()]);N.write(H/'recompile-preview.json',r)
   elif mode=='PREPARE_FRESH_INSTANCE':
    assert s['selected'] and not (H/'candidate-before-fresh-instance.json').exists();m=read(H/'candidate.json');dest='/Game/SeaplaneVR/Islands/Island02/LagoonSurface_V1Trial';assert not U.EditorAssetLibrary.does_asset_exist(dest+'/MI_LagoonSurface02');mi=U.AssetToolsHelpers.get_asset_tools().create_asset('MI_LagoonSurface02',dest,U.MaterialInstanceConstant,U.MaterialInstanceConstantFactoryNew());assert mi;E.set_material_instance_parent(mi,U.load_asset(m['parent']))
    for name,value in m['parameters']['scalar'].items():assert E.set_material_instance_scalar_parameter_value(mi,name,value)
    for name,value in m['parameters']['vector'].items():assert E.set_material_instance_vector_parameter_value(mi,name,U.LinearColor(*value))
    for name,value in m['parameters']['texture'].items():assert E.set_material_instance_texture_parameter_value(mi,name,U.load_asset(value))
    E.update_material_instance(mi);assert U.EditorAssetLibrary.save_loaded_asset(mi,False);N.write(H/'candidate-before-fresh-instance.json',m);m['material']=mi.get_path_name();file=N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Islands/Island02/LagoonSurface_V1Trial/MI_LagoonSurface02.uasset';m['packages']=[m['packages'][0],dict(path=file.relative_to(N.ROOT).as_posix(),sha256=N.sha(file))];N.write(H/'candidate.json',m);select(True);r.update(result='LAGOON_SURFACE_FRESH_INSTANCE_SAVED',material=mi.get_path_name(),packages=m['packages'])
   elif mode=='FINISH_FRESH_INSTANCE':
    assert s['selected'] and not (H/'candidate-before-fresh-instance.json').exists();m=read(H/'candidate.json');mi=U.load_asset('/Game/SeaplaneVR/Islands/Island02/LagoonSurface_V1Trial/MI_LagoonSurface02');assert mi and mi.get_editor_property('parent')==U.load_asset(m['parent']);E.update_material_instance(mi);r['available_scalar_names']=[str(n) for n in E.get_scalar_parameter_names(mi.get_editor_property('parent'))];N.write(out/'inspection.json',r)
    for name,value in m['parameters']['scalar'].items():E.set_material_instance_scalar_parameter_value(mi,name,value)
    for name,value in m['parameters']['vector'].items():E.set_material_instance_vector_parameter_value(mi,name,U.LinearColor(*value))
    for name,value in m['parameters']['texture'].items():E.set_material_instance_texture_parameter_value(mi,name,U.load_asset(value))
    E.update_material_instance(mi);R=N.module('probe_production_water');params={kind:{str(n):R.encode(getattr(E,'get_material_instance_'+kind+'_parameter_value')(mi,n)) for n in getattr(E,'get_'+kind+'_parameter_names')(U.load_asset(m['parent']))} for kind in ('scalar','vector','texture')};V.C.equal(params,m['parameters'],'Fresh instance all parameters match');assert U.EditorAssetLibrary.save_loaded_asset(mi,False);N.write(H/'candidate-before-fresh-instance.json',m);m['material']=mi.get_path_name();file=N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Islands/Island02/LagoonSurface_V1Trial/MI_LagoonSurface02.uasset';m['packages']=[m['packages'][0],dict(path=file.relative_to(N.ROOT).as_posix(),sha256=N.sha(file))];N.write(H/'candidate.json',m);select(True);r.update(result='LAGOON_SURFACE_FRESH_INSTANCE_SAVED',material=mi.get_path_name(),packages=m['packages'])
   elif mode=='SAVE_RECOMPILED':
    assert s['selected'] and not (H/'candidate-before-recompile.json').exists();m=read(H/'candidate.json');mat=U.load_asset(m['parent']);mi=U.load_asset(m['material']);sig,graph=W.graph_proof(N,mat);assert sig==m['signature'];V.C.equal(graph,m['graph'],'Recompile did not change graph')
    N.write(H/'candidate-before-recompile.json',m)
    for row in m['packages']:
     path=N.ROOT/row['path'];assert N.sha(path)==row['sha256'];(H/(path.name+'.rollback')).write_bytes(path.read_bytes())
    for asset in (mat,mi):assert U.EditorAssetLibrary.save_loaded_asset(asset,False)
    for row in m['packages']:row['sha256']=N.sha(N.ROOT/row['path'])
    m['fresh_recompile_note']='Initial saved candidate reproduced flat water after two fresh loads despite graph equality. Native recompile and instance update restored reviewed appearance. Explicitly saved again; another fresh render required.';N.write(H/'candidate.json',m);r.update(result='LAGOON_SURFACE_RECOMPILED_SAVED',packages=m['packages']);N.write(H/'recompiled-save.json',r)
   elif mode=='VERIFY_ASSETS':
    m=read(H/'candidate.json');mat=U.load_asset(m['parent']);sig,graph=W.graph_proof(N,mat);assert sig==m['signature'];V.C.equal(graph,m['graph'],'Saved candidate graph exact');mi=U.load_asset(m['material']);assert mi.get_editor_property('parent')==mat
    R=N.module('probe_production_water');params={kind:{str(n):R.encode(getattr(E,'get_material_instance_'+kind+'_parameter_value')(mi,n)) for n in getattr(E,'get_'+kind+'_parameter_names')(mi)} for kind in ('scalar','vector','texture')};V.C.equal(params,m['parameters'],'Saved candidate parameters exact')
    for row in m['packages']:assert N.sha(N.ROOT/row['path'])==row['sha256']
    r.update(result='LAGOON_SURFACE_ASSETS_VERIFIED',packages=m['packages'],signature=sig,parameters_exact=True,whole_world_exact=True);N.write(H/('asset-verification-'+str(os.getpid())+'.json'),r)
   elif mode=='MOTION_START_WATERLINE':
    s['motion_kind']='waterline';return runpy.run_path(str(H/'motion.py'))['start'](N,s,out,run_id,observe)
   elif mode=='TIMING_START':return runpy.run_path(str(H/'perf.py'))['start'](N,s,out,run_id,observe,select,True)
   elif mode.startswith('VIEW_'):
    name=mode.removeprefix('VIEW_').lower();p=read(H.with_name('massing-v035')/'runtime-config.json');p['review_cameras_local_m']=read(H/'views.json')
    if name=='home':
     p['world_transform']=dict(location_cm=[0,0,0],yaw_deg=0);p['review_cameras_local_m']['home']=dict(position=[60,-155,2.9],target=[-22.13,-116.7,-35])
    r.update(N.capture_view(p,out,name));r['candidate']=s['selected']
   elif mode=='CLOSE':
    if s['selected']:select(False)
    assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);verify();N.clean_world();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);r['result']='LAGOON_SURFACE_RESTORED_CLOSED';N.write(out/'result.json',r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
   else:raise ValueError(mode)
  verify();N.write(out/'result.json',r);return json.dumps(r)
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
