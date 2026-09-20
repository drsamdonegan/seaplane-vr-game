"""Prepare bounded native review without editing assets outside MCP."""
from pathlib import Path
import ast
H=Path(__file__).parent;P=H.with_name('lagoon-readability-v001')
for name in ('perf.py','motion.py','capture-motion.py','summarize-perf.py'):
 t=(P/name).read_text().replace('LAGOON_READABILITY1','LAGOON_VOLUME1').replace("s['selected']=='Live'","s['selected']=='BedBounce01'").replace('one water material binding','three destination seabed material bindings').replace('all placements, materials and other scene fields','all placements and other scene fields').replace('entrance camera motion','interior camera motion')
 if name=='motion.py':t=t.replace('first=[0,-4,2.6];last=[0,83,2.6]','first=[-14,168,3.2];last=[8,216,2.6]').replace('aim=N.local_world(p,[0,170,15])','aim=N.local_world(p,[12,233,3])')
 ast.parse(t);assert not (H/name).exists();(H/name).write_text(t)
p=H/'native-pilot.py';t=p.read_text();t=t.replace("owner=json.loads((N.ROOT/'gates/mcp/aaa45-lagoon-volume-native-1/editor-process.json').read_text(encoding='utf-8-sig'));assert owner['pid']==os.getpid()","owners=[json.loads(p.read_text(encoding='utf-8-sig')) for p in (N.ROOT/'gates/mcp').glob('aaa45-lagoon-volume-*/editor-process.json')];assert sum(o['pid']==os.getpid() for o in owners)==1")
t=t.replace(" out=Path("," if mode in ('MOTION_STATUS','MOTION_CANCEL'):\n  assert s and s.get('motion',{}).get('run_id')==run_id\n  if mode.endswith('_CANCEL') and s['motion']['active']:s['motion']['finish']('Explicit cancellation')\n  return json.dumps(s['motion']['record'])\n assert not s or not s.get('motion',{}).get('active')\n out=Path(",1)
t=t.replace("==proof['map_sha256'];assert", "==s.get('saved_map_sha',proof['map_sha256']);assert",1)
pos=t.index(' try:\n')
t=t[:pos]+''' def select(enabled):
  assert s['selected'] in ('Original','BedBounce01');g=json.loads((H/'bed-inspection.json').read_text())['groups'];p=json.loads((H/'bounce-prepared.json').read_text());expected=copy.deepcopy(s['before'])
  for row in g:
   c=U.find_object(None,row['component']);path=p['materials'][row['material']] if enabled else row['material'];mi=U.load_asset(path)
   if c.get_material(row['slot'])!=mi:c.get_owner().modify();c.modify();c.set_material(row['slot'],mi)
   record=expected['actors'][row['actor']]['components'][row['component']]
   for key in ('materials','override_materials'):record[key][row['slot']]=path
  s.update(after=expected,selected='BedBounce01' if enabled else 'Original');verify()
'''+t[pos:]
start=t.index("    assert s['selected'] in ('Original','BedBounce01');g=",t.index("elif mode in ('SELECT_BOUNCE'"));end=t.index("   elif mode.startswith('VIEW_'):",start)
t=t[:start]+"    select(mode=='SELECT_BOUNCE');r.update(result='BED_BOUNCE_SELECTED',selected=s['selected'],bindings=3)\n   elif mode=='TIMING_START':return runpy.run_path(str(H/'perf.py'))['start'](N,s,out,run_id,lambda:O.observe(U,V),select,True)\n   elif mode=='MOTION_START':return runpy.run_path(str(H/'motion.py'))['start'](N,s,out,run_id,lambda:O.observe(U,V))\n"+t[end:]
start=t.index('  else:\n   assert s and s[\'pid\']')
t=t[:start]+'''  elif mode=='LOAD_SAVED':
   assert not s;N.clean_world();saved=json.loads((H/'saved-candidate.json').read_text());assert saved['pid']!=os.getpid();world=O.observe(U,V);before=json.loads(gzip.decompress((H/'world-before.json.gz').read_bytes()));V.C.equal(world,json.loads(gzip.decompress((H/'world-candidate.json.gz').read_bytes())),'Exact saved BedBounce01 world');initial=json.loads((H/'inspection.json').read_text());c=U.load_object(None,W.recipe()['component']);assert c.get_material(0).get_path_name()==initial['material'];check=runpy.run_path(str(H/'bed-bounce.py'))['verify'](N,H);N.write(out/'reopened-material-proof.json',check)
   for path,digest in saved['new_packages'].items():assert N.sha(content/path)==digest,path
   s=dict(pid=os.getpid(),before=before,after=world,component=c.get_path_name(),material=initial['material'],parent=initial['parent'],selected='BedBounce01',saved=True,saved_map_sha=saved['map_sha256'],camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view());setattr(U,KEY,s);select(True);r.update(saved,result='LAGOON_VOLUME_FRESH_EDITOR_VERIFIED',pid=os.getpid(),save_pid=saved['pid'],mode=mode);N.write(H/'saved-manifest.json',r)
'''+t[start:]
t=t.replace("    c=U.find_object(None,s['component']);visible=", "    assert s['selected'] in ('Original','SeabedOnly');c=U.find_object(None,s['component']);visible=")
t=t.replace("    assert U.EditorLoadingAndSavingUtils.load_map(N.MAP)","    assert not s.get('saved');assert U.EditorLoadingAndSavingUtils.load_map(N.MAP)")
start=t.index("   elif mode=='CLOSE':")
t=t[:start]+'''   elif mode=='SAVE':
    assert s['selected']=='BedBounce01' and not s.get('saved');assert json.loads((H/'visual-review.json').read_text())['decision']=='retain_working_revision';N.write(out/'save-material-proof.json',runpy.run_path(str(H/'bed-bounce.py'))['verify'](N,H));mapfile=content/'SeaplaneVR/Maps/L_IslandJourney_V1.umap';backup=H/'JourneyBeforeLagoonVolume.umap.rollback';assert not backup.exists();backup.write_bytes(mapfile.read_bytes());assert N.sha(backup)==proof['map_sha256'];assert level.save_current_level();N.clean_world();saved={k:proof[k] for k in ('built_data_sha256','source_file','source_sha256','tree_source_sha256','tree_derivatives','grass_source_file','grass_source_sha256','actors','plants','pebbles','reef_stones','beach_grass','upper_grass','material','parent','signature')};bed=json.loads((H/'bounce-prepared.json').read_text());saved.update(result='LAGOON_VOLUME_SAVED_REOPEN_REQUIRED',pid=os.getpid(),map=N.MAP,map_sha256=N.sha(mapfile),prior_map_sha256=proof['map_sha256'],bed_materials=bed['materials'],material_bindings=3,all_other_observed_fields_exact=True,new_packages={p.relative_to(content).as_posix():N.sha(p) for p in (content/'SeaplaneVR/Islands/Island02/LagoonVolume_V1Trial').glob('*BedBounce01*.uasset')});assert len(saved['new_packages'])==4;s.update(saved=True,saved_map_sha=saved['map_sha256']);verify();N.write(H/'saved-candidate.json',saved);(H/'world-candidate.json.gz').write_bytes(gzip.compress(json.dumps(O.observe(U,V)).encode(),mtime=0));r.update(saved)
'''+t[start:]
t=t.replace("assert s['selected']=='Original';N.clean_world();verify()","assert s.get('saved') or s['selected']=='Original';N.clean_world();verify()")
ast.parse(t);p.write_text(t)
print('Prepared bounded native validation/save/fresh helpers')
