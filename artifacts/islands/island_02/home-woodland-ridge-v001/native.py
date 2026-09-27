"""One source-authored rocky crown; bounded unsaved native preview."""
from pathlib import Path
import json,gzip,os,copy,math,runpy,traceback
H=Path(__file__).parent;KEY='_aaa226_woodland_ridge'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def stable(w):return runpy.run_path(str(H.with_name('two-island-art-v001')/'native.py'))['stable_world'](w)
def verify(s,w):
 expected=copy.deepcopy(s['before'])
 for cp,row in s.get('canopy_controls',{}).items():
  c=w['actors'][row['actor']]['components'][cp]
  for k in ['instance_count','instance_local_transforms','instance_transforms_sha256','instance_custom_data_sha256']:
   assert c[k]==row[k];expected['actors'][row['actor']]['components'][cp][k]=row[k]
 for ap,row in s.get('rock_controls',{}).items():assert w['actors'][ap]==row;expected['actors'][ap]=row
 assert stable(w)==stable(expected),'Unexpected scene change'
def main(N,mode,run_id):
 try:return operate(N,mode,run_id)
 except Exception:
  r=dict(mode=mode,error=traceback.format_exc());N.write(H/(run_id+'-failure.json'),r);return json.dumps(r)
def operate(N,mode,run_id):
 U=N.U;assert os.getpid()==read(H/'editor-owner.json')['pid'];world=N.clean_world(mode=='OPEN');O=N.module('assign_production_cockpit');V=N.module('make_navigation_scene');actors=U.get_editor_subsystem(U.EditorActorSubsystem);ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);s=getattr(U,KEY,None);r=dict(mode=mode,pid=os.getpid())
 if mode=='OPEN':
  assert s is None;w=O.observe(U,V);expected=json.loads(gzip.decompress((H/'world-baseline.json.gz').read_bytes()));assert stable(w)==stable(expected),'Scene changed; explicitly rebase'
  proof=read(H/'source-final.json');assert N.sha(Path(proof['source']))==proof['sha256'] and N.sha(H/proof['proposal_file'])==proof['proposal_sha256'];p=read(H/proof['proposal_file'])
  for path,row in proof['assets'].items():assert N.sha(Path(row['file']))==row['sha256'],path
  for row in p['canopy_groups']+p['small_plant_groups']:
   old=w['actors'][row['actor']]['components'][row['component']];c=U.find_object(None,row['component']);assert old['mesh']==row['mesh'] and old['materials']==row['materials'] and old['world_transform']==row['component_transform'] and old['instance_local_transforms']==row['before'];assert c.get_editor_property('num_custom_data_floats')==row['custom_floats'] and list(c.get_editor_property('per_instance_sm_custom_data'))==row['custom_before']
  rows=[]
  for path in sorted({x['mesh'] for x in p['rocks']}):
   m=U.load_asset(path);b=m.get_bounding_box();body=m.get_editor_property('body_setup');rows.append(dict(mesh=path,triangles=[m.get_num_triangles(i) for i in range(m.get_num_lods())],box_min=N.xyz(b.min),box_max=N.xyz(b.max),collision_trace_flag=str(body.get_editor_property('collision_trace_flag'))))
  s=dict(before=w,proposal=p,camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view());setattr(U,KEY,s);N.write(H/'native-inspection.json',dict(result='CURRENT_CROWN_INPUTS_INSPECTED',scene_actors=len(w['actors']),rock_meshes=rows,removed_trees=len(p['removed'])));r.update(result='CURRENT_CROWN_INPUTS_INSPECTED',removed_trees=len(p['removed']))
 elif mode=='REFRESH':
  U.SystemLibrary.execute_console_command(world,'ModelContextProtocol.RefreshTools');r['result']='REFRESHED_RECONNECT_CLIENT'
 elif mode=='GROUND_CHECK':
  verify(s,O.observe(U,V));Q=N.module('probe_journey_spawn');ignored=[a for a in actors.get_all_level_actors() if not a.get_actor_label().startswith('NavRuntime_COLQ_')];rows=[]
  for rock in s['proposal']['rocks']:
   for p in rock['ground_samples']:
    hit=Q.hit_record(U,U.SystemLibrary.line_trace_single_by_profile(world,U.Vector(p[0]*100,p[1]*100,15000),U.Vector(p[0]*100,p[1]*100,0),U.Name('BlockAll'),True,ignored,U.DrawDebugTrace.NONE,False));assert hit['blocking_hit'];err=abs(hit['impact_point_cm'][2]-p[2]*100);assert err<2,(rock['name'],err);rows.append(dict(rock=rock['name'],source=p,hit=hit,error_cm=err))
  N.write(H/'ground-check.json',dict(result='SOURCE_NATIVE_GROUND_MATCH',samples=rows,max_error_cm=max(x['error_cm'] for x in rows)));r.update(result='SOURCE_NATIVE_GROUND_MATCH',samples=len(rows))
 elif mode=='APPLY':
  assert s and not s.get('canopy_controls');verify(s,O.observe(U,V));assert read(H/'ground-check.json')['result']=='SOURCE_NATIVE_GROUND_MATCH';added=[]
  for row in s['proposal']['canopy_groups']+s['proposal']['small_plant_groups']:
   c=U.find_object(None,row['component']);c.get_owner().modify();c.modify();c.clear_instances();ts=[U.Transform(U.Vector(*p[:3]),U.Quat(*p[3:7]).rotator(),U.Vector(*p[7:])) for p in row['after']];c.add_instances(ts,False,False,False)
   for i in range(len(ts)):
    for j in range(row['custom_floats']):assert c.set_custom_data_value(i,j,row['custom_after'][i*row['custom_floats']+j],i==len(ts)-1 and j==row['custom_floats']-1)
   assert list(c.get_editor_property('per_instance_sm_custom_data'))==row['custom_after']
  for row in s['proposal']['rocks']:
   p=row['native_transform'];a=actors.spawn_actor_from_class(U.StaticMeshActor,U.Vector(*p[:3]),U.Quat(*p[3:7]).rotator());a.set_actor_label(row['name']);a.set_folder_path(U.Name('SeaplaneVR/HomeEnvironment/WoodlandRidge'));c=a.get_component_by_class(U.StaticMeshComponent);c.set_static_mesh(U.load_asset(row['mesh']));c.set_material(0,U.load_asset(row['material']));c.set_editor_property('use_default_collision',False);c.set_collision_profile_name(U.Name('BlockAll'),True);c.set_collision_enabled(U.CollisionEnabled.QUERY_AND_PHYSICS);a.set_actor_scale3d(U.Vector(*p[7:]));added.append(a.get_path_name())
  after=O.observe(U,V);s['canopy_controls']={}
  for row in s['proposal']['canopy_groups']+s['proposal']['small_plant_groups']:
   c=after['actors'][row['actor']]['components'][row['component']];assert c['instance_count']==len(row['after'])
   for p,q in zip(c['instance_local_transforms'],row['after']):assert math.dist(p[:3],q[:3])<.02 and max(abs(a-b) for a,b in zip(p[3:],q[3:]))<1e-6
   s['canopy_controls'][row['component']]=dict(actor=row['actor'],**{k:c[k] for k in ['instance_count','instance_local_transforms','instance_transforms_sha256','instance_custom_data_sha256']})
  s['rock_controls']={ap:after['actors'][ap] for ap in added};N.write(H/'preview-controls.json',dict(result='UNSAVED_ROCKY_CROWN_PREVIEW',canopy=s['canopy_controls'],rocks=s['rock_controls']));r.update(result='UNSAVED_ROCKY_CROWN_PREVIEW',added_rocks=len(added),removed_trees=len(s['proposal']['removed']))
 elif mode=='COLLISION':
  verify(s,O.observe(U,V))
  for ap in s['rock_controls']:
   a=U.find_object(None,ap);c=a.get_component_by_class(U.StaticMeshComponent);c.modify();c.set_editor_property('use_default_collision',False);c.set_collision_profile_name(U.Name('BlockAll'),True);c.set_collision_enabled(U.CollisionEnabled.QUERY_AND_PHYSICS);assert not c.is_simulating_physics()
  after=O.observe(U,V);s['rock_controls']={ap:after['actors'][ap] for ap in s['rock_controls']};r['result']='EXISTING_COMPLEX_ROCK_COLLISION_ENABLED'
 elif mode=='PLANT_SURVEY':
  verify(s,O.observe(U,V));Q=N.module('probe_journey_spawn');ignored=[a for a in actors.get_all_level_actors() if a.get_path_name() not in s['rock_controls']];rows=[];components={}
  for row in read(H/'nearby-plants.json'):
   p=row['root_m'];hit=Q.hit_record(U,U.SystemLibrary.line_trace_single_by_profile(world,U.Vector(p[0]*100,p[1]*100,15000),U.Vector(p[0]*100,p[1]*100,1000),U.Name('BlockAll'),True,ignored,U.DrawDebugTrace.NONE,False));c=U.find_object(None,row['component']);assert row['index'] is not None
   if row['component'] not in components:
    components[row['component']]=dict(actor=row['actor'],before=s['before']['actors'][row['actor']]['components'][row['component']],custom_floats=c.get_editor_property('num_custom_data_floats'),custom_data=list(c.get_editor_property('per_instance_sm_custom_data')))
   rows.append(dict(**row,rock_hit=hit,intersects=bool(hit['blocking_hit'] and hit['impact_point_cm'][2]>p[2]*100+50)))
  result=dict(result='NEARBY_SMALL_PLANTS_INSPECTED',rows=rows,components=components);N.write(H/'plant-survey.json',result);r.update(result=result['result'],plants=len(rows),intersections=sum(x['intersects'] for x in rows))
 elif mode=='SMALL_MESHES':
  rows=[]
  for cp,g in read(H/'plant-survey.json')['components'].items():
   m=U.load_asset(g['before']['mesh']);box=m.get_bounding_box();rows.append(dict(component=cp,mesh=g['before']['mesh'],box_min=N.xyz(box.min),box_max=N.xyz(box.max),lod_triangles=[m.get_num_triangles(i) for i in range(m.get_num_lods())]))
  N.write(H/'small-mesh-bounds.json',rows);r.update(result='SMALL_PLANT_MESHES_INSPECTED',meshes=len(rows))
 elif mode=='PLANT_SITES':
  verify(s,O.observe(U,V));Q=N.module('probe_journey_spawn');allactors=list(actors.get_all_level_actors());ignored=[a for a in allactors if a.get_path_name() not in s['rock_controls']];ground_ignored=[a for a in allactors if not a.get_actor_label().startswith('NavRuntime_COLQ_')];rows=[]
  def trace(x,y,ignore):return Q.hit_record(U,U.SystemLibrary.line_trace_single_by_profile(world,U.Vector(x,y,15000),U.Vector(x,y,1000),U.Name('BlockAll'),True,ignore,U.DrawDebugTrace.NONE,False))
  for row in read(H/'plant-site-rays.json'):
   x,y=row['xy_cm'];hit=trace(x,y,ignored);feet=[trace(x+dx,y+dy,ignored) for dx,dy in [(-25,0),(25,0),(0,-25),(0,25)]];ground=trace(x,y,ground_ignored);good=hit['blocking_hit'] and hit['impact_normal'][2]>.85 and ground['blocking_hit'] and hit['impact_point_cm'][2]>ground['impact_point_cm'][2]+300 and all(f['blocking_hit'] and abs(f['impact_point_cm'][2]-hit['impact_point_cm'][2])<18 for f in feet);rows.append(dict(**row,hit=hit,feet=feet,ground=ground,suitable=good))
  failure_point=[21829.599679725827,-32371.071631299117];diag=[]
  target=next(ap for ap,row in s['rock_controls'].items() if row['label']=='HomeRidge_Shoulder');target_ignore=[a for a in allactors if a.get_path_name()!=target]
  for dx,dy in [(0,0),(.5,0),(-.5,0),(0,.5),(0,-.5),(2,0),(-2,0),(0,2),(0,-2)]:
   x,y=[failure_point[0]+dx,failure_point[1]+dy];diag.append(dict(xy=[x,y],target_hit=trace(x,y,target_ignore),ground=trace(x,y,ground_ignored)))
  N.write(H/'plant-sites.json',dict(rows=rows,missed_edge_diagnosis=diag));r.update(result='UPPER_LEDGE_SITES_INSPECTED',sites=len(rows),suitable=sum(x['suitable'] for x in rows))
 elif mode=='QUALIFY':
  verify(s,O.observe(U,V));Q=N.module('probe_journey_spawn');allactors=list(actors.get_all_level_actors());rock_by_name={row['label']:ap for ap,row in s['rock_controls'].items()};contacts=[]
  for row in read(H/'rock-contact-rays.json'):
   ap=rock_by_name[row['rock']];ignored=[a for a in allactors if a.get_path_name()!=ap];p=row['expected_cm'];hit=Q.hit_record(U,U.SystemLibrary.line_trace_single_by_profile(world,U.Vector(p[0],p[1],15000),U.Vector(p[0],p[1],1000),U.Name('BlockAll'),True,ignored,U.DrawDebugTrace.NONE,False));assert hit['blocking_hit'] and hit['actor']==ap,dict(sample=row,hit=hit,target=ap);err=math.dist(hit['impact_point_cm'],p);assert err<2,(row['rock'],err);contacts.append(dict(**row,hit=hit,error_cm=err))
  ignored=[a for a in allactors if a.get_path_name() not in s['rock_controls']];plants=[]
  for row in s['proposal']['small_plant_moves']+s['proposal'].get('small_plant_additions',[]):
   p=row['after_world_cm'];hit=Q.hit_record(U,U.SystemLibrary.line_trace_single_by_profile(world,U.Vector(p[0],p[1],15000),U.Vector(p[0],p[1],1000),U.Name('BlockAll'),True,ignored,U.DrawDebugTrace.NONE,False));assert hit['blocking_hit'];embed=hit['impact_point_cm'][2]-p[2];assert abs(embed-row['root_embed_cm'])<2 and hit['impact_normal'][2]>.75;plants.append(dict(component=row['component'],source_index=row['index'],embed_cm=embed,hit=hit))
  retained=[]
  for row in s['proposal']['canopy_groups']:
   c=U.find_object(None,row['component'])
   for i in range(c.get_instance_count()):
    p=c.get_instance_transform(i,True).translation
    if not (17500<p.x<24800 and -36500<p.y<-28000):continue
    hit=Q.hit_record(U,U.SystemLibrary.line_trace_single_by_profile(world,U.Vector(p.x,p.y,15000),U.Vector(p.x,p.y,1000),U.Name('BlockAll'),True,ignored,U.DrawDebugTrace.NONE,False));assert not hit['blocking_hit'] or hit['impact_point_cm'][2]<p.z+60;retained.append(dict(component=row['component'],index=i,root_cm=N.xyz(p),hit=hit))
  current=O.observe(U,V)
  for row in s['proposal']['rocks']:
   a=current['actors'][rock_by_name[row['name']]];p=a['transform'];q=row['native_transform'];assert math.dist(p[:3],q[:3])<.02 and max(abs(x-y) for x,y in zip(p[3:],q[3:]))<1e-6;c=next(x for x in a['components'].values() if x.get('mesh'));assert c['mesh']==row['mesh'] and c['materials']==[row['material']] and not c['simulating_physics'] and c['collision_enabled']=='<CollisionEnabled.QUERY_AND_PHYSICS: 3>'
  result=dict(result='STATIC_CROWN_AND_PLANT_CONTACTS_PASS',rock_contacts=contacts,plant_contacts=plants,retained_roots=retained,unchanged_terrain=True,flight_tests=False);N.write(H/'contacts-final.json',result);s['qualified']=True;r.update(result=result['result'],rock_contacts=len(contacts),plant_contacts=len(plants),retained_roots=len(retained))
 elif mode=='SAVE':
  assert s.get('qualified') and not s.get('saved');assert read(H/'visual-review.json')['native_accepted_for_delivery'];proof=read(H/'source-final.json');assert N.sha(Path(proof['source']))==proof['sha256'] and N.sha(H/proof['proposal_file'])==proof['proposal_sha256']
  before=O.observe(U,V);verify(s,before);assert U.EditorLoadingAndSavingUtils.save_map(world,N.MAP) and U.EditorLoadingAndSavingUtils.load_map(N.MAP);after=O.observe(U,V);assert stable(before)==stable(after);N.clean_world();s.update(saved=True,after=after);(H/'world-after.json.gz').write_bytes(gzip.compress(json.dumps(after).encode(),mtime=0));r.update(result='ROCKY_CROWN_SAVED_REOPENED',map_sha256=N.sha(N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap'),actor_count=len(after['actors']),added_rocks=len(s["proposal"]["rocks"]),large_trees_removed=len(s["proposal"]["removed"]),small_plants_moved=len(s["proposal"]["small_plant_moves"]),small_plants_removed=len(s["proposal"]["small_plants_removed"]),small_plants_added=len(s["proposal"].get("small_plant_additions",[])),all_other_scene_fields_exact=True,flight_tests=False);N.write(H/'saved-manifest.json',r)
 elif mode=='RESTORE':
  assert s.get('canopy_controls');verify(s,O.observe(U,V));assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);s['canopy_controls']={};s['rock_controls']={};r['result']='SAVED_H225_SCENE_RESTORED'
 elif mode.startswith('POSE_'):
  v=read(H/'views.json')[mode[5:].lower()];p=v['position_cm'];d=[b-a for a,b in zip(p,v['target_cm'])];ed.set_level_viewport_camera_info(U.Vector(*p),U.Rotator(math.degrees(math.atan2(d[2],math.hypot(d[0],d[1]))),math.degrees(math.atan2(d[1],d[0])),0));level.editor_set_game_view(True);actors.clear_actor_selection_set();r['result']='CROWN_CAMERA_SET'
 elif mode in ['CLOSE_READONLY','CLOSE_SAVED']:
  if mode=='CLOSE_SAVED':assert s.get('saved') and stable(O.observe(U,V))==stable(s['after'])
  else:assert not s.get('canopy_controls') and stable(O.observe(U,V))==stable(s['before'])
  N.clean_world();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);actors.clear_actor_selection_set();r['result']='CROWN_SESSION_CLOSED';N.write(H/(run_id+'.json'),r);U.SystemLibrary.execute_console_command(world,'QUIT_EDITOR');return json.dumps(r)
 else:raise ValueError(mode)
 if s:verify(s,O.observe(U,V))
 N.write(H/(run_id+'.json'),r);return json.dumps(r)
