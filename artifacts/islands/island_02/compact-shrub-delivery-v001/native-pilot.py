"""Integrate the saved, reviewed shrub mesh references; preserve the full world."""
from pathlib import Path
import json,gzip,re,os,traceback,copy,runpy
H=Path(__file__).parent;P=H.with_name('shrub-detail-delivery-v001');S=H.with_name('compact-shrub-v001');KEY='_island02_compact_delivery1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def norm(w):return json.loads(re.sub(r'0x[0-9A-Fa-f]+','ADDR',json.dumps(w)))
def world(p):return norm(json.loads(gzip.decompress(p.read_bytes())))
def main(N,mode,run_id):
 U=N.U;V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');observe=lambda:norm(O.observe(U,V));ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);s=getattr(U,KEY,None)
 assert read(N.ROOT/'gates/mcp/aaa108-compact-delivery-1/editor-process.json')['pid']==os.getpid();out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',mode=mode,pid=os.getpid(),whole_goal_accepted=False)
 original=world(P/'production-world.json.gz');candidate=read(H/'candidate.json');rows=candidate['changes'];assert len(rows)==3 and sum(x['instances'] for x in rows)==420;expected=copy.deepcopy(original)
 for row in rows:
  found=0
  for a in expected['actors'].values():
   if row['component'] in a['components']:
    c=a['components'][row['component']];assert c['mesh']==row['old_mesh'];c['mesh']=row['new_mesh'];found+=1
  assert found==1
 def assets():
  assert N.sha(Path(candidate['source']))==candidate['source_sha256'];assert read(S/'visual-review.json')['result']=='COMPACT_SHRUB_CANDIDATE_RETAINED_FOR_INTEGRATION'
  assert read(S/'solid-contact-wood.json')['result']=='COMPACT_STATIC_FOUNDATIONS_SOLID_PASS'
  for dep in read(S/'manifest.json')['dependencies']:assert N.sha(Path(dep['path']))==dep['sha256']
  for row in candidate['new_assets']:
   path=N.ROOT/'unreal/SeaplaneVR/Content'/(row['mesh'].split('.')[0][6:]+'.uasset');assert N.sha(path)==row['asset_sha256'];mesh=U.load_asset(row['mesh']);assert mesh and [mesh.get_num_triangles(i) for i in range(mesh.get_num_lods())]==[31907,22874,8285,1587]
 def verify():
  N.clean_world(False);actual=observe()
  if s['selected']:
   for row in rows:
    cp=row['component'];moves={r['index']:r for r in candidate['placements'] if r['component']==cp}
    for actor,a in actual['actors'].items():
     if cp not in a['components']:continue
     c=a['components'][cp];old=original['actors'][actor]['components'][cp];assert c['mesh']==row['new_mesh'];assert len(c['instance_local_transforms'])==len(old['instance_local_transforms'])
     for i,(now,before) in enumerate(zip(c['instance_local_transforms'],old['instance_local_transforms'])):
      wanted=before[:]
      if i in moves:
       x,y,z=moves[i]['local_after'];wanted[:3]=[234000+100*(.8*x+.6*y),312000+100*(-.6*x+.8*y),100*z]
      assert max(abs(a-b) for a,b in zip(now,wanted))<2e-9,(cp,i,now,wanted)
     for key in ('mesh','instance_local_transforms','instance_transforms_sha256'):c[key]=old[key]
  V.C.equal(actual,original,'Only three compact shrub meshes and fifty reviewed translations');assert not U.EditorLoadingAndSavingUtils.get_dirty_content_packages();assert N.sha(N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap')==s['map_sha']
  for row in rows:
   c=U.find_object(None,row['component']);assert c.get_instance_count()==row['instances'] and c.get_lod_distance_scale()==row['lod_distance_scale'] and c.get_editor_property('forced_lod_model')==0 and c.get_collision_enabled()==U.CollisionEnabled.NO_COLLISION
 try:
  if mode in ('OPEN','OPEN_PRODUCTION'):
   assert not s;N.clean_world();source=H if mode=='OPEN_PRODUCTION' else P;V.C.equal(observe(),world(source/'production-world.json.gz'),'Fresh saved production exact');s=dict(camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),selected=mode=='OPEN_PRODUCTION',saved=mode=='OPEN_PRODUCTION',map_sha=read(source/'production-manifest.json')['map_sha256']);setattr(U,KEY,s);assets();r.update(result='COMPACT_DELIVERY_OPENED',actors=625);N.write(H/('fresh-production.json' if s['saved'] else 'inspection.json'),r)
  else:
   assert s;verify()
   if mode=='SELECT_CANDIDATE':
    assert not s['selected'];assets()
    for row in rows:
     c=U.find_object(None,row['component']);assert c.static_mesh.get_path_name()==row['old_mesh'];c.get_owner().modify();c.modify();assert c.set_static_mesh(U.load_asset(row['new_mesh']))
    for row in candidate['placements']:
     c=U.find_object(None,row['component']);x,y,z=row['local_after'];t=c.get_instance_transform(row['index'],False);t.translation=U.Vector(234000+100*(.8*x+.6*y),312000+100*(-.6*x+.8*y),100*z);assert c.update_instance_transform(row['index'],t,False,True,True)
    s['selected']=True;r.update(result='COMPACT_CANDIDATE_SELECTED',groups=3,plants=420)
   elif mode=='VERIFY_ASSETS':assets();r.update(result='COMPACT_SOURCE_NATIVE_VERIFIED')
   elif mode.startswith('VIEW_'):
    name=mode.removeprefix('VIEW_').lower();p=read(H.with_name('massing-v035')/'runtime-config.json');p['review_cameras_local_m']=read(H/'views.json');r.update(N.capture_view(p,out,name))
   elif mode=='PROMOTE_IN_PLACE':
    assert s['selected'] and not s['saved'] and not (H/'production-manifest.json').exists();assets();file=N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap';backup=H/'JourneyBeforeCompactShrubs.umap.rollback';assert not backup.exists();backup.write_bytes(file.read_bytes());assert N.sha(backup)==s['map_sha'];assert level.save_current_level();s.update(saved=True,map_sha=N.sha(file));assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);verify();N.clean_world();(H/'production-world.json.gz').write_bytes(gzip.compress(json.dumps(observe()).encode(),mtime=0));r.update(result='COMPACT_PRODUCTION_SAVED_REOPENED',map=N.MAP,map_sha256=s['map_sha'],built_data=N.MAP+'_BuiltData',built_data_sha256=N.sha(N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData.uasset'),actors=625,groups=3,plants=420,package_pending=True);assert r['built_data_sha256']==read(P/'production-manifest.json')['built_data_sha256'];N.write(H/'production-manifest.json',r)
   elif mode=='CLOSE':
    assert U.EditorLoadingAndSavingUtils.load_map(N.MAP)
    if not s['saved']:s['selected']=False
    verify();N.clean_world();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);r['result']='COMPACT_SAVED_CLOSED' if s['saved'] else 'COMPACT_RESTORED_CLOSED';N.write(out/'result.json',r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
   else:raise ValueError(mode)
  verify();N.write(out/'result.json',r);return json.dumps(r)
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
