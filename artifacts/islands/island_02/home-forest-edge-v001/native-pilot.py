"""H231 serial native inspection and bounded forest-edge composition preview."""
from pathlib import Path
import os,json,gzip,math,runpy,traceback,copy
H=Path(__file__).parent;KEY='_aaa231_forest_edge'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def stable(w):return runpy.run_path(str(H.with_name('two-island-art-v001')/'native.py'))['stable_world'](w)
def verify(s,w):
 expected=copy.deepcopy(s['before'])
 for path,row in s.get('added',{}).items():expected['actors'][path]=row
 for path,row in s.get('partial',{}).items():expected['actors'][path]=row
 assert stable(w)==stable(expected),'Unexpected scene change'
def main(N,mode,run_id):
 try:return operate(N,mode,run_id)
 except Exception:
  r=dict(mode=mode,error=traceback.format_exc());N.write(H/(run_id+'-failure.json'),r);return json.dumps(r)
def operate(N,mode,run_id):
 assert not (H/'native-slot-release.json').exists(),'H231 closed'
 U=N.U;assert os.getpid()==read(H/'editor-owner.json')['pid'];world=N.clean_world(mode=='OPEN');O=N.module('assign_production_cockpit');V=N.module('make_navigation_scene');ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);actors=U.get_editor_subsystem(U.EditorActorSubsystem);sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem);s=getattr(U,KEY,None);r=dict(mode=mode,pid=os.getpid())
 if mode=='OPEN':
  assert s is None;w=O.observe(U,V);assert stable(w)==stable(json.loads(gzip.decompress((H/'world-baseline.json.gz').read_bytes())));s=dict(before=w,camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),added={});setattr(U,KEY,s);r.update(result='H230_SCENE_INSPECTED',actors=len(w['actors']))
 elif mode=='REFRESH':
  U.SystemLibrary.execute_console_command(world,'ModelContextProtocol.RefreshTools');r['result']='REFRESHED_RECONNECT_CLIENT'
 elif mode=='ASSETS':
  verify(s,O.observe(U,V));rows=[];meshes={}
  for ap,a in s['before']['actors'].items():
   for cp,c in a['components'].items():
    path=c.get('mesh') or ''
    if not c.get('observable_render_eligible') or not c.get('instance_local_transforms') or not any(x in path for x in ['/CompactShrubs_V1Trial/','/SmallPlants_V1/']):continue
    comp=U.find_object(None,cp);mesh=comp.static_mesh;box=mesh.get_bounding_box();props={}
    for k in ['bounds_scale','instance_start_cull_distance','instance_end_cull_distance','enable_density_scaling','can_enable_density_scaling','instance_lod_distance_scale','num_custom_data_floats','evaluate_world_position_offset','world_position_offset_disable_distance']:
     try:props[k]=str(comp.get_editor_property(k))
     except Exception as error:props[k]=dict(unavailable=str(error))
    rows.append(dict(actor=ap,label=a['label'],component=cp,mesh=path,materials=c['materials'],component_transform=c['world_transform'],instances=comp.get_instance_count(),custom_data=list(comp.get_editor_property('per_instance_sm_custom_data')),properties=props,collision=str(comp.get_collision_enabled()),lod_distance_scale=comp.get_lod_distance_scale()))
    if path in meshes:continue
    refs={}
    for asset in [path]+c['materials']:
     p=N.ROOT/('unreal/SeaplaneVR/Content/'+asset[6:].split('.')[0]+'.uasset');assert asset.startswith('/Game/');refs[asset]=dict(file=str(p),sha256=N.sha(p))
    meshes[path]=dict(mesh=path,box_min=N.xyz(box.min),box_max=N.xyz(box.max),triangles=[mesh.get_num_triangles(i) for i in range(mesh.get_num_lods())],screens=list(sub.get_lod_screen_sizes(mesh)),references=refs)
    if '/CompactShrubs_V1Trial/' in path:
     lods=[]
     for lod in range(mesh.get_num_lods()):
      sections=[]
      for section in range(mesh.get_num_sections(lod)):
       q=U.ProceduralMeshLibrary.get_section_from_static_mesh(mesh,lod,section);sections.append(dict(section=section,vertices=[N.xyz(v) for v in q[0]],triangles=list(q[1]),uvs=[[v.x,v.y] for v in q[3]]))
      lods.append(dict(lod=lod,sections=sections))
     file=H/(mesh.get_name()+'.json.gz');file.write_bytes(gzip.compress(json.dumps(dict(mesh=path,lods=lods)).encode(),mtime=0));meshes[path].update(geometry_file=file.name,geometry_sha256=N.sha(file))
  N.write(H/'asset-inspection.json',dict(result='EXISTING_SHRUB_AND_LOW_PLANT_ASSETS_INSPECTED',groups=rows,meshes=meshes));r.update(result='EXISTING_SHRUB_AND_LOW_PLANT_ASSETS_INSPECTED',groups=len(rows),meshes=len(meshes))
 elif mode=='INSPECT_PARTIAL':
  w=O.observe(U,V);extra=set(w['actors'])-set(s['before']['actors']);assert len(extra)==1 and all(w['actors'][ap]['label']=='HomeArt_ForestEdge02_Shrubs_00' for ap in extra);expected=copy.deepcopy(s['before'])
  for ap in extra:expected['actors'][ap]=w['actors'][ap]
  assert stable(w)==stable(expected);s['partial']={ap:w['actors'][ap] for ap in extra};N.write(H/'partial-preview-inspection.json',s['partial']);r.update(result='ONE_OWNED_PARTIAL_SHRUB_GROUP_INSPECTED',actors=list(extra))
  a=U.find_object(None,next(iter(extra)));c=a.get_components_by_class(U.HierarchicalInstancedStaticMeshComponent)[0];chosen=[row for row in read(H/'placement02.json')['items'] if row['variant']==0];rows=[]
  for i,row in enumerate(chosen):
   p=N.pose(c.get_instance_transform(i,True));actual=p['location_cm']+p['quaternion_xyzw']+p['scale'];expected=row['transform'];rows.append(dict(name=row['name'],actual=actual,expected=expected,delta=[x-y for x,y in zip(actual,expected)],position_error=math.dist(actual[:3],expected[:3])))
  N.write(H/'partial-pose-diagnostic.json',dict(component_transform=N.pose(c.get_world_transform()),rows=rows))
 elif mode=='RESTORE_PARTIAL':
  assert s.get('partial');w=O.observe(U,V);expected=copy.deepcopy(s['before']);expected['actors'].update(s['partial']);assert stable(w)==stable(expected);assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);assert stable(O.observe(U,V))==stable(s['before']);s.pop('partial');r['result']='PARTIAL_SHRUB_PREVIEW_RESTORED_TO_H230'
 elif mode=='APPLY':
  assert not s['added'];verify(s,O.observe(U,V));proof=read(H/'source02-manifest.json');plan=read(H/'placement02.json');assert N.sha(Path(proof['source']))==proof['sha256'] and N.sha(H/'placement02.json')==proof['placement_sha256'];controls=[]
  for asset,row in proof['referenced_assets'].items():assert N.sha(Path(row['file']))==row['sha256']
  for variant,g in enumerate(plan['groups']):
   template=U.find_object(None,g['actor']);original=U.find_object(None,g['component']);assert template and original and original.static_mesh.get_path_name()==g['mesh'];assert list(original.get_editor_property('per_instance_sm_custom_data'))==g['custom_data'];assert original.get_collision_enabled()==U.CollisionEnabled.NO_COLLISION
   chosen=[row for row in plan['items'] if row['variant']==variant];assert chosen;actor=actors.duplicate_actor(template,world,U.Vector(0,0,0));assert actor;actor.set_actor_label('HomeArt_ForestEdge02_Shrubs_%02d'%variant);actor.set_folder_path(U.Name('SeaplaneVR/HomeEnvironment/ForestEdge'));cs=actor.get_components_by_class(U.HierarchicalInstancedStaticMeshComponent);assert len(cs)==1;c=cs[0];c.modify();c.clear_instances();ts=[]
   for row in chosen:
    p=row['transform'];ts.append(U.Transform(U.Vector(*p[:3]),U.Quat(*p[3:7]).rotator(),U.Vector(*p[7:])))
   c.add_instances(ts,False,False,False);assert c.get_instance_count()==len(chosen) and c.get_editor_property('num_custom_data_floats')==2
   for i,row in enumerate(chosen):
    for j,value in enumerate(row['custom_data']):assert c.set_custom_data_value(i,j,value,i==len(chosen)-1 and j==1)
   assert c.get_collision_enabled()==U.CollisionEnabled.NO_COLLISION and [m.get_path_name() for m in c.get_materials()]==g['materials'];records=[N.pose(c.get_instance_transform(i,True)) for i in range(c.get_instance_count())];poses=[p['location_cm']+p['quaternion_xyzw']+p['scale'] for p in records]
   for a,b in zip(poses,[row['transform'] for row in chosen]):
    # Unreal can return either quaternion sign; q and -q encode the same rotation.
    q_error=min(max(abs(x-y) for x,y in zip(a[3:7],b[3:7])),max(abs(x+y) for x,y in zip(a[3:7],b[3:7])))
    assert math.dist(a[:3],b[:3])<.02 and q_error<1e-6 and max(abs(x-y) for x,y in zip(a[7:],b[7:]))<1e-6
   assert list(c.get_editor_property('per_instance_sm_custom_data'))==[v for row in chosen for v in row['custom_data']];controls.append(dict(actor=actor.get_path_name(),component=c.get_path_name(),variant=variant,poses=poses,mesh=g['mesh'],materials=g['materials'],items=[row['name'] for row in chosen],lod_distance_scale=c.get_lod_distance_scale()))
  after=O.observe(U,V);s['added']={row['actor']:after['actors'][row['actor']] for row in controls};s['controls']=controls;verify(s,after);N.write(H/'preview-controls.json',dict(groups=controls,actors=s['added']));r.update(result='UNSAVED_FOREST_EDGE_PREVIEW',groups=len(controls),shrubs=sum(len(x['poses']) for x in controls),original_scene_exact=True)
 elif mode=='SUPPORT':
  assert s['added'];verify(s,O.observe(U,V));Q=N.module('probe_journey_spawn');plan=read(H/'placement02.json');target=next(ap for ap,a in s['before']['actors'].items() if a['label']=='NavRuntime_COLQ_SM_NAV_Plateau_R');ignored=[a for a in actors.get_all_level_actors() if a.get_path_name()!=target];errors=[]
  for row in plan['items']:
   for p in row['support_points']:
    x,y=p['xy_cm'];z=p['source_ground_cm'];hit=Q.hit_record(U,U.SystemLibrary.line_trace_single_by_profile(world,U.Vector(x,y,z+10),U.Vector(x,y,z-10),U.Name('BlockAll'),True,ignored,U.DrawDebugTrace.NONE,False));assert hit['blocking_hit'] and hit['actor']==target,(row['name'],p,hit);error=math.dist(hit['impact_point_cm'],[x,y,z]);assert error<.2,(row['name'],error);errors.append(error)
  r.update(result='FOREST_EDGE_STATIC_GROUND_SUPPORT_PASS',shrubs=len(plan['items']),rays=len(errors),maximum_ground_error_cm=max(errors),flight_tests=False);N.write(H/'native-support.json',r);s['qualified']=True
 elif mode=='SAVE':
  assert s.get('added') and s.get('qualified') and not s.get('saved');review=read(H/'visual-review.json');assert review['reviewed'] and review['native_accepted_for_delivery'];source=read(H/'source02-manifest.json');assert N.sha(Path(source['source']))==source['sha256'];assert N.sha(H/'placement02.json')==source['placement_sha256']
  for asset,row in source['referenced_assets'].items():assert N.sha(Path(row['file']))==row['sha256']
  before=O.observe(U,V);verify(s,before);assert U.EditorLoadingAndSavingUtils.save_map(world,N.MAP) and U.EditorLoadingAndSavingUtils.load_map(N.MAP);after=O.observe(U,V);assert stable(before)==stable(after);N.clean_world();s.update(saved=True,after=after);(H/'world-after.json.gz').write_bytes(gzip.compress(json.dumps(after).encode(),mtime=0))
  r.update(result='FOREST_EDGE_SAVED_REOPENED',map_sha256=N.sha(N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap'),packages={},source_blends={Path(source['source']).name:source['sha256']},actor_count=len(after['actors']),new_groups=len(s['added']),shrubs=source['shrubs'],original_scene_exact=True,flight_tests=False);N.write(H/'saved-manifest.json',r)
 elif mode=='CLOSE_SAVED':
  assert s.get('saved') and stable(O.observe(U,V))==stable(s['after']);N.clean_world();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);actors.clear_actor_selection_set();r['result']='SAVED_FOREST_EDGE_SESSION_CLOSED';N.write(H/(run_id+'.json'),r);U.SystemLibrary.execute_console_command(world,'QUIT_EDITOR');return json.dumps(r)
 elif mode=='RESTORE':
  assert s['added'];verify(s,O.observe(U,V));assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);s['added']={};s.pop('controls',None);s.pop('qualified',None);verify(s,O.observe(U,V));r['result']='SAVED_H230_RESTORED'
 elif mode.startswith('POSE_'):
  v=read(H/'views.json')[mode[5:].lower()];p=v['position_cm'];d=[b-a for a,b in zip(p,v['target_cm'])];ed.set_level_viewport_camera_info(U.Vector(*p),U.Rotator(math.degrees(math.atan2(d[2],math.hypot(d[0],d[1]))),math.degrees(math.atan2(d[1],d[0])),0));level.editor_set_game_view(True);actors.clear_actor_selection_set();r['result']='FOREST_EDGE_CAMERA_SET'
 elif mode=='CLOSE_READONLY':
  assert not s['added'];verify(s,O.observe(U,V));N.clean_world();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);r['result']='FOREST_EDGE_INSPECTION_CLOSED';N.write(H/(run_id+'.json'),r);U.SystemLibrary.execute_console_command(world,'QUIT_EDITOR');return json.dumps(r)
 else:raise ValueError(mode)
 if s:verify(s,O.observe(U,V))
 N.write(H/(run_id+'.json'),r);return json.dumps(r)
