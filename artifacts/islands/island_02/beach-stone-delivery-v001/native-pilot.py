"""Integrate exactly four stone meshes and two matching beach contact materials."""
from pathlib import Path
import json,gzip,re,os,copy,traceback,runpy
H=Path(__file__).parent;P=H.with_name('beach-light-delivery-v001');S=H.with_name('beach-limestone-v001');KEY='_island02_beach_stone_delivery1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def norm(w):return json.loads(re.sub(r'0x[0-9A-Fa-f]+','ADDR',json.dumps(w)))
def main(N,mode,run_id):
 U=N.U;E=U.MaterialEditingLibrary;V=N.module('make_navigation_scene');W=N.module('new_island_water_native');O=N.module('assign_production_cockpit');observe=lambda:norm(O.observe(U,V));ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);s=getattr(U,KEY,None)
 assert read(N.ROOT/'gates/mcp/aaa101-beach-stone-delivery-1/editor-process.json')['pid']==os.getpid()
 out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',mode=mode,pid=os.getpid(),whole_goal_accepted=False)
 def verify():
  N.clean_world(False);V.C.equal(observe(),s['after'],'Only four pebble meshes and two terrain material references');assert N.sha(N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap')==s['map_sha'];assert not U.EditorLoadingAndSavingUtils.get_dirty_content_packages()
 def assets():
  runpy.run_path(str(S/'verify-native.py'))['run'](N,H)
  m=read(S/'contact-candidate.json');assert W.graph_proof(N,U.load_asset(m['parent']))[0]==m['signature']
  for row in read(H/'candidate.json')['packages']:assert N.sha(N.ROOT/row['path'])==row['sha256']
  for p in (m['parent'],m['material']):E.get_statistics(U.load_asset(p))
 def select(enabled):
  expected=copy.deepcopy(s['before']);imports={x['variant']:x['mesh'] for x in read(S/'import02-proof.json')['meshes']};changed=[];count=0
  for actor,a in expected['actors'].items():
   if a['label'].startswith('Island02_Dressing_pebble_'):
    for cp,row in a['components'].items():
     if not row.get('mesh'):continue
     c=U.find_object(None,cp);path=imports[a['label'][-1]] if enabled else row['mesh'];assert c.get_collision_enabled()==U.CollisionEnabled.NO_COLLISION
     if c.static_mesh.get_path_name()!=path:assert c.set_static_mesh(U.load_asset(path))
     row['mesh']=path;count+=c.get_instance_count();changed.append(cp)
   if a['label']=='Island02_Continuous69_Diagnostic':
    cp=next(k for k,c in a['components'].items() if c.get('mesh'));row=a['components'][cp];c=U.find_object(None,cp)
    for index in (1,3):
     path=read(S/'contact-candidate.json')['material'] if enabled else row['materials'][index];c.set_material(index,U.load_asset(path))
     for key in ('materials','override_materials'):row[key][index]=path
    changed.append(cp)
  assert len(changed)==5 and count==1855;s.update(after=expected,selected=enabled,changed=changed);verify()
 try:
  if mode in ('OPEN','OPEN_PRODUCTION'):
   assert not s;N.clean_world();w=observe();source=H if mode=='OPEN_PRODUCTION' else P;V.C.equal(w,norm(json.loads(gzip.decompress((source/'production-world.json.gz').read_bytes()))),'Fresh625actor saved world');s=dict(pid=os.getpid(),before=w,after=copy.deepcopy(w),camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),selected=mode=='OPEN_PRODUCTION',saved=mode=='OPEN_PRODUCTION',map_sha=read(source/'production-manifest.json')['map_sha256']);setattr(U,KEY,s);assets();r.update(result='BEACH_STONE_DELIVERY_OPENED',actors=625)
   N.write(H/('fresh-production.json' if mode=='OPEN_PRODUCTION' else 'inspection.json'),r)
  else:
   assert s and s['pid']==os.getpid();verify()
   if mode in ('SELECT_CANDIDATE','SELECT_ORIGINAL'):select(mode=='SELECT_CANDIDATE');r.update(result='BEACH_STONES_SELECTED',candidate=s['selected'])
   elif mode=='VERIFY_ASSETS':assets();r.update(result='BEACH_STONE_SAVED_ASSETS_VERIFIED',assets=7)
   elif mode.startswith('VIEW_'):
    name=mode.removeprefix('VIEW_').lower();p=read(H.with_name('massing-v035')/'runtime-config.json');p['review_cameras_local_m']=read(H/'views.json');r.update(N.capture_view(p,out,name));r['candidate']=s['selected']
   elif mode=='PROMOTE_IN_PLACE':
    assert s['selected'] and not s['saved'];assert not (H/'production-manifest.json').exists();assert read(S/'visual-review.json')['result']=='RETAIN_SCANNED_GEOMETRY_WITH_MATCHING_CONTACT_FOR_INTEGRATION';assets();file=N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap';backup=H/'JourneyBeforeBeachStones.umap.rollback';assert not backup.exists();backup.write_bytes(file.read_bytes());assert N.sha(backup)==s['map_sha']
    for cp in s['changed']:
     c=U.find_object(None,cp);c.get_owner().modify();c.modify()
    select(True);assert level.save_current_level();s.update(saved=True,map_sha=N.sha(file));assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);verify();N.clean_world();(H/'production-world.json.gz').write_bytes(gzip.compress(json.dumps(observe()).encode(),mtime=0));r.update(result='BEACH_STONE_PRODUCTION_SAVED_REOPENED',map=N.MAP,map_sha256=s['map_sha'],built_data=N.MAP+'_BuiltData',built_data_sha256=N.sha(N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData.uasset'),actors=625,pebble_instances=1855,mesh_overrides=4,terrain_material_slots=[1,3],package_pending=True);assert r['built_data_sha256']==read(P/'production-manifest.json')['built_data_sha256'];N.write(H/'production-manifest.json',r)
   elif mode=='CLOSE':
    if s['selected'] and not s['saved']:select(False)
    assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);verify();N.clean_world();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);r['result']='BEACH_STONE_SAVED_CLOSED' if s['saved'] else 'BEACH_STONE_RESTORED_CLOSED';N.write(out/'result.json',r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
   else:raise ValueError(mode)
  verify();N.write(out/'result.json',r);return json.dumps(r)
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
