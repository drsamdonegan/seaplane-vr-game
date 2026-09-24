"""Inspect current coastal geometry serially; transient isolation is always restored."""
from pathlib import Path
import json,gzip,re,os,copy,traceback,runpy,math
H=Path(__file__).parent;Q=H.with_name('arch-continuity-v001');P=H.with_name('water-facet-delivery-v001');KEY='_island02_arch_shader1'
DEST='/Game/SeaplaneVR/Islands/Island02/ArchContinuity_V1Trial'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def norm(w):return json.loads(re.sub(r'0x[0-9A-Fa-f]+','ADDR',json.dumps(w)))
def main(N,mode,run_id):
 U=N.U;V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);observe=lambda:O.observe(U,V);s=getattr(U,KEY,None)
 gate='aaa169-arch-shader-native-2'
 assert read(N.ROOT/'gates/mcp'/gate/'editor-process.json')['pid']==os.getpid()
 if mode in ('MOTION_STATUS','MOTION_CANCEL','PERF_STATUS'):
  assert s and s.get('motion');state=s['motion']
  if mode=='MOTION_CANCEL' and state['active']:state['finish']('Cancelled')
  return json.dumps(state['record'])
 out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',mode=mode,pid=os.getpid(),whole_goal_accepted=False)
 def verify():
  N.clean_world(False);V.C.equal(norm(observe()),norm(s['after']),'Only declared transient geometry/visibility changes');assert N.sha(N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap')==read(P/'production-manifest.json')['map_sha256']
 def visibility(names):
  for key,cp in s['targets'].items():
   c=U.find_object(None,cp);visible=key not in names;c.set_visibility(visible,False);row=s['after']['actors'][c.get_owner().get_path_name()]['components'][cp]
   row['visible']=visible;row['observable_render_eligible']=visible
  s['hidden']=sorted(names)
 try:
  if mode=='OPEN':
   assert not s;N.clean_world();actual=observe();V.C.equal(norm(actual),norm(json.loads(gzip.decompress((P/'production-world.json.gz').read_bytes()))),'Canonical AAA160 full625actor world exact')
   labels={'shelf':'Island02_CoastShelf03_TRIAL','apron':'Island02_EntranceApron01','water':'GEN_Sea','deep':'GEN_DeepOcean','cliff':'Island02_Continuous69_Diagnostic'};targets={};details={}
   for key,label in labels.items():
    actor=next(a for a in actual['actors'].values() if a['label']==label);cp=next(k for k,c in actor['components'].items() if c.get('mesh'));targets[key]=cp;assert actor['components'][cp]['visible'];details[key]=actor
   s=dict(pid=os.getpid(),before=actual,after=copy.deepcopy(actual),camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),targets=targets,hidden=[],selected='Original');setattr(U,KEY,s)
   r.update(result='COAST_CONTINUITY_OPENED',actors=len(actual['actors']),targets=targets,details=details);N.write(H/'native-inspection.json',r)
  else:
   assert s and s['pid']==os.getpid();verify()
   if mode=='INSPECT':r.update(runpy.run_path(str(H/'shade.py'))['inspect'](N,s,H))
   elif mode=='PREPARE':r.update(runpy.run_path(str(H/'shade.py'))['prepare'](N,s,H))
   elif mode=='FRESH_PROOF':
    q=read(H/'candidate.json');assert N.module('new_island_water_native').graph_proof(N,U.load_asset(q['parent']))[0]==q['signature']
    for p,d in {**q['packages'],**read(H/'baseline.json')['continuity_packages']}.items():assert N.sha(N.ROOT/p)==d
    for item in q['instances']:
     mi=U.load_asset(item['material']);assert mi and mi.get_editor_property('parent').get_path_name()==q['parent'];E=U.MaterialEditingLibrary
     params={k:{str(n):N.module('probe_production_water').encode(getattr(E,'get_material_instance_'+k+'_parameter_value')(mi,n)) for n in getattr(E,'get_'+k+'_parameter_names')(mi)} for k in ('scalar','vector','texture')};assert params==item['parameters']
    r.update(result='SAVED_SHADER_FRESH_PASS',packages=q['packages'],signature=q['signature'],instances_reopened=len(q['instances']));N.write(H/('fresh-proof-'+str(os.getpid())+'.json'),r)
   elif mode in ('LOCAL','PREVIOUS'):
    assert s['selected']=='Original';c=U.find_object(None,s['targets']['cliff']);row=s['after']['actors'][c.get_owner().get_path_name()]['components'][c.get_path_name()];mesh=U.load_asset(DEST+'/SM_Island02_ArchContinuity01');assert mesh;c.set_static_mesh(mesh);row['mesh']=mesh.get_path_name();q=read((H if mode=='LOCAL' else Q)/'candidate.json')
    for i,item in enumerate(q['instances'],5):c.set_material(i,U.load_asset(item['material']))
    row['materials']=[c.get_material(i).get_path_name() for i in range(7)];row['override_materials']=[m.get_path_name() if m else None for m in c.get_editor_property('override_materials')];s['selected']=mode;r.update(result='SAME_MESH_MATERIAL_SELECTED',selected=mode)
   elif mode=='PERF_START':
    assert s['selected']=='LOCAL' and not s.get('motion',{}).get('active');c=U.find_object(None,s['targets']['cliff']);row=s['after']['actors'][c.get_owner().get_path_name()]['components'][c.get_path_name()];candidate=list(c.get_editor_property('override_materials'));old=read(Q/'candidate.json')
    def select_phase(label):
     if label=='Baseline':
      for i,item in enumerate(old['instances'],5):c.set_material(i,U.load_asset(item['material']))
     else:c.set_editor_property('override_materials',candidate)
     row['materials']=[c.get_material(i).get_path_name() for i in range(7)];row['override_materials']=[m.get_path_name() if m else None for m in c.get_editor_property('override_materials')]
    return runpy.run_path(str(H/'perf.py'))['start'](N,s,out,run_id,observe,select_phase,True)
   elif mode=='MOTION_START_ARCH':
    assert s['selected']=='LOCAL';s['motion_kind']='arch';return runpy.run_path(str(H/'motion.py'))['start'](N,s,out,run_id,observe)
   elif mode=='RESTORE':
    assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);s.update(after=copy.deepcopy(s['before']),selected='Original',hidden=[]);N.clean_world();r['result']='CANONICAL_RELOADED'
   elif mode.startswith('HIDE_'):
    names=set(mode.removeprefix('HIDE_').lower().split('_'));names.discard('none');assert names.issubset(s['targets']);visibility(names);r.update(result='TRANSIENT_LAYERS_SET',hidden=s['hidden'])
   elif mode.startswith('VIEW_'):
    name=mode.removeprefix('VIEW_').lower();p=read(H.with_name('massing-v035')/'runtime-config.json');p['review_cameras_local_m']=read(N.ROOT/'scripts/game/new_island_art_views.json')['views'];p['review_cameras_local_m'].update(read(H/'views.json'));r.update(N.capture_view(p,out,name));r['hidden']=s['hidden']
   elif mode.startswith('POSE_'):
    cfg=read(H.with_name('massing-v035')/'runtime-config.json');v=read(H/'views.json')[mode.removeprefix('POSE_').lower()];pos=N.local_world(cfg,v['position']);d=N.local_world(cfg,v['target'])-pos;rot=U.Rotator(pitch=math.degrees(math.atan2(d.z,math.hypot(d.x,d.y))),yaw=math.degrees(math.atan2(d.y,d.x)),roll=0);ed.set_level_viewport_camera_info(pos,rot);level.editor_set_game_view(True);level.editor_invalidate_viewports();r.update(result='POSE_SET_NO_CAPTURE',camera_cm=N.xyz(pos),rotation_deg=[rot.pitch,rot.yaw,rot.roll],selected=s['selected'])
   elif mode=='RELOAD_BASELINE':
    assert s['selected']=='Original';visibility(set());V.C.equal(norm(s['after']),norm(s['before']),'All transients restored before reload');assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);verify();N.clean_world();r['result']='COAST_CONTINUITY_BASELINE_RELOADED'
   elif mode=='CLOSE':
    assert s['selected']=='Original';visibility(set());V.C.equal(norm(s['after']),norm(s['before']),'Full production world restored');assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);verify();N.clean_world();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);r['result']='COAST_CONTINUITY_RESTORED_CLOSED';N.write(out/'result.json',r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
   else:raise ValueError(mode)
  verify();N.write(out/'result.json',r);return json.dumps(r)
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
