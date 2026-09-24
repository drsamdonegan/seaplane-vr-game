"""Serial diagnostic material/visibility comparisons; never save the production map."""
from pathlib import Path
import json,gzip,re,copy,os,math,traceback,runpy
H=Path(__file__).parent;P=H.with_name('volume-delivery-v001');Q=H.with_name('arch-transmission-v001');KEY='_island02_beach_delivery1'
DEST='/Game/SeaplaneVR/Islands/Island02/ShoreEdgeDiagnosis_V1Trial'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def norm(v):return json.loads(re.sub(r'0x[0-9A-Fa-f]+','ADDR',json.dumps(v)))
def main(N,mode,run_id):
 U=N.U;V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');W=N.module('new_island_water_native');E=U.MaterialEditingLibrary
 ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);observe=lambda:norm(O.observe(U,V));s=getattr(U,KEY,None)
 assert os.getpid() in {read(p)['pid'] for p in (N.ROOT/'gates/mcp').glob('aaa176-beach-delivery-native-*/editor-process.json')}
 if mode in ('COST_STATUS','COST_CANCEL'):
  task=s['cost'];assert task['run_id']==run_id
  if mode=='COST_CANCEL' and task['active']:task['finish']('Explicit cancellation')
  return json.dumps(task['record'])
 assert not s or not s.get('cost',{}).get('active')
 out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',mode=mode,pid=os.getpid(),whole_goal_accepted=False)
 saved=read(P/'production-manifest.json');original=read(Q/'CoherentVolume01.json')
 def verify():
  N.clean_world(False);V.C.equal(observe(),s['after'],'Only declared diagnostic world changes')
  for file,key in [('L_IslandJourney_V1.umap','map_sha256'),('L_IslandJourney_V1_BuiltData.uasset','built_data_sha256')]:assert N.sha(N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps'/file)==saved[key]
  for p,d in saved['packages'].items():assert N.sha(N.ROOT/p)==d,p
 def restore():
  U.SystemLibrary.execute_console_command(ed.get_editor_world(),'viewmode lit');assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);s.update(after=copy.deepcopy(s['before']),selected='Original');N.clean_world()
 try:
  if mode=='OPEN':
   assert not s;N.clean_world();actual=observe();V.C.equal(actual,norm(json.loads(gzip.decompress((P/'production-world.json.gz').read_bytes()))),'Fresh canonical625world')
   targets={}
   for key,label in [('water','GEN_Sea'),('deep','GEN_DeepOcean')]:
    a=next(a for a in actual['actors'].values() if a['label']==label);cp=next(k for k,c in a['components'].items() if c.get('mesh'));targets[key]=cp;assert a['components'][cp]['visible']
   c=U.find_object(None,targets['water']);mi=c.get_material(0);assert mi.get_path_name()==saved['water'];sig,graph=W.graph_proof(N,mi.get_editor_property('parent'));assert sig==saved['water_graph_signature'];V.C.equal(graph,original['graph'],'Current WaterFacet graph')
   s=dict(pid=os.getpid(),before=actual,after=copy.deepcopy(actual),camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),targets=targets,selected='Original');setattr(U,KEY,s)
   r.update(result='CURRENT_SHORE_EDGE_DIAGNOSTIC_OPENED',targets=targets,signature=sig,actors=len(actual['actors']));N.write(H/('native-inspection-'+str(os.getpid())+'.json'),r)
  else:
   assert s and s['pid']==os.getpid();verify()
   if mode=='COST':
    assert s['selected']=='Original';return runpy.run_path(str(H/'cost.py'))['start'](N,s,out,run_id,observe)
   elif mode.startswith(('INSPECT_BEACH','PREPARE_','SELECT_')) and mode!='SELECT_WaterHidden':r.update(runpy.run_path(str(H/'material-study.py'))['run'](N,s,mode,out))
   elif mode.startswith('SELECT_'):
    name=mode.removeprefix('SELECT_');assert s['selected']=='Original';assert name in ('WaterHidden','UnlitHidden')
    if name in ('WaterHidden','UnlitHidden'):
     for cp in s['targets'].values():
      c=U.find_object(None,cp);c.set_visibility(False,False);row=s['after']['actors'][c.get_owner().get_path_name()]['components'][cp];row['visible']=False;row['observable_render_eligible']=False
    else:
     q=read(H/(name+'.json'));mat=U.load_asset(q['material']);assert W.graph_proof(N,U.load_asset(q['parent']))[0]==q['signature']
     for p,d in q['packages'].items():assert N.sha(N.ROOT/p)==d
     c=U.find_object(None,s['targets']['water']);c.set_material(0,mat);row=s['after']['actors'][c.get_owner().get_path_name()]['components'][c.get_path_name()];row['materials'][0]=mat.get_path_name();row['override_materials'][0]=mat.get_path_name()
    if name=='UnlitHidden':U.SystemLibrary.execute_console_command(ed.get_editor_world(),'viewmode unlit')
    s['selected']=name;r.update(result='DIAGNOSTIC_SELECTED',selected=name)
   elif mode=='RESTORE':restore();r['result']='CANONICAL_RELOADED'
   elif mode.startswith('POSE_'):
    cfg=read(H.with_name('massing-v035')/'runtime-config.json');v=read(H/'views.json')[mode.removeprefix('POSE_').lower()];pos=N.local_world(cfg,v['position']);d=N.local_world(cfg,v['target'])-pos;rot=U.Rotator(pitch=math.degrees(math.atan2(d.z,math.hypot(d.x,d.y))),yaw=math.degrees(math.atan2(d.y,d.x)),roll=0);ed.set_level_viewport_camera_info(pos,rot);level.editor_set_game_view(True);level.editor_invalidate_viewports();r.update(result='POSE_SET_NO_CAPTURE',camera_cm=N.xyz(pos),rotation_deg=[rot.pitch,rot.yaw,rot.roll],selected=s['selected'])
   elif mode=='CLOSE':
    restore();verify();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);r['result']='SHORE_EDGE_CANONICAL_RESTORED_CLOSED';N.write(out/'result.json',r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
   else:raise ValueError(mode)
  verify();N.write(out/'result.json',r);return json.dumps(r)
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
