"""Reversible camera review of an already qualified, owned V11 preview."""
from pathlib import Path
import importlib.util,json,os,re,math,traceback
KEY='_island02_hero_v11_motion'
TRIAL='_island02_hero_wall_v11_trial'
SOURCE='6ec4aa843a6d5525fb55ed8eccd3e0734e25daee419e94eb8748a58d2d78436c'

def main(N,mode,run_id):
 assert mode in ('MOTION_START','MOTION_STATUS','MOTION_CANCEL') and re.fullmatch('[a-z0-9-]{1,70}',run_id)
 U=N.U; directory=Path(__file__).parent; out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id
 if mode!='MOTION_START':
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
  check=json.loads((out.parent/'aaa03-hero-v11-check-1/result.json').read_text())
  assert check['result']=='HERO_APPLIED_UNSAVED' and check['pid']==os.getpid() and check['canopy']['source_sha256']==SOURCE
  assert N.sha(directory/'DriftwoodCove_HeroWall.blend')==SOURCE
  world=N.clean_world(False); level=U.get_editor_subsystem(U.LevelEditorSubsystem)
  V=N.module('make_navigation_scene'); O=N.module('assign_production_cockpit')
  before=O.observe(U,V);V.C.equal(before,trial['after'],'Exact owned four-mesh/27-plant preview before motion')
  dirty=sorted(O.dirty_package_names(U));assert dirty and set(dirty)=={N.MAP}
  spec=importlib.util.spec_from_file_location('_hero_v11_motion_runner',directory/'preview-motion-runner.py');C=importlib.util.module_from_spec(spec);spec.loader.exec_module(C)
  C.S.compare_world(C.O.observe(U,C.N),before,C.N.C)
  packages=C.A.packages();assert packages==trial['packages']
  C.F.world_file(out/'world-before.json.gz',before)
  p=json.loads((N.ROOT/'scripts/game/new_island_massing_v25.json').read_text())
  def camera(local):
   a=N.local_world(p,local);b=N.local_world(p,[0,243,26]);x,y,z=b.x-a.x,b.y-a.y,b.z-a.z
   return dict(location_cm=[a.x,a.y,a.z],rotation_deg=[math.degrees(math.atan2(z,math.hypot(x,y))),math.degrees(math.atan2(y,x)),0])
  targets=[a for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors() if a.get_actor_label()=='Island02_SM_Island02_Sector_07']
  assert len(targets)==1
  material=targets[0].static_mesh_component.get_material(0).get_path_name()
  profile=dict(views=dict(pier=camera([-26,171,4]),boarding=camera([26,171,4])),orders={},corrected_material=material,previous_material=material)
  r.update(profile=profile,checked_preview_receipt=str(out.parent/'aaa03-hero-v11-check-1/result.json'),owned_mesh_changes=4,owned_plant_translations=27,no_material_assignments=True)
  return C.start('START_MOTION',run_id,out,r,profile,world,level,[],before,packages)
 except Exception:
  r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
