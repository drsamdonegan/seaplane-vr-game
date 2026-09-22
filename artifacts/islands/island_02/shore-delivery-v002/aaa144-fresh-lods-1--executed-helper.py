"""Integrate reviewed shoreline components through serial native operations."""
from pathlib import Path
import json,gzip,re,os,copy,traceback,runpy
H=Path(__file__).parent;P=H.with_name('canopy-distance-delivery-v001');KEY='_island02_shore_delivery2'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def norm(x):return json.loads(re.sub(r'0x[0-9A-Fa-f]+','ADDR',json.dumps(x)))
def main(N,mode,run_id):
 U=N.U;V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);observe=lambda:O.observe(U,V);s=getattr(U,KEY,None)
 assert os.getpid() in {read(p)['pid'] for p in (N.ROOT/'gates/mcp').glob('aaa144-shore-integration-native-*/editor-process.json')}
 if mode in ('MOTION_STATUS','MOTION_CANCEL'):
  assert s and s.get('motion',{}).get('run_id')==run_id
  if mode=='MOTION_CANCEL' and s['motion']['active']:s['motion']['finish']('Explicit cancellation')
  return json.dumps(s['motion']['record'])
 assert not s or not s.get('motion',{}).get('active')
 out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',mode=mode,pid=os.getpid(),whole_goal_accepted=False)
 def verify():
  N.clean_world(False);V.C.equal(norm(observe()),norm(s['after']),'Only declared shoreline integration changes');assert N.sha(N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap')==read(P/'production-manifest.json')['map_sha256']
 try:
  if mode=='INSPECT_APPLY_FAILURE':
   assert s and s['selected']=='Original';N.clean_world(False);actual=observe();expected,proof=runpy.run_path(str(H/'candidate-native.py'))['scope'](N,s,H,actual,False);L=runpy.run_path(str(H/'lod-native.py'));source=U.load_asset(L['SOURCE']);candidate=U.load_asset(L['DEST']);r.update(result='PARTIAL_APPLY_SCOPE_INSPECTED',scope=proof,source_tag=U.EditorAssetLibrary.get_metadata_tag(source,'SeaplaneVR.SourceFbxSha256'),candidate_tag=U.EditorAssetLibrary.get_metadata_tag(candidate,'SeaplaneVR.SourceFbxSha256'));N.write(H/'partial-apply-inspected.json',r);N.write(out/'result.json',r);return json.dumps(r)
  elif mode=='RECOVER_SOURCE_TAG':
   seen=read(H/'partial-apply-inspected.json');assert seen['candidate_tag']=='' and seen['source_tag']==read(H/'export-manifest.json')['fbx_sha256'];actual=observe();runpy.run_path(str(H/'candidate-native.py'))['scope'](N,s,H,actual,False)
   assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);V.C.equal(norm(observe()),norm(s['before']),'Partial apply restored exactly');s.update(after=copy.deepcopy(s['before']),selected='Original');verify();N.clean_world()
   L=runpy.run_path(str(H/'lod-native.py'));candidate=U.load_asset(L['DEST']);U.EditorAssetLibrary.set_metadata_tag(candidate,'SeaplaneVR.SourceFbxSha256',seen['source_tag']);assert U.EditorAssetLibrary.get_metadata_tag(candidate,'SeaplaneVR.SourceFbxSha256')==seen['source_tag'];assert U.EditorAssetLibrary.save_loaded_asset(candidate,False)
   saved=read(H/'lod-saved.json');saved['packages']={p:N.sha(N.ROOT/p) for p in saved['packages']};saved['source_tag_recovered_from_verified_original']=seen['source_tag'];N.write(H/'lod-saved.json',saved);r.update(result='SOURCE_TAG_REPAIRED_AND_PARTIAL_APPLY_RESTORED')
  elif mode=='OPEN':
   assert not s;N.clean_world();actual=observe();V.C.equal(norm(actual),norm(json.loads(gzip.decompress((P/'production-world.json.gz').read_bytes()))),'Canonical625world exact');saved=read(P/'production-manifest.json')
   for file,digest in {**saved['packages'],**read(H/'candidate-packages.json')['packages']}.items():assert N.sha(N.ROOT/file)==digest
   for file in read(H/'candidate-packages.json')['packages']:assert U.load_asset('/Game/'+file.split('/Content/')[1].removesuffix('.uasset'))
   W=runpy.run_path(str(H/'water-native.py'));R=N.module('probe_production_water')
   for record in read(H/'depth-balance-manifest.json')['records']:
    mi=U.load_asset(record['candidate']);assert W['parameters'](U,R,mi)==record['after'];assert mi.get_editor_property('parent').get_path_name()==record['parent']
   actor=next(a for a in actual['actors'].values() if a['label']=='Island02_Continuous69_Diagnostic');cp=next(k for k,c in actor['components'].items() if c.get('mesh'));s=dict(pid=os.getpid(),before=actual,after=copy.deepcopy(actual),camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),terrain=cp,selected='Original');setattr(U,KEY,s);r.update(result='SHORE_DELIVERY_OPENED',actors=625,prior_trial_assets_loaded=11,depth450_fresh_reopen=True);N.write(H/'fresh-inspection.json',r)
  else:
   assert s and s['pid']==os.getpid();verify()
   if mode in ('GENERATE_LODS','FINGERPRINT_BASE','FINGERPRINT_CANDIDATE','SAVE_LODS','VERIFY_LODS'):
    assert s['selected']=='Original';(out/'executed-lod-helper.py').write_bytes((H/'lod-native.py').read_bytes());r.update(runpy.run_path(str(H/'lod-native.py'))['run'](N,mode,out))
   elif mode in ('INSPECT_TRANSFER','APPLY','RESTORE','SCOPE_PROOF'):
    if mode=='APPLY':assert read(H/'lod-saved.json')['result']=='SHORE_DISTANCE_SAVED_UNASSIGNED' and read(H/'lod0-proof.json')['result']=='SHORE_DISTANCE_LOD0_EXACT'
    r.update(runpy.run_path(str(H/'candidate-native.py'))['run'](N,s,H,mode,out,observe,verify))
   elif mode=='PERF_START':
    seq=[0]
    def select(name):
     assert name in ('Original','ShoreGrade01')
     if s['selected']==name:return
     seq[0]+=1;step=out/('select-'+str(seq[0]));step.mkdir();verify();runpy.run_path(str(H/'candidate-native.py'))['run'](N,s,H,'APPLY' if name=='ShoreGrade01' else 'RESTORE',step,observe,verify)
    return runpy.run_path(str(H/'perf.py'))['start'](N,s,out,run_id,lambda:norm(observe()),select)
   elif mode=='CHECK_BERTH':r.update(runpy.run_path(str(H/'berth-native.py'))['run'](N,s,H,out))
   elif mode=='CHECK_ROUTES':r.update(runpy.run_path(str(H/'routes.py'))['run'](N,s,H,out))
   elif mode.startswith('MOTION_START_'):
    assert s['selected']=='ShoreGrade01';s['motion_kind']=mode.removeprefix('MOTION_START_').lower();return runpy.run_path(str(H/'motion.py'))['start'](N,s,out,run_id,observe)
   elif mode.startswith('VIEW_'):
    name=mode.removeprefix('VIEW_').lower();cfg=read(H.with_name('massing-v035')/'runtime-config.json');cfg['review_cameras_local_m']=read(H/'views.json');r.update(N.capture_view(cfg,out,name));r['selected']=s['selected']
   elif mode=='CLOSE':
    assert s['selected']=='Original';assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);verify();N.clean_world();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);r['result']='SHORE_DELIVERY_RESTORED_CLOSED';N.write(out/'result.json',r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
   else:raise ValueError(mode)
  verify();N.write(out/'result.json',r);return json.dumps(r)
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
