"""Serial current-home seabed inspection and eventual coherent geometry repair."""
from pathlib import Path
import os,json,gzip,math,runpy,copy
H=Path(__file__).parent;OWNER=None;KEY='_aaa212_geometry_bed'
DEST='/Game/SeaplaneVR/Islands/HomeDepth_V1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def stable(w):return runpy.run_path(str(H.with_name('two-island-art-v001')/'native.py'))['stable_world'](w)

def verify(s,w):
 a=copy.deepcopy(w)
 if s.get('applied'):
  for row in s['repair_targets']:
   c=a['actors'][row['actor']]['components'][row['component']];old=s['before']['actors'][row['actor']]['components'][row['component']]
   assert c['mesh']==s['meshes'][row['label']];c['mesh']=old['mesh'];assert c['materials']==old['materials']
 if stable(a)!=stable(s['before']):
  (H/'unexpected-world.json.gz').write_bytes(gzip.compress(json.dumps(a).encode(),mtime=0));raise AssertionError('Unexpected world delta')
 return dict(actors=len(w['actors']),mesh_bindings=3 if s.get('applied') else 0,all_other_fields_exact=True)
def main(N,mode,run_id):
 import traceback
 try:return _main(N,mode,run_id)
 except Exception:
  r=dict(error=traceback.format_exc(),mode=mode);N.write(H/(run_id+'-failure.json'),r);return json.dumps(r)
def _main(N,mode,run_id):
 U=N.U;assert os.getpid()==OWNER;world=N.clean_world(mode=='OPEN');E=U.MaterialEditingLibrary
 actors=U.get_editor_subsystem(U.EditorActorSubsystem);ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem)
 O=N.module('assign_production_cockpit');V=N.module('make_navigation_scene');s=getattr(U,KEY,None);r=dict(mode=mode,pid=os.getpid())
 if mode=='OPEN':
  assert s is None;before=O.observe(U,V);expected=json.loads(gzip.decompress((H.with_name('water-naturalness-v001')/'world-after.json.gz').read_bytes()));assert stable(before)==stable(expected)
  s=dict(before=before,camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),targets=[]);setattr(U,KEY,s)
  (H/'world-before.json.gz').write_bytes(gzip.compress(json.dumps(before).encode(),mtime=0));packages={};meshes={}
  for ap,a in before['actors'].items():
   if not any(term in a['label'] for term in ['DeepSeabed','EntranceSeabed','OuterShelf']):continue
   for cp,facts in a['components'].items():
    if not facts.get('mesh'):continue
    c=U.find_object(None,cp);m=c.static_mesh;body=m.get_editor_property('body_setup');centre,extent,radius=U.SystemLibrary.get_component_bounds(c)
    row=dict(actor=ap,label=a['label'],component=cp,mesh=m.get_path_name(),facts=facts,bounds_cm=[N.xyz(centre-extent),N.xyz(centre+extent)],trace_flag=str(body.get_editor_property('collision_trace_flag')),double_sided=body.get_editor_property('double_sided_geometry'),lods=m.get_num_lods(),triangles=m.get_num_triangles(0))
    s['targets'].append(row);meshes.setdefault(m.get_path_name(),[]).append(row)
  for path,matches in meshes.items():
   m=U.load_asset(path);sections=[]
   for i in range(m.get_num_sections(0)):
    d=U.ProceduralMeshLibrary.get_section_from_static_mesh(m,0,i);sections.append(dict(vertices_local_cm=[N.xyz(v) for v in d[0]],triangles=list(d[1]),normals=[N.xyz(v) for v in d[2]],uvs=[[v.x,v.y] for v in d[3]]))
   p=H/(m.get_name()+'-geometry.json.gz');p.write_bytes(gzip.compress(json.dumps(dict(mesh=path,matches=matches,sections=sections)).encode(),mtime=0))
   source='unreal/SeaplaneVR/Content/'+path[6:].split('.')[0]+'.uasset';packages[source]=N.sha(N.ROOT/source)
  N.write(H/'geometry-inspection.json',dict(actors=len(before['actors']),targets=s['targets'],mesh_exports=[dict(mesh=p,file=U.load_asset(p).get_name()+'-geometry.json.gz') for p in meshes]));N.write(H/'original-assets.json',packages)
  r.update(result='CURRENT_HOME_SEABED_RENDER_AND_COLLISION_INSPECTED',targets=[dict(label=t['label'],mesh=t['mesh'],triangles=t['triangles'],visible=t['facts']['visible'],collision=t['facts']['collision_enabled'],bounds_cm=t['bounds_cm']) for t in s['targets']])
 elif mode=='OPEN_REPAIR':
  assert s is None;before=O.observe(U,V);expected=json.loads(gzip.decompress((H/'world-before.json.gz').read_bytes()));assert stable(before)==stable(expected)
  targets=read(H/'geometry-inspection.json')['targets'];selected=[t for t in targets if t['label'].startswith('NavRuntime_') and t['label'].endswith('_EntranceSeabed')];assert len(selected)==3
  s=dict(before=before,targets=targets,repair_targets=selected,meshes={},camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view());setattr(U,KEY,s)
  r.update(result='CURRENT_ENTRANCE_REPAIR_TARGETS_REINSPECTED',targets=selected)
 elif mode=='IMPORT':
  assert not s['meshes'];proof=read(H/'export.json')['meshes'][0];p=Path(proof['file']);assert N.sha(p)==proof['sha256'];assert not U.EditorAssetLibrary.does_asset_exist(DEST+'/'+p.stem)
  I=N.module('import_navigation_runtime');I.common.enable_interchange_fbx();override,settings=I.pipeline(p);task=U.AssetImportTask();task.filename=str(p);task.destination_path=DEST;task.automated=True;task.save=False;task.replace_existing=False;task.options=override;U.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task]);U.InterchangeManager.get_interchange_manager_scripted().wait_until_all_tasks_done(False)
  assert len(task.imported_object_paths)==1;m=U.load_asset(task.imported_object_paths[0]);b=m.get_bounding_box();q=proof['bounds_cm'];expected=[q[0][0],-q[1][1],q[0][2],q[1][0],-q[0][1],q[1][2]];assert max(abs(a-b) for a,b in zip(N.xyz(b.min)+N.xyz(b.max),expected))<.15 and m.get_num_triangles(0)==proof['triangles'];sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem)
  for row in s['repair_targets']:
   render=row['facts']['visible'];new=m if render else U.EditorAssetLibrary.duplicate_asset(m.get_path_name(),DEST+'/'+('COLQ' if '_COLQ_' in row['label'] else 'COLV')+'_HomeEntranceSeabed_02');assert new
   old=U.load_asset(row['mesh']);new.set_editor_property('static_materials',old.get_editor_property('static_materials'));ob=old.get_editor_property('body_setup');nb=new.get_editor_property('body_setup')
   for prop in ['collision_trace_flag','double_sided_geometry']:nb.set_editor_property(prop,ob.get_editor_property(prop))
   for i in range(new.get_num_sections(0)):sub.enable_section_collision(new,True,0,i)
   s['meshes'][row['label']]=new.get_path_name()
  r.update(result='ENTRANCE_RENDER_QUERY_PHYSICS_IMPORTED',meshes=s['meshes'],triangles=m.get_num_triangles(0))
 elif mode=='APPLY':
  assert len(s['meshes'])==3 and not s.get('applied');verify(s,O.observe(U,V))
  for row in s['repair_targets']:
   c=U.find_object(None,row['component']);c.get_owner().modify();c.modify();c.set_static_mesh(U.load_asset(s['meshes'][row['label']]))
  s['applied']=True;r.update(result='SUBMERGED_ENTRANCE_REPAIR_APPLIED',world_delta=verify(s,O.observe(U,V)))
 elif mode=='LOD':
  row=next(t for t in s['repair_targets'] if t['facts']['visible']);m=U.load_asset(s['meshes'][row['label']]);assert m.get_num_lods()==1;sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem);settings=U.Array(U.StaticMeshReductionSettings)
  for fraction in [1,.55,.25,.1]:
   item=U.StaticMeshReductionSettings();item.percent_triangles=fraction;settings.append(item)
  opts=U.StaticMeshReductionOptions();opts.reduction_settings=settings;opts.auto_compute_lod_screen_size=False;assert sub.set_lods(m,opts)==4 and sub.set_lod_screen_sizes(m,[1,.3,.12,.045]);r.update(result='FOUR_ENTRANCE_DISTANCE_LEVELS_CREATED',triangles=[m.get_num_triangles(i) for i in range(4)])
 elif mode=='CONTACT':
  assert s.get('applied');Q=N.module('probe_journey_spawn');rays=read(H/'contact-rays.json')['EntranceSeabed'];errors=[];reverse=0
  for row in s['repair_targets']:
   c=U.find_object(None,row['component'])
   if c.get_collision_enabled()==U.CollisionEnabled.NO_COLLISION:continue
   target=row['actor'];ignored=[a for a in actors.get_all_level_actors() if a.get_path_name()!=target]
   for ray in rays:
    start=U.Vector(*ray['start_cm']);end=U.Vector(*ray['end_cm']);hit=Q.hit_record(U,U.SystemLibrary.line_trace_single_by_profile(world,start,end,U.Name('BlockAll'),True,ignored,U.DrawDebugTrace.NONE,False))
    if not hit['blocking_hit'] or math.dist(hit['impact_point_cm'],ray['expected_cm'])>=.2:
     hit=Q.hit_record(U,U.SystemLibrary.line_trace_single_by_profile(world,end,start,U.Name('BlockAll'),True,ignored,U.DrawDebugTrace.NONE,False));reverse+=1
    assert hit['blocking_hit'] and hit['actor']==target,(target,ray,hit);error=math.dist(hit['impact_point_cm'],ray['expected_cm']);assert error<.2,(target,error);errors.append(error)
  s['contacts']=True;r.update(result='ENTRANCE_STATIC_CONTACTS_PASS',rays=len(errors),max_error_cm=max(errors),reverse_rays=reverse,flight_tests=False)
 elif mode=='SAVE':
  assert s.get('applied') and s.get('contacts');after=O.observe(U,V);delta=verify(s,after)
  for path in s['meshes'].values():assert U.EditorAssetLibrary.save_loaded_asset(U.load_asset(path),False)
  assert U.EditorLoadingAndSavingUtils.save_map(world,N.MAP) and U.EditorLoadingAndSavingUtils.load_map(N.MAP);persisted=O.observe(U,V);assert stable(persisted)==stable(after);N.clean_world();s.update(saved=True,after=persisted);(H/'world-after.json.gz').write_bytes(gzip.compress(json.dumps(persisted).encode(),mtime=0))
  paths=['unreal/SeaplaneVR/Content/'+p[6:].split('.')[0]+'.uasset' for p in s['meshes'].values()];r.update(result='HOME_ENTRANCE_SEABED_SAVED_REOPENED',world_delta=delta,map_sha256=N.sha(N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap'),packages={p:N.sha(N.ROOT/p) for p in paths},source_blends={'HomeEntranceSeabed02.blend':N.sha(H/'HomeEntranceSeabed02.blend')});N.write(H/'saved-manifest.json',r)
 elif mode=='CLOSE_SAVED':
  assert s.get('saved') and stable(O.observe(U,V))==stable(s['after']);N.clean_world();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);actors.clear_actor_selection_set();r['result']='SAVED_SEABED_SESSION_CLOSED';N.write(H/(run_id+'.json'),r);U.SystemLibrary.execute_console_command(world,'QUIT_EDITOR');return json.dumps(r)
 elif mode.startswith('POSE_'):
  v=read(H/'views.json')[mode[5:].lower()];p=v['position_cm'];d=[b-a for a,b in zip(p,v['target_cm'])];rot=U.Rotator(math.degrees(math.atan2(d[2],math.hypot(d[0],d[1]))),math.degrees(math.atan2(d[1],d[0])),0);ed.set_level_viewport_camera_info(U.Vector(*p),rot);level.editor_set_game_view(True);actors.clear_actor_selection_set();r['result']='SEABED_CAMERA_SET'
 elif mode=='CLOSE_READONLY':
  assert stable(O.observe(U,V))==stable(s['before']);N.clean_world();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);actors.clear_actor_selection_set();r['result']='READ_ONLY_SEABED_SESSION_CLOSED';N.write(H/(run_id+'.json'),r);U.SystemLibrary.execute_console_command(world,'QUIT_EDITOR');return json.dumps(r)
 else:raise ValueError(mode)
 verify(s,O.observe(U,V));N.write(H/(run_id+'.json'),r);return json.dumps(r)
