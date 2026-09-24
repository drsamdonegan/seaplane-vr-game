"""Replace only four existing submerged HISM groups through serial official Unreal MCP."""
from pathlib import Path
import json,gzip,copy,os,runpy,traceback
H=Path(__file__).parent;P=H.with_name('shore-pattern-v001');KEY='_island02_reef_clusters1';DEST='/Game/SeaplaneVR/Islands/Island02/ReefClusters_V1Trial'
def main(N,mode,run_id):
 U=N.U;V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');F=N.module('place_foliage_rollout');ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);observe=lambda:O.observe(U,V);saved=json.loads((P/'saved-manifest.json').read_text());content=N.ROOT/'unreal/SeaplaneVR/Content';s=getattr(U,KEY,None)
 if mode in ('PERF_STATUS','MOTION_STATUS','MOTION_CANCEL'):
  assert s and s.get('motion',{}).get('run_id')==run_id
  if mode.endswith('CANCEL') and s['motion']['active']:s['motion']['finish']('Explicit cancellation')
  return json.dumps(s['motion']['record'])
 assert not s or not s.get('motion',{}).get('active')
 out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',pid=os.getpid(),mode=mode,whole_goal_accepted=False)
 def verify():
  assert s and s['pid']==os.getpid();N.clean_world(False);V.C.equal(observe(),s['after'],'Only declared four reef groups change');assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1.umap')==s.get('saved_map_sha',saved['map_sha256']);assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData.uasset')==saved['built_data_sha256']
 def poses():
  source=json.loads((H/'source-manifest.json').read_text());assert N.sha(H/'placements.json')==source['placements_sha256'];rows=json.loads((H/'placements.json').read_text())['rows'];p=json.loads((H.with_name('massing-v035')/'runtime-config.json').read_text());wq=U.Rotator(pitch=0,yaw=p['world_transform']['yaw_deg'],roll=0).quaternion()
  return {v:[U.Transform(N.local_world(p,x['position_m']),(wq*U.Quat(*x['quaternion_xyzw'])).rotator(),U.Vector(*x['scale'])) for x in rows if x['variant']==v] for v in ('0','1','2','3')}
 def scope():
  expected=copy.deepcopy(s['before']);actual=observe();errors={};wanted=poses();imports={x['variant']:x for x in json.loads((H/'import-proof.json').read_text())['meshes']}
  for group in s['groups']:
   c=U.find_object(None,group['component']);variant=group['variant'];errors[variant]=N.module('place_groundcover').verify_generated_poses([F.observed_pose(c.get_instance_transform(i,True)) for i in range(c.get_instance_count())],[F.observed_pose(t) for t in wanted[variant]]);assert c.static_mesh.get_path_name()==imports[variant]['mesh'];assert c.get_collision_enabled()==U.CollisionEnabled.NO_COLLISION and not c.get_editor_property('generate_overlap_events') and not c.get_editor_property('cast_shadow')
   for k,value in group['extra'].items():assert str(c.get_editor_property(k))==value,k
   row=expected['actors'][group['actor']]['components'][group['component']];live=actual['actors'][group['actor']]['components'][group['component']]
   for key in ('mesh','instance_count','instance_local_transforms','instance_transforms_sha256'):row[key]=live[key]
  V.C.equal(actual,expected,'Full593 actor record exact except four verified mesh/population fields');result=dict(result='REEF_CLUSTERS_SCOPE_VERIFIED',actors=593,groups=4,stones=sum(len(x) for x in wanted.values()),errors=errors,all_other_observed_fields_exact=True,non_colliding=True);N.write(H/'scope-proof.json',result);return result
 try:
  if mode=='INSPECT':
   assert not s;N.clean_world();world=observe();V.C.equal(world,json.loads(gzip.decompress((P/'world-candidate.json.gz').read_bytes())),'Current ShorePattern03 world');groups=[]
   for key,a in world['actors'].items():
    if not a['label'].startswith('Island02_ReefShelf_'):continue
    c=F.live_hism(U.find_object(None,key));groups.append(dict(actor=key,component=c.get_path_name(),variant=a['label'][-1],mesh=c.static_mesh.get_path_name(),material=c.get_material(0).get_path_name(),count=c.get_instance_count(),extra={k:str(c.get_editor_property(k)) for k in ('instancing_random_seed','instance_start_cull_distance','instance_end_cull_distance','bounds_scale','cast_dynamic_shadow')}))
   assert len(groups)==4 and sum(x['count'] for x in groups)==124;s=dict(pid=os.getpid(),before=world,after=world,camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),groups=groups,selected='Original');setattr(U,KEY,s);N.write(H/'groups.json',groups);(H/'world-before.json.gz').write_bytes(gzip.compress(json.dumps(world).encode(),mtime=0));verify();r.update(result='REEF_CLUSTERS_NATIVE_INSPECTED',groups=groups)
  elif mode=='LOAD_SAVED':
   assert not s;N.clean_world();proof=json.loads((H/'saved-candidate.json').read_text());world=observe();V.C.equal(world,json.loads(gzip.decompress((H/'world-candidate.json.gz').read_bytes())),'Fresh saved cluster world');s=dict(pid=os.getpid(),before=json.loads(gzip.decompress((H/'world-before.json.gz').read_bytes())),after=world,camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),groups=json.loads((H/'groups.json').read_text()),selected='Clusters01',saved=True,saved_map_sha=proof['map_sha256']);setattr(U,KEY,s);verify();r.update(scope())
   for path,digest in proof['new_packages'].items():assert N.sha(content/path)==digest,path
   r.update(proof,result='REEF_CLUSTERS_FRESH_EDITOR_VERIFIED',pid=os.getpid(),save_pid=proof['pid']);N.write(H/'saved-manifest.json',r)
  else:
   verify()
   if mode=='IMPORT_INSPECT':
    rows=[]
    for path in U.EditorAssetLibrary.list_assets(DEST,True,False):
     mesh=U.load_asset(path);rows.append(dict(path=path,name=mesh.get_name(),sections=mesh.get_num_sections(0),triangles=mesh.get_num_triangles(0),lods=mesh.get_num_lods()))
    r.update(result='IMPORT_INVENTORY',assets=rows)
   elif mode=='IMPORT':r.update(runpy.run_path(str(H/'import.py'))['run'](N,H,DEST));verify()
   elif mode=='APPLY':
    assert s['selected']=='Original';wanted=poses();imports={x['variant']:x for x in json.loads((H/'import-proof.json').read_text())['meshes']}
    for group in s['groups']:
     c=U.find_object(None,group['component']);c.get_owner().modify();c.modify();c.clear_instances();assert c.set_static_mesh(U.load_asset(imports[group['variant']]['mesh']));c.add_instances(wanted[group['variant']],False,True,False);c.set_bounds_scale(float(group['extra']['bounds_scale']))
    r.update(scope());s.update(after=observe(),selected='Clusters01');verify();r['result']='REEF_CLUSTERS_PREVIEW_APPLIED'
   elif mode=='SCOPE_PROOF':r.update(scope())
   elif mode=='MOTION_START':return runpy.run_path(str(H/'motion.py'))['start'](N,s,out,run_id,observe)
   elif mode=='PERF':
    s['clip']=U.SystemLibrary.get_console_variable_int_value('r.AllowGlobalClipPlane');return runpy.run_path(str(H/'perf.py'))['start'](N,s,out,run_id,observe,lambda wanted:None,False)
   elif mode.startswith('VIEW_'):
    p=json.loads((H.with_name('massing-v035')/'runtime-config.json').read_text());views=dict(reef_close=dict(position=[30,208,3.2],target=[37,217,-1]),reef_broad=dict(position=[-4,181,14],target=[30,217,-1]),beach_detail=dict(position=[7,225,3.4],target=[-23,234,2]),bowl_waterline=dict(position=[0,145,1.4],target=[0,238,20]));p['review_cameras_local_m']=views;name={'VIEW_REEF':'reef_close','VIEW_BROAD':'reef_broad','VIEW_BEACH':'beach_detail','VIEW_BOWL':'bowl_waterline'}[mode];r.update(N.capture_view(p,out,name));r.update(selected=s['selected'],camera=views[name])
   elif mode=='SAVE':
    assert s['selected']=='Clusters01' and not s.get('saved');assert json.loads((H/'visual-review.json').read_text())['decision']=='retain_working_revision';r.update(scope());mapfile=content/'SeaplaneVR/Maps/L_IslandJourney_V1.umap';backup=H/'JourneyBeforeReefClusters.umap.rollback';assert not backup.exists();backup.write_bytes(mapfile.read_bytes());assert N.sha(backup)==saved['map_sha256'];assert level.save_current_level();N.clean_world();source=json.loads((H/'source-manifest.json').read_text());proof=dict(result='REEF_CLUSTERS_SAVED_REOPEN_REQUIRED',pid=os.getpid(),map=N.MAP,map_sha256=N.sha(mapfile),prior_map_sha256=saved['map_sha256'],built_data_sha256=saved['built_data_sha256'],source_sha256=source['sha256'],source_file=source['source'],tree_source_sha256=saved['tree_source_sha256'],actors=593,plants=1162,pebbles=1855,reef_stones=source['stones'],new_packages={p.relative_to(content).as_posix():N.sha(p) for p in (content/'SeaplaneVR/Islands/Island02/ReefClusters_V1Trial').glob('*.uasset')});s.update(saved=True,saved_map_sha=proof['map_sha256']);verify();N.write(H/'saved-candidate.json',proof);(H/'world-candidate.json.gz').write_bytes(gzip.compress(json.dumps(observe()).encode(),mtime=0));r.update(proof)
   elif mode=='CLOSE':
    assert s.get('saved') or s['selected']=='Original';N.clean_world();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);r.update(result='REEF_CLUSTERS_EDITOR_CLOSED');N.write(out/'result.json',r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
   else:raise ValueError(mode)
  N.write(out/'result.json',r);return json.dumps(r)
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
