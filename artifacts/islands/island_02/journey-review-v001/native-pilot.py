"""Owned current-world journey review. No authored asset or gameplay setting edits."""
from pathlib import Path
import json,gzip,re,os,traceback,itertools,runpy
H=Path(__file__).parent;P=H.with_name('horizon-water-v001');KEY='_island02_journey_review1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def norm(w):return json.loads(re.sub(r'0x[0-9A-Fa-f]+','ADDR',json.dumps(w)))
def main(N,mode,run_id):
 U=N.U;V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);s=getattr(U,KEY,None)
 assert read(N.ROOT/'gates/mcp/aaa117-journey-review-native-1/editor-process.json')['pid']==os.getpid()
 out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',mode=mode,pid=os.getpid(),whole_goal_accepted=False)
 def verify():
  N.clean_world();V.C.equal(norm(O.observe(U,V)),norm(s['before']),'Current full world exact');assert N.sha(N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap')==read(P/'production-manifest.json')['map_sha256']
 try:
  if mode=='OPEN':
   assert not s;N.clean_world();actual=O.observe(U,V);V.C.equal(norm(actual),norm(json.loads(gzip.decompress((P/'production-world.json.gz').read_bytes()))),'Canonical AAA115 full625actor world exact')
   s=dict(pid=os.getpid(),before=actual,camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view());setattr(U,KEY,s)
   r.update(result='JOURNEY_REVIEW_OPENED',actors=len(actual['actors']),api={n:str(getattr(level,n).__doc__) for n in dir(level) if 'play' in n.lower()},editor_api={n:str(getattr(U.EditorLevelLibrary,n).__doc__) for n in dir(U.EditorLevelLibrary) if 'play' in n.lower()});N.write(H/'native-inspection.json',r);verify()
  else:
   assert s and s['pid']==os.getpid()
   if mode=='CLOSE':
    assert not level.is_in_play_in_editor();verify();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);r['result']='JOURNEY_REVIEW_RESTORED_CLOSED';N.write(out/'result.json',r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
   elif mode=='PASSAGE_SURVEY':
    world=ed.get_game_world();assert world and level.is_in_play_in_editor();planes=U.GameplayStatics.get_all_actors_of_class(world,U.SeaplaneJourneyAircraft);assert len(planes)==1;plane=planes[0];body=plane.get_editor_property('physics_body');parts=[];corners=[]
    for c in plane.get_components_by_class(U.StaticMeshComponent):
     if not c.static_mesh:continue
     box=c.static_mesh.get_bounding_box();points=[N.xyz(body.get_world_transform().inverse_transform_location(c.get_world_transform().transform_location(U.Vector(*v)))) for v in itertools.product(*zip(N.xyz(box.min),N.xyz(box.max)))];corners.extend(points);parts.append(dict(component=c.get_path_name(),mesh=c.static_mesh.get_path_name(),body_corners_cm=points,collision=str(c.get_collision_enabled()),profile=str(c.get_collision_profile_name())))
    r.update(result='LIVE_AIRCRAFT_ENVELOPE_SURVEY',world=world.get_path_name(),aircraft=plane.get_path_name(),body_transform=body.get_world_transform().export_text(),components=parts,all_mesh_body_bounds_cm=[[min(v[i] for v in corners) for i in range(3)],[max(v[i] for v in corners) for i in range(3)]],box_trace_api=str(U.SystemLibrary.box_trace_single_by_profile.__doc__),line_trace_api=str(U.SystemLibrary.line_trace_single_by_profile.__doc__),scope='Read-only current aircraft component bounds; not route clearance or played movement.');N.write(H/'aircraft-envelope.json',r)
   elif mode=='PASSAGE_CHECK':r.update(runpy.run_path(str(H/'passage-check.py'))['run'](N,H,out))
   elif mode=='PIE_CAPTURE':
    assert level.is_in_play_in_editor();path=out/'actual-pie.png';U.AutomationLibrary.take_high_res_screenshot(1280,720,str(path));r.update(result='PIE_CAPTURE_REQUESTED',image=str(path),scope='Actual current PIE viewport; no scene, camera, player or aircraft mutation')
   else:raise ValueError(mode)
  N.write(out/'result.json',r);return json.dumps(r)
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
