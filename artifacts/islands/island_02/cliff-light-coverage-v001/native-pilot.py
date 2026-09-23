"""Cliff reflected-light coverage trial. Current production remains saved unchanged."""
from pathlib import Path
import json,gzip,re,copy,os,math,traceback,runpy
H=Path(__file__).parent;P=H.with_name('beach-delivery-v001');KEY='_island02_light_coverage1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def norm(v):return json.loads(re.sub(r'0x[0-9A-Fa-f]+','ADDR',json.dumps(v)))
def main(N,mode,run_id):
 U=N.U;V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');W=N.module('new_island_water_native');E=U.MaterialEditingLibrary;R=N.module('probe_production_water')
 ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);observe=lambda:norm(O.observe(U,V));s=getattr(U,KEY,None)
 assert os.getpid() in {read(p)['pid'] for p in (N.ROOT/'gates/mcp').glob('aaa178-light-native-*/editor-process.json')}
 if mode in ('COST_STATUS','COST_CANCEL'):
  task=s['cost'];assert task['run_id']==run_id
  if mode=='COST_CANCEL' and task['active']:task['finish']('Explicit cancellation')
  return json.dumps(task['record'])
 assert not s or not s.get('cost',{}).get('active')
 out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',mode=mode,pid=os.getpid(),whole_goal_accepted=False);saved=read(P/'production-manifest.json')
 params=runpy.run_path(str(H.with_name('shore-edge-analysis-v001')/'water-native.py'))['parameters']
 def bindings(mat):return {n.get_name():n.get_editor_property('texture').get_path_name() if n.get_editor_property('texture') else None for n in E.get_material_expressions(mat) if n.get_class().get_name().startswith(('MaterialExpressionTextureObject','MaterialExpressionTextureSample'))}
 def verify():
  N.clean_world(False);V.C.equal(observe(),s['after'],'Only declared diagnostic material changes')
  for file,key in [('L_IslandJourney_V1.umap','map_sha256'),('L_IslandJourney_V1_BuiltData.uasset','built_data_sha256')]:assert N.sha(N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps'/file)==saved[key]
  for p,d in saved['packages'].items():assert N.sha(N.ROOT/p)==d,p
  assert not U.EditorLoadingAndSavingUtils.get_dirty_content_packages()
 def restore():
  assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);s.update(after=copy.deepcopy(s['before']),selected='Original');N.clean_world()
 try:
  if mode=='OPEN':
   assert not s;N.clean_world();actual=observe();V.C.equal(actual,norm(json.loads(gzip.decompress((P/'production-world.json.gz').read_bytes()))),'Fresh canonical world')
   a=next(a for a in actual['actors'].values() if a['label']=='Island02_Continuous69_Diagnostic');cp=next(k for k,c in a['components'].items() if c.get('mesh'));mi=U.find_object(None,cp).get_material(0);mat=mi.get_editor_property('parent');sig,graph=W.graph_proof(N,mat);old=read(H.with_name('beach-light-delivery-v001')/'candidate.json');assert sig==old['signature'];V.C.equal(graph,old['graph'],'Current cliff graph')
   s=dict(pid=os.getpid(),before=actual,after=copy.deepcopy(actual),camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),target=cp,selected='Original');setattr(U,KEY,s)
   record=dict(result='CURRENT_CLIFF_LIGHT_INSPECTED',pid=os.getpid(),component=cp,source=mi.get_path_name(),parent=mat.get_path_name(),signature=sig,graph=graph,parameters=params(U,R,mi),texture_bindings=bindings(mat),base_overrides=mi.get_editor_property('base_property_overrides').export_text(),selected_actors=[a.get_path_name() for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_selected_level_actors()],actors=len(actual['actors']));N.write(H/('inspection-'+str(os.getpid())+'.json'),record);r.update({k:v for k,v in record.items() if k not in ('graph','parameters','texture_bindings','base_overrides')})
  else:
   assert s and s['pid']==os.getpid()
   if mode!='VERIFY_REVIEW_MAP':verify()
   if mode=='COST':
    assert s['selected']=='Original';return runpy.run_path(str(H/'cost.py'))['start'](N,s,out,run_id,observe)
   elif mode=='PREPARE':r.update(runpy.run_path(str(H/'material.py'))['prepare'](N,s,out))
   elif mode=='SELECT':
    assert s['selected']=='Original';q=read(H/'Coverage01.json');mat=U.load_asset(q['material']);assert W.graph_proof(N,mat.get_editor_property('parent'))[0]==q['signature'];V.C.equal(params(U,R,mat),q['parameters'],'Candidate full parameters');V.C.equal(bindings(mat.get_editor_property('parent')),q['texture_bindings'],'Candidate texture bindings');assert mat.get_editor_property('base_property_overrides').export_text()==q['base_overrides']
    for p,d in q['packages'].items():assert N.sha(N.ROOT/p)==d,p
    c=U.find_object(None,s['target']);c.set_material(0,mat);row=s['after']['actors'][c.get_owner().get_path_name()]['components'][s['target']]
    for k in ('materials','override_materials'):row[k][0]=mat.get_path_name()
    s['selected']='Coverage01';r.update(result='CLIFF_COVERAGE_DIAGNOSTIC_SELECTED',selected=s['selected'])
   elif mode in ('SAVE_REVIEW_MAP','VERIFY_REVIEW_MAP'):
    assert s['selected']=='Coverage01';destination='/Game/SeaplaneVR/Islands/Island02/LightCoverage_V1Trial/L_CoverageReview01'
    if mode=='SAVE_REVIEW_MAP':assert not U.EditorAssetLibrary.does_asset_exist(destination)
    else:assert ed.get_editor_world().get_outermost().get_path_name()==destination
    expected=json.loads(json.dumps(s['after']).replace(N.MAP,destination).replace('.'+N.MAP.split('/')[-1],'.'+destination.split('/')[-1]))
    if mode=='SAVE_REVIEW_MAP':assert U.EditorLoadingAndSavingUtils.save_map(ed.get_editor_world(),destination)
    assert U.EditorLoadingAndSavingUtils.load_map(destination);actual=observe();V.C.equal(actual,expected,'Review clone only map identity and previously verified cliff material change');assert not U.EditorLoadingAndSavingUtils.get_dirty_map_packages() and not U.EditorLoadingAndSavingUtils.get_dirty_content_packages()
    file=N.ROOT/'unreal/SeaplaneVR/Content'/(destination[6:]+'.umap');record=dict(result='REVIEW_MAP_SAVED_REOPENED',map=destination,map_sha256=N.sha(file),file=str(file),material=read(H/'Coverage01.json')['material'],actors=len(actual['actors']),scope='Uncooked diagnostic map only; not production or selected packaged delivery.');(H/'review-world.json.gz').write_bytes(gzip.compress(json.dumps(actual).encode(),mtime=0));N.write(H/'review-map.json',record);restore();r.update(record)
   elif mode=='RESTORE':restore();r['result']='CANONICAL_RELOADED'
   elif mode.startswith('POSE_'):
    cfg=read(H.with_name('massing-v035')/'runtime-config.json');v=read(H/'views.json')[mode.removeprefix('POSE_').lower()];pos=N.local_world(cfg,v['position']);d=N.local_world(cfg,v['target'])-pos;rot=U.Rotator(pitch=math.degrees(math.atan2(d.z,math.hypot(d.x,d.y))),yaw=math.degrees(math.atan2(d.y,d.x)),roll=0);ed.set_level_viewport_camera_info(pos,rot);level.editor_set_game_view(True);level.editor_invalidate_viewports();r.update(result='POSE_SET_NO_CAPTURE',camera_cm=N.xyz(pos),rotation_deg=[rot.pitch,rot.yaw,rot.roll],selected=s['selected'])
   elif mode=='CLOSE':
    restore();verify();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);r['result']='CURRENT_PRODUCTION_RESTORED_CLOSED';N.write(out/'result.json',r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
   else:raise ValueError(mode)
  verify();N.write(out/'result.json',r);return json.dumps(r)
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
