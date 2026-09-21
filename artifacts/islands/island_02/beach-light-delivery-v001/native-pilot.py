"""Integrate the reviewed shoreline receiver material, saving only its terrain binding."""
from pathlib import Path
import json,gzip,re,os,copy,traceback
H=Path(__file__).parent;P=H.with_name('sunlight-delivery-v001');S=H.with_name('beach-surface-v001');KEY='_island02_beach_light_delivery1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def norm(w):return json.loads(re.sub(r'0x[0-9A-Fa-f]+','ADDR',json.dumps(w)))
def main(N,mode,run_id):
 U=N.U;E=U.MaterialEditingLibrary;V=N.module('make_navigation_scene');W=N.module('new_island_water_native');O=N.module('assign_production_cockpit');observe=lambda:norm(O.observe(U,V));ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);s=getattr(U,KEY,None)
 assert read(N.ROOT/'gates/mcp/aaa99-beach-light-delivery-1/editor-process.json')['pid']==os.getpid()
 out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',mode=mode,pid=os.getpid(),whole_goal_accepted=False)
 def verify():
  N.clean_world(False);V.C.equal(observe(),s['after'],'Only declared cliff slot0 override');assert N.sha(N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap')==s['map_sha'];assert not U.EditorLoadingAndSavingUtils.get_dirty_content_packages()
 def select(enabled):
  c=U.find_object(None,s['target']);path=read(H/'candidate.json')['material'] if enabled else s['original'];c.set_material(0,U.load_asset(path));row=s['after']['actors'][c.get_owner().get_path_name()]['components'][s['target']]
  for key in ('materials','override_materials'):row[key][0]=path
  s['selected']=enabled;verify()
 try:
  if mode in ('OPEN','OPEN_PRODUCTION'):
   assert not s;N.clean_world();w=observe();V.C.equal(w,norm(json.loads(gzip.decompress(((H if mode=='OPEN_PRODUCTION' else P)/'production-world.json.gz').read_bytes()))),'Fresh full625actor production exact');a=next(a for a in w['actors'].values() if a['label']=='Island02_Continuous69_Diagnostic');cp=next(k for k,c in a['components'].items() if c.get('mesh'));c=U.find_object(None,cp);mi=c.get_material(0);parent=mi.get_editor_property('parent');sig,graph=W.graph_proof(N,parent);expected=read(H/'candidate.json') if mode=='OPEN_PRODUCTION' else read(S/'inspection.json')['materials'][0];assert sig==expected['signature'];s=dict(pid=os.getpid(),before=w,after=copy.deepcopy(w),camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),target=cp,original=mi.get_path_name(),selected=mode=='OPEN_PRODUCTION',saved=mode=='OPEN_PRODUCTION',map_sha=read((H if mode=='OPEN_PRODUCTION' else P)/'production-manifest.json')['map_sha256']);setattr(U,KEY,s)
   for path in (parent.get_path_name(),mi.get_path_name(),read(P/'candidate.json')['parent'],read(P/'candidate.json')['material']):E.get_statistics(U.load_asset(path))
   N.write(H/'inspection.json',dict(component=cp,material=mi.get_path_name(),parent=parent.get_path_name(),signature=sig,graph=graph));r.update(result='BEACH_LIGHT_DELIVERY_OPENED',actors=625,signature=sig)
   if mode=='OPEN_PRODUCTION':N.write(H/'fresh-production.json',r)
  else:
   assert s and s['pid']==os.getpid();verify()
   if mode in ('SELECT_CANDIDATE','SELECT_ORIGINAL'):select(mode=='SELECT_CANDIDATE');r.update(result='BEACH_LIGHT_SELECTED',candidate=s['selected'])
   elif mode=='VERIFY_ASSETS':
    m=read(H/'candidate.json');assert W.graph_proof(N,U.load_asset(m['parent']))[0]==m['signature']
    for row in m['packages']:assert N.sha(N.ROOT/row['path'])==row['sha256']
    for path in (m['parent'],m['material']):E.get_statistics(U.load_asset(path))
    r.update(result='BEACH_LIGHT_SAVED_ASSETS_VERIFIED',signature=m['signature'])
   elif mode.startswith('VIEW_'):
    name=mode.removeprefix('VIEW_').lower();p=read(H.with_name('massing-v035')/'runtime-config.json');p['review_cameras_local_m']=read(H/'views.json');r.update(N.capture_view(p,out,name));r['candidate']=s['selected']
   elif mode=='PROMOTE_IN_PLACE':
    assert s['selected'] and not s['saved'];assert not (H/'production-manifest.json').exists();assert read(S/'visual-review.json')['decision']=='retain_for_integration';file=N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap';backup=H/'JourneyBeforeBeachLight.umap.rollback';assert not backup.exists();backup.write_bytes(file.read_bytes());assert N.sha(backup)==s['map_sha'];c=U.find_object(None,s['target']);c.get_owner().modify();c.modify();c.set_material(0,U.load_asset(read(H/'candidate.json')['material']));assert level.save_current_level();s.update(saved=True,map_sha=N.sha(file));assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);verify();N.clean_world();(H/'production-world.json.gz').write_bytes(gzip.compress(json.dumps(observe()).encode(),mtime=0));r.update(result='BEACH_LIGHT_PRODUCTION_SAVED_REOPENED',map=N.MAP,map_sha256=s['map_sha'],built_data=N.MAP+'_BuiltData',built_data_sha256=N.sha(N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData.uasset'),actors=625,material=read(H/'candidate.json')['material'],component=s['target'],original_material=s['original'],package_pending=True);assert r['built_data_sha256']==read(P/'production-manifest.json')['built_data_sha256'];N.write(H/'production-manifest.json',r)
   elif mode=='CLOSE':
    if s['selected'] and not s['saved']:select(False)
    assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);verify();N.clean_world();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);r['result']='BEACH_LIGHT_SAVED_CLOSED' if s['saved'] else 'BEACH_LIGHT_RESTORED_CLOSED';N.write(out/'result.json',r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
   else:raise ValueError(mode)
  verify();N.write(out/'result.json',r);return json.dumps(r)
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
