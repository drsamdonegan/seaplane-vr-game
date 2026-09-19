"""Submerged source-authored shelf; serial Unreal MCP operations only."""
from pathlib import Path
import json,gzip,copy,os,runpy,traceback
H=Path(__file__).parent;P=H.with_name('look-integration-v001');KEY='_island02_reef_shelf1'

def main(N,mode,run_id):
 U=N.U;V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');F=N.module('place_foliage_rollout');W=N.module('new_island_water_native')
 ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);actors=U.get_editor_subsystem(U.EditorActorSubsystem);observe=lambda:O.observe(U,V);saved=json.loads((P/'saved-manifest.json').read_text());content=N.ROOT/'unreal/SeaplaneVR/Content';s=getattr(U,KEY,None)
 if mode in ('MOTION_STATUS','MOTION_CANCEL'):
  assert s and s.get('motion',{}).get('run_id')==run_id
  if mode.endswith('CANCEL') and s['motion']['active']:s['motion']['finish']('Explicit cancellation')
  return json.dumps(s['motion']['record'])
 assert not s or not s.get('motion',{}).get('active')
 out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',pid=os.getpid(),mode=mode,whole_goal_accepted=False)
 def verify():
  assert s and s['pid']==os.getpid();N.clean_world(False);V.C.equal(observe(),s['after'],'Existing world exact; only four declared reef HISM additions');assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1.umap')==s.get('saved_map_sha',saved['map_sha256']);assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData.uasset')==saved['built_data_sha256']
 def pose_proof():
  source=json.loads((H/'source-manifest.json').read_text());assert N.sha(H/'placements.json')==source['placements_sha256'];rows=json.loads((H/'placements.json').read_text())['rows'];p=json.loads((H.with_name('massing-v035')/'runtime-config.json').read_text());wq=U.Rotator(pitch=0,yaw=p['world_transform']['yaw_deg'],roll=0).quaternion();errors={}
  for row in s['groups']:
   c=U.find_object(None,row['component']);selected=[x for x in rows if x['variant']==row['variant']];wanted=[F.observed_pose(U.Transform(N.local_world(p,x['position_m']),(wq*U.Quat(*x['quaternion_xyzw'])).rotator(),U.Vector(*x['scale']))) for x in selected];actual=[F.observed_pose(c.get_instance_transform(i,True)) for i in range(c.get_instance_count())];errors[row['variant']]=N.module('place_groundcover').verify_generated_poses(actual,wanted)
   assert c.static_mesh.get_path_name()==row['mesh'] and c.get_material(0).get_path_name()==row['material'];assert c.get_collision_enabled()==U.CollisionEnabled.NO_COLLISION and not c.get_editor_property('generate_overlap_events') and not c.get_editor_property('cast_shadow')
  return dict(stones=len(rows),errors=errors,source_sha256=source['sha256'],placements_sha256=source['placements_sha256'],existing_actors_exact=589,non_colliding=True)
 try:
  if mode=='INSPECT':
   assert not s;N.clean_world();world=observe();V.C.equal(world,json.loads(gzip.decompress((P/'world-candidate.json.gz').read_bytes())),'Current LookIntegration world');s=dict(pid=os.getpid(),before=world,after=world,camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view());setattr(U,KEY,s);verify();templates=[]
   for key,a in world['actors'].items():
    if not a['label'].startswith('Island02_Dressing_pebble_'):continue
    actor=U.find_object(None,key);c=F.live_hism(actor);templates.append(dict(actor=key,component=c.get_path_name(),variant=a['label'][-1],mesh=c.static_mesh.get_path_name(),material=c.get_material(0).get_path_name(),triangles=c.static_mesh.get_num_triangles(0),collision=str(c.get_collision_enabled())))
   assert len(templates)==4;N.write(H/'inspection.json',dict(templates=templates,pid=os.getpid(),actors=len(world['actors'])));(H/'world-before.json.gz').write_bytes(gzip.compress(json.dumps(world).encode(),mtime=0));r.update(result='REEF_SHELF_CURRENT_WORLD_INSPECTED',templates=templates)
  elif mode=='LOAD_SAVED':
   assert not s;N.clean_world();proof=json.loads((H/'saved-candidate.json').read_text());world=observe();expected=json.loads(gzip.decompress((H/'world-candidate.json.gz').read_bytes()));groups=json.loads((H/'native-placement-proof.json').read_text())['groups']
   # New actor editor-only billboard names can change on reconstruction. Retain
   # every billboard property and compare its complete payload after canonical naming.
   def normalized(w):
    w=copy.deepcopy(w)
    for row in groups:
     a=w['actors'][row['actor']];keys=[k for k,c in a['components'].items() if c['class']=='/Script/Engine.BillboardComponent'];assert len(keys)==1;c=a['components'][keys[0]];assert c['hidden_in_game'] and c['collision_profile']=='NoCollision' and not c['cast_shadow'];a['components'][row['actor']+'.VerifiedEditorBillboard']=a['components'].pop(keys[0])
    return w
   V.C.equal(normalized(world),normalized(expected),'Fresh saved reef world including every runtime property');s=dict(pid=os.getpid(),before=json.loads(gzip.decompress((H/'world-before.json.gz').read_bytes())),after=world,camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),applied=True,saved=True,saved_map_sha=proof['map_sha256'],groups=groups);setattr(U,KEY,s);verify();assert all(N.sha(content/k)==v for k,v in proof['new_packages'].items());r.update(proof,**pose_proof());r.update(result='REEF_SHELF_FRESH_EDITOR_VERIFIED',pid=os.getpid(),save_pid=proof['pid']);N.write(H/'saved-manifest.json',r);(H/'world-candidate.json.gz').write_bytes(gzip.compress(json.dumps(world).encode(),mtime=0))
  else:
   verify()
   if mode.startswith('VIEW_'):
    p=json.loads((H.with_name('massing-v035')/'runtime-config.json').read_text());views=dict(reef_close=dict(position=[30,208,3.2],target=[37,217,-1]),shelf_detail=dict(position=[4,217,2.2],target=[18,226,-.6]),reef_broad=dict(position=[-4,181,14],target=[30,217,-1]),bowl_waterline=dict(position=[0,145,1.4],target=[0,238,20]),beach_to_water=dict(position=[7,239,2.8],target=[0,135,8]));name={'VIEW_CLOSE':'reef_close','VIEW_SHELF':'shelf_detail','VIEW_BROAD':'reef_broad','VIEW_BOWL':'bowl_waterline','VIEW_BEACH':'beach_to_water'}[mode];p['review_cameras_local_m']=views;r.update(N.capture_view(p,out,name));r['camera_definition']=views[name]
   elif mode=='APPLY':
    assert not s.get('applied');source=json.loads((H/'source-manifest.json').read_text());assert N.sha(H/'placements.json')==source['placements_sha256'];cfg=json.loads((H/'recipe.json').read_text());rows=json.loads((H/'placements.json').read_text())['rows'];p=json.loads((H.with_name('massing-v035')/'runtime-config.json').read_text());wq=U.Rotator(pitch=0,yaw=p['world_transform']['yaw_deg'],roll=0).quaternion();bp=U.EditorAssetLibrary.load_blueprint_class(F.c.BP);assert bp;groups=[]
    for template in json.loads((H/'inspection.json').read_text())['templates']:
     variant=template['variant'];a=actors.spawn_actor_from_class(bp,U.Vector(),U.Rotator());a.set_actor_label('Island02_ReefShelf_'+variant);a.set_editor_property('tags',[U.Name('island02:reef-shelf-v001')]);a.set_folder_path(U.Name('SeaplaneVR/Island02/UnderwaterShelf'));mesh=U.load_asset(template['mesh']);roles=[str(x.get_editor_property('imported_material_slot_name')) for x in mesh.get_editor_property('static_materials')];spec=dict(derivative_mesh_proposed=mesh.get_path_name(),material_mapping={k:template['material'] for k in roles});settings=dict(cast_shadow=False,instancing_seed=cfg['seed'],start_cull_distance_cm=cfg['cull_start_cm'],end_cull_distance_cm=cfg['cull_end_cm']);transforms=[U.Transform(N.local_world(p,x['position_m']),(wq*U.Quat(*x['quaternion_xyzw'])).rotator(),U.Vector(*x['scale'])) for x in rows if x['variant']==variant];steps=[];F.populate_hism(a,spec,settings,transforms,steps);c=F.live_hism(a);groups.append(dict(actor=a.get_path_name(),component=c.get_path_name(),variant=variant,mesh=mesh.get_path_name(),material=template['material'],count=len(transforms)))
    actual=observe();expected=copy.deepcopy(s['before'])
    for row in groups:expected['actors'][row['actor']]=actual['actors'][row['actor']]
    s.update(after=expected,groups=groups,applied=True);verify();proof=pose_proof();N.write(H/'native-placement-proof.json',dict(groups=groups,**proof));r.update(result='REEF_SHELF_APPLIED',groups=4,**proof)
   elif mode=='MATERIAL':
    assert s.get('applied') and not s.get('saved');result=runpy.run_path(str(H/'material.py'))['prepare'](N,H,'/Game/SeaplaneVR/Islands/Island02/ReefShelf_V1Trial');material=result['material']
    for row in s['groups']:
     c=U.find_object(None,row['component']);c.get_owner().modify();c.modify();c.set_material(0,U.load_asset(material));row['material']=material;target=s['after']['actors'][row['actor']]['components'][row['component']];target['materials']=target['override_materials']=[material]
    verify();N.write(H/'native-placement-proof.json',dict(groups=s['groups'],**pose_proof()));r.update(result)
   elif mode=='MOTION_START':return runpy.run_path(str(H/'motion.py'))['start'](N,s,out,run_id,observe)
   elif mode=='SAVE':
    assert s.get('applied') and not s.get('saved');assert json.loads((H/'visual-review.json').read_text())['decision']=='retain_working_revision';r.update(pose_proof());mapfile=content/'SeaplaneVR/Maps/L_IslandJourney_V1.umap';backup=H/'JourneyBeforeReefShelf.umap.rollback';assert not backup.exists();backup.write_bytes(mapfile.read_bytes());assert N.sha(backup)==saved['map_sha256'];assert level.save_current_level();N.clean_world();source=json.loads((H/'source-manifest.json').read_text());proof=dict(result='REEF_SHELF_SAVED_REOPEN_REQUIRED',pid=os.getpid(),map=N.MAP,map_sha256=N.sha(mapfile),prior_map_sha256=saved['map_sha256'],built_data_sha256=saved['built_data_sha256'],source_sha256=source['sha256'],source_file=source['source'],tree_source_sha256=saved['tree_source_sha256'],actors=593,plants=1162,pebbles=1855,reef_stones=source['stones'],new_packages={p.relative_to(content).as_posix():N.sha(p) for p in (content/"SeaplaneVR/Islands/Island02/ReefShelf_V1Trial").glob("*.uasset")});s.update(saved=True,saved_map_sha=proof['map_sha256']);verify();N.write(H/'saved-candidate.json',proof);(H/'world-candidate.json.gz').write_bytes(gzip.compress(json.dumps(observe()).encode(),mtime=0));r.update(proof)
   elif mode=='CLOSE':
    assert not s.get('applied') or s.get('saved');N.clean_world();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);r['result']='REEF_SHELF_EDITOR_CLOSED';N.write(out/'result.json',r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
   else:raise ValueError(mode)
  N.write(out/'result.json',r);return json.dumps(r)
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
