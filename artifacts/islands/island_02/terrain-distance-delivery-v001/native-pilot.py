"""Integrate the qualified render LOD copy; preserve all other world properties."""
from pathlib import Path
import json,gzip,re,os,copy,runpy,traceback
H=Path(__file__).parent;P=H.with_name('shallow-colour-v001');T=H.with_name('terrain-distance-v001');KEY='_island02_terrain_delivery1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def norm(x):return json.loads(re.sub(r'0x[0-9A-Fa-f]+','ADDR',json.dumps(x)))
def main(N,mode,run_id):
 U=N.U;V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);observe=lambda:norm(O.observe(U,V));s=getattr(U,KEY,None);M=runpy.run_path(str(T/'mesh-tools.py'))
 assert os.getpid() in {read(p)['pid'] for p in (N.ROOT/'gates/mcp').glob('aaa136-terrain-distance-native-*/editor-process.json')}
 out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',mode=mode,pid=os.getpid(),whole_goal_accepted=False)
 def verify():
  N.clean_world();V.C.equal(observe(),s['after'],'Only terrain render mesh changed');saved=read((H if (H/'production-manifest.json').exists() else P)/'production-manifest.json')
  for name,key in [('L_IslandJourney_V1.umap','map_sha256'),('L_IslandJourney_V1_BuiltData.uasset','built_data_sha256')]:assert N.sha(N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps'/name)==saved[key]
 try:
  if mode=='OPEN':
   assert not s;N.clean_world();canonical=H if (H/'production-manifest.json').exists() else P;actual=observe();V.C.equal(actual,norm(json.loads(gzip.decompress((canonical/'production-world.json.gz').read_bytes()))),'Current canonical625world exact')
   saved=read(canonical/'production-manifest.json');q=read(T/'generated.json')
   for path,digest in {**saved['packages'],**q['packages']}.items():assert N.sha(N.ROOT/path)==digest,path
   candidate=U.load_asset(M['DEST']);V.C.equal(M['facts'](N,candidate),q['candidate'],'Qualified candidate facts exact');assert read(T/'lod0-proof.json')['result']=='TERRAIN_DISTANCE_RENDER_LOD0_EXACT'
   row=read(H.with_name('aerial-cost-v001')/'terrain-lods.json')[0];c=U.find_object(None,row['component']);assert c.static_mesh.get_path_name()==saved['mesh']
   assert N.module('new_island_water_native').graph_proof(N,U.load_asset(saved['water']).get_editor_property('parent'))[0]==saved['water_graph_signature']
   s=dict(pid=os.getpid(),before=actual,after=copy.deepcopy(actual),component=row['component'],selected='Original',saved=canonical==H,camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view());setattr(U,KEY,s)
   r.update(result='TERRAIN_DELIVERY_CURRENT_VERIFIED',canonical=str(canonical),actors=625,mesh=c.static_mesh.get_path_name(),effective_materials=[c.get_material(i).get_path_name() for i in range(5)],candidate=q['candidate']);N.write(H/('inspection-'+str(os.getpid())+'.json'),r)
  else:
   assert s and s['pid']==os.getpid();verify()
   if mode=='APPLY':
    assert not s['saved'] and s['selected']=='Original';c=U.find_object(None,s['component']);assert c.set_static_mesh(U.load_asset(M['DEST']));a=next(k for k,v in s['after']['actors'].items() if s['component'] in v['components']);s['after']['actors'][a]['components'][s['component']]['mesh']=c.static_mesh.get_path_name();s['selected']='Candidate';r['result']='TERRAIN_DELIVERY_CANDIDATE_ASSIGNED'
   elif mode=='RESTORE':
    assert not s['saved'];assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);s.update(after=copy.deepcopy(s['before']),selected='Original');r['result']='TERRAIN_DELIVERY_PREVIEW_RESTORED'
   elif mode=='CHECK_BERTH':r.update(runpy.run_path(str(H.with_name('beach-remesh-integration-v001')/'berth-native.py'))['run'](N,s,H,out))
   elif mode=='CHECK_ROUTES':r.update(runpy.run_path(str(H/'routes.py'))['run'](N,s,H,out))
   elif mode=='PROMOTE':
    assert s['selected']=='Candidate' and not s['saved'];assert read(H/'berth-Candidate.json')['result']=='EDITOR_BERTH_ENVELOPE_CLEAR';assert read(H/'routes-Candidate.json')['result']=='EDITOR_ARCH_AND_TURN_CLEAR';assert read(H/'preservation.json')['result']=='INTEGRATED_PRESERVATION_PASS'
    old=read(P/'production-manifest.json');file=N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap';backup=H/'JourneyBeforeTerrainDistance.umap.rollback';assert not backup.exists();backup.write_bytes(file.read_bytes());assert N.sha(backup)==old['map_sha256']
    assert level.save_current_level();assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);V.C.equal(observe(),s['after'],'Single mesh swap saved and reopened');N.clean_world()
    built=N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData.uasset';assert N.sha(built)==old['built_data_sha256'];(H/'production-world.json.gz').write_bytes(gzip.compress(json.dumps(observe()).encode(),mtime=0))
    saved=copy.deepcopy(old);saved.update(result='TERRAIN_DISTANCE_PRODUCTION_SAVED_REOPENED',map_sha256=N.sha(file),mesh=U.load_asset(M['DEST']).get_path_name(),packages={**old['packages'],**read(T/'generated.json')['packages']},prior_production=str(P/'production-manifest.json'),package_pending=True,terrain_render_source=str(T/'generated.json'),whole_goal_accepted=False);saved.pop('package',None);saved.pop('package_sha256',None);N.write(H/'production-manifest.json',saved);s.update(before=copy.deepcopy(s['after']),selected='Original',saved=True);r.update(result=saved['result'],map_sha256=saved['map_sha256'],actors=625)
   elif mode=='CAPTURE_STATUS':
    tasks=[]
    for name in ('/Engine/Transient.AutomationEditorTask_0','/Engine/Transient.AutomationEditorTask_1'):
     task=U.find_object(None,name);tasks.append(dict(path=name,exists=bool(task),valid=task.is_valid_task() if task else False,done=task.is_task_done() if task else None))
    r.update(result='CAPTURE_TASKS_INSPECTED',tasks=tasks)
   elif mode.startswith('VIEW_'):
    name=mode.removeprefix('VIEW_').lower();cfg=read(H.with_name('massing-v035')/'runtime-config.json');cfg['review_cameras_local_m']=read(H/'views.json');r.update(N.capture_view(cfg,out,name))
   elif mode=='CLOSE':
    assert s['selected']=='Original';ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);N.clean_world();r['result']='TERRAIN_DELIVERY_CLOSED';N.write(out/'result.json',r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
   else:raise ValueError(mode)
  verify();N.write(out/'result.json',r);return json.dumps(r)
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
