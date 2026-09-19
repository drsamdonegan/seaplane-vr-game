from pathlib import Path
import json,gzip,copy,os,traceback,runpy
H=Path(__file__).parent;P=H.with_name('foliage-normals-v001');KEY='_island02_shore_integration1';DEST='/Game/SeaplaneVR/Islands/Island02/ShoreIntegration_V1Trial'
def main(N,mode,run_id):
 U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');R=N.module('probe_production_water');V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);observe=lambda:O.observe(U,V);saved=json.loads((P/'saved-manifest.json').read_text());content=N.ROOT/'unreal/SeaplaneVR/Content';s=getattr(U,KEY,None)
 if mode in ('MOTION_STATUS','MOTION_CANCEL'):
  assert s and s.get('motion',{}).get('run_id')==run_id
  if mode.endswith('CANCEL') and s['motion']['active']:s['motion']['finish']('Explicit cancellation')
  return json.dumps(s['motion']['record'])
 assert not s or not s.get('motion',{}).get('active')
 out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',mode=mode,pid=os.getpid(),whole_goal_accepted=False)
 def verify():
  assert s and s['pid']==os.getpid();N.clean_world(False);V.C.equal(observe(),s['after'],'Only declared local shore material bindings');assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1.umap')==s.get('saved_map_sha',saved['map_sha256']);assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData.uasset')==saved['built_data_sha256']
 def select(name):
  assert not s.get('water_hidden');mapping={} if name=='Original' else s['variants'][name];expected=copy.deepcopy(s['before'])
  for group in s['groups']:
   c=U.find_object(None,group['component']);base=s['before']['actors'][group['actor']]['components'][group['component']];row=expected['actors'][group['actor']]['components'][group['component']]
   for slot,src in enumerate(group['materials']):
    if src in s['materials']:c.get_owner().modify();c.modify();c.set_material(slot,U.load_asset(mapping.get(src,src)))
   for key in ('materials','override_materials'):row[key]=[mapping.get(x,x) for x in base[key]]
  s.update(after=expected,selected=name)
 try:
  if mode=='LOAD_SAVED':
   assert not s;N.clean_world();proof=json.loads((H/'saved-candidate.json').read_text());world=observe();V.C.equal(world,json.loads(gzip.decompress((H/'world-candidate.json.gz').read_bytes())),'Fresh saved stone depth world');s=dict(pid=os.getpid(),before=json.loads(gzip.decompress((H/'world-before.json.gz').read_bytes())),after=world,camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),groups=json.loads((H/'groups.json').read_text()),materials=json.loads((H/'materials.json').read_text()),variants={'StoneDepth01':json.loads((H/'StoneDepth01-prepared.json').read_text())['materials']},selected='StoneDepth01',saved=True,saved_map_sha=proof['map_sha256']);setattr(U,KEY,s);verify();r.update(runpy.run_path(str(H/'scope-proof.py'))['verify'](N,s,H))
   for path,digest in proof['new_packages'].items():assert N.sha(content/path)==digest,path
   r.update(proof,result='SHORE_INTEGRATION_FRESH_EDITOR_VERIFIED',pid=os.getpid(),save_pid=proof['pid']);N.write(H/'saved-manifest.json',r)
  elif mode=='INSPECT':
   assert not s;N.clean_world();world=observe();V.C.equal(world,json.loads(gzip.decompress((P/'world-candidate.json.gz').read_bytes())),'Saved FoliageNormals01 world');s=dict(pid=os.getpid(),before=world,after=world,camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),groups=[],materials={},variants={},selected='Original');setattr(U,KEY,s)
   def wanted(src):return src and any(x in src for x in ['MI_ShoreFinish03_Pattern03','MI_BeachContactBlend01_Pattern03','M_ReefStone01'])
   for key,a in world['actors'].items():
    for path,c in a['components'].items():
     if not any(wanted(src) for src in c.get('materials',[])):continue
     s['groups'].append(dict(actor=key,component=path,label=a['label'],mesh=c.get('mesh'),count=c.get('instance_count',0),materials=c['materials']))
     for src in c['materials']:
      if src in s['materials'] or not wanted(src):continue
      obj=U.load_asset(src);instance=isinstance(obj,U.MaterialInstanceConstant);mat=obj.get_editor_property('parent') if instance else obj;sig,g=W.graph_proof(N,mat);params={}
      if instance:
       for kind in ('scalar','vector','texture'):params[kind]={str(n):R.encode(getattr(E,'get_material_instance_'+kind+'_parameter_value')(obj,n)) for n in getattr(E,'get_'+kind+'_parameter_names')(obj)}
      s['materials'][src]=dict(parent=mat.get_path_name(),instance=instance,signature=sig,graph=g,parameters=params)
   assert len(s['groups'])==5 and len(s['materials'])==3
   N.write(H/'materials.json',s['materials']);N.write(H/'groups.json',s['groups']);(H/'world-before.json.gz').write_bytes(gzip.compress(json.dumps(world).encode(),mtime=0));verify();r.update(result='SHORE_INTEGRATION_INSPECTED',groups=s['groups'],materials=[dict(material=k,nodes=len(v['graph']['nodes'])) for k,v in s['materials'].items()]);N.write(H/'inspection.json',r)
  else:
   verify()
   if mode=='MOTION_START':return runpy.run_path(str(H/'motion.py'))['start'](N,s,out,run_id,observe)
   elif mode=='SCOPE_PROOF':r.update(runpy.run_path(str(H/'scope-proof.py'))['verify'](N,s,H))
   elif mode=='SAVE':
    assert not s.get('saved') and json.loads((H/'visual-review.json').read_text())['decision']=='retain_working_revision';r.update(runpy.run_path(str(H/'scope-proof.py'))['verify'](N,s,H));mapfile=content/'SeaplaneVR/Maps/L_IslandJourney_V1.umap';backup=H/'JourneyBeforeShoreIntegration.umap.rollback';assert not backup.exists();backup.write_bytes(mapfile.read_bytes());assert N.sha(backup)==saved['map_sha256'];assert level.save_current_level();N.clean_world();proof=dict(result='SHORE_INTEGRATION_SAVED_REOPEN_REQUIRED',pid=os.getpid(),map=N.MAP,map_sha256=N.sha(mapfile),prior_map_sha256=saved['map_sha256'],built_data_sha256=saved['built_data_sha256'],source_sha256=saved['source_sha256'],source_file=saved['source_file'],tree_source_sha256=saved['tree_source_sha256'],actors=593,plants=1162,pebbles=1855,reef_stones=599,new_packages={p.relative_to(content).as_posix():N.sha(p) for p in (content/'SeaplaneVR/Islands/Island02/ShoreIntegration_V1Trial').glob('*.uasset')});s.update(saved=True,saved_map_sha=proof['map_sha256']);verify();N.write(H/'saved-candidate.json',proof);(H/'world-candidate.json.gz').write_bytes(gzip.compress(json.dumps(observe()).encode(),mtime=0));r.update(proof)
   elif mode in ('DIAG_REFRACTION_OFF','DIAG_REFRACTION_RESTORE'):
    if mode=='DIAG_REFRACTION_OFF':
     assert 'refraction_before' not in s;s['refraction_before']=U.SystemLibrary.get_console_variable_int_value('r.RefractionQuality');U.SystemLibrary.execute_console_command(ed.get_editor_world(),'r.RefractionQuality 0')
    else:
     assert 'refraction_before' in s;U.SystemLibrary.execute_console_command(ed.get_editor_world(),'r.RefractionQuality '+str(s['refraction_before']));assert U.SystemLibrary.get_console_variable_int_value('r.RefractionQuality')==s.pop('refraction_before')
    r.update(result='REFRACTION_DIAGNOSTIC_SETTING',value=U.SystemLibrary.get_console_variable_int_value('r.RefractionQuality'));verify()
   elif mode in ('DIAG_HIDE_WATER','DIAG_RESTORE_WATER'):
    c=U.find_object(None,W.recipe()['component']);a=c.get_owner().get_path_name();path=c.get_path_name()
    if mode=='DIAG_HIDE_WATER':
     assert not s.get('water_hidden');s['water_before']=copy.deepcopy(s['after']);s['water_hidden']=True;c.set_visibility(False,False);row=s['after']['actors'][a]['components'][path];row['visible']=False;row['observable_render_eligible']=False
    else:
     assert s.get('water_hidden');c.set_visibility(True,False);s['after']=s.pop('water_before');s['water_hidden']=False
    verify();r.update(result='SHORE_INTEGRATION_DIAGNOSTIC_VISIBILITY',water_hidden=s['water_hidden'])
   elif mode=='PREPARE':r.update(runpy.run_path(str(H/'prepare.py'))['run'](N,s,H,DEST));verify()
   elif mode.startswith('SELECT_'):
    select(mode.removeprefix('SELECT_'));verify();r.update(result='SHORE_INTEGRATION_SELECTED',selected=s['selected'])
   elif mode.startswith('VIEW_'):
    p=json.loads((H.with_name('massing-v035')/'runtime-config.json').read_text());views=dict(reef_close=dict(position=[30,208,3.2],target=[37,217,-1]),reef_broad=dict(position=[-4,181,14],target=[30,217,-1]),beach_detail=dict(position=[7,225,3.4],target=[-23,234,2]),shore_detail=dict(position=[16,221,1.5],target=[25,226,.6]),bowl_waterline=dict(position=[0,145,1.4],target=[0,238,20]));p['review_cameras_local_m']=views;name={'VIEW_REEF':'reef_close','VIEW_BROAD':'reef_broad','VIEW_BEACH':'beach_detail','VIEW_SHORE':'shore_detail','VIEW_BOWL':'bowl_waterline'}[mode];r.update(N.capture_view(p,out,name));r.update(selected=s['selected'],camera=views[name])
   elif mode=='CLOSE':
    assert not s.get('water_hidden') and 'refraction_before' not in s
    if s.get('saved'):N.clean_world()
    else:V.C.equal(observe(),s['before'],'Original world restored before close')
    ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);r.update(result='SHORE_INTEGRATION_CLOSED');N.write(out/'result.json',r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
   else:raise ValueError(mode)
  N.write(out/'result.json',r);return json.dumps(r)
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
