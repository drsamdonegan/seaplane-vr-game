"""Serial Unreal MCP: preview only six source-authored coastal rock placements."""
from pathlib import Path
import os,json,gzip,copy,math,runpy,traceback
H=Path(__file__).parent;KEY='_aaa228_coast_buttresses'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def stable(w):return runpy.run_path(str(H.with_name('two-island-art-v001')/'native.py'))['stable_world'](w)
def verify(s,w):
 expected=copy.deepcopy(s['before'])
 for ap,row in s.get('rocks',{}).items():assert w['actors'][ap]==row;expected['actors'][ap]=row
 assert stable(w)==stable(expected),'Unexpected scene change'
def main(N,mode,run_id):
 try:return operate(N,mode,run_id)
 except Exception:
  r=dict(mode=mode,error=traceback.format_exc());N.write(H/(run_id+'-failure.json'),r);return json.dumps(r)
def operate(N,mode,run_id):
 U=N.U;assert os.getpid()==read(H/'editor-owner.json')['pid'];world=N.clean_world(mode=='OPEN');O=N.module('assign_production_cockpit');V=N.module('make_navigation_scene');ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);actors=U.get_editor_subsystem(U.EditorActorSubsystem);s=getattr(U,KEY,None);r=dict(mode=mode,pid=os.getpid())
 if mode=='OPEN':
  assert s is None;w=O.observe(U,V);assert stable(w)==stable(json.loads(gzip.decompress((H/'world-baseline.json.gz').read_bytes())));proof=read(H/'source-manifest.json');assert N.sha(Path(proof['source']))==proof['sha256'] and N.sha(H/'proposal02.json')==proof['proposal_sha256'];p=read(H/'proposal02.json');assert not p['vegetation_intersections'];facts=[]
  for path,row in proof['assets'].items():assert N.sha(Path(row['file']))==row['sha256'],path
  for path in sorted({row['mesh'] for row in p['rocks']}):
   m=U.load_asset(path);facts.append(dict(mesh=path,triangles=[m.get_num_triangles(i) for i in range(m.get_num_lods())],collision_trace_flag=str(m.get_editor_property('body_setup').get_editor_property('collision_trace_flag'))))
  s=dict(before=w,proposal=p,camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),rocks={});setattr(U,KEY,s);r.update(result='CURRENT_H227_COAST_AND_ASSETS_INSPECTED',actors=len(w['actors']),meshes=facts);N.write(H/'native-inspection.json',r)
 elif mode=='REFRESH':
  U.SystemLibrary.execute_console_command(world,'ModelContextProtocol.RefreshTools');r['result']='REFRESHED_RECONNECT_CLIENT'
 elif mode=='GROUND_CHECK':
  verify(s,O.observe(U,V));Q=N.module('probe_journey_spawn');allowed=[]
  for ap,a in s['before']['actors'].items():
   if a['label']=='HomeEastGeology03_COLQ' or a['label']=='NavRuntime_COLQ_SM_NAV_Plateau_R':allowed.append(ap)
  assert len(allowed)==2;ignored=[a for a in actors.get_all_level_actors() if a.get_path_name() not in allowed];hits=[]
  for survey in read(H/'coast-survey.json'):
   if survey['angle'] not in [19,44,65]:continue
   a=math.radians(survey['angle']);direction=[math.cos(a),-math.sin(a),0]
   for sample in survey['samples']:
    p=[v*100 for v in sample['point_m']];start=[p[i]+direction[i]*100 for i in range(3)];end=[p[i]-direction[i]*200 for i in range(3)];hit=Q.hit_record(U,U.SystemLibrary.line_trace_single_by_profile(world,U.Vector(*start),U.Vector(*end),U.Name('BlockAll'),True,ignored,U.DrawDebugTrace.NONE,False));assert hit['blocking_hit'] and hit['actor'] in allowed,(sample,hit);err=math.dist(p,hit['impact_point_cm']);assert err<.2,(sample,err);hits.append(dict(sample=sample,error_cm=err,hit=hit))
  N.write(H/'ground-check.json',dict(result='SOURCE_NATIVE_COAST_MATCH',rays=len(hits),maximum_error_cm=max(x['error_cm'] for x in hits),hits=hits));s['ground_checked']=True;r.update(result='SOURCE_NATIVE_COAST_MATCH',rays=len(hits))
 elif mode=='APPLY':
  assert s.get('ground_checked') and not s['rocks'];verify(s,O.observe(U,V));added=[]
  for row in s['proposal']['rocks']:
   p=row['native_transform'];a=actors.spawn_actor_from_class(U.StaticMeshActor,U.Vector(*p[:3]),U.Quat(*p[3:7]).rotator());a.set_actor_label(row['name']);a.set_folder_path(U.Name('SeaplaneVR/HomeEnvironment/CoastButtresses'));c=a.get_component_by_class(U.StaticMeshComponent);c.set_static_mesh(U.load_asset(row['mesh']));c.set_material(0,U.load_asset(row['material']));c.set_editor_property('use_default_collision',False);c.set_collision_profile_name(U.Name('BlockAll'),True);c.set_collision_enabled(U.CollisionEnabled.QUERY_AND_PHYSICS);a.set_actor_scale3d(U.Vector(*p[7:]));added.append(a.get_path_name())
  after=O.observe(U,V);s['rocks']={ap:after['actors'][ap] for ap in added};N.write(H/'preview-controls.json',dict(result='UNSAVED_COAST_BUTTRESS_PREVIEW',rocks=s['rocks']));r.update(result='UNSAVED_COAST_BUTTRESS_PREVIEW',added_rocks=len(added),terrain_and_vegetation_unchanged=True)
 elif mode=='QUALIFY':
  assert s['rocks'];verify(s,O.observe(U,V));Q=N.module('probe_journey_spawn');allactors=list(actors.get_all_level_actors());lookup={a['label']:ap for ap,a in s['rocks'].items()};contacts=[]
  for row in read(H/'rock-contact-rays.json'):
   p=row['expected_cm'];ap=lookup[row['rock']];ignored=[a for a in allactors if a.get_path_name()!=ap];hit=Q.hit_record(U,U.SystemLibrary.line_trace_single_by_profile(world,U.Vector(p[0],p[1],10000),U.Vector(p[0],p[1],-2000),U.Name('BlockAll'),True,ignored,U.DrawDebugTrace.NONE,False));assert hit['blocking_hit'] and hit['actor']==ap;err=math.dist(hit['impact_point_cm'],p);assert err<2,(row,err);contacts.append(dict(row,error_cm=err))
  ignored=[a for a in allactors if a.get_path_name() not in s['rocks']];plants=[]
  for row in s['proposal']['nearby_vegetation']:
   p=[x*100 for x in row['root_m']];hit=Q.hit_record(U,U.SystemLibrary.line_trace_single_by_profile(world,U.Vector(p[0],p[1],10000),U.Vector(p[0],p[1],-2000),U.Name('BlockAll'),True,ignored,U.DrawDebugTrace.NONE,False));assert not hit['blocking_hit'] or hit['impact_point_cm'][2]<p[2]+60;plants.append(dict(component=row['component'],index=row['index'],hit=hit))
  r.update(result='COAST_ROCK_CONTACTS_PASS',rock_contacts=len(contacts),nearby_vegetation=len(plants),maximum_error_cm=max(x['error_cm'] for x in contacts),flight_tests=False);N.write(H/'contacts-final.json',dict(r,contacts=contacts,plants=plants));s['qualified']=True
 elif mode=='RESTORE':
  assert s['rocks'];verify(s,O.observe(U,V));assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);s['rocks']={};r['result']='SAVED_H227_RESTORED'
 elif mode.startswith('POSE_'):
  v=read(H/'views.json')[mode[5:].lower()];p=v['position_cm'];d=[b-a for a,b in zip(p,v['target_cm'])];ed.set_level_viewport_camera_info(U.Vector(*p),U.Rotator(math.degrees(math.atan2(d[2],math.hypot(d[0],d[1]))),math.degrees(math.atan2(d[1],d[0])),0));level.editor_set_game_view(True);actors.clear_actor_selection_set();r['result']='COAST_CAMERA_SET'
 elif mode=='CLOSE_READONLY':
  assert not s['rocks'];verify(s,O.observe(U,V));N.clean_world();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);r['result']='COAST_PREVIEW_SESSION_CLOSED';N.write(H/(run_id+'.json'),r);U.SystemLibrary.execute_console_command(world,'QUIT_EDITOR');return json.dumps(r)
 else:raise ValueError(mode)
 if s:verify(s,O.observe(U,V))
 N.write(H/(run_id+'.json'),r);return json.dumps(r)
