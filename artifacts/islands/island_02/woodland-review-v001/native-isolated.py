"""Dedicated small shrub batches with their own measured native distance policy."""
from pathlib import Path
import json,gzip,re,os,copy,traceback,runpy
H=Path(__file__).parent;P=H.with_name('camp-review-v001');KEY='_island02_understorey2';TRIAL='/Game/SeaplaneVR/Islands/Island02/Understorey_V1Trial/L_Understorey02'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def norm(w):return json.loads(re.sub(r'0x[0-9A-Fa-f]+','ADDR',json.dumps(w)))
def main(N,mode,run_id):
 U=N.U;V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);actors=U.get_editor_subsystem(U.EditorActorSubsystem);observe=lambda:norm(O.observe(U,V));s=getattr(U,KEY,None);canonical=N.MAP;source=read(H/'source-manifest.json');p=read(H.with_name('massing-v035')/'runtime-config.json')
 assert read(N.ROOT/'gates/mcp/aaa91-canopy-review-1/editor-process.json')['pid']==os.getpid()
 if mode in ('MOTION_STATUS','TIMING_STATUS','MOTION_CANCEL'):
  assert s and s.get('motion');m=s['motion']
  if mode=='MOTION_CANCEL' and m['active']:m['finish']('Requested cancellation')
  return json.dumps(m['record'])
 assert not s or not s.get('motion',{}).get('active')
 out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',pid=os.getpid(),mode=mode,whole_goal_accepted=False)
 def cleanpath(v):return v.replace(TRIAL,canonical).replace('.L_Understorey02:','.L_IslandJourney_V1:')
 def livepath(v):return v.replace(canonical,s['map']).replace('.L_IslandJourney_V1:', '.L_Understorey02:' if s['map']==TRIAL else '.L_IslandJourney_V1:')
 def scope():
  w=json.loads(cleanpath(json.dumps(observe())));added=0
  for path in s['new']:
   row=w['actors'].pop(path);added+=sum(c.get('instance_count',0) for c in row['components'].values())
   live=U.find_object(None,livepath(path));c=live.get_component_by_class(U.HierarchicalInstancedStaticMeshComponent);rows=[r for r in source['placements'] if live.get_actor_label().endswith(r['prototype'])];original=U.find_object(None,livepath(rows[0]['component']));assert c.static_mesh==original.static_mesh and list(c.get_materials())==list(original.get_materials());assert abs(c.get_lod_distance_scale()-.2)<1e-6;assert c.get_instance_count()==len(rows);assert all(v==0 for v in c.get_editor_property('per_instance_sm_custom_data'))
   transforms=[U.Transform(N.local_world(p,r['location_m']),U.Rotator(pitch=0,yaw=p['world_transform']['yaw_deg']+r['yaw_deg'],roll=0),U.Vector(*r['scale'])) for r in rows];F=N.module('place_foliage_rollout');N.module('place_groundcover').verify_generated_poses([F.observed_pose(c.get_instance_transform(i,True)) for i in range(len(rows))],[F.observed_pose(t) for t in transforms])
  V.C.equal(w,s['before'],'All622preexisting actors/1337plants exact');assert added==(420 if s['new'] else 0);return added
 def verify():
  N.MAP=s['map']
  try:N.clean_world(not s['new'] or s['map']==TRIAL)
  finally:N.MAP=canonical
  scope();assert N.sha(N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap')==read(P/'production-manifest.json')['map_sha256']
 def select(candidate):
  for ap in s['new']:
   c=U.find_object(None,livepath(ap)).get_component_by_class(U.HierarchicalInstancedStaticMeshComponent);c.set_visibility(candidate,True);assert not c.get_editor_property('cast_hidden_shadow')
  s['selected']=candidate;verify()
 try:
  if mode=='OPEN':
   assert not s;N.clean_world();w=observe();V.C.equal(w,norm(json.loads(gzip.decompress((P/'production-world.json.gz').read_bytes()))),'Current production exact');s=dict(pid=os.getpid(),before=w,camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),map=canonical,new=[],selected=False);setattr(U,KEY,s);r['result']='UNDERSTOREY2_BASELINE_INSPECTED'
  else:
   assert s and s['pid']==os.getpid();verify()
   if mode=='APPLY':
    assert not s['new'] and s['map']==canonical;assert N.sha(Path(source['source']))==source['source_sha256'];by={};groups=[]
    for row in source['placements']:by.setdefault(row['component'],[]).append(row)
    for component,rows in by.items():
     original=U.find_object(None,component);a=actors.duplicate_actor(original.get_owner(),ed.get_editor_world(),U.Vector());assert a;a.set_actor_label('Island02_Understorey02_'+rows[0]['prototype']);a.set_folder_path(U.Name('SeaplaneVR/Island02/Understorey'));s['new'].append(a.get_path_name());c=a.get_component_by_class(U.HierarchicalInstancedStaticMeshComponent);c.clear_instances();assert c.get_instance_count()==0;c.set_lod_distance_scale(.2);assert abs(c.get_lod_distance_scale()-.2)<1e-6;assert c.static_mesh==original.static_mesh;assert list(c.get_materials())==list(original.get_materials());assert c.get_collision_profile_name()==original.get_collision_profile_name()
     transforms=[U.Transform(N.local_world(p,row['location_m']),U.Rotator(pitch=0,yaw=p['world_transform']['yaw_deg']+row['yaw_deg'],roll=0),U.Vector(*row['scale'])) for row in rows];ids=c.add_instances(transforms,True,True,False);assert list(ids)==list(range(len(rows)));F=N.module('place_foliage_rollout');N.module('place_groundcover').verify_generated_poses([F.observed_pose(c.get_instance_transform(i,True)) for i in ids],[F.observed_pose(t) for t in transforms]);assert all(v==0 for v in c.get_editor_property('per_instance_sm_custom_data'));groups.append(dict(actor=a.get_path_name(),component=c.get_path_name(),source_component=component,mesh=c.static_mesh.get_path_name(),count=len(rows),distance_scale=c.get_lod_distance_scale(),original_distance_scale=original.get_lod_distance_scale(),lods=c.static_mesh.get_num_lods(),triangles=[c.static_mesh.get_num_triangles(i) for i in range(c.static_mesh.get_num_lods())],source_pose_ids=[row['index'] for row in rows]))
    s['selected']=True;r.update(result='UNDERSTOREY2_APPLIED',added=scope(),groups=groups,geometry_materials_original_plants_unchanged=True);N.write(H/'isolated-placement-proof.json',r)
   elif mode.startswith('VIEW_'):
    name=mode.removeprefix('VIEW_').lower();p['review_cameras_local_m']=read(H/'views.json');r.update(N.capture_view(p,out,name))
   elif mode=='TIMING_START':
    assert s['selected'];return runpy.run_path(str(H/'perf.py'))['start'](N,s,out,run_id,observe,select,True)
   elif mode=='MOTION_START_APPROACH':
    assert s['selected'];s.update(motion_kind='approach',after=observe());return runpy.run_path(str(H/'motion.py'))['start'](N,s,out,run_id,observe)
   elif mode=='SAVE_TRIAL':
    assert s['selected'] and s['map']==canonical and not U.EditorAssetLibrary.does_asset_exist(TRIAL);assert U.EditorLoadingAndSavingUtils.save_map(ed.get_editor_world(),TRIAL);assert U.EditorLoadingAndSavingUtils.load_map(TRIAL);s['map']=TRIAL;verify();(H/'world-isolated.json.gz').write_bytes(gzip.compress(json.dumps(observe()).encode(),mtime=0));r.update(result='UNDERSTOREY2_SAVED_REOPENED',map=TRIAL,map_sha256=N.sha(N.ROOT/'unreal/SeaplaneVR/Content'/(TRIAL[6:]+'.umap')),source_sha256=source['source_sha256'],new_actors=s['new'],actors=625,added=420,production_promoted=False);N.write(H/'isolated-manifest.json',r)
   elif mode=='LOAD_TRIAL':
    assert not s['new'];m=read(H/'isolated-manifest.json');assert N.sha(N.ROOT/'unreal/SeaplaneVR/Content'/(TRIAL[6:]+'.umap'))==m['map_sha256'];assert U.EditorLoadingAndSavingUtils.load_map(TRIAL);s.update(map=TRIAL,new=m['new_actors'],selected=True);V.C.equal(observe(),norm(json.loads(gzip.decompress((H/'world-isolated.json.gz').read_bytes()))),'Exact saved isolated trial');r.update(result='UNDERSTOREY2_FRESH_VERIFIED',map_sha256=m['map_sha256']);N.write(H/('isolated-fresh-'+str(os.getpid())+'.json'),r)
   elif mode=='RESTORE':
    assert U.EditorLoadingAndSavingUtils.load_map(canonical);s.update(map=canonical,new=[],selected=False);r['result']='UNDERSTOREY2_PRODUCTION_RESTORED'
   elif mode=='CLOSE':
    assert not s['new'];ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);r['result']='UNDERSTOREY2_EDITOR_CLOSED';N.write(out/'result.json',r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
   else:raise ValueError(mode)
  verify();N.write(out/'result.json',r);return json.dumps(r)
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
