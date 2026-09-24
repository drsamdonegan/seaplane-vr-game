"""Serial camp cloth study against the delivered AAA54 world."""
from pathlib import Path
import copy,gzip,json,os,runpy,traceback
H=Path(__file__).parent
KEY='_island02_camp_finish1'
DEST='/Game/SeaplaneVR/Islands/Island02/CampFinish_V1Trial'

def main(N,mode,run_id):
 U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem)
 observe=lambda:O.observe(U,V)
 baseline=json.loads((H/'baseline.json').read_text(encoding='utf-8-sig'));saved=baseline['saved'];content=N.ROOT/'unreal/SeaplaneVR/Content';s=getattr(U,KEY,None)
 owners=[json.loads(p.read_text(encoding='utf-8-sig')) for p in (N.ROOT/'gates/mcp').glob('aaa55-camp-finish-*/editor-process.json')];assert sum(o['pid']==os.getpid() for o in owners)==1
 if mode in ('MOTION_STATUS','MOTION_CANCEL'):
  assert s and s.get('motion',{}).get('run_id')==run_id
  if mode.endswith('CANCEL') and s['motion']['active']:s['motion']['finish']('Explicit cancellation')
  return json.dumps(s['motion']['record'])
 assert not s or not s.get('motion',{}).get('active')
 out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',pid=os.getpid(),mode=mode,whole_goal_accepted=False)
 def verify():
  N.clean_world(False);V.C.equal(observe(),s['after'],'Declared camp cloth state only');assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1.umap')==s.get('saved_map_sha',saved['map_sha256']);assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData.uasset')==saved['built_data_sha256']
 def select(value):
  mapping=s['candidates'] if value is True or value in ('Cloth01','Cloth02') else {};expected=copy.deepcopy(s['before']);changed=0
  for path,group in s['components'].items():
   c=U.find_object(None,path);row=expected['actors'][group['actor']]['components'][path];overrides=list(row['override_materials'])
   for i,old in enumerate(group['materials']):
    if old not in s['candidates']:continue
    c.get_owner().modify();c.modify();c.set_material(i,U.load_asset(mapping.get(old,old)));changed+=1
    while len(overrides)<=i:overrides.append(None)
    overrides[i]=mapping.get(old,old)
   row['materials']=[mapping.get(x,x) for x in row['materials']];row['override_materials']=overrides if mapping else list(s['before']['actors'][group['actor']]['components'][path]['override_materials'])
   c.set_editor_property('override_materials',[U.load_asset(x) if x else None for x in row['override_materials']])
  assert changed==len(s['candidates']);s.update(after=expected,selected=('Cloth02' if (H/'prepared2.json').exists() else 'Cloth01') if mapping else 'Original');verify()
 try:
  if mode=='LOAD_SAVED':
   assert not s;N.clean_world();proof=json.loads((H/'saved-candidate.json').read_text());assert proof['pid']!=os.getpid();world=observe();V.C.equal(world,json.loads(gzip.decompress((H/'world-candidate.json.gz').read_bytes())),'Fresh saved camp world');s=dict(pid=os.getpid(),before=json.loads(gzip.decompress((H/'world-before.json.gz').read_bytes())),after=world,camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),components=json.loads((H/'components.json').read_text()),materials=json.loads((H/'materials.json').read_text()),candidates=json.loads((H/'prepared2.json').read_text())['materials'],selected='Cloth02',saved=True,saved_map_sha=proof['map_sha256']);setattr(U,KEY,s);verify();runpy.run_path(str(H/'scope.py'))['run'](N,s,H,observe)
   for path,digest in proof['new_packages'].items():assert N.sha(content/path)==digest,path
   proof.update(result='CAMP_FINISH_FRESH_EDITOR_VERIFIED',save_pid=proof['pid'],pid=os.getpid(),mode=mode);N.write(H/'saved-manifest.json',proof);r.update(result=proof['result'],map_sha256=proof['map_sha256']);N.write(out/'result.json',r);return json.dumps(r)
  if mode=='INSPECT':
   assert not s;N.clean_world();world=observe();V.C.equal(world,json.loads(gzip.decompress((H/'world-baseline.json.gz').read_bytes())),'Delivered AAA54 world');s=dict(pid=os.getpid(),before=world,after=copy.deepcopy(world),camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),selected='Original',components={},materials={},candidates={});setattr(U,KEY,s)
   for a,record in world['actors'].items():
    if not record['label'].startswith('Island02_Camp_'):continue
    actor=U.find_object(None,a)
    for c in actor.get_components_by_class(U.StaticMeshComponent):
     mesh=c.static_mesh;materials=[c.get_material(i).get_path_name() for i in range(c.get_num_materials())];sections=[]
     for i in range(mesh.get_num_sections(0)):
      d=U.ProceduralMeshLibrary.get_section_from_static_mesh(mesh,0,i);sections.append(dict(vertices=[N.xyz(x) for x in d[0]],indices=list(d[1]),uvs=[[x.x,x.y] for x in d[3]]))
     s['components'][c.get_path_name()]=dict(actor=a,label=record['label'],mesh=mesh.get_path_name(),materials=materials,slots=[str(x.material_slot_name) for x in mesh.static_materials],sections=sections)
     for path in materials:
      if path in s['materials']:continue
      mat=U.load_asset(path);sig,g=W.graph_proof(N,mat);s['materials'][path]=dict(signature=sig,graph=g)
   N.write(H/'components.json',s['components']);N.write(H/'materials.json',s['materials']);(H/'world-before.json.gz').write_bytes(gzip.compress(json.dumps(world).encode(),mtime=0));verify();r.update(result='CAMP_FINISH_INSPECTED',actors=len(world['actors']),components=len(s['components']),materials=len(s['materials']))
  else:
   assert s and s['pid']==os.getpid();verify()
   if mode=='GROUND_CHECK':
    probe=N.module('probe_journey_spawn');layout=N.config();placements=json.loads((H.with_name('arrival-camp-v001')/'placements.json').read_text());actors=[U.find_object(None,g['actor']) for g in s['components'].values()];rows=[]
    for p in placements['contacts']:
     q=N.local_world(layout,p['position']);hit=probe.hit_record(U,U.SystemLibrary.line_trace_single_by_profile(ed.get_editor_world(),q+U.Vector(0,0,300),q-U.Vector(0,0,600),U.Name('PhysicsActor'),True,actors,U.DrawDebugTrace.NONE,False));rows.append(dict(source=p,hit=hit))
    N.write(H/'ground-check.json',rows);r.update(result='CAMP_GROUND_SURVEY',samples=len(rows));verify()
   elif mode=='PREPARE':r.update(runpy.run_path(str(H/'prepare.py'))['run'](N,s,H,DEST));verify()
   elif mode=='REFINE':r.update(runpy.run_path(str(H/'refine.py'))['run'](N,s,H,DEST));verify()
   elif mode=='MOTION_START':return runpy.run_path(str(H/'motion.py'))['start'](N,s,out,run_id,observe)
   elif mode=='TIMING_START':return runpy.run_path(str(H/'perf.py'))['start'](N,s,out,run_id,observe,select,True)
   elif mode=='SCOPE_PROOF':r.update(runpy.run_path(str(H/'scope.py'))['run'](N,s,H,observe));verify()
   elif mode=='GROUND_SURFACE':
    probe=N.module('probe_journey_spawn');actors=[U.find_object(None,g['actor']) for g in s['components'].values()];path,g=next((k,v) for k,v in s['components'].items() if 'Tent' in v['label']);c=U.find_object(None,path);t=c.get_world_transform();section=g['sections'][0];points=sorted(set(tuple(p) for p,uv in zip(section['vertices'],section['uvs']) if abs(uv[0])<1e-6));rows=[]
    for p in points:
     q=t.transform_location(U.Vector(*p));hit=probe.hit_record(U,U.SystemLibrary.line_trace_single_by_profile(ed.get_editor_world(),q+U.Vector(0,0,100),q-U.Vector(0,0,100),U.Name('PhysicsActor'),True,actors,U.DrawDebugTrace.NONE,False));assert hit['blocking_hit'];gap=q.z-hit['impact_point_cm'][2];rows.append(dict(vertex_cm=p,world_cm=N.xyz(q),gap_cm=gap,hit=hit))
    N.write(H/'hem-ground-check.json',rows);r.update(result='CAMP_HEM_SURVEY',samples=len(rows),gap_min_cm=min(x['gap_cm'] for x in rows),gap_max_cm=max(x['gap_cm'] for x in rows));verify()
   elif mode=='SAVE':
    assert s['selected']=='Cloth02' and not s.get('saved');assert json.loads((H/'visual-review.json').read_text())['decision']=='retain_working_revision';runpy.run_path(str(H/'scope.py'))['run'](N,s,H,observe);file=content/'SeaplaneVR/Maps/L_IslandJourney_V1.umap';backup=H/'JourneyBeforeCampFinish.umap.rollback';assert not backup.exists();backup.write_bytes(file.read_bytes());assert N.sha(backup)==saved['map_sha256'];assert level.save_current_level();N.clean_world();proof=copy.deepcopy(saved)
    proof.update(result='CAMP_FINISH_SAVED_REOPEN_REQUIRED',pid=os.getpid(),mode=mode,map_sha256=N.sha(file),prior_map_sha256=saved['map_sha256'],camp_materials=1,camp_bindings=1,new_packages={p.relative_to(content).as_posix():N.sha(p) for p in (content/'SeaplaneVR/Islands/Island02/CampFinish_V1Trial').glob('*.uasset')});assert len(proof['new_packages'])==2;s.update(saved=True,saved_map_sha=proof['map_sha256']);verify();N.write(H/'saved-candidate.json',proof);(H/'world-candidate.json.gz').write_bytes(gzip.compress(json.dumps(observe()).encode(),mtime=0));r.update(result=proof['result'],map_sha256=proof['map_sha256'])
   elif mode in ('SELECT_CANDIDATE','SELECT_ORIGINAL'):select(mode=='SELECT_CANDIDATE');r.update(result='CAMP_CLOTH_SELECTED',selected=s['selected'])
   elif mode.startswith('VIEW_'):
    views=json.loads((N.ROOT/'scripts/game/new_island_art_views.json').read_text())['views'];views.update(camp_close=dict(position=[18,230,3.1],target=[14,234,2.4]),cloth_detail=dict(position=[16.7,232.6,2.8],target=[14.9,234,2.65]),camp_ground=dict(position=[17,230,1.8],target=[14,234,1.6]));name={'VIEW_CAMP':'camp_close','VIEW_CLOTH':'cloth_detail','VIEW_GROUND':'camp_ground','VIEW_BEACH':'beach_to_water'}[mode];p=json.loads((H.with_name('massing-v035')/'runtime-config.json').read_text());p['review_cameras_local_m']=views;r.update(N.capture_view(p,out,name));r.update(selected=s['selected'],camera=views[name])
   elif mode=='CLOSE':
    assert s['selected']=='Original' or s.get('saved');verify();N.clean_world();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);r['result']='CAMP_FINISH_CLOSED';N.write(out/'result.json',r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
   else:raise ValueError(mode)
  N.write(out/'result.json',r);return json.dumps(r)
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
