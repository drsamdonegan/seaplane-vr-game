"""Save the23 source-reviewed cliffside poses; no geometry/material/gameplay change."""
from pathlib import Path
import json,gzip,re,os,traceback,copy
H=Path(__file__).parent;P=H.with_name('beach-stone-delivery-v001');S=H.with_name('composition-review-v001');KEY='_island02_cliffside_delivery1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def norm(w):return json.loads(re.sub(r'0x[0-9A-Fa-f]+','ADDR',json.dumps(w)))
def world(p):return norm(json.loads(gzip.decompress(p.read_bytes())))
def main(N,mode,run_id):
 U=N.U;V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');observe=lambda:norm(O.observe(U,V));ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);s=getattr(U,KEY,None)
 assert read(N.ROOT/'gates/mcp/aaa103-cliffside-delivery-1/editor-process.json')['pid']==os.getpid()
 out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',mode=mode,pid=os.getpid(),whole_goal_accepted=False)
 original=world(P/'production-world.json.gz');candidate=read(H/'candidate.json');rows=candidate['placements'];assert len(rows)==23
 def check_change(w):
  w=copy.deepcopy(w);groups={}
  for row in rows:groups.setdefault(row['component'],{})[row['index']]=row
  count=0
  for actor,a in w['actors'].items():
   for cp,c in a['components'].items():
    if cp not in groups:continue
    old=original['actors'][actor]['components'][cp];assert c['instance_count']==old['instance_count']
    for i,(actual,before) in enumerate(zip(c['instance_local_transforms'],old['instance_local_transforms'])):
     expected=list(before)
     if i in groups[cp]:
      row=groups[cp][i];expected[7:]=[v*.55 for v in before[7:]];expected[2]-=row['contact_sink_m']*100;count+=1
     assert len(actual)==10 and max(abs(x-y) for x,y in zip(actual,expected))<1e-10,(cp,i)
    for key in ('instance_local_transforms','instance_transforms_sha256'):c[key]=old[key]
  assert count==23;V.C.equal(w,original,'Only23 scales and threeZ corrections; all other fields exact')
 def verify():
  N.clean_world(False);w=observe();check_change(w) if s['selected'] else V.C.equal(w,original,'Original625actor world exact')
  assert N.sha(N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap')==s['map_sha'];assert not U.EditorLoadingAndSavingUtils.get_dirty_content_packages()
 def assets():
  assert N.sha(Path(candidate['source']))==candidate['source_sha256'];assert N.sha(S/'source-manifest.json')==candidate['source_manifest_sha256'];manifest=read(S/'source-manifest.json')
  for path,digest in manifest['linked_dependencies'].items():assert N.sha(Path(path))==digest,path
  for row in rows:
   c=U.find_object(None,row['component']);assert c.static_mesh.get_path_name()==row['mesh'] and c.get_collision_enabled()==U.CollisionEnabled.NO_COLLISION
  assert read(S/'visual-review.json')['result']=='RETAIN_SMALLER_CLIFFSIDE_GROWTH_FOR_INTEGRATION'
 def select():
  assert not s['selected'];assets();changed=[]
  for row in rows:
   c=U.find_object(None,row['component']);c.get_owner().modify();c.modify();t=c.get_instance_transform(row['index'],False);t.translation=U.Vector(t.translation.x,t.translation.y,t.translation.z-row['contact_sink_m']*100);t.scale3d=U.Vector(*row['scale_after']);assert c.update_instance_transform(row['index'],t,False,True,True);changed.append(dict(component=row['component'],index=row['index']))
  s.update(selected=True,changed=changed);verify()
 try:
  if mode in ('OPEN','OPEN_PRODUCTION'):
   assert not s;N.clean_world();w=observe();source=H if mode=='OPEN_PRODUCTION' else P;V.C.equal(w,world(source/'production-world.json.gz'),'Fresh saved world exact');s=dict(before=original,camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),selected=mode=='OPEN_PRODUCTION',saved=mode=='OPEN_PRODUCTION',map_sha=read(source/'production-manifest.json')['map_sha256']);setattr(U,KEY,s);assets();r.update(result='CLIFFSIDE_DELIVERY_OPENED',actors=625);N.write(H/('fresh-production.json' if s['saved'] else 'inspection.json'),r)
  else:
   assert s;verify()
   if mode=='SELECT_CANDIDATE':select();r.update(result='CLIFFSIDE_CANDIDATE_SELECTED',trees=23)
   elif mode=='VERIFY_ASSETS':assets();r.update(result='SOURCE_AND_NATIVE_REFERENCES_VERIFIED',trees=23)
   elif mode.startswith('VIEW_'):
    name=mode.removeprefix('VIEW_').lower();p=read(H.with_name('massing-v035')/'runtime-config.json');p['review_cameras_local_m']=read(H/'views.json');r.update(N.capture_view(p,out,name));r['candidate']=s['selected']
   elif mode=='PROMOTE_IN_PLACE':
    assert s['selected'] and not s['saved'] and not (H/'production-manifest.json').exists();assets();file=N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap';backup=H/'JourneyBeforeCliffsideGrowth.umap.rollback';assert not backup.exists();backup.write_bytes(file.read_bytes());assert N.sha(backup)==s['map_sha'];before_save=observe();assert level.save_current_level();s.update(saved=True,map_sha=N.sha(file));assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);verify();V.C.equal(observe(),before_save,'Saved23 poses persist exactly');N.clean_world();(H/'production-world.json.gz').write_bytes(gzip.compress(json.dumps(observe()).encode(),mtime=0));r.update(result='CLIFFSIDE_PRODUCTION_SAVED_REOPENED',map=N.MAP,map_sha256=s['map_sha'],built_data=N.MAP+'_BuiltData',built_data_sha256=N.sha(N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData.uasset'),actors=625,trees_scaled=23,contacts_lowered=3,package_pending=True);assert r['built_data_sha256']==read(P/'production-manifest.json')['built_data_sha256'];N.write(H/'production-manifest.json',r)
   elif mode=='CLOSE':
    assert U.EditorLoadingAndSavingUtils.load_map(N.MAP)
    if not s['saved']:s['selected']=False
    verify();N.clean_world();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);r['result']='CLIFFSIDE_SAVED_CLOSED' if s['saved'] else 'CLIFFSIDE_RESTORED_CLOSED';N.write(out/'result.json',r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
   else:raise ValueError(mode)
  verify();N.write(out/'result.json',r);return json.dumps(r)
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
