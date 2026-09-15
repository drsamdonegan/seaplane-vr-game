"""Reversible camera review of the source-checked, owned V24 preview."""
from pathlib import Path
import importlib.util,json,os,re,math,traceback
KEY='_island02_rim_v25_motion'
TRIAL='_island02_rim_v24_trial'
SOURCE='82fe070079750cfea65101dd283d05028263f41db493ac8ed915eb64858d92a7'

def main(N,mode,run_id):
 assert mode in ('MOTION_START','MOTION_CAP_START','MOTION_STATUS','MOTION_CANCEL') and re.fullmatch('[a-z0-9-]{1,70}',run_id)
 U=N.U; directory=Path(__file__).parent; out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id
 if mode not in ('MOTION_START','MOTION_CAP_START'):
  state=getattr(U,KEY,{})
  assert state and state['out'].name==run_id
  if mode=='MOTION_CANCEL' and state['active']:state['finish']('Explicit cancellation')
  return json.dumps(dict(active=state['active'],result=state['receipt']['result'],receipt=str(out/'result.json')))
 assert not getattr(U,KEY,{}).get('active')
 assert not out.exists()
 out.mkdir()
 r=dict(result='FAIL',mode=mode,pid=os.getpid(),acceptance_eligible=False,source_sha256=SOURCE,wrapper_sha256=N.sha(Path(__file__)),runner_sha256=N.sha(directory/'preview-motion-runner.py'))
 try:
  trial=getattr(U,TRIAL,None)
  assert trial and trial['pid']==os.getpid() and N.packages()==trial['packages']
  check=json.loads((out.parent/'aaa03-rim-v25-geometry-check-1/result.json').read_text())
  assert check['result']=='RIM_APPLIED_UNSAVED' and check['pid']==os.getpid() and check['canopy']['source_sha256']==SOURCE
  assert N.sha(directory.parent/'rim-v024/DriftwoodCove_Rim.blend')==SOURCE
  boundary=getattr(U,'_island02_rim_v25_boundary',None)
  assert boundary and boundary['bound'] and boundary['pid']==os.getpid()
  check_boundary=json.loads((out.parent/'aaa03-rim-v25-bind-1/result.json').read_text())
  assert check_boundary['pid']==os.getpid() and check_boundary['result']=='RIM_BOUNDARY_COMBINED_CHECK_PASS'
  assert not getattr(U,'_island02_rim_v25_cost',{}).get('active')
  world=N.clean_world(False); level=U.get_editor_subsystem(U.LevelEditorSubsystem)
  V=N.module('make_navigation_scene'); O=N.module('assign_production_cockpit')
  before=O.observe(U,V);V.C.equal(before,trial['after'],'Exact owned two-mesh/30-plant preview before motion')
  dirty=sorted(O.dirty_package_names(U));assert dirty and set(dirty)=={N.MAP}
  spec=importlib.util.spec_from_file_location('_rim_v25_motion_runner',directory/'preview-motion-runner.py');C=importlib.util.module_from_spec(spec);spec.loader.exec_module(C)
  C.S.compare_world(C.O.observe(U,C.N),before,C.N.C)
  packages=C.A.packages();assert packages==trial['packages']
  C.F.world_file(out/'world-before.json.gz',before)
  p=json.loads((N.ROOT/'artifacts/islands/island_02/massing-v029/runtime-config.json').read_text())
  def camera(local):
   a=N.local_world(p,local);b=N.local_world(p,[-32,275,48] if mode=='MOTION_CAP_START' else [-33,280,38]);x,y,z=b.x-a.x,b.y-a.y,b.z-a.z
   return dict(location_cm=[a.x,a.y,a.z],rotation_deg=[math.degrees(math.atan2(z,math.hypot(x,y))),math.degrees(math.atan2(y,x)),0])
  targets=[a for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors() if a.get_actor_label()=='Island02_SM_Island02_Sector_08']
  assert len(targets)==1
  material=targets[0].static_mesh_component.get_material(0).get_path_name()
  profile=dict(views=dict(pier=camera([-4,251,76] if mode=='MOTION_CAP_START' else [-88,326,63]),boarding=camera([-40,243,80] if mode=='MOTION_CAP_START' else [-38,338,54])),orders={},corrected_material=material,previous_material=material)
  r.update(profile=profile,checked_preview_receipt=str(out.parent/'aaa03-rim-v25-geometry-check-1/result.json'),owned_mesh_changes=2,owned_plant_translations=30,owned_ground_bindings=17,no_material_assignments_during_motion=True,boundary_source_sha256=boundary['source_sha256'])
  return C.start('START_MOTION',run_id,out,r,profile,world,level,[],before,packages)
 except Exception:
  r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
