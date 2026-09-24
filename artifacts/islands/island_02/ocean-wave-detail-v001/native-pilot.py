"""Serial reversible palette variants with exact full-world and graph scope."""
from pathlib import Path
import json,gzip,re,copy,os,runpy,traceback
H=Path(__file__).parent;P=H.with_name('beach-remesh-integration-v001');KEY='_island02_ocean_wave1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def norm(v):return json.loads(re.sub(r'0x[0-9A-Fa-f]+','ADDR',json.dumps(v)))
def main(N,mode,run_id):
 U=N.U;V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');W=N.module('new_island_water_native');ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);observe=lambda:norm(O.observe(U,V));s=getattr(U,KEY,None)
 assert read(N.ROOT/'gates/mcp/aaa131-ocean-wave-native-1/editor-process.json')['pid']==os.getpid()
 if mode in ('MOTION_STATUS','MOTION_CANCEL'):
  assert s and s.get('motion',{}).get('run_id')==run_id
  if mode=='MOTION_CANCEL' and s['motion']['active']:s['motion']['finish']('Explicit cancellation')
  return json.dumps(s['motion']['record'])
 assert not s or not s.get('motion',{}).get('active')
 out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',mode=mode,pid=os.getpid(),whole_goal_accepted=False)
 def verify():
  N.clean_world(False);V.C.equal(observe(),s['after'],'Only copied water palette binding allowed');saved=read((H if (H/'production-manifest.json').exists() else P)/'production-manifest.json')
  for name,key in [('L_IslandJourney_V1.umap','map_sha256'),('L_IslandJourney_V1_BuiltData.uasset','built_data_sha256')]:assert N.sha(N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps'/name)==saved[key]
 try:
  if mode=='OPEN':
   assert not s;N.clean_world();actual=observe();canonical=H if (H/'production-manifest.json').exists() else P;V.C.equal(actual,norm(json.loads(gzip.decompress((canonical/'production-world.json.gz').read_bytes()))),'Current canonical625world exact')
   for name,digest in read(canonical/'production-manifest.json')['packages'].items():assert N.sha(N.ROOT/name)==digest
   q=read(P/'water-inspection.json');c=U.find_object(None,q['component']);mi=c.get_material(0);parent=mi.get_editor_property('parent');sig,graph=W.graph_proof(N,parent);water=read(H/'SeaGroups02.json') if canonical==H else read(P/'water-manifest.json');assert mi.get_path_name()==water['material'] and sig==(water.get('graph_signature') or water['signature'])
   s=dict(pid=os.getpid(),before=actual,after=copy.deepcopy(actual),selected='Original',camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),actor=q['actor'],component=q['component']);setattr(U,KEY,s)
   r.update(result='OCEAN_WAVE_CURRENT_INSPECTED',actors=625,actor=q['actor'],component=q['component'],sea_material=mi.get_path_name(),parent=parent.get_path_name(),signature=sig,graph=graph);N.write(H/('reopen-'+str(os.getpid())+'.json' if canonical==H else 'inspection.json'),r)
  else:
   assert s and s['pid']==os.getpid();verify()
   if mode.startswith('PREPARE_'):r.update(runpy.run_path(str(H/'prepare.py'))['run'](N,H,mode.removeprefix('PREPARE_')))
   elif mode.startswith('SELECT_'):
    assert s['selected']=='Original';name=mode.removeprefix('SELECT_');q=read(H/(name+'.json'));mat=U.load_asset(q['material']);assert W.graph_proof(N,U.load_asset(q['parent']))[0]==q['signature'];c=U.find_object(None,s['component']);c.set_material(0,mat);expected=copy.deepcopy(s['before']);row=expected['actors'][s['actor']]['components'][s['component']];row['materials'][0]=mat.get_path_name();row['override_materials'][0]=mat.get_path_name();s.update(after=expected,selected=name);r.update(result='OCEAN_WAVE_SELECTED',selected=name)
   elif mode=='RESTORE':
    assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);s.update(after=copy.deepcopy(s['before']),selected='Original');N.clean_world();r['result']='OCEAN_WAVE_ORIGINAL_RESTORED'
   elif mode=='PROMOTE':
    r.update(runpy.run_path(str(H/'promote.py'))['run'](N,s,H,out,observe,verify))
   elif mode.startswith('MOTION_START_'):
    assert s['selected']=='SeaGroups02';s['motion_kind']=mode.removeprefix('MOTION_START_').lower();return runpy.run_path(str(H/'motion.py'))['start'](N,s,out,run_id,observe)
   elif mode=='PERF_ABAB':
    def select(name):
     verify();mat=U.load_asset(read(H/'inspection.json')['sea_material'] if name=='Original' else read(H/(name+'.json'))['material']);U.find_object(None,s['component']).set_material(0,mat);expected=copy.deepcopy(s['before']);row=expected['actors'][s['actor']]['components'][s['component']];row['materials'][0]=mat.get_path_name();row['override_materials'][0]=mat.get_path_name();s.update(after=expected,selected=name);verify()
    return runpy.run_path(str(H/'perf.py'))['start'](N,s,out,run_id,observe,select,True)
   elif mode.startswith('VIEW_'):
    name=mode.removeprefix('VIEW_').lower();cfg=read(H.with_name('massing-v035')/'runtime-config.json');cfg['review_cameras_local_m']=read(H/'views.json');r.update(N.capture_view(cfg,out,name));r['selected']=s['selected']
   elif mode=='VERIFY_ASSETS':
    q=read(H/'SeaGroups02.json');assert W.graph_proof(N,U.load_asset(q['parent']))[0]==q['signature']
    for name,digest in q['packages'].items():assert N.sha(N.ROOT/name)==digest
    old=U.load_asset(read(H/'inspection.json')['sea_material']);new=U.load_asset(q['material']);params={}
    for key in ('scalar_parameter_values','vector_parameter_values','texture_parameter_values'):
     values=lambda mat:[v.export_text() for v in mat.get_editor_property(key)]
     a=values(old);b=values(new);V.C.equal(a,b,'Copied instance '+key);params[key]=a
    flags={}
    for key in ('base_property_overrides','lightmass_settings'):
     a=old.get_editor_property(key).export_text();b=new.get_editor_property(key).export_text();V.C.equal(a,b,'Copied instance '+key);flags[key]=a
    stats={}
    for label,mat in [('original',old),('candidate',new)]:
     v=U.MaterialEditingLibrary.get_statistics(mat);stats[label]={k:int(v.get_editor_property(k)) for k in ('num_pixel_shader_instructions','num_vertex_shader_instructions','num_samplers')}
    r.update(result='OCEAN_WAVE_ASSETS_VERIFIED',packages=len(q['packages']),instance_parameters=params,instance_flags=flags,statistics=stats);N.write(H/'asset-verification.json',r)
   elif mode=='CLOSE':
    assert s['selected']=='Original';assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);verify();N.clean_world();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);r['result']='OCEAN_WAVE_RESTORED_CLOSED';N.write(out/'result.json',r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
   else:raise ValueError(mode)
  verify();N.write(out/'result.json',r);return json.dumps({k:v for k,v in r.items() if k!='graph'})
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
