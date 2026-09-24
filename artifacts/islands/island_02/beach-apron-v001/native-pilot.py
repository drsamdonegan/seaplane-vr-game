"""Integrate already verified bank geometry, stone contacts and matching water atlas."""
from pathlib import Path
import json,gzip,re,os,copy,traceback,runpy
H=Path(__file__).parent;P=H.with_name('camp-detail-v003');KEY='_island02_beach_apron1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def norm(x):return json.loads(re.sub(r'0x[0-9A-Fa-f]+','ADDR',json.dumps(x)))
def main(N,mode,run_id):
 U=N.U;V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);observe=lambda:O.observe(U,V);s=getattr(U,KEY,None)
 assert read(N.ROOT/'gates/mcp/aaa126-beach-apron-native-1/editor-process.json')['pid']==os.getpid()
 out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',mode=mode,pid=os.getpid(),whole_goal_accepted=False)
 def verify():
  N.clean_world(False);V.C.equal(norm(observe()),norm(s['after']),'Declared integrated transient changes only');assert N.sha(N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap')==read(P/'production-manifest.json')['map_sha256']
 try:
  if mode=='OPEN':
   assert not s;N.clean_world();actual=observe();V.C.equal(norm(actual),norm(json.loads(gzip.decompress((P/'production-world.json.gz').read_bytes()))),'Current AAA122625world exact');actor=next(a for a in actual['actors'].values() if a['label']=='Island02_Continuous69_Diagnostic');cp=next(k for k,c in actor['components'].items() if c.get('mesh'))
   s=dict(pid=os.getpid(),before=actual,after=copy.deepcopy(actual),camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),terrain=cp,selected='Original');setattr(U,KEY,s);r.update(result='INTEGRATED_BANK_OPENED',actors=len(actual['actors']));N.write(H/'native-inspection.json',r)
  else:
   assert s and s['pid']==os.getpid();verify()
   if mode in ('IMPORT','DUMP_CANDIDATE','INSPECT_TRANSFER','DUMP_COLORS','PREPARE_WATER','APPLY','RESTORE','SCOPE_PROOF'):r.update(runpy.run_path(str(H/'candidate-native.py'))['run'](N,s,H,mode,out,observe,verify))
   elif mode=='HIDE_WATER':
    q=read(H/'water-inspection.json');c=U.find_object(None,q['component']);assert c.is_visible();c.set_visibility(False,False);row=s['after']['actors'][q['actor']]['components'][q['component']];row['visible']=False;row['observable_render_eligible']=False;r.update(result='WATER_HIDDEN_FOR_GEOMETRY_DIAGNOSIS',scope='Transient only; restore reloads complete saved map.')
   elif mode.startswith('VIEW_'):
    name=mode.removeprefix('VIEW_').lower();p=read(H.with_name('massing-v035')/'runtime-config.json');p['review_cameras_local_m']=read(H/'views.json');r.update(N.capture_view(p,out,name));r['selected']=s['selected']
   elif mode=='CLOSE':
    assert s['selected']=='Original';assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);verify();N.clean_world();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);r['result']='INTEGRATED_BANK_RESTORED_CLOSED';N.write(out/'result.json',r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
   else:raise ValueError(mode)
  verify();N.write(out/'result.json',r);return json.dumps(r)
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
