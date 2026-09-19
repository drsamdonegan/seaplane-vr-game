"""Serial MCP pilot: preserve all placements and swap four visual reef meshes only."""
from pathlib import Path
import json,gzip,copy,os,runpy,traceback
H=Path(__file__).parent;P=H.with_name('tree-breeze-v001');KEY='_island02_shore_contact2';DEST='/Game/SeaplaneVR/Islands/Island02/BeachStones_V1Trial'
def main(N,mode,run_id):
 U=N.U;V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');F=N.module('place_foliage_rollout');ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);observe=lambda:O.observe(U,V);saved=json.loads((P/'saved-manifest.json').read_text());content=N.ROOT/'unreal/SeaplaneVR/Content';s=getattr(U,KEY,None)
 if mode in ('MOTION_STATUS','MOTION_CANCEL'):
  assert s and s.get('motion',{}).get('run_id')==run_id
  if mode=='MOTION_CANCEL' and s['motion']['active']:s['motion']['finish']('Explicit cancellation')
  return json.dumps(s['motion']['record'])
 assert not s or not s.get('motion',{}).get('active')
 out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',pid=os.getpid(),mode=mode,whole_goal_accepted=False)
 def verify():
  assert s and s['pid']==os.getpid();N.clean_world(False);V.C.equal(observe(),s['after'],'Only four stone mesh bindings may change');assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1.umap')==s.get('saved_map_sha',saved['map_sha256']);assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData.uasset')==saved['built_data_sha256']
 def scope():
  expected=copy.deepcopy(s['before']);imports={x['variant']:x for x in json.loads((H/'import-proof.json').read_text())['meshes']}
  for g in s['groups']:
   c=U.find_object(None,g['component']);assert c.static_mesh.get_path_name()==imports[g['variant']]['mesh'];expected['actors'][g['actor']]['components'][g['component']]['mesh']=c.static_mesh.get_path_name();assert c.get_collision_enabled()==U.CollisionEnabled.NO_COLLISION
  V.C.equal(observe(),expected,'All world fields exact except four verified mesh references');return expected
 try:
  if mode in ('INSPECT','LOAD_SAVED'):
   assert not s;N.clean_world();world=observe();candidate=mode=='LOAD_SAVED';prior=json.loads((H/'saved-candidate.json').read_text()) if candidate else saved
   V.C.equal(world,json.loads(gzip.decompress(((H if candidate else P)/'world-candidate.json.gz').read_bytes())),'Exact saved production world');groups=[]
   for key,a in world['actors'].items():
    if not a['label'].startswith('Island02_Dressing_pebble_'):continue
    c=F.live_hism(U.find_object(None,key));groups.append(dict(actor=key,component=c.get_path_name(),variant=a['label'][-1],mesh=c.static_mesh.get_path_name(),material=c.get_material(0).get_path_name(),count=c.get_instance_count()))
   assert len(groups)==4 and sum(g['count'] for g in groups)==1855
   s=dict(pid=os.getpid(),before=json.loads(gzip.decompress((H/'world-before.json.gz').read_bytes())) if candidate else world,after=world,camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),groups=json.loads((H/'groups.json').read_text()) if candidate else groups,selected='BeachStone01' if candidate else 'Original',saved=candidate,saved_map_sha=prior['map_sha256']);setattr(U,KEY,s);verify()
   if candidate:
    scope()
    runpy.run_path(str(H/'verify-native.py'))['run'](N,H)
    for path,digest in prior['new_packages'].items():assert N.sha(content/path)==digest,path
    r.update(prior,result='BEACH_STONES_FRESH_EDITOR_VERIFIED',pid=os.getpid(),save_pid=prior['pid']);N.write(H/'saved-manifest.json',r)
   else:
    N.write(H/'groups.json',groups);(H/'world-before.json.gz').write_bytes(gzip.compress(json.dumps(world).encode(),mtime=0));r.update(result='BEACH_STONES_NATIVE_INSPECTED',actors=593,groups=groups)
  else:
   verify()
   if mode=='IMPORT':r.update(runpy.run_path(str(H/'import.py'))['run'](N,H,DEST));verify()
   elif mode=='APPLY':
    assert s['selected']=='Original';imports={x['variant']:x for x in json.loads((H/'import-proof.json').read_text())['meshes']}
    for g in s['groups']:
     c=U.find_object(None,g['component']);c.get_owner().modify();c.modify();assert c.set_static_mesh(U.load_asset(imports[g['variant']]['mesh']))
    s.update(after=scope(),selected='BeachStone01');verify();r.update(result='BEACH_STONES_APPLIED',stones=1855,mesh_bindings=4,placements_materials_and_other_fields_exact=True)
   elif mode.startswith('VIEW_'):
    p=json.loads((H.with_name('massing-v035')/'runtime-config.json').read_text());views=dict(beach_detail=dict(position=[7,225,3.4],target=[-23,234,2]),contact_close=dict(position=[-25,232,2.7],target=[-25,235,2]),pebble_close=dict(position=[-22,228,3],target=[-25,232,1.5]),stone_close=dict(position=[35,213,1.05],target=[37,217,-1]),arch_water=dict(position=[5,180,1.5],target=[0,60,4]));p['review_cameras_local_m']=views;name={'VIEW_BEACH':'beach_detail','VIEW_CONTACT':'contact_close','VIEW_PEBBLE':'pebble_close','VIEW_STONE':'stone_close','VIEW_ARCH':'arch_water'}[mode];r.update(N.capture_view(p,out,name));r.update(selected=s['selected'],camera=views[name])
   elif mode=='MOTION_START':return runpy.run_path(str(H/'motion.py'))['start'](N,s,out,run_id,observe)
   elif mode=='RESTORE':
    assert not s['saved'];assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);s.update(after=copy.deepcopy(s['before']),selected='Original');verify();N.clean_world();r['result']='BEACH_STONES_ORIGINAL_RESTORED'
   elif mode=='SAVE':
    assert s['selected']=='BeachStone01' and not s['saved'];assert json.loads((H/'visual-review.json').read_text())['decision']=='retain_working_revision';scope();mapfile=content/'SeaplaneVR/Maps/L_IslandJourney_V1.umap';backup=H/'JourneyBeforeBeachStones.umap.rollback';assert not backup.exists();backup.write_bytes(mapfile.read_bytes());assert N.sha(backup)==saved['map_sha256'];assert level.save_current_level();N.clean_world();source=json.loads((H/'source-manifest.json').read_text());proof=dict(result='BEACH_STONES_SAVED_REOPEN_REQUIRED',pid=os.getpid(),map=N.MAP,map_sha256=N.sha(mapfile),prior_map_sha256=saved['map_sha256'],built_data_sha256=saved['built_data_sha256'],source_sha256=source['sha256'],source_file=source['source'],tree_source_sha256=saved['tree_source_sha256'],tree_derivatives=saved['tree_derivatives'],actors=593,plants=1162,pebbles=1855,reef_stones=599,mesh_bindings=4,all_other_observed_fields_exact=True,new_packages={p.relative_to(content).as_posix():N.sha(p) for p in (content/'SeaplaneVR/Islands/Island02/BeachStones_V1Trial').glob('*.uasset')});s.update(saved=True,saved_map_sha=proof['map_sha256']);verify();N.write(H/'saved-candidate.json',proof);(H/'world-candidate.json.gz').write_bytes(gzip.compress(json.dumps(observe()).encode(),mtime=0));r.update(proof)
   elif mode=='CLOSE':
    assert s['saved'] or s['selected']=='Original';N.clean_world();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);r['result']='BEACH_STONES_EDITOR_CLOSED';N.write(out/'result.json',r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
   else:raise ValueError(mode)
  N.write(out/'result.json',r);return json.dumps(r)
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
