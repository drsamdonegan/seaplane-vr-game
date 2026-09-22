"""Serial inspection and versioned canopy render-detail trial on current production."""
from pathlib import Path
import json,gzip,re,os,copy,runpy,traceback
H=Path(__file__).parent;P=H.with_name('terrain-distance-delivery-v001');KEY='_island02_canopy_distance1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def norm(x):return json.loads(re.sub(r'0x[0-9A-Fa-f]+','ADDR',json.dumps(x)))
def main(N,mode,run_id):
 U=N.U;V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);observe=lambda:norm(O.observe(U,V));s=getattr(U,KEY,None)
 assert os.getpid() in {read(p)['pid'] for p in (N.ROOT/'gates/mcp').glob('aaa137-canopy-distance-native-*/editor-process.json')}
 if mode in ('STATUS','CANCEL'):
  assert s and s.get('motion',{}).get('run_id')==run_id
  if mode=='CANCEL' and s['motion']['active']:s['motion']['finish']('Explicit cancellation')
  return json.dumps(s['motion']['record'])
 assert not s or not s.get('motion',{}).get('active')
 out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',mode=mode,pid=os.getpid(),whole_goal_accepted=False)
 if mode=='RECOVER_PARTIAL':
  assert s and s['selected']=='Original';N.clean_world(False);V.C.equal(observe(),s['before'],'Recovery leaves world exact');inspected=read(H/'partial-inspection.json');dirty=[p.get_path_name() for p in U.EditorLoadingAndSavingUtils.get_dirty_content_packages()];assert dirty==inspected['dirty']
  try:r.update(runpy.run_path(str(H/'mesh-tools.py'))['prepare'](N,H,s['groups'],1,True));N.clean_world();N.write(out/'result.json',r);return json.dumps(r)
  except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
 if mode=='INSPECT_PARTIAL':
  assert s and s['selected']=='Original';N.clean_world(False);V.C.equal(observe(),s['before'],'Unassigned copy leaves world exact');M=runpy.run_path(str(H/'mesh-tools.py'));F=runpy.run_path(str(H.with_name('terrain-distance-v001')/'mesh-tools.py'));dirty=[p.get_path_name() for p in U.EditorLoadingAndSavingUtils.get_dirty_content_packages()];assert len(dirty)==1;g=next(g for g in s['groups'] if M['DEST']+'/'+U.load_asset(g['mesh']).get_name()+'_WoodLite01'==dirty[0]);original=U.load_asset(g['mesh']);dest=dirty[0];candidate=U.load_asset(dest)
  r.update(result='CANOPY_DISTANCE_PARTIAL_INSPECTED',original=F['facts'](N,original),candidate=F['facts'](N,candidate),dirty=dirty,original_positive=N.xyz(original.get_editor_property('positive_bounds_extension')),original_negative=N.xyz(original.get_editor_property('negative_bounds_extension')),candidate_positive=N.xyz(candidate.get_editor_property('positive_bounds_extension')),candidate_negative=N.xyz(candidate.get_editor_property('negative_bounds_extension')));N.write(H/'partial-inspection.json',r);N.write(out/'result.json',r);return json.dumps(r)
 def verify():
  N.clean_world();V.C.equal(observe(),s['after'],'Only declared canopy mesh preview');saved=read(P/'production-manifest.json')
  for name,key in [('L_IslandJourney_V1.umap','map_sha256'),('L_IslandJourney_V1_BuiltData.uasset','built_data_sha256')]:assert N.sha(N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps'/name)==saved[key]
 def select(name):
  assert name in ('Original','Candidate');proof=read(H/'prepared.json') if name=='Candidate' else {};assert name=='Original' or len(proof)==18;expected=copy.deepcopy(s['before'])
  for g in s['groups']:
   c=U.find_object(None,g['component']);target=proof[g['mesh']]['candidate'] if proof else g['mesh']
   if c.static_mesh.get_path_name()!=target:assert c.set_static_mesh(U.load_asset(target))
   expected['actors'][g['actor']]['components'][g['component']]['mesh']=target
  s.update(after=expected,selected=name);verify()
 try:
  if mode=='OPEN':
   assert not s;N.clean_world();actual=observe();V.C.equal(actual,norm(json.loads(gzip.decompress((P/'production-world.json.gz').read_bytes()))),'Current625world exact');saved=read(P/'production-manifest.json')
   for p,d in saved['packages'].items():assert N.sha(N.ROOT/p)==d,p
   sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem);groups=[]
   for a,row in actual['actors'].items():
    if not row['label'].startswith('Island02_Canopy_'):continue
    for cp,c in row['components'].items():
     if not c.get('mesh') or 'MidHold01' not in c['mesh']:continue
     comp=U.find_object(None,cp);mesh=comp.static_mesh;groups.append(dict(actor=a,label=row['label'],component=cp,mesh=mesh.get_path_name(),instances=comp.get_instance_count(),materials=c['materials'],lod_screens=list(sub.get_lod_screen_sizes(mesh)),lod_triangles=[mesh.get_num_triangles(i) for i in range(mesh.get_num_lods())],cast_shadow=comp.get_editor_property('cast_shadow'),lod_scale=comp.get_lod_distance_scale()))
   assert len(groups)==18 and sum(g['instances'] for g in groups)==748
   s=dict(pid=os.getpid(),before=actual,after=copy.deepcopy(actual),groups=groups,selected='Original',camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view());setattr(U,KEY,s);N.write(H/'groups.json',groups);r.update(result='CANOPY_DISTANCE_CURRENT_INSPECTED',actors=625,mature_groups=18,mature_trees=748,groups=groups);N.write(H/('inspection-'+str(os.getpid())+'.json'),r)
  else:
   assert s;verify()
   if mode in ('PREPARE_ONE','PREPARE_THREE'):r.update(runpy.run_path(str(H/'mesh-tools.py'))['prepare'](N,H,s['groups'],1 if mode=='PREPARE_ONE' else 3))
   elif mode=='RENDER_SETTINGS':
    r.update(result='CANOPY_RENDER_SETTINGS',variables={k:U.SystemLibrary.get_console_variable_int_value(k) for k in ('foliage.DitheredLOD','foliage.ForceLOD','foliage.MinLOD','r.ForceLOD')},groups=[dict(component=g['component'],mesh=U.find_object(None,g['component']).static_mesh.get_path_name(),forced_lod=U.find_object(None,g['component']).get_editor_property('forced_lod_model'),minimum_lod_platforms={str(k):v for k,v in U.load_asset(g['mesh']).get_minimum_lod_for_platforms().items()}) for g in s['groups']]);N.write(H/'render-settings.json',r)
   elif mode=='VERIFY_THREE':r.update(runpy.run_path(str(H/'mesh-tools.py'))['verify_saved'](N,H,3))
   elif mode.startswith('SELECT_'):select(mode.removeprefix('SELECT_').title());r.update(result='CANOPY_DISTANCE_PREVIEW_SELECTED',selected=s['selected'])
   elif mode=='MOTION_START_CANOPY':s['motion_kind']='canopy';return runpy.run_path(str(H/'motion.py'))['start'](N,s,out,run_id,observe)
   elif mode in ('TIMING','TIMING_BAB'):return runpy.run_path(str(H/'perf.py'))['start'](N,s,out,run_id,observe,select,mode=='TIMING')
   elif mode.startswith('VIEW_'):
    name=mode.removeprefix('VIEW_').lower();cfg=read(H.with_name('massing-v035')/'runtime-config.json');cfg['review_cameras_local_m']=read(H/'views.json');r.update(N.capture_view(cfg,out,name));r['selected']=s['selected']
   elif mode=='CLOSE':
    assert s['selected']=='Original';ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);r['result']='CANOPY_DISTANCE_UNCHANGED_CLOSED';N.write(out/'result.json',r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
   else:raise ValueError(mode)
  verify();N.write(out/'result.json',r);return json.dumps({k:v for k,v in r.items() if k!='groups'})
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
