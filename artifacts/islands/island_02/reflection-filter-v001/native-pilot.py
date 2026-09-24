"""Inspect current water and review a copied local reflection filter reversibly."""
from pathlib import Path
import json,gzip,re,copy,os,runpy,traceback
H=Path(__file__).parent;P=H.with_name('lagoon-light-delivery-v001');KEY='_island02_reflection_filter1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def norm(v):return json.loads(re.sub(r'0x[0-9A-Fa-f]+','ADDR',json.dumps(v)))
def main(N,mode,run_id):
 U=N.U;V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');W=N.module('new_island_water_native');ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);observe=lambda:norm(O.observe(U,V));s=getattr(U,KEY,None)
 assert os.getpid() in {read(p)['pid'] for p in (N.ROOT/'gates/mcp').glob('aaa154-reflection-filter-native-*/editor-process.json')}
 if mode in ('COST_STATUS','COST_CANCEL'):
  assert s and s['cost']['run_id']==run_id
  if mode=='COST_CANCEL' and s['cost']['active']:s['cost']['finish']('Explicit cancellation')
  return json.dumps(s['cost']['record'])
 assert not s or not s.get('cost',{}).get('active')
 if mode in ('MOTION_STATUS','MOTION_CANCEL'):
  assert s and s['motion']['run_id']==run_id
  if mode=='MOTION_CANCEL' and s['motion']['active']:s['motion']['finish']('Explicit cancellation')
  return json.dumps(s['motion']['record'])
 assert not s or not s.get('motion',{}).get('active')
 out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',mode=mode,pid=os.getpid(),whole_goal_accepted=False)
 def verify():
  N.clean_world(False);V.C.equal(observe(),s['after'],'Only declared water material binding');saved=read(P/'production-manifest.json')
  for name,key in [('L_IslandJourney_V1.umap','map_sha256'),('L_IslandJourney_V1_BuiltData.uasset','built_data_sha256')]:assert N.sha(N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps'/name)==saved[key]
 try:
  if mode=='OPEN':
   assert not s;N.clean_world();actual=observe();V.C.equal(actual,norm(json.loads(gzip.decompress((P/'production-world.json.gz').read_bytes()))),'Current saved625world')
   for name,digest in read(P/'production-manifest.json')['packages'].items():assert N.sha(N.ROOT/name)==digest
   q=read(P/'water-inspection.json');c=U.find_object(None,q['component']);mi=c.get_material(0);parent=mi.get_editor_property('parent');sig,graph=W.graph_proof(N,parent)
   assert mi.get_path_name()==read(P/'production-manifest.json')['water'];assert sig==read(P/'production-manifest.json')['water_graph_signature']
   s=dict(pid=os.getpid(),before=actual,after=copy.deepcopy(actual),selected='Original',camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),actor=q['actor'],component=q['component']);setattr(U,KEY,s)
   r.update(result='REFLECTION_FILTER_CURRENT_INSPECTED',actors=625,actor=q['actor'],component=q['component'],sea_material=mi.get_path_name(),parent=parent.get_path_name(),signature=sig,graph=graph);N.write(H/'inspection.json',r)
  else:
   assert s and s['pid']==os.getpid();verify()
   if mode=='COST':return runpy.run_path(str(H/'cost.py'))['start'](N,s,out,run_id,observe)
   elif mode=='VERIFY_CANDIDATE':
    assert s['selected']=='Original';q=read(H/'ReflectionFilter01.json')
    for path,digest in q['packages'].items():assert N.sha(N.ROOT/path)==digest,path
    mat=U.load_asset(q['parent']);mi=U.load_asset(q['material']);assert mi.get_editor_property('parent')==mat;sig,graph=W.graph_proof(N,mat);assert sig==q['signature'];V.C.equal(graph,q['graph'],'Saved candidate full recorded graph')
    for key,value in q['instance_parameters'].items():V.C.equal([v.export_text() for v in mi.get_editor_property(key)],value,'Saved instance '+key)
    r.update(result='REFLECTION_FILTER_SAVED_ASSETS_VERIFIED',signature=sig,packages=q['packages'],production_binding_unchanged=True);N.write(H/('saved-assets-'+str(os.getpid())+'.json'),r)
   elif mode.startswith('MOTION_'):
    s['review_name']=mode.removeprefix('MOTION_').lower();s['review_config']=read(H/'motion-configs.json')[s['review_name']];return runpy.run_path(str(H/'motion.py'))['start'](N,s,out,run_id,observe)
   elif mode.startswith('PREPARE_'):r.update(runpy.run_path(str(H/'prepare.py'))['run'](N,H,mode.removeprefix('PREPARE_')))
   elif mode.startswith('SELECT_'):
    assert s['selected']=='Original';name=mode.removeprefix('SELECT_');q=read(H/(name+'.json'));mat=U.load_asset(q['material']);assert W.graph_proof(N,U.load_asset(q['parent']))[0]==q['signature'];c=U.find_object(None,s['component']);c.set_material(0,mat);expected=copy.deepcopy(s['before']);row=expected['actors'][s['actor']]['components'][s['component']];row['materials'][0]=mat.get_path_name();row['override_materials'][0]=mat.get_path_name();s.update(after=expected,selected=name);r.update(result='REFLECTION_FILTER_SELECTED',selected=name)
   elif mode=='RESTORE':
    assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);s.update(after=copy.deepcopy(s['before']),selected='Original');N.clean_world();r['result']='REFLECTION_FILTER_ORIGINAL_RESTORED'
   elif mode.startswith('VIEW_'):
    name=mode.removeprefix('VIEW_').lower();cfg=read(H.with_name('massing-v035')/'runtime-config.json');cfg['review_cameras_local_m']=read(H/'views.json');r.update(N.capture_view(cfg,out,name));r['selected']=s['selected']
   elif mode=='CLOSE':
    assert s['selected']=='Original';assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);verify();N.clean_world();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);r['result']='REFLECTION_FILTER_RESTORED_CLOSED';N.write(out/'result.json',r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
   else:raise ValueError(mode)
  verify();N.write(out/'result.json',r);return json.dumps({k:v for k,v in r.items() if k!='graph'})
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
