from pathlib import Path
H=Path(__file__).parent;P=H.with_name('canopy-volume-v001');p=H/'native-pilot.py';t=p.read_text()
t=t.replace("out=Path('D:","if mode in ('PERF_STATUS','MOTION_STATUS','MOTION_CANCEL'):\n  assert s and s.get('motion',{}).get('run_id')==run_id\n  if mode.endswith('CANCEL') and s['motion']['active']:s['motion']['finish']('Explicit cancellation')\n  return json.dumps(s['motion']['record'])\n assert not s or not s.get('motion',{}).get('active')\n out=Path('D:",1)
t=t.replace("==saved['map_sha256'];assert", "==s.get('saved_map_sha',saved['map_sha256']);assert")
select=""" def select(wanted):
  use=wanted if isinstance(wanted,bool) else wanted=='Pattern03';mapping=s['variants']['Pattern03'] if use else {};expected=copy.deepcopy(s['before'])
  for group in s['groups']:
   c=U.find_object(None,group['component']);c.get_owner().modify();c.modify();base=s['before']['actors'][group['actor']]['components'][group['component']];row=expected['actors'][group['actor']]['components'][group['component']]
   for slot,src in enumerate(group['materials']):
    if src in s['candidates']:c.set_material(slot,U.load_asset(mapping.get(src,src)))
   for key in ('materials','override_materials'):row[key]=[mapping.get(x,x) for x in base[key]]
  s.update(after=expected,selected='Pattern03' if use else 'Original')
"""
t=t.replace(' try:\n  if mode',select+' try:\n  if mode',1)
load="""if mode=='LOAD_SAVED':
   assert not s;N.clean_world();proof=json.loads((H/'saved-candidate.json').read_text());world=observe();V.C.equal(world,json.loads(gzip.decompress((H/'world-candidate.json.gz').read_bytes())),'Fresh saved shore world');mapping=json.loads((H/'prepared3.json').read_text())['materials'];s=dict(pid=os.getpid(),before=json.loads(gzip.decompress((H/'world-before.json.gz').read_bytes())),after=world,camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),groups=json.loads((H/'groups.json').read_text()),materials=json.loads((H/'materials.json').read_text()),candidates=mapping,variants={'Pattern03':mapping},selected='Pattern03',saved=True,saved_map_sha=proof['map_sha256']);setattr(U,KEY,s);verify();r.update(runpy.run_path(str(H/'scope-proof.py'))['verify'](N,s,H))
   for path,digest in proof['new_packages'].items():assert N.sha(content/path)==digest,path
   r.update(proof,result='SHORE_PATTERN_FRESH_EDITOR_VERIFIED',pid=os.getpid(),save_pid=proof['pid']);N.write(H/'saved-manifest.json',r)
  elif mode=='INSPECT':"""
t=t.replace("if mode=='INSPECT':",load,1)
extra="""if mode=='MOTION_START':return runpy.run_path(str(H/'motion.py'))['start'](N,s,out,run_id,observe)
   elif mode=='PERF_ABAB':
    s['clip']=U.SystemLibrary.get_console_variable_int_value('r.AllowGlobalClipPlane');return runpy.run_path(str(H/'perf.py'))['start'](N,s,out,run_id,observe,select,True)
   elif mode=='SCOPE_PROOF':r.update(runpy.run_path(str(H/'scope-proof.py'))['verify'](N,s,H))
   elif mode=='SAVE':
    assert s['selected']=='Pattern03' and not s.get('saved');assert json.loads((H/'visual-review.json').read_text())['decision']=='retain_working_revision';r.update(runpy.run_path(str(H/'scope-proof.py'))['verify'](N,s,H));mapfile=content/'SeaplaneVR/Maps/L_IslandJourney_V1.umap';backup=H/'JourneyBeforeShorePattern.umap.rollback';assert not backup.exists();backup.write_bytes(mapfile.read_bytes());assert N.sha(backup)==saved['map_sha256'];assert level.save_current_level();N.clean_world();proof=dict(result='SHORE_PATTERN_SAVED_REOPEN_REQUIRED',pid=os.getpid(),map=N.MAP,map_sha256=N.sha(mapfile),prior_map_sha256=saved['map_sha256'],built_data_sha256=saved['built_data_sha256'],source_sha256=saved['source_sha256'],source_file=saved['source_file'],tree_source_sha256=saved['tree_source_sha256'],actors=593,plants=1162,pebbles=1855,reef_stones=124,new_packages={p.relative_to(content).as_posix():N.sha(p) for p in (content/'SeaplaneVR/Islands/Island02/ShorePattern_V1Trial').glob('*.uasset')});s.update(saved=True,saved_map_sha=proof['map_sha256']);verify();N.write(H/'saved-candidate.json',proof);(H/'world-candidate.json.gz').write_bytes(gzip.compress(json.dumps(observe()).encode(),mtime=0));r.update(proof)
   elif mode=='PREPARE3':"""
t=t.replace("if mode=='PREPARE3':",extra,1)
t=t.replace("V.C.equal(observe(),s['before'],'Original world restored before discard');ed.set", "assert s.get('saved') or s['selected']=='Original'\n    if s.get('saved'):N.clean_world()\n    else:V.C.equal(observe(),s['before'],'Original world restored before discard')\n    ed.set")
compile(t,str(p),'exec');p.write_text(t)
for name in ('motion.py','capture-motion.py','perf.py','summarize-perf.py'):
 t=(P/name).read_text().replace('CANOPY_VOLUME1','SHORE_PATTERN1').replace('canopy camera','shore camera').replace('canopy leaf material bindings','shore material bindings').replace('Canopy timing','Shore timing')
 if name=='motion.py':t=t.replace('first=[76,194,58];last=[70,202,58]','first=[25,206,4.5];last=[36,210,4.5]').replace('aim=N.local_world(p,[62,222,53])','aim=N.local_world(p,[37,218,-1])')
 (H/name).write_text(t)
