"""Integrated coastal transparency review; serial official Unreal MCP only."""
from pathlib import Path
import json,gzip,re,os,copy,traceback,runpy
H=Path(__file__).parent;P=H.with_name('leaf-silhouette-v001');KEY='_island02_coast_finish1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def norm(w):return json.loads(re.sub(r'0x[0-9A-Fa-f]+','ADDR',json.dumps(w)))
def main(N,mode,run_id):
 U=N.U;V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');W=N.module('new_island_water_native');ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);observe=lambda:O.observe(U,V);original=N.MAP;s=getattr(U,KEY,None);study=read(P/'study-manifest.json');b=read(H/'baseline.json');content=N.ROOT/'unreal/SeaplaneVR/Content'
 assert sum(read(x)['pid']==os.getpid() for x in (N.ROOT/'gates/mcp').glob('aaa75-coast-finish-native-*/editor-process.json'))==1
 if mode in ('MOTION_STATUS','MOTION_CANCEL'):
  assert s and s['motion']['run_id']==run_id
  if mode.endswith('CANCEL') and s['motion']['active']:s['motion']['finish']('Explicit cancellation')
  return json.dumps(s['motion']['record'])
 assert not s or not s.get('motion',{}).get('active')
 out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',mode=mode,pid=os.getpid(),whole_goal_accepted=False)
 def verify():
  N.clean_world(False);V.C.equal(norm(observe()),norm(s['after']),'Only declared coast bindings');assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1.umap')==s.get('production_sha',b['saved']['map_sha256']);assert N.sha(content/(study['map'][6:]+'.umap'))==study['map_sha256']
 def select(name):
  assert not s.get('promoted'),'Water trials belong to the retained study, not the promoted production world'
  rows=read(H.with_name('coast-column-v001')/'water-manifest.json')['candidates'];rows.update(read(H/'water-manifest.json')['candidates'] if (H/'water-manifest.json').exists() else {});path=rows[name]['material'];c=U.find_object(None,s['water']);c.get_owner().modify();c.modify();c.set_material(0,U.load_asset(path));row=s['after']['actors'][c.get_owner().get_path_name()]['components'][s['water']]
  for k in ('materials','override_materials'):row[k]=[path]
  s['selected']=name;return dict(result='COAST_FINISH_WATER_SELECTED',material=path)
 try:
  if mode=='OPEN_PRODUCTION':
   assert not s;N.clean_world();saved=read(H/'production-manifest.json');assert N.sha(content/(original[6:]+'.umap'))==saved['map_sha256'];assert U.EditorLoadingAndSavingUtils.load_map(original);actual=observe();V.C.equal(norm(actual),norm(json.loads(gzip.decompress((H/'production-world.json.gz').read_bytes()))),'Fresh production full world exact');assert len(actual['actors'])==607
   s=dict(pid=os.getpid(),before=actual,after=actual,camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),active_map=original,production_sha=saved['map_sha256'],selected='ColumnShelf03',promoted=True);setattr(U,KEY,s);r.update(result='INTEGRATED_PRODUCTION_FRESH_VERIFIED',actors=607,map=original,map_sha256=saved['map_sha256']);N.write(H/'production-fresh.json',r)
  elif mode=='OPEN':
   assert not s;N.clean_world();before=observe();V.C.equal(norm(before),norm(json.loads(gzip.decompress((H.with_name('coast-column-v001')/'world-baseline.json.gz').read_bytes()))),'Production exact');s=dict(pid=os.getpid(),before=before,camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),active_map=study['map']);setattr(U,KEY,s);assert N.sha(content/(study['map'][6:]+'.umap'))==study['map_sha256'];assert U.EditorLoadingAndSavingUtils.load_map(study['map']);N.MAP=study['map'];N.clean_world();world=observe();V.C.equal(norm(world),norm(json.loads(gzip.decompress((P/'study-world.json.gz').read_bytes()))),'AAA74 integrated scene exact');s.update(after=world,working_before=copy.deepcopy(world),selected='ColumnShelf03');s['water']=next(ck for a in world['actors'].values() for ck,c in a['components'].items() if any('MI_ColumnShelf03.' in x for x in c.get('materials',[])));r.update(result='COAST_FINISH_OPENED',actors=len(world['actors']),map=study['map'],water=s['water']);N.write(H/'native-inspection.json',r)
  else:
   assert s and s['pid']==os.getpid();N.MAP=s['active_map'];verify()
   if mode in ('INSPECT_REFLECTION','SAVE_REFLECTION'):
    r.update(runpy.run_path(str(H/'reflection.py'))['main'](N,s,mode,observe,out));N.MAP=s['active_map']
   elif mode=='VERIFY_ASSETS':
    rows=[]
    for path,digest in read(H/'native-package-hashes.json').items():
     assert N.sha(content/(path[6:]+'.uasset'))==digest;asset=U.load_asset(path);assert asset;rows.append(dict(path=path,sha256=digest))
    for label,row in read(H/'water-manifest.json')['candidates'].items():
     sig,graph=W.graph_proof(N,U.load_asset(row['parent']));assert sig==row['signature'];V.C.equal(graph,row['graph'],'Fresh rejected water graph exact');assert U.load_asset(row['material']).get_editor_property('parent').get_path_name()==row['parent'];assert not row['compile_errors']
    runpy.run_path(str(P/'study.py'))['main'](N,s,'VERIFY_ASSETS',observe)
    r.update(result='INTEGRATED_ASSETS_VERIFIED',packages=rows);N.write(H/('asset-verification-'+str(os.getpid())+'.json'),r)
   elif mode.startswith('SELECT_'):r.update(select(mode.removeprefix('SELECT_')))
   elif mode=='PROMOTE':
    r.update(runpy.run_path(str(H/'promote.py'))['main'](N,s,observe,original));N.MAP=s['active_map']
   elif mode.startswith('PREPARE_'):r.update(runpy.run_path(str(H/'water.py'))['prepare'](N,mode.removeprefix('PREPARE_')))
   elif mode.startswith('VIEW_'):
    name=mode.removeprefix('VIEW_').lower();p=read(H.with_name('massing-v035')/'runtime-config.json');views=read(N.ROOT/'scripts/game/new_island_art_views.json')['views'];views.update(west=dict(position=[-255,150,65],target=[-120,145,-3]),east=dict(position=[255,145,65],target=[125,145,-3]),entrance=dict(position=[60,-40,28],target=[10,58,-1]),inner=dict(position=[0,140,3],target=[0,233,18]),coast=dict(position=[-190,265,38],target=[-111,225,-5]));p['review_cameras_local_m']=views;r.update(N.capture_view(p,out,name));r['selected']=s['selected']
   elif mode=='CLOSE':
    assert U.EditorLoadingAndSavingUtils.load_map(original);N.MAP=original;s['active_map']=original;s['after']=copy.deepcopy(s['before']);verify();N.clean_world();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);r['result']='COAST_FINISH_CLOSED';N.write(out/'result.json',r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
   else:raise ValueError(mode)
  verify();N.write(out/'result.json',r);return json.dumps(r)
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
 finally:N.MAP=original
