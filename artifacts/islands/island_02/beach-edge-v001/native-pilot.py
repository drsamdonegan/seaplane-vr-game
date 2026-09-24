"""Inspect and develop the current shoreline through serial Unreal MCP."""
from pathlib import Path
import json,gzip,copy,os,traceback,runpy
H=Path(__file__).parent;KEY='_island02_beach_edge1';DEST='/Game/SeaplaneVR/Islands/Island02/BeachEdge_V1Trial'
def main(N,mode,run_id):
 U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');P=N.module('probe_production_water');ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);observe=lambda:O.observe(U,V);proof=json.loads((H/'baseline.json').read_text())['saved'];content=N.ROOT/'unreal/SeaplaneVR/Content';s=getattr(U,KEY,None);owners=[json.loads(p.read_text(encoding='utf-8-sig')) for p in (N.ROOT/'gates/mcp').glob('aaa50-beach-edge-*/editor-process.json')];assert sum(o['pid']==os.getpid() for o in owners)==1
 if mode in ('MOTION_STATUS','MOTION_CANCEL'):
  assert s and s.get('motion',{}).get('run_id')==run_id
  if mode.endswith('_CANCEL') and s['motion']['active']:s['motion']['finish']('Explicit cancellation')
  return json.dumps(s['motion']['record'])
 assert not s or not s.get('motion',{}).get('active')
 out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',pid=os.getpid(),mode=mode,whole_goal_accepted=False)
 def verify():
  N.clean_world(False);V.C.equal(observe(),s['after'],'Only declared beach material changes');assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1.umap')==s.get('saved_map_sha',proof['map_sha256']);assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData.uasset')==proof['built_data_sha256'];assert W.graph_proof(N,U.load_asset(proof['parent']))[0]==proof['signature'];assert W.graph_proof(N,U.load_asset(proof['sky_parent']))[0]==proof['sky_signature']
 def select(enabled):
  q=json.loads((H/'prepared2.json').read_text());g=s['groups'][0];c=U.find_object(None,g['component']);path=q['material'] if enabled else q['original'];wanted=copy.deepcopy(s['before']);row=wanted['actors'][g['actor']]['components'][g['component']]
  for slot in (1,3):
   if c.get_material(slot).get_path_name()!=path:c.get_owner().modify();c.modify();c.set_material(slot,U.load_asset(path))
   row['materials'][slot]=path;row['override_materials'][slot]=path
  s.update(after=wanted,selected='MineralBeach02' if enabled else 'Original');verify()
 try:
  if mode=='INSPECT':
   assert not s;N.clean_world();world=observe();V.C.equal(world,json.loads(gzip.decompress((H/'world-baseline.json.gz').read_bytes())),'Current restored AAA48 world');s=dict(pid=os.getpid(),before=world,after=copy.deepcopy(world),camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),groups=[],materials={},selected='Original');setattr(U,KEY,s)
   for actor,a in world['actors'].items():
    if a['label']!='Island02_Continuous69_Diagnostic':continue
    for path,c in a['components'].items():
     if not c.get('mesh'):continue
     s['groups'].append(dict(actor=actor,component=path,label=a['label'],mesh=c['mesh'],materials=c['materials']))
     for src in c['materials']:
      if src in s['materials']:continue
      mi=U.load_asset(src);mat=mi.get_editor_property('parent');sig,graph=W.graph_proof(N,mat);params={kind:{str(n):P.encode(getattr(E,'get_material_instance_'+kind+'_parameter_value')(mi,n)) for n in getattr(E,'get_'+kind+'_parameter_names')(mi)} for kind in ('scalar','vector','texture')};s['materials'][src]=dict(parent=mat.get_path_name(),signature=sig,graph=graph,parameters=params)
   assert len(s['groups'])==1;N.write(H/'groups.json',s['groups']);N.write(H/'materials.json',s['materials']);(H/'world-before.json.gz').write_bytes(gzip.compress(json.dumps(world).encode(),mtime=0));verify();r.update(result='BEACH_EDGE_INSPECTED',actors=len(world['actors']),groups=s['groups'],materials=len(s['materials']));N.write(H/'inspection.json',r)
  elif mode=='LOAD_SAVED':
   assert not s;N.clean_world();saved=json.loads((H/'saved-candidate.json').read_text());assert saved['pid']!=os.getpid();world=observe();V.C.equal(world,json.loads(gzip.decompress((H/'world-candidate.json.gz').read_bytes())),'Exact saved MineralBeach02 world');N.write(out/'reopened-material-proof.json',runpy.run_path(str(H/'verify-material.py'))['verify'](N,H))
   for path,digest in saved['new_packages'].items():assert N.sha(content/path)==digest,path
   s=dict(pid=os.getpid(),before=json.loads(gzip.decompress((H/'world-before.json.gz').read_bytes())),after=world,groups=json.loads((H/'groups.json').read_text()),selected='MineralBeach02',saved=True,saved_map_sha=saved['map_sha256'],camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view());setattr(U,KEY,s);verify();r.update(saved,result='BEACH_EDGE_FRESH_EDITOR_VERIFIED',pid=os.getpid(),save_pid=saved['pid'],mode=mode);N.write(H/'saved-manifest.json',r)
  else:
   assert s and s['pid']==os.getpid();verify()
   if mode.startswith('VIEW_'):
    views=json.loads((N.ROOT/'scripts/game/new_island_art_views.json').read_text())['views'];views.update(beach_detail=dict(position=[7,225,3.4],target=[-23,234,2]),shore_close=dict(position=[15,228,1.7],target=[20,222,0]),shore_float=dict(position=[20,209,1.4],target=[18,230,2.5]),shelf_detail=dict(position=[4,217,2.2],target=[18,226,-.6]),bowl_waterline=dict(position=[0,145,1.4],target=[0,238,20]));name={'VIEW_BEACH':'beach_to_water','VIEW_DETAIL':'beach_detail','VIEW_CLOSE':'shore_close','VIEW_FLOAT':'shore_float','VIEW_SHELF':'shelf_detail','VIEW_BOWL':'bowl_waterline','VIEW_OVERHEAD':'lagoon_overhead'}[mode];p=json.loads((H.with_name('massing-v035')/'runtime-config.json').read_text());p['review_cameras_local_m']=views;r.update(N.capture_view(p,out,name));r['selected']=s['selected']
   elif mode=='TIMING_START':return runpy.run_path(str(H/'perf.py'))['start'](N,s,out,run_id,observe,select,True)
   elif mode=='MOTION_START':return runpy.run_path(str(H/'motion.py'))['start'](N,s,out,run_id,observe)
   elif mode=='SURVEY':
    p=json.loads((H.with_name('massing-v035')/'runtime-config.json').read_text());probe=N.module('probe_journey_spawn');world=ed.get_editor_world();rows=[]
    for x in (-25,0,20,35):
     for y in range(214,243):
      hit=U.SystemLibrary.line_trace_single_by_profile(world,N.local_world(p,[x,y,5]),N.local_world(p,[x,y,-12]),U.Name('PhysicsActor'),True,[],U.DrawDebugTrace.NONE,False);rec=probe.hit_record(U,hit);rows.append(dict(local_xy_m=[x,y],hit=rec))
    N.write(H/'shore-survey.json',dict(result='READ_ONLY_SHORE_SURVEY',rows=rows));r.update(result='SHORE_SURVEY_COMPLETE',rays=len(rows));verify()
   elif mode=='PREPARE':r.update(runpy.run_path(str(H/'mineral-beach.py'))['prepare'](N,H,DEST));verify()
   elif mode=='PREPARE2':r.update(runpy.run_path(str(H/'pebble-beach.py'))['prepare'](N,H,DEST));verify()
   elif mode in ('SELECT_CANDIDATE','SELECT_CANDIDATE2','SELECT_ORIGINAL'):
    q=json.loads((H/('prepared2.json' if mode.endswith('2') else 'prepared.json')).read_text());g=s['groups'][0];c=U.find_object(None,g['component']);path=q['material'] if mode.startswith('SELECT_CANDIDATE') else q['original'];wanted=copy.deepcopy(s['before']);row=wanted['actors'][g['actor']]['components'][g['component']]
    for slot in (1,3):
     c.get_owner().modify();c.modify();c.set_material(slot,U.load_asset(path));row['materials'][slot]=path;row['override_materials'][slot]=path
    s.update(after=wanted,selected=q['material'].split('.')[-1].removeprefix('MI_') if mode.startswith('SELECT_CANDIDATE') else 'Original');verify();r.update(result='BEACH_EDGE_SELECTED',selected=s['selected'])
   elif mode=='RESTORE':
    assert not s.get('saved');assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);s.update(after=copy.deepcopy(s['before']),selected='Original');verify();N.clean_world();r['result']='BEACH_EDGE_ORIGINAL_RESTORED'
   elif mode=='SCOPE_PROOF':verify();(H/'world-restored.json.gz').write_bytes(gzip.compress(json.dumps(observe()).encode(),mtime=0));r.update(result='BEACH_EDGE_SCOPE_PASS',actors=len(observe()['actors']),selected=s['selected'])
   elif mode=='SAVE':
    assert s['selected']=='MineralBeach02' and not s.get('saved');review=json.loads((H/'visual-review.json').read_text());assert review['decision']=='retain_working_revision';assert json.loads((Path('D:/SeaplaneVR-Authoring/new-island/art-native')/review['timing_run']/'metrics.json').read_text())['result']=='NATIVE_BEACH_EDGE_TIMINGS_VERIFIED';assert json.loads((Path('D:/SeaplaneVR-Authoring/new-island/art-native')/review['motion_run']/'result.json').read_text())['result']=='BEACH_EDGE1_MOTION_RESTORED';N.write(out/'save-material-proof.json',runpy.run_path(str(H/'verify-material.py'))['verify'](N,H));mapfile=content/'SeaplaneVR/Maps/L_IslandJourney_V1.umap';backup=H/'JourneyBeforeBeachEdge.umap.rollback';assert not backup.exists();backup.write_bytes(mapfile.read_bytes());assert N.sha(backup)==proof['map_sha256'];assert level.save_current_level();N.clean_world();p=json.loads((H/'prepared2.json').read_text());saved=copy.deepcopy(proof);saved.pop('save_pid',None);saved.update(mode=mode,result='BEACH_EDGE_SAVED_REOPEN_REQUIRED',pid=os.getpid(),map=N.MAP,map_sha256=N.sha(mapfile),prior_map_sha256=proof['map_sha256'],beach_material=p['material'],beach_parent=p['parent'],beach_signature=p['signature'],material_bindings=2,all_other_observed_fields_exact=True,new_packages={p.relative_to(content).as_posix():N.sha(p) for p in (content/'SeaplaneVR/Islands/Island02/BeachEdge_V1Trial').glob('*.uasset')});assert len(saved['new_packages'])==8;old_key=next(k for k,v in saved['bed_materials'].items() if v.endswith('MI_BedBounce01_0.MI_BedBounce01_0'));saved['bed_materials'][old_key]=saved['beach_material'];s.update(saved=True,saved_map_sha=saved['map_sha256']);verify();N.write(H/'saved-candidate.json',saved);(H/'world-candidate.json.gz').write_bytes(gzip.compress(json.dumps(observe()).encode(),mtime=0));r.update({k:v for k,v in saved.items() if k not in ('tree_derivatives','new_packages')})
   elif mode=='CLOSE':
    assert s['selected']=='Original' or s.get('saved');N.clean_world();verify();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);r['result']='BEACH_EDGE_CLOSED';N.write(out/'result.json',r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
   else:raise ValueError(mode)
  N.write(out/'result.json',r);return json.dumps(r)
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
