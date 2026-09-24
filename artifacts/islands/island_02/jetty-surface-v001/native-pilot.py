"""Serial inspected destination jetty/camp surface authoring; production geometry frozen."""
from pathlib import Path
import json,gzip,copy,os,traceback,runpy
H=Path(__file__).parent;KEY='_island02_jetty_surface1';DEST='/Game/SeaplaneVR/Islands/Island02/JettySurface_V1Trial'
def main(N,mode,run_id):
 U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');J=N.module('new_island_jetty_native');R=N.module('probe_production_water');ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem)
 observe=lambda:O.observe(U,V);saved=json.loads((H/'baseline.json').read_text())['saved'];content=N.ROOT/'unreal/SeaplaneVR/Content';s=getattr(U,KEY,None)
 owners=[json.loads(p.read_text(encoding='utf-8-sig')) for p in (N.ROOT/'gates/mcp').glob('aaa53-jetty-surface-*/editor-process.json')];assert sum(o['pid']==os.getpid() for o in owners)==1
 if mode in ('MOTION_STATUS','MOTION_CANCEL'):
  assert s and s.get('motion',{}).get('run_id')==run_id
  if mode.endswith('CANCEL') and s['motion']['active']:s['motion']['finish']('Explicit cancellation')
  return json.dumps(s['motion']['record'])
 assert not s or not s.get('motion',{}).get('active')
 out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',pid=os.getpid(),mode=mode,whole_goal_accepted=False)
 def verify():
  N.clean_world(False);V.C.equal(observe(),s['after'],'Declared jetty surface diagnostic state only');assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1.umap')==s.get('saved_map_sha',saved['map_sha256']);assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData.uasset')==saved['built_data_sha256']
 def select(value):
  mapping=s['candidates'] if value is True or value in ('Surface01','Surface02','Surface03') else {};assert not mapping or len(mapping)==3;expected=copy.deepcopy(s['before']);changed=0
  for path,group in s['components'].items():
   c=U.find_object(None,path);row=expected['actors'][group['actor']]['components'][path]
   for i,old in enumerate(group['materials']):
    if old in s['candidates']:c.get_owner().modify();c.modify();c.set_material(i,U.load_asset(mapping.get(old,old)));changed+=1
   row['materials']=[mapping.get(x,x) for x in row['materials']]
   overrides=list(row['override_materials'])
   for i,old in enumerate(group['materials']):
    if old not in s['candidates']:continue
    while len(overrides)<=i:overrides.append(None)
    overrides[i]=mapping.get(old,old)
   row['override_materials']=overrides if mapping else list(s['before']['actors'][group['actor']]['components'][path]['override_materials'])
   c.set_editor_property('override_materials',[U.load_asset(x) if x else None for x in row['override_materials']])
  assert changed==5;s.update(after=expected,selected=('Surface03' if (H/'prepared3.json').exists() else 'Surface02' if (H/'prepared2.json').exists() else 'Surface01') if mapping else 'Original');verify()
 try:
  if mode=='LOAD_SAVED':
   assert not s;N.clean_world();proof=json.loads((H/'saved-candidate.json').read_text());assert proof['pid']!=os.getpid();world=observe();V.C.equal(world,json.loads(gzip.decompress((H/'world-candidate.json.gz').read_bytes())),'Fresh saved JettySurface02 world');s=dict(pid=os.getpid(),before=json.loads(gzip.decompress((H/'world-before.json.gz').read_bytes())),after=world,camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),components=json.loads((H/'components.json').read_text()),materials=json.loads((H/'materials.json').read_text()),physical=json.loads((H/'physical.json').read_text()),candidates=json.loads((H/'prepared3.json').read_text())['materials'],selected='Surface03',saved=True,saved_map_sha=proof['map_sha256']);setattr(U,KEY,s);verify();runpy.run_path(str(H/'scope.py'))['run'](N,s,H,observe)
   for path,digest in proof['new_packages'].items():assert N.sha(content/path)==digest,path
   proof.update(result='JETTY_SURFACE_FRESH_EDITOR_VERIFIED',save_pid=proof['pid'],pid=os.getpid(),mode=mode);N.write(H/'saved-manifest.json',proof);r.update(result=proof['result'],map_sha256=proof['map_sha256']);N.write(out/'result.json',r);return json.dumps(r)
  if mode=='INSPECT_RETRY':
   assert s and s['selected']=='Original';verify();setattr(U,KEY,None);s=None;mode='INSPECT'
  if mode=='INSPECT':
   assert not s;N.clean_world();world=observe();V.C.equal(world,json.loads(gzip.decompress((H/'world-baseline.json.gz').read_bytes())),'Exact delivered AAA52 world');s=dict(pid=os.getpid(),before=world,after=copy.deepcopy(world),camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),selected='Original',components={},materials={},candidates={});setattr(U,KEY,s)
   for a,record in world['actors'].items():
    if record['label']!='Island02_BarrelJetty' and not record['label'].startswith('Island02_Camp_'):continue
    actor=U.find_object(None,a)
    for c in actor.get_components_by_class(U.StaticMeshComponent):
     mesh=c.static_mesh;materials=[c.get_material(i).get_path_name() for i in range(c.get_num_materials())];sections=[]
     for i in range(mesh.get_num_sections(0)):
      d=U.ProceduralMeshLibrary.get_section_from_static_mesh(mesh,0,i);sections.append(dict(vertices=[N.xyz(x) for x in d[0]],indices=list(d[1]),uvs=[[x.x,x.y] for x in d[3]]))
     s['components'][c.get_path_name()]=dict(actor=a,label=record['label'],mesh=mesh.get_path_name(),materials=materials,slots=[str(x.material_slot_name) for x in mesh.static_materials],sections=sections)
     for path in materials:
      if path in s['materials']:continue
      mat=U.load_asset(path);sig,g=W.graph_proof(N,mat);s['materials'][path]=dict(signature=sig,graph=g,textures={})
      for n in E.get_material_expressions(mat):
       if not isinstance(n,(U.MaterialExpressionTextureObject,U.MaterialExpressionTextureSample)):continue
       t=n.get_editor_property('texture')
       if t:s['materials'][path]['textures'][n.get_name()]=dict(path=t.get_path_name(),source=list(t.get_editor_property('asset_import_data').extract_filenames()),size=[t.blueprint_get_size_x(),t.blueprint_get_size_y()],srgb=t.get_editor_property('srgb'),compression=str(t.get_editor_property('compression_settings')))
   a=J.owned_actors()[0];s['physical']=dict(properties={k:R.encode(a.get_editor_property(k)) for k in J.properties(J.config())},pose=J.pose_record(a,J.config()),contacts=J.contacts(ed.get_editor_world(),a));N.write(H/'physical.json',s['physical']);N.write(H/'components.json',s['components']);N.write(H/'materials.json',s['materials']);(H/'world-before.json.gz').write_bytes(gzip.compress(json.dumps(world).encode(),mtime=0));verify();r.update(result='JETTY_SURFACE_INSPECTED',actors=len(world['actors']),components=len(s['components']),materials=len(s['materials']))
  else:
   assert s and s['pid']==os.getpid()
   if mode=='RECONCILE_SELECTION':
    assert s['selected']=='Surface01';select(True);r.update(result='JETTY_SURFACE_SELECTION_RECONCILED',reason='Crate inherited wood slot now has an explicit destination override; source mesh remains exact.');N.write(out/'result.json',r);return json.dumps(r)
   verify()
   if mode=='PREPARE':r.update(runpy.run_path(str(H/'prepare.py'))['run'](N,s,H,DEST));verify()
   elif mode=='REFINE':r.update(runpy.run_path(str(H/'refine.py'))['run'](N,s,H,DEST));verify()
   elif mode=='FIX_BASIS':r.update(runpy.run_path(str(H/'fix-basis.py'))['run'](N,s,H,DEST));verify()
   elif mode=='MOTION_START':return runpy.run_path(str(H/'motion.py'))['start'](N,s,out,run_id,observe)
   elif mode=='TIMING_START':return runpy.run_path(str(H/'perf.py'))['start'](N,s,out,run_id,observe,select,True)
   elif mode=='SCOPE_PROOF':r.update(runpy.run_path(str(H/'scope.py'))['run'](N,s,H,observe));verify()
   elif mode=='SHORT_SURVEY':
    h=N.module('probe_journey_spawn');a=J.owned_actors()[0];layout=N.config();rows=[]
    for y in (213,218.5,220,223,225,228,230.65,231.5,234,237):
     for x in (-8,-4,-.72,0,.72,4,8):
      q=N.local_world(layout,[x,y,0]);hit=h.hit_record(U,U.SystemLibrary.line_trace_single_by_profile(ed.get_editor_world(),q+U.Vector(0,0,300),q-U.Vector(0,0,3000),U.Name('PhysicsActor'),True,[a],U.DrawDebugTrace.NONE,False));rows.append(dict(local_m=[x,y],hit=hit))
    N.write(H/'short-jetty-depth-survey.json',rows);verify();r.update(result='SHORT_JETTY_DEPTH_SURVEY',samples=len(rows))
   elif mode=='SAVE':
    assert s['selected']=='Surface03' and not s.get('saved');assert json.loads((H/'visual-review.json').read_text())['decision']=='retain_working_revision';runpy.run_path(str(H/'scope.py'))['run'](N,s,H,observe);file=content/'SeaplaneVR/Maps/L_IslandJourney_V1.umap';backup=H/'JourneyBeforeJettySurface.umap.rollback';assert not backup.exists();backup.write_bytes(file.read_bytes());assert N.sha(backup)==saved['map_sha256'];assert level.save_current_level();N.clean_world();proof=copy.deepcopy(saved)
    for key in ('save_pid','near_leaf_materials','near_leaf_bindings'):proof.pop(key,None)
    proof.update(result='JETTY_SURFACE_SAVED_REOPEN_REQUIRED',pid=os.getpid(),mode=mode,map_sha256=N.sha(file),prior_map_sha256=saved['map_sha256'],jetty_materials=3,jetty_material_bindings=5,new_packages={p.relative_to(content).as_posix():N.sha(p) for p in (content/'SeaplaneVR/Islands/Island02/JettySurface_V1Trial').glob('*.uasset')});assert len(proof['new_packages'])==10;s.update(saved=True,saved_map_sha=proof['map_sha256']);verify();N.write(H/'saved-candidate.json',proof);(H/'world-candidate.json.gz').write_bytes(gzip.compress(json.dumps(observe()).encode(),mtime=0));r.update(result=proof['result'],map_sha256=proof['map_sha256'])
   elif mode in ('SELECT_CANDIDATE','SELECT_ORIGINAL'):select(mode=='SELECT_CANDIDATE');r.update(result='JETTY_SURFACE_SELECTED',selected=s['selected'],bindings=5)
   elif mode.startswith('VIEW_'):
    views=json.loads((N.ROOT/'scripts/game/new_island_art_views.json').read_text())['views'];views.update(barrel_detail=dict(position=[2.6,219.2,.95],target=[.72,218.52,.08]),jetty_close=dict(position=[4,219,1.55],target=[0,220,.15]),jetty_deck=dict(position=[.7,211,2.1],target=[0,222,.45]),camp_close=dict(position=[18,237,3.1],target=[14,234,2.4]));name={'VIEW_BARREL':'barrel_detail','VIEW_JETTY':'jetty_close','VIEW_DECK':'jetty_deck','VIEW_CAMP':'camp_close','VIEW_FLOAT':'jetty_float_height','VIEW_BEACH':'beach_to_water'}[mode];p=json.loads((H.with_name('massing-v035')/'runtime-config.json').read_text());p['review_cameras_local_m']=views;r.update(N.capture_view(p,out,name));r.update(selected=s['selected'],camera=views[name])
   elif mode=='CLOSE':
    assert s['selected']=='Original' or s.get('saved');verify();N.clean_world();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);r['result']='JETTY_SURFACE_CLOSED';N.write(out/'result.json',r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
   else:raise ValueError(mode)
  N.write(out/'result.json',r);return json.dumps(r)
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
