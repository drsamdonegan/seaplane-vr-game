"""Saved-material load diagnosis; only transient binding and compilation completion."""
from pathlib import Path
import json,gzip,re,os,copy,traceback,runpy
H=Path(__file__).parent;P=H.with_name('woodland-delivery-v001');KEY='_island02_lagoon_load1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def norm(w):return json.loads(re.sub(r'0x[0-9A-Fa-f]+','ADDR',json.dumps(w)))
def main(N,mode,run_id):
 U=N.U;V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);observe=lambda:norm(O.observe(U,V));s=getattr(U,KEY,None);m=read(H/'candidate.json')
 assert read(N.ROOT/'gates/mcp/aaa94-lagoon-load-1/editor-process.json')['pid']==os.getpid()
 if mode in ('MOTION_STATUS','MOTION_CANCEL'):
  assert s and s.get('motion');motion=s['motion']
  if mode=='MOTION_CANCEL' and motion['active']:motion['finish']('Requested cancellation')
  return json.dumps(motion['record'])
 assert not s or not s.get('motion',{}).get('active')
 out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',mode=mode,pid=os.getpid(),whole_goal_accepted=False)
 def verify():
  N.clean_world(False);V.C.equal(observe(),s['after'],'Only declared sea material substitution');assert N.sha(N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap')==s.get('map_sha',read(P/'production-manifest.json')['map_sha256']);assert N.sha(N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData.uasset')==read(P/'production-manifest.json')['built_data_sha256']
  for row in m['packages']:assert N.sha(N.ROOT/row['path'])==row['sha256']
  assert not U.EditorLoadingAndSavingUtils.get_dirty_content_packages()
 def select(candidate):
  path=m['material'] if candidate else s['original'];c=U.find_object(None,s['target']);c.set_material(0,U.load_asset(path));row=s['after']['actors'][c.get_owner().get_path_name()]['components'][s['target']]
  for key in ('materials','override_materials'):row[key]=[path]
  s['selected']=candidate;verify()
 try:
  if mode=='OPEN_PRODUCTION':
   assert not s;N.clean_world();saved=read(H/'production-manifest.json');w=observe();V.C.equal(w,norm(json.loads(gzip.decompress((H/'production-world.json.gz').read_bytes()))),'Fresh625actor saved production exact');s=dict(pid=os.getpid(),before=w,after=copy.deepcopy(w),camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),target=saved['component'],original=read(H/'baseline.json')['saved'].get('original_material',''),selected=True,saved=True,map_sha=saved['map_sha256']);setattr(U,KEY,s);r.update(result='LAGOON_LOAD_FRESH_PRODUCTION_VERIFIED',map_sha256=s['map_sha'],actors=625);N.write(H/'fresh-production.json',r)
  elif mode=='OPEN':
   assert not s;N.clean_world();w=observe();V.C.equal(w,norm(json.loads(gzip.decompress((P/'production-world.json.gz').read_bytes()))),'Current625actor production exact');a=next(a for a in w['actors'].values() if a['label']=='GEN_Sea');cp=next(k for k,c in a['components'].items() if c.get('mesh'));mi=U.find_object(None,cp).get_material(0);s=dict(pid=os.getpid(),before=w,after=copy.deepcopy(w),camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),target=cp,original=mi.get_path_name(),selected=False);setattr(U,KEY,s);r.update(result='LAGOON_LOAD_BASELINE_INSPECTED',actors=625,component=cp,material=mi.get_path_name())
  else:
   assert s and s['pid']==os.getpid();verify()
   if mode in ('SELECT_CANDIDATE','SELECT_ORIGINAL'):select(mode=='SELECT_CANDIDATE');r.update(result='LAGOON_LOAD_SELECTED',candidate=s['selected'])
   elif mode=='FINISH_SHADER_COMPILATION':
    # Engine source: GetStatistics submits missing resource compile jobs and waits
    # for FinishCompilation, without PostEditChange, UpdateInstance or resave.
    stats={}
    for path in (m['parent'],m['material']):
     asset=U.load_asset(path);a=E.get_statistics(asset);stats[path]={k:int(a.get_editor_property(k)) for k in ('num_pixel_shader_instructions','num_vertex_shader_instructions','num_samplers')}
    sig,graph=W.graph_proof(N,U.load_asset(m['parent']));assert sig==m['signature'];V.C.equal(graph,m['graph'],'Shader completion does not edit graph');s['compiled_ready']=True;r.update(result='LAGOON_LOAD_SHADERS_FINISHED',statistics=stats,assets_unchanged=True)
   elif mode=='VERIFY_ASSETS':
    mat=U.load_asset(m['parent']);sig,graph=W.graph_proof(N,mat);assert sig==m['signature'];V.C.equal(graph,m['graph'],'Saved graph exact');mi=U.load_asset(m['material']);assert mi.get_editor_property('parent')==mat;R=N.module('probe_production_water');params={kind:{str(n):R.encode(getattr(E,'get_material_instance_'+kind+'_parameter_value')(mi,n)) for n in getattr(E,'get_'+kind+'_parameter_names')(mi)} for kind in ('scalar','vector','texture')};V.C.equal(params,m['parameters'],'Saved parameters exact');r.update(result='LAGOON_LOAD_ASSETS_VERIFIED',signature=sig,packages=m['packages'])
   elif mode.startswith('MOTION_START_'):
    assert s.get('compiled_ready');s['motion_kind']=mode.removeprefix('MOTION_START_').lower();assert s['motion_kind'] in ('waterline','entrance');return runpy.run_path(str(H/'motion.py'))['start'](N,s,out,run_id,observe)
   elif mode=='PROMOTE_IN_PLACE':
    assert s.get('compiled_ready') and s['selected'] and not s.get('saved') and not (H/'production-manifest.json').exists();assert read(H/'visual-review.json')['decision']=='retain_for_production';file=N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap';backup=H/'JourneyBeforeLagoonSurface.umap.rollback';assert not backup.exists();backup.write_bytes(file.read_bytes());prior=N.sha(backup);assert prior==read(P/'production-manifest.json')['map_sha256'];c=U.find_object(None,s['target']);c.get_owner().modify();c.modify();c.set_material(0,U.load_asset(m['material']));assert level.save_current_level();s.update(saved=True,map_sha=N.sha(file));assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);verify();N.clean_world();(H/'production-world.json.gz').write_bytes(gzip.compress(json.dumps(observe()).encode(),mtime=0));r.update(result='LAGOON_SURFACE_PRODUCTION_SAVED_REOPENED',map=N.MAP,map_sha256=s['map_sha'],prior_map_sha256=prior,built_data=N.MAP+'_BuiltData',built_data_sha256=read(P/'production-manifest.json')['built_data_sha256'],actors=625,component=s['target'],material=m['material'],original_material=s['original'],package_pending=True);N.write(H/'production-manifest.json',r)
   elif mode.startswith('VIEW_'):
    name=mode.removeprefix('VIEW_').lower();p=read(H.with_name('massing-v035')/'runtime-config.json');p['review_cameras_local_m']=read(H/'views.json');r.update(N.capture_view(p,out,name));r['candidate']=s['selected']
   elif mode=='CLOSE':
    if s['selected'] and not s.get('saved'):select(False)
    assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);verify();N.clean_world();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);r['result']='LAGOON_LOAD_RESTORED_CLOSED';N.write(out/'result.json',r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
   else:raise ValueError(mode)
  verify();N.write(out/'result.json',r);return json.dumps(r)
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
