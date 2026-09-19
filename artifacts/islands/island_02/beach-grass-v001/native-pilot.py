"""Beach grass proportions, via serial Unreal MCP; preserve all other instances."""
from pathlib import Path
import json,gzip,copy,os,runpy,traceback,math
H=Path(__file__).parent;P=H.with_name('beach-foot-v001')/'transition-v002';KEY='_island02_beach_grass1';DEST='/Game/SeaplaneVR/Islands/Island02/BeachGrass_V1Trial'

def main(N,mode,run_id):
 U=N.U;V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');F=N.module('place_foliage_rollout');G=N.module('place_groundcover');W=N.module('new_island_water_native')
 ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);actors=U.get_editor_subsystem(U.EditorActorSubsystem);observe=lambda:O.observe(U,V)
 record=json.loads((P/'saved-manifest.json').read_text());content=N.ROOT/'unreal/SeaplaneVR/Content';s=getattr(U,KEY,None)
 if mode in ('MOTION_STATUS','MOTION_CANCEL','PERF_STATUS','PERF_CANCEL'):
  assert s and s.get('motion',{}).get('run_id')==run_id
  if mode.endswith('_CANCEL') and s['motion']['active']:s['motion']['finish']('Explicit cancellation')
  return json.dumps(s['motion']['record'])
 assert not s or not s.get('motion',{}).get('active')
 out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',mode=mode,pid=os.getpid(),whole_goal_accepted=False)
 def verify():
  assert s and s['pid']==os.getpid();N.clean_world(False);expected=copy.deepcopy(s['after'])
  if s.get('capture_actor'):expected['actors'][s['capture_actor']]=s['capture_world']
  V.C.equal(observe(),expected,'Only 283 beach grass proportions/root heights and optional cube binding')
  assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1.umap')==s.get('saved_map_sha',record['map_sha256'])
  assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData.uasset')==record['built_data_sha256']
 def scoped():
  facts=json.loads((H/'inspection.json').read_text());expected=copy.deepcopy(s['before']);changed=0;canopy=0
  for row in facts['rows']:
   old=expected['actors'][row['actor']]['components'][row['component']];new=s['after']['actors'][row['actor']]['components'][row['component']];ids={x['index'] for x in row['beach']}
   for i,(a,b) in enumerate(zip(old['instance_local_transforms'],new['instance_local_transforms'])):
    if i not in ids:assert a==b;canopy+=1
    else:
     assert a[:2]==b[:2] and max(abs(x-y) for x,y in zip(a[3:7],b[3:7]))<1e-7
     old['instance_local_transforms'][i]=b;changed+=1
   old['instance_transforms_sha256']=V.C.digest(old['instance_local_transforms'])
  assert changed==283 and canopy==4606
  if s.get('water'):
   w=s['water'];c=U.find_object(None,w['component']);row=expected['actors'][c.get_owner().get_path_name()]['components'][w['component']];row['materials']=row['override_materials']=[w['candidate']]
   E=U.MaterialEditingLibrary;R=N.module('probe_production_water');sig0,g0=W.graph_proof(N,U.load_asset(w['parent']));sig1,g1=W.graph_proof(N,U.load_asset(w['candidate_parent']));oldcube='/Game/SeaplaneVR/Islands/Island02/BeachFoot_V1Trial/T_LagoonReflection05.T_LagoonReflection05'
   def norm(g):return json.loads(json.dumps(g).replace(g['material'],'MATERIAL'))
   assert U.find_object(None,w['candidate_parent']+':'+w['cube_node']).get_editor_property('texture').get_path_name()==w['cube']
   assert U.find_object(None,w['parent']+':'+w['cube_node']).get_editor_property('texture').get_path_name()==oldcube
   assert norm(g0)==json.loads(json.dumps(norm(g1)).replace(w['cube'],oldcube))
   for kind in ['scalar','vector','texture']:
    pair=[]
    for path in [w['original'],w['candidate']]:
     asset=U.load_asset(path);names=getattr(E,'get_'+kind+'_parameter_names')(asset);getter=getattr(E,'get_material_instance_'+kind+'_parameter_value');pair.append({str(n):R.encode(getter(asset,n)) for n in names})
    V.C.equal(*pair,'Unchanged water '+kind+' parameters')
  V.C.equal(s['after'],expected,'Exact original scene except beach grass scales/heights and declared reflection')
  proof=dict(result='BEACH_GRASS_SCOPE_VERIFIED',actors=len(expected['actors']),beach_grass=changed,canopy_grass_exact=canopy,all_other_world_fields_exact=True,no_new_collision=True)
  N.write(H/'scope-proof.json',proof);return proof
 try:
  if mode in ('INSPECT','LOAD_SAVED'):
   N.clean_world();assert not s;world=observe();saved=mode=='LOAD_SAVED';want=json.loads(gzip.decompress(((H if saved else P)/'world-candidate.json.gz').read_bytes()));V.C.equal(world,want,'Current saved world')
   s=dict(pid=os.getpid(),before=json.loads(gzip.decompress((H/'world-before.json.gz').read_bytes())) if saved else world,after=world,camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),applied=saved);setattr(U,KEY,s)
   if saved:
    proof=json.loads((H/'saved-candidate.json').read_text());s.update(saved=True,saved_map_sha=proof['map_sha256'],water=json.loads((H/'reflection.json').read_text()));verify();r.update(scoped())
    for path,digest in proof['new_packages'].items():assert N.sha(content/path)==digest,path
    r.update(proof,result='BEACH_GRASS_FRESH_EDITOR_VERIFIED',pid=os.getpid(),save_pid=proof['pid']);N.write(H/'saved-manifest.json',r)
   else:
    verify();retained=json.loads((H.with_name('ground-dressing-v001')/'placements-retained.json').read_text())['rows'];p=json.loads((H.with_name('massing-v035')/'runtime-config.json').read_text());wq=U.Rotator(pitch=0,yaw=p['world_transform']['yaw_deg'],roll=0).quaternion();rows=[]
    for a in actors.get_all_level_actors():
     if not a.get_actor_label().startswith('Island02_Dressing_grass_'):continue
     c=F.live_hism(a);variant=a.get_actor_label()[-1];source=[x for x in retained if x['kind']=='grass' and x['variant']==variant];assert len(source)==c.get_instance_count()
     target=[U.Transform(N.local_world(p,x['position_m']),(wq*U.Quat(*x['quaternion_xyzw'])).rotator(),U.Vector(*x['scale'])) for x in source];poses=[F.observed_pose(c.get_instance_transform(i,True)) for i in range(len(source))];errors=G.verify_generated_poses(poses,[F.observed_pose(t) for t in target])
     rows.append(dict(actor=a.get_path_name(),component=c.get_path_name(),label=a.get_actor_label(),mesh=c.static_mesh.get_path_name(),count=len(source),materials=[m.get_path_name() for m in c.get_materials()],collision=str(c.get_collision_enabled()),beach=[dict(index=i,name=x['name']) for i,x in enumerate(source) if x['zone']=='beach'],source_pose_error=errors))
    assert len(rows)==5 and sum(len(x['beach']) for x in rows)==283
    N.write(H/'inspection.json',dict(pid=os.getpid(),rows=rows));(H/'world-before.json.gz').write_bytes(gzip.compress(json.dumps(world).encode(),mtime=0));r.update(result='BEACH_GRASS_CURRENT_WORLD_INSPECTED',groups=5,beach=283,canopy=4606)
  elif mode=='RECOVER_ROUNDTRIP':
   assert s and s['applied'] and not s.get('motion',{}).get('active');actual=observe();expected=copy.deepcopy(s['after']);facts=json.loads((H/'inspection.json').read_text());errors=[]
   for row in facts['rows']:
    target=expected['actors'][row['actor']]['components'][row['component']];now=actual['actors'][row['actor']]['components'][row['component']];ids=[x['index'] for x in row['beach']]
    wanted=[target['instance_local_transforms'][i] for i in ids];got=[now['instance_local_transforms'][i] for i in ids];proof=G.verify_generated_poses(got,wanted);errors.append(proof)
    for i,a,b in zip(ids,got,wanted):
     assert a[:3]==b[:3] and max(abs(x-y) for x,y in zip(a[3:],b[3:]))<1e-6
     target['instance_local_transforms'][i]=a
    target['instance_transforms_sha256']=V.C.digest(target['instance_local_transforms'])
   V.C.equal(actual,expected,'Only measured transform matrix decomposition precision on283 owned grass instances');s['after']=expected;verify();r.update(scoped());r.update(result='BEACH_GRASS_ROUNDTRIP_MEASURED',errors=errors,scene_mutated=False);N.write(H/'roundtrip-recovery.json',r)
  else:
   verify()
   if mode.startswith('VIEW_'):
    p=json.loads((H.with_name('massing-v035')/'runtime-config.json').read_text());views=json.loads((N.ROOT/'scripts/game/new_island_art_views.json').read_text())['views'];views.update(json.loads((H.with_name('cliff-cage-v063')/'native-config.json').read_text())['camera_overrides'])
    views.update(contact_close=dict(position=[-25,232,2.7],target=[-25,235,2]),beach_detail=dict(position=[7,225,3.4],target=[-23,234,2]),pebble_close=dict(position=[-22,228,3],target=[-25,232,1.5]),beach_broad=dict(position=[0,207,6],target=[0,237,2]))
    name={'VIEW_CONTACT':'contact_close','VIEW_CLOSE':'pebble_close','VIEW_SAND':'beach_detail','VIEW_BROAD':'beach_broad','VIEW_BEACH':'beach_to_water'}[mode];p['review_cameras_local_m']=views;r.update(N.capture_view(p,out,name));r['view_definition']=views[name]
   elif mode=='APPLY':
    assert not s['applied'];source=json.loads((H/'source-manifest.json').read_text());assert N.sha(H/'placements.json')==source['placements_sha256'];placements={x['name']:x for x in json.loads((H/'placements.json').read_text())['rows']};facts=json.loads((H/'inspection.json').read_text());p=json.loads((H.with_name('massing-v035')/'runtime-config.json').read_text());wq=U.Rotator(pitch=0,yaw=p['world_transform']['yaw_deg'],roll=0).quaternion();expected=copy.deepcopy(s['before']);proof={}
    for row in facts['rows']:
     c=U.find_object(None,row['component']);c.get_owner().modify();c.modify();want=[];actual=[];target=expected['actors'][row['actor']]['components'][row['component']]
     for item in row['beach']:
      i=item['index'];pose=placements[item['name']];t=c.get_instance_transform(i,True);newpos=N.local_world(p,pose['position_m']);t.translation=U.Vector(t.translation.x,t.translation.y,newpos.z);t.scale3d=U.Vector(*pose['scale']);assert c.update_instance_transform(i,t,True,True,True)
      actual.append(F.observed_pose(c.get_instance_transform(i,True)));want.append(F.observed_pose(U.Transform(newpos,(wq*U.Quat(*pose['quaternion_xyzw'])).rotator(),U.Vector(*pose['scale']))));target['instance_local_transforms'][i]=F.observed_pose(c.get_instance_transform(i,False))
     target['instance_transforms_sha256']=V.C.digest(target['instance_local_transforms']);proof[row['label']]=G.verify_generated_poses(actual,want)
    s.update(after=expected,applied=True);verify();r.update(scoped());N.write(H/'native-placement-proof.json',dict(source_sha256=source['sha256'],errors=proof,count=283));(H/'world-candidate.json.gz').write_bytes(gzip.compress(json.dumps(expected).encode(),mtime=0));r.update(result='BEACH_GRASS_CANDIDATE_APPLIED')
   elif mode in ('MOTION_START','PERF_START'):return runpy.run_path(str(H/('motion.py' if mode=='MOTION_START' else 'perf.py')))['start'](N,s,out,run_id,observe)
   elif mode in ('PREPARE_REFLECTION','CAPTURE_REFLECTION','SAVE_REFLECTION'):r.update(runpy.run_path(str(H/'reflection.py'))['run'](N,s,mode,H,DEST,observe));verify()
   elif mode=='SAVE':
    assert s['applied'] and s.get('water') and not s.get('saved') and not s.get('capture_actor');assert json.loads((H/'visual-review.json').read_text())['decision']=='retain_working_revision';r.update(scoped());mapfile=content/'SeaplaneVR/Maps/L_IslandJourney_V1.umap';backup=H/'JourneyBeforeBeachGrass.umap.rollback';assert not backup.exists();backup.write_bytes(mapfile.read_bytes());assert N.sha(backup)==record['map_sha256'];water=U.find_object(None,s['water']['component']);water.get_owner().modify();water.modify();assert level.save_current_level();N.clean_world();source=json.loads((H/'source-manifest.json').read_text())
    proof=dict(result='BEACH_GRASS_SAVED_REOPEN_REQUIRED',pid=os.getpid(),map=N.MAP,map_sha256=N.sha(mapfile),prior_map_sha256=record['map_sha256'],built_data_sha256=record['built_data_sha256'],source_sha256=source['sha256'],source_file=source['source'],tree_source_sha256=record['tree_source_sha256'],actors=584,plants=1162,pebbles=1855,new_packages={p.relative_to(content).as_posix():N.sha(p) for p in (content/'SeaplaneVR/Islands/Island02/BeachGrass_V1Trial').glob('*.uasset')});s.update(saved=True,saved_map_sha=proof['map_sha256']);verify();N.write(H/'saved-candidate.json',proof);(H/'world-candidate.json.gz').write_bytes(gzip.compress(json.dumps(observe()).encode(),mtime=0));r.update(proof)
   elif mode=='CLOSE':
    assert not s['applied'] or s.get('saved');verify();N.clean_world();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);r['result']='BEACH_GRASS_CLOSED';N.write(out/'result.json',r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
   else:raise ValueError(mode)
  N.write(out/'result.json',r);return json.dumps(r)
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
