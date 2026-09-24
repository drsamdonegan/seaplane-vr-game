"""Source-authored beach transitions, serial Unreal MCP only."""
from pathlib import Path
import json,gzip,copy,os,runpy,traceback
H=Path(__file__).parent;P=H.with_name('jetty-finish-v001');KEY='_island02_beach_scatter1';DEST='/Game/SeaplaneVR/Islands/Island02/BeachScatter_V1Trial'
def main(N,mode,run_id):
 U=N.U;V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');F=N.module('place_foliage_rollout');W=N.module('new_island_water_native');R=N.module('probe_production_water')
 ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);actors=U.get_editor_subsystem(U.EditorActorSubsystem);observe=lambda:O.observe(U,V)
 record=json.loads((P/'saved-manifest.json').read_text());content=N.ROOT/'unreal/SeaplaneVR/Content';s=getattr(U,KEY,None)
 if mode in ('MOTION_STATUS','MOTION_CANCEL','PERF_STATUS','PERF_CANCEL'):
  assert s and s.get('motion',{}).get('run_id')==run_id
  if mode.endswith('_CANCEL') and s['motion']['active']:s['motion']['finish']('Explicit cancellation')
  return json.dumps(s['motion']['record'])
 assert not s or not s.get('motion',{}).get('active'),'Native camera/performance operation is active'
 out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',mode=mode,pid=os.getpid(),whole_goal_accepted=False)
 def verify():
  assert s and s['pid']==os.getpid();N.clean_world(False);expected=copy.deepcopy(s['after'])
  if s.get('capture_actor'):expected['actors'][s['capture_actor']]=s['capture_world']
  V.C.equal(observe(),expected,'Only declared beach dressing fields and refreshed reflection')
  assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1.umap')==s.get('saved_map_sha',record['map_sha256'])
  assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData.uasset')==record['built_data_sha256']
 try:
  if mode=='INSPECT':
   N.clean_world();assert not s;world=observe();V.C.equal(world,json.loads(gzip.decompress((P/'world-candidate.json.gz').read_bytes())),'Current JettyFinish world')
   s=dict(pid=os.getpid(),before=world,after=world,camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),applied=False);setattr(U,KEY,s);verify();rows=[];materials={}
   for a in actors.get_all_level_actors():
    if not a.get_actor_label().startswith('Island02_Dressing_'):continue
    c=F.live_hism(a);row=dict(actor=a.get_path_name(),label=a.get_actor_label(),component=c.get_path_name(),mesh=c.static_mesh.get_path_name(),count=c.get_instance_count(),poses=[F.observed_pose(c.get_instance_transform(i,True)) for i in range(c.get_instance_count())],collision=str(c.get_collision_enabled()),materials=[m.get_path_name() for m in c.get_materials()]);rows.append(row)
    for m in c.get_materials():
     if m.get_path_name() in materials:continue
     sig,g=W.graph_proof(N,m);materials[m.get_path_name()]=dict(signature=sig,graph=g)
   assert len(rows)==9 and sum(x['count'] for x in rows if 'pebble' in x['label'])==393
   N.write(H/'inspection.json',dict(rows=rows,materials=materials));(H/'world-before.json.gz').write_bytes(gzip.compress(json.dumps(world).encode(),mtime=0));r.update(result='BEACH_SCATTER1_INSPECTED',groups=len(rows),pebbles=393)
  elif mode=='LOAD_SAVED':
   N.clean_world();assert not s;proof=json.loads((H/'saved-candidate.json').read_text());world=observe();V.C.equal(world,json.loads(gzip.decompress((H/'world-candidate.json.gz').read_bytes())),'Fresh saved BeachScatter world')
   s=dict(pid=os.getpid(),before=json.loads(gzip.decompress((H/'world-before.json.gz').read_bytes())),after=world,camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),applied=True,saved=True,saved_map_sha=proof['map_sha256'],water=json.loads((H/'reflection.json').read_text()),material=DEST+'/M_BeachPebble03.M_BeachPebble03');setattr(U,KEY,s);verify()
   for path,digest in proof['new_packages'].items():assert N.sha(content/path)==digest,path
   r.update(runpy.run_path(str(H/'scope-proof.py'))['verify'](N,s,H));r.update(proof,result='BEACH_SCATTER1_FRESH_EDITOR_VERIFIED',pid=os.getpid(),save_pid=proof['pid']);N.write(H/'saved-manifest.json',r)
  elif mode=='RECOVER_POSE_DIGEST':
   assert s and s['applied'] and not s.get('saved')
   facts=json.loads((H/'inspection.json').read_text());placements=json.loads((H/'placements.json').read_text())['rows'];p=json.loads((H.with_name('massing-v035')/'runtime-config.json').read_text());wq=U.Rotator(pitch=0,yaw=p['world_transform']['yaw_deg'],roll=0).quaternion();proof={}
   for row in facts['rows']:
    if 'pebble_' not in row['label']:continue
    target=s['after']['actors'][row['actor']]['components'][row['component']];target['instance_transforms_sha256']=V.C.digest(target['instance_local_transforms'])
    c=U.find_object(None,row['component']);selected=[r for r in placements if r['variant']==row['label'][-1]];expected=[U.Transform(N.local_world(p,r['position_m']),(wq*U.Quat(*r['quaternion_xyzw'])).rotator(),U.Vector(*r['scale'])) for r in selected]
    proof[row['label'][-1]]=N.module('place_groundcover').verify_generated_poses([F.observed_pose(c.get_instance_transform(i,True)) for i in range(c.get_instance_count())],[F.observed_pose(t) for t in expected])
   verify();source=json.loads((H/'source-manifest.json').read_text());N.write(H/'native-placement-proof.json',dict(source_sha256=source['sha256'],placements_sha256=source['placements_sha256'],errors=proof,count=len(placements),non_colliding=True));(H/'world-candidate.json.gz').write_bytes(gzip.compress(json.dumps(observe()).encode(),mtime=0));r.update(result='BEACH_SCATTER1_POSE_DIGEST_VERIFIED',scope='Expected transform digest recomputed from already source-verified transforms; no scene mutation')
  else:
   verify()
   if mode.startswith('VIEW_'):
    p=json.loads((H.with_name('massing-v035')/'runtime-config.json').read_text());views=json.loads((N.ROOT/'scripts/game/new_island_art_views.json').read_text())['views'];views.update(json.loads((H.with_name('cliff-cage-v063')/'native-config.json').read_text())['camera_overrides'])
    views.update(beach_detail=dict(position=[7,225,3.4],target=[-23,234,2.0]),pebble_close=dict(position=[-22,228,3.0],target=[-25,232,1.5]),beach_broad=dict(position=[0,207,6],target=[0,237,2]))
    name={'VIEW_SAND':'beach_detail','VIEW_CLOSE':'pebble_close','VIEW_BEACH':'beach_to_water','VIEW_BROAD':'beach_broad'}[mode];p['review_cameras_local_m']=views;r.update(N.capture_view(p,out,name));r['view_definition']=views[name]
   elif mode=='PREPARE':
    assert not s['applied'];r.update(runpy.run_path(str(H/'material.py'))['prepare'](N,H,DEST));verify()
   elif mode in ('MOTION_START','PERF_START'):
    assert s['applied'];return runpy.run_path(str(H/('motion.py' if mode=='MOTION_START' else 'perf.py')))['start'](N,s,out,run_id,observe)
   elif mode in ('PREPARE_REFLECTION','CAPTURE_REFLECTION','SAVE_REFLECTION'):
    assert s['applied'];r.update(runpy.run_path(str(H/'reflection.py'))['run'](N,s,mode,H,DEST,observe));verify()
   elif mode=='SCOPE_PROOF':r.update(runpy.run_path(str(H/'scope-proof.py'))['verify'](N,s,H))
   elif mode=='SAVE':
    assert s['applied'] and s.get('water') and not s.get('saved') and not s.get('capture_actor');assert json.loads((H/'visual-review.json').read_text())['decision']=='retain_working_revision';r.update(runpy.run_path(str(H/'scope-proof.py'))['verify'](N,s,H))
    mapfile=content/'SeaplaneVR/Maps/L_IslandJourney_V1.umap';backup=H/'JourneyBeforeBeachScatter.umap.rollback';assert not backup.exists();backup.write_bytes(mapfile.read_bytes());assert N.sha(backup)==record['map_sha256']
    for row in json.loads((H/'inspection.json').read_text())['rows']:
     if 'pebble_' in row['label']:U.find_object(None,row['actor']).modify();U.find_object(None,row['component']).modify()
    assert {p.get_path_name() for p in U.EditorLoadingAndSavingUtils.get_dirty_map_packages()}=={N.MAP};assert level.save_current_level();N.clean_world();source=json.loads((H/'source-manifest.json').read_text())
    proof=dict(result='BEACH_SCATTER1_SAVED_REOPEN_REQUIRED',pid=os.getpid(),map=N.MAP,map_sha256=N.sha(mapfile),prior_map_sha256=record['map_sha256'],built_data_sha256=record['built_data_sha256'],source_sha256=source['sha256'],source_file=source['source'],tree_source_sha256=record['tree_source_sha256'],actors=584,plants=1162,pebbles=1855,new_packages={p.relative_to(content).as_posix():N.sha(p) for p in (content/'SeaplaneVR/Islands/Island02/BeachScatter_V1Trial').glob('*.uasset')})
    s.update(saved=True,saved_map_sha=proof['map_sha256']);verify();N.write(H/'saved-candidate.json',proof);(H/'world-candidate.json.gz').write_bytes(gzip.compress(json.dumps(observe()).encode(),mtime=0));r.update(proof)
   elif mode in ('REVISE_MATERIAL','WARM_MATERIAL'):
    assert s['applied'] and not s.get('saved');r.update(runpy.run_path(str(H/'material.py'))['prepare'](N,H,DEST,2 if mode=='REVISE_MATERIAL' else 3));mat=U.load_asset(r['material'])
    for row in json.loads((H/'inspection.json').read_text())['rows']:
     if 'pebble_' not in row['label']:continue
     c=U.find_object(None,row['component']);c.modify();c.set_material(0,mat);target=s['after']['actors'][row['actor']]['components'][row['component']];target['materials']=target['override_materials']=[mat.get_path_name()]
    s['material']=mat.get_path_name();verify();(H/'world-candidate.json.gz').write_bytes(gzip.compress(json.dumps(observe()).encode(),mtime=0))
   elif mode in ('APPLY','RESTORE'):
    assert not s.get('saved');facts=json.loads((H/'inspection.json').read_text());source=json.loads((H/'source-manifest.json').read_text());assert N.sha(H/'placements.json')==source['placements_sha256']
    placements=json.loads((H/'placements.json').read_text())['rows'];p=json.loads((H.with_name('massing-v035')/'runtime-config.json').read_text());wq=U.Rotator(pitch=0,yaw=p['world_transform']['yaw_deg'],roll=0).quaternion();proof={};expected=copy.deepcopy(s['before'])
    for row in facts['rows']:
     if 'pebble_' not in row['label']:continue
     a=U.find_object(None,row['actor']);c=F.live_hism(a);a.modify();c.modify();variant=row['label'][-1]
     if mode=='APPLY':
      selected=[r for r in placements if r['variant']==variant];transforms=[U.Transform(N.local_world(p,r['position_m']),(wq*U.Quat(*r['quaternion_xyzw'])).rotator(),U.Vector(*r['scale'])) for r in selected];material=s.get('material',DEST+'/M_BeachPebble01.M_BeachPebble01')
     else:
      transforms=[U.Transform(U.Vector(*v[:3]),U.Quat(*v[3:7]).rotator(),U.Vector(*v[7:])) for v in row['poses']];material=row['materials'][0]
     c.clear_instances();c.add_instances(transforms,False,True,False);c.set_material(0,U.load_asset(material))
     actual=[F.observed_pose(c.get_instance_transform(i,True)) for i in range(c.get_instance_count())];proof[variant]=N.module('place_groundcover').verify_generated_poses(actual,[F.observed_pose(t) for t in transforms])
     assert str(c.get_collision_enabled())==row['collision'];target=expected['actors'][row['actor']]['components'][row['component']]
     target['instance_count']=len(actual);target['instance_local_transforms']=actual;target['instance_transforms_sha256']=V.C.digest(actual);target['materials']=[material]
     if 'override_materials' in target:target['override_materials']=[material]
    s.update(after=expected,applied=mode=='APPLY');verify();N.write(out/'pose-proof.json',proof)
    if s['applied']:N.write(H/'native-placement-proof.json',dict(source_sha256=source['sha256'],placements_sha256=source['placements_sha256'],errors=proof,count=len(placements),non_colliding=True));(H/'world-candidate.json.gz').write_bytes(gzip.compress(json.dumps(observe()).encode(),mtime=0))
    r.update(result='BEACH_SCATTER1_SELECTED',candidate=s['applied'],pebbles=len(placements) if s['applied'] else 393)
   elif mode=='CLOSE':
    assert not s['applied'] or s.get('saved');N.clean_world();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);r.update(result='BEACH_SCATTER1_CLOSED');N.write(out/'result.json',r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
   else:raise ValueError(mode)
  N.write(out/'result.json',r);return json.dumps(r)
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
