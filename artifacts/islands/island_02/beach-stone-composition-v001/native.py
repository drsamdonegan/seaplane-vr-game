"""Twelve existing reef-stone translations, reviewed before saving the map."""
from pathlib import Path
import os,json,gzip,math,runpy,traceback,copy
H=Path(__file__).parent;KEY='_aaa221_beach_stones'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def stable(w):return runpy.run_path(str(H.with_name('two-island-art-v001')/'native.py'))['stable_world'](w)
def verify(s,w):
 a=copy.deepcopy(w)
 for cp,row in s.get('controls',{}).items():
  now=a['actors'][row['actor']]['components'][cp];old=s['before']['actors'][row['actor']]['components'][cp]
  assert now['instance_transforms_sha256']==row['hash']
  for idx,pose in row['poses'].items():
   assert now['instance_local_transforms'][idx]==pose
   now['instance_local_transforms'][idx]=old['instance_local_transforms'][idx]
  assert now['instance_local_transforms']==old['instance_local_transforms']
  now['instance_transforms_sha256']=old['instance_transforms_sha256']
 assert stable(a)==stable(s['before']),'Unexpected scene change'
def main(N,mode,run_id):
 try:return operate(N,mode,run_id)
 except Exception:
  r=dict(mode=mode,error=traceback.format_exc());N.write(H/(run_id+'-failure.json'),r);return json.dumps(r)
def operate(N,mode,run_id):
 U=N.U;assert os.getpid()==read(H/'editor-owner.json')['pid'];world=N.clean_world(mode=='OPEN');O=N.module('assign_production_cockpit');V=N.module('make_navigation_scene');ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);actors=U.get_editor_subsystem(U.EditorActorSubsystem);s=getattr(U,KEY,None);r=dict(mode=mode,pid=os.getpid())
 if mode=='OPEN':
  assert s is None;w=O.observe(U,V);expected=json.loads(gzip.decompress((H/'world-baseline.json.gz').read_bytes()));assert stable(w)==stable(expected)
  proposal=read(H/'proposal.json');inspected=[]
  for row in proposal['rows']:
   a=w['actors'][row['actor']];c=a['components'][row['component']]
   assert a['label']==row['label'] and c['mesh']==row['mesh'] and c['instance_local_transforms'][row['index']]==row['old_transform']
   assert c['world_transform']==[0,0,0,0,0,0,1,1,1,1]
   inspected.append(dict(key=row['key'],mesh=c['mesh'],count=c['instance_count'],pose=row['old_transform']))
  s=dict(before=w,camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),proposal=proposal);setattr(U,KEY,s)
  N.write(H/'native-inspection.json',dict(instances=inspected,actors=len(w['actors']),unchanged_world=True));r.update(result='TWELVE_REEF_INSTANCES_INSPECTED',actors=len(w['actors']))
 elif mode=='APPLY':
  assert s and not s.get('controls');verify(s,O.observe(U,V));s['controls']={};actual=[]
  for row in s['proposal']['rows']:
   c=U.find_object(None,row['component']);c.get_owner().modify();c.modify();t=c.get_instance_transform(row['index'],False);t.translation=U.Vector(*row['new_transform'][:3]);assert c.update_instance_transform(row['index'],t,False,True,True)
  after=O.observe(U,V)
  for row in s['proposal']['rows']:
   c=after['actors'][row['actor']]['components'][row['component']];pose=c['instance_local_transforms'][row['index']]
   assert math.dist(pose[:3],row['new_transform'][:3])<.02 and max(abs(a-b) for a,b in zip(pose[3:],row['old_transform'][3:]))<1e-12
   s['controls'].setdefault(row['component'],dict(actor=row['actor'],hash=c['instance_transforms_sha256'],poses={}))['poses'][row['index']]=pose
   actual.append(dict(row,actual_transform=pose))
  N.write(H/'actual.json',dict(result='REEF_STONE_TRANSLATIONS_READ_BACK',rows=actual));r.update(result='UNSAVED_IRREGULAR_BEACH_STONE_COMPOSITION',instances=len(actual))
 elif mode=='RESTORE':
  assert s.get('controls');verify(s,O.observe(U,V));assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);s['controls']={};r['result']='ACCEPTED_MAP_RESTORED'
 elif mode=='SAVE':
  assert s.get('controls') and not s.get('saved');review=read(H/'visual-review.json');assert review['native_accepted_for_delivery'];source=read(H/'source-manifest.json');assert N.sha(Path(source['source']))==source['sha256']
  before=O.observe(U,V);verify(s,before);assert U.EditorLoadingAndSavingUtils.save_map(world,N.MAP) and U.EditorLoadingAndSavingUtils.load_map(N.MAP);after=O.observe(U,V);assert stable(before)==stable(after);N.clean_world();s.update(saved=True,after=after)
  (H/'world-after.json.gz').write_bytes(gzip.compress(json.dumps(after).encode(),mtime=0));r.update(result='BEACH_STONE_COMPOSITION_SAVED_REOPENED',map_sha256=N.sha(N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap'),instances=12,actor_count=len(after['actors']),all_other_observed_scene_fields_exact=True,flight_tests=False);N.write(H/'saved-manifest.json',r)
 elif mode.startswith('POSE_'):
  v=read(H/'views.json')[mode[5:].lower()];p=v['position_cm'];d=[b-a for a,b in zip(p,v['target_cm'])];ed.set_level_viewport_camera_info(U.Vector(*p),U.Rotator(math.degrees(math.atan2(d[2],math.hypot(d[0],d[1]))),math.degrees(math.atan2(d[1],d[0])),0));level.editor_set_game_view(True);actors.clear_actor_selection_set();r['result']='SCENERY_CAMERA_SET'
 elif mode in ['CLOSE_READONLY','CLOSE_SAVED']:
  if mode=='CLOSE_SAVED':assert s.get('saved') and stable(O.observe(U,V))==stable(s['after'])
  else:assert not s.get('controls') and stable(O.observe(U,V))==stable(s['before'])
  N.clean_world();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);actors.clear_actor_selection_set();r['result']='BEACH_STONE_SESSION_CLOSED';N.write(H/(run_id+'.json'),r);U.SystemLibrary.execute_console_command(world,'QUIT_EDITOR');return json.dumps(r)
 else:raise ValueError(mode)
 if s:verify(s,O.observe(U,V))
 N.write(H/(run_id+'.json'),r);return json.dumps(r)
