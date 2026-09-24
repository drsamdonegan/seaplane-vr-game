from pathlib import Path
import json
H=Path(__file__).parent;P=H.with_name('foliage-normals-v001');R=Path('C:/Users/User/Desktop/seaplane-vr-game')
p=H/'native-pilot.py';t=p.read_text()
t=t.replace(" out=Path('D:/", " if mode in ('MOTION_STATUS','MOTION_CANCEL'):\n  assert s and s.get('motion',{}).get('run_id')==run_id\n  if mode.endswith('CANCEL') and s['motion']['active']:s['motion']['finish']('Explicit cancellation')\n  return json.dumps(s['motion']['record'])\n assert not s or not s.get('motion',{}).get('active')\n out=Path('D:/",1)
t=t.replace("==saved['map_sha256'];assert N.sha", "==s.get('saved_map_sha',saved['map_sha256']);assert N.sha")
t=t.replace("  if mode=='INSPECT':", """  if mode=='LOAD_SAVED':
   assert not s;N.clean_world();proof=json.loads((H/'saved-candidate.json').read_text());world=observe();V.C.equal(world,json.loads(gzip.decompress((H/'world-candidate.json.gz').read_bytes())),'Fresh saved stone depth world');s=dict(pid=os.getpid(),before=json.loads(gzip.decompress((H/'world-before.json.gz').read_bytes())),after=world,camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),groups=json.loads((H/'groups.json').read_text()),materials=json.loads((H/'materials.json').read_text()),variants={'StoneDepth01':json.loads((H/'StoneDepth01-prepared.json').read_text())['materials']},selected='StoneDepth01',saved=True,saved_map_sha=proof['map_sha256']);setattr(U,KEY,s);verify();r.update(runpy.run_path(str(H/'scope-proof.py'))['verify'](N,s,H))
   for path,digest in proof['new_packages'].items():assert N.sha(content/path)==digest,path
   r.update(proof,result='SHORE_INTEGRATION_FRESH_EDITOR_VERIFIED',pid=os.getpid(),save_pid=proof['pid']);N.write(H/'saved-manifest.json',r)
  elif mode=='INSPECT':""")
t=t.replace("   if mode in ('DIAG_REFRACTION_OFF'", """   if mode=='MOTION_START':return runpy.run_path(str(H/'motion.py'))['start'](N,s,out,run_id,observe)
   elif mode=='SCOPE_PROOF':r.update(runpy.run_path(str(H/'scope-proof.py'))['verify'](N,s,H))
   elif mode=='SAVE':
    assert not s.get('saved') and json.loads((H/'visual-review.json').read_text())['decision']=='retain_working_revision';r.update(runpy.run_path(str(H/'scope-proof.py'))['verify'](N,s,H));mapfile=content/'SeaplaneVR/Maps/L_IslandJourney_V1.umap';backup=H/'JourneyBeforeShoreIntegration.umap.rollback';assert not backup.exists();backup.write_bytes(mapfile.read_bytes());assert N.sha(backup)==saved['map_sha256'];assert level.save_current_level();N.clean_world();proof=dict(result='SHORE_INTEGRATION_SAVED_REOPEN_REQUIRED',pid=os.getpid(),map=N.MAP,map_sha256=N.sha(mapfile),prior_map_sha256=saved['map_sha256'],built_data_sha256=saved['built_data_sha256'],source_sha256=saved['source_sha256'],source_file=saved['source_file'],tree_source_sha256=saved['tree_source_sha256'],actors=593,plants=1162,pebbles=1855,reef_stones=599,new_packages={p.relative_to(content).as_posix():N.sha(p) for p in (content/'SeaplaneVR/Islands/Island02/ShoreIntegration_V1Trial').glob('*.uasset')});s.update(saved=True,saved_map_sha=proof['map_sha256']);verify();N.write(H/'saved-candidate.json',proof);(H/'world-candidate.json.gz').write_bytes(gzip.compress(json.dumps(observe()).encode(),mtime=0));r.update(proof)
   elif mode in ('DIAG_REFRACTION_OFF'""")
t=t.replace("    V.C.equal(observe(),s['before'],'Original world restored before close');ed.set_level_viewport_camera_info", "    assert not s.get('water_hidden') and 'refraction_before' not in s\n    if s.get('saved'):N.clean_world()\n    else:V.C.equal(observe(),s['before'],'Original world restored before close')\n    ed.set_level_viewport_camera_info")
assert t!=p.read_text();p.write_text(t)
for name in ('motion.py','capture-motion.py'):
 t=(H.with_name('reef-clusters-v001')/name).read_text().replace('REEF_CLUSTERS1','SHORE_INTEGRATION1');(H/name).write_text(t)
state=R/'docs/goals/GAME-STATE.md';t=state.read_text();start=t.index('**Current AAA-32');end=t.index('**Previous AAA-31',start)
t=t[:start]+'''**Current AAA-32 / StoneDepth01 shore integration, from verified835ee84e.**
Sole native editor25336, controlaaa32-shore-integration-native-1. Inspected593actor world,
three existing shore/stone graphs and original reference1/3. One copied18-node reef material
uses surrounding seabed depth attenuation and reduced wet specular; four reef HISM slots
preview it across599stones. Original geometry, water, beach, trees, cliffs, jetty/home exact.
Close/broad views show less pale, disconnected stone tops. Shelf line remains unresolved.
Water-hidden and r.RefractionQuality=0 diagnostics did not establish its cause; both restored
(water visible, refraction2). No diagnostic settings may be saved as a fix.
H=shore-integration-v001; nativeShoreIntegration_V1Trial. Next matched moving review,
scope/save/fresh reopen, then verified package and scoped checkpoint if retained.
Map still4c5f6026...; launchers stillFoliageNormals01. NI-AAA ACTIVE, no final acceptance.

'''+t[end:];state.write_text(t,encoding='utf-8')
print('Prepared bounded motion, scope, save/reopen and live state')
