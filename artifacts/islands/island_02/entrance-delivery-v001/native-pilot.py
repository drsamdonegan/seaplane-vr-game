"""Deliver only the verified submerged apron and retained MouthBlend02 water binding."""
from pathlib import Path
import json,gzip,copy,os,traceback
H=Path(__file__).parent;P=H.with_name('water-mouth-v001');KEY='_island02_entrance_delivery1'
APRON='/Game/SeaplaneVR/Islands/Island02/BedApron_V1Trial/SM_Island02_EntranceApron01'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def main(N,mode,run_id):
 U=N.U;W=N.module('new_island_water_native');V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);actors=U.get_editor_subsystem(U.EditorActorSubsystem);observe=lambda:O.observe(U,V);s=getattr(U,KEY,None);proof=read(H/'baseline.json')['saved'];candidate=read(H/'candidate.json');source=read(H/'source-manifest.json');content=N.ROOT/'unreal/SeaplaneVR/Content';mapfile=content/'SeaplaneVR/Maps/L_IslandJourney_V1.umap'
 assert sum(read(p)['pid']==os.getpid() for p in (N.ROOT/'gates/mcp').glob('aaa63-entrance-delivery-native-*/editor-process.json'))==1
 out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',pid=os.getpid(),mode=mode,whole_goal_accepted=False)
 def verify():
  N.clean_world(False);V.C.equal(observe(),s['after'],'Only declared entrance delivery changes');assert N.sha(mapfile)==s.get('saved_map_sha',proof['map_sha256']);assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData.uasset')==proof['built_data_sha256']
 def assets():
  assert W.graph_proof(N,U.load_asset(proof['parent']))[0]==proof['signature'];sig,g=W.graph_proof(N,U.load_asset(candidate['parent']));assert sig==candidate['signature'];V.C.equal(g,candidate['graph'],'Retained graph exact');assert U.load_asset(candidate['material']).get_editor_property('parent').get_path_name()==candidate['parent']
  packages=dict(read(P/'assets-verified-8136.json')['packages'],**read(P.with_name('bed-apron-v001')/'assets-verified-17552.json')['packages'])
  for path,digest in packages.items():assert N.sha(content/path)==digest,path
  mesh=U.load_asset(APRON);assert mesh.get_num_triangles(0)==64000;assert mesh.get_material(0).get_path_name()=='/Game/SeaplaneVR/Islands/Island02/ShoreFinish_V1Trial/MI_ShoreFinish03.MI_ShoreFinish03';assert U.EditorAssetLibrary.get_metadata_tag(mesh,'SeaplaneVR.SourceFbxSha256')==source['fbx_sha256'];assert read(P/'native-fidelity.json')['result']=='APRON_NATIVE_FIDELITY_PASS';return packages
 def scope():
  world=observe();old=copy.deepcopy(world);old['actors'].pop(s['apron']);c=s['water'];owner=U.find_object(None,c).get_owner().get_path_name();row=old['actors'][owner]['components'][c]
  for k in ('materials','override_materials'):row[k]=copy.deepcopy(s['before']['actors'][owner]['components'][c][k])
  V.C.equal(old,s['before'],'Every original actor exact except sea material');assert len(world['actors'])==594
 try:
  if mode in ('INSPECT','LOAD_SAVED'):
   assert not s;N.clean_world();world=observe();before=json.loads(gzip.decompress((H/'world-baseline.json.gz').read_bytes()));water=U.find_object(None,W.recipe()['component']);s=dict(pid=os.getpid(),before=before,after=world,water=water.get_path_name(),camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),applied=False,saved=False);setattr(U,KEY,s)
   if mode=='INSPECT':V.C.equal(world,before,'Delivered AAA58 world exact');assert water.get_material(0).get_path_name()==proof['material']
   else:
    saved=read(H/'saved-candidate.json');assert saved['pid']!=os.getpid();V.C.equal(world,json.loads(gzip.decompress((H/'world-candidate.json.gz').read_bytes())),'Fresh delivered world exact');s.update(saved=True,applied=True,saved_map_sha=saved['map_sha256'],apron=saved['apron_actor']);scope();saved.update(result='ENTRANCE_DELIVERY_FRESH_EDITOR_VERIFIED',save_pid=saved['pid'],pid=os.getpid());N.write(H/'saved-manifest.json',saved)
   verify();r.update(result='ENTRANCE_DELIVERY_INSPECTED',actors=len(world['actors']),packages=assets(),saved=s['saved'])
  else:
   assert s and s['pid']==os.getpid();verify()
   if mode=='APPLY':
    assert not s['applied'];assets();p=read(H.with_name('massing-v035')/'runtime-config.json');a=actors.spawn_actor_from_class(U.StaticMeshActor,N.local_world(p,[0,0,0]),U.Rotator(pitch=0,yaw=p['world_transform']['yaw_deg'],roll=0));a.set_actor_label('Island02_EntranceApron01');a.set_folder_path(U.Name('SeaplaneVR/Island02/UnderwaterShelf'));c=a.static_mesh_component;c.set_static_mesh(U.load_asset(APRON));c.set_collision_profile_name(U.Name('BlockAll'));c.set_editor_property('cast_shadow',False);s['apron']=a.get_path_name();water=U.find_object(None,s['water']);water.get_owner().modify();water.modify();water.set_material(0,U.load_asset(candidate['material']));scope();s.update(after=observe(),applied=True);verify();r.update(result='ENTRANCE_DELIVERY_APPLIED_UNSAVED',actor=s['apron'],original_actors=593)
   elif mode=='COLLISION':
    assert s['applied'];probe=N.module('probe_journey_spawn');p=read(H.with_name('massing-v035')/'runtime-config.json');apron=U.find_object(None,s['apron']);ignored=[a for a in actors.get_all_level_actors() if a!=apron];rows=[]
    for x,y,z in read(H.with_name('bed-apron-v001')/'collision-samples.json'):
     start=N.local_world(p,[x,y,.2]);end=N.local_world(p,[x,y,-60]);hit=probe.hit_record(U,U.SystemLibrary.line_trace_single_by_profile(ed.get_editor_world(),start,end,U.Name('PhysicsActor'),True,ignored,U.DrawDebugTrace.NONE,False));assert hit['blocking_hit'];error=abs(hit['impact_point_cm'][2]-z*100);assert error<.15;rows.append(dict(local=[x,y,z],hit=hit,error_cm=error))
    scope();r.update(result='ENTRANCE_DELIVERY_COLLISION_PASS',samples=len(rows),maximum_error_cm=max(x['error_cm'] for x in rows),rows=rows,scope='Vertical complex collision traces of added apron; not played arrival or full swept-volume clearance.');N.write(H/'collision-proof.json',r)
   elif mode=='SAVE':
    assert s['applied'] and not s['saved'];assert read(P/'visual-review.json')['decision']=='retain_working_revision_for_delivery_validation';assert read(H/'collision-proof.json')['result']=='ENTRANCE_DELIVERY_COLLISION_PASS';packages=assets();scope();backup=H/'JourneyBeforeEntranceDelivery.umap.rollback';assert not backup.exists();backup.write_bytes(mapfile.read_bytes());assert N.sha(backup)==proof['map_sha256'];assert level.save_current_level();N.clean_world();saved=copy.deepcopy(proof);saved.update(result='ENTRANCE_DELIVERY_SAVED_REOPEN_REQUIRED',pid=os.getpid(),map_sha256=N.sha(mapfile),prior_map_sha256=proof['map_sha256'],material=candidate['material'],parent=candidate['parent'],signature=candidate['signature'],new_packages=packages,apron_actor=s['apron'],apron_mesh=APRON,apron_source=source);s.update(saved=True,saved_map_sha=saved['map_sha256']);verify();N.write(H/'saved-candidate.json',saved);(H/'world-candidate.json.gz').write_bytes(gzip.compress(json.dumps(observe()).encode(),mtime=0));r.update(result=saved['result'],map_sha256=saved['map_sha256'])
   elif mode=='VIEW_EXIT':
    p=read(H.with_name('massing-v035')/'runtime-config.json');p['review_cameras_local_m']=dict(exit=dict(position=[0,104,2.6],target=[0,-180,10]));r.update(N.capture_view(p,out,'exit'))
   elif mode=='CLOSE':
    assert s['saved'] or not s['applied'];verify();N.clean_world();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);r['result']='ENTRANCE_DELIVERY_CLOSED';N.write(out/'result.json',r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
   else:raise ValueError(mode)
  N.write(out/'result.json',r);return json.dumps(r)
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
