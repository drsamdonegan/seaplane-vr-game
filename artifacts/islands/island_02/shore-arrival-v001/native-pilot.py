"""Inspect the delivered world and review shoreline composition with reversible cameras."""
from pathlib import Path
import json,gzip,re,os,traceback
H=Path(__file__).parent;P=H.with_name('shallow-colour-v001');KEY='_island02_shore_arrival1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def norm(v):return json.loads(re.sub(r'0x[0-9A-Fa-f]+','ADDR',json.dumps(v)))
def main(N,mode,run_id):
 U=N.U;V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');W=N.module('new_island_water_native');ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);observe=lambda:norm(O.observe(U,V));s=getattr(U,KEY,None)
 assert read(N.ROOT/'gates/mcp/aaa133-shore-arrival-native-1/editor-process.json')['pid']==os.getpid()
 out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',mode=mode,pid=os.getpid(),whole_goal_accepted=False)
 def verify():
  N.clean_world();V.C.equal(observe(),s['before'],'Delivered world exact');saved=read(P/'production-manifest.json')
  for name,key in [('L_IslandJourney_V1.umap','map_sha256'),('L_IslandJourney_V1_BuiltData.uasset','built_data_sha256')]:assert N.sha(N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps'/name)==saved[key]
 try:
  if mode=='OPEN':
   assert not s;N.clean_world();actual=observe();V.C.equal(actual,norm(json.loads(gzip.decompress((P/'production-world.json.gz').read_bytes()))),'Current625world exact')
   saved=read(P/'production-manifest.json')
   for name,digest in saved['packages'].items():assert N.sha(N.ROOT/name)==digest
   for row in saved['seabed_materials']:
    mi=U.load_asset(row['material']);assert W.graph_proof(N,mi.get_editor_property('parent'))[0]==row['signature']
   s=dict(pid=os.getpid(),before=actual,camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view());setattr(U,KEY,s);r.update(result='SHORE_ARRIVAL_CURRENT_INSPECTED',actors=len(actual['actors']),map_sha256=saved['map_sha256']);N.write(H/'inspection.json',r)
  else:
   assert s;verify()
   if mode.startswith('VIEW_'):
    name=mode.removeprefix('VIEW_').lower();cfg=read(H.with_name('massing-v035')/'runtime-config.json');cfg['review_cameras_local_m']=read(H/'views.json');r.update(N.capture_view(cfg,out,name))
   elif mode=='CLOSE':
    ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);r['result']='SHORE_ARRIVAL_UNCHANGED_CLOSED';N.write(out/'result.json',r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
   else:raise ValueError(mode)
  verify();N.write(out/'result.json',r);return json.dumps(r)
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
