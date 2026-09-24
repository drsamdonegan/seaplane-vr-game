"""Serial native inspection of interior-water contributors, always restore previews."""
from pathlib import Path
import os,json,gzip,copy,traceback,runpy
H=Path(__file__).parent;KEY='_island02_lagoon_volume1';DEST='/Game/SeaplaneVR/Islands/Island02/LagoonVolume_V1Trial'
def main(N,mode,run_id):
 U=N.U;W=N.module('new_island_water_native');V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);s=getattr(U,KEY,None);proof=json.loads((H/'baseline.json').read_text())['saved'];content=N.ROOT/'unreal/SeaplaneVR/Content';owners=[json.loads(p.read_text(encoding='utf-8-sig')) for p in (N.ROOT/'gates/mcp').glob('aaa45-lagoon-volume-*/editor-process.json')];assert sum(o['pid']==os.getpid() for o in owners)==1
 if mode in ('MOTION_STATUS','MOTION_CANCEL'):
  assert s and s.get('motion',{}).get('run_id')==run_id
  if mode.endswith('_CANCEL') and s['motion']['active']:s['motion']['finish']('Explicit cancellation')
  return json.dumps(s['motion']['record'])
 assert not s or not s.get('motion',{}).get('active')
 out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',pid=os.getpid(),mode=mode,whole_goal_accepted=False)
 def verify():
  N.clean_world(False);V.C.equal(O.observe(U,V),s['after'],'Only declared water visibility/material preview');assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1.umap')==s.get('saved_map_sha',proof['map_sha256']);assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData.uasset')==proof['built_data_sha256'];assert W.graph_proof(N,U.load_asset(s['parent']))[0]==proof['signature']
 def select(enabled):
  assert s['selected'] in ('Original','BedBounce01');g=json.loads((H/'bed-inspection.json').read_text())['groups'];p=json.loads((H/'bounce-prepared.json').read_text());expected=copy.deepcopy(s['before'])
  for row in g:
   c=U.find_object(None,row['component']);path=p['materials'][row['material']] if enabled else row['material'];mi=U.load_asset(path)
   if c.get_material(row['slot'])!=mi:c.get_owner().modify();c.modify();c.set_material(row['slot'],mi)
   record=expected['actors'][row['actor']]['components'][row['component']]
   for key in ('materials','override_materials'):record[key][row['slot']]=path
  s.update(after=expected,selected='BedBounce01' if enabled else 'Original');verify()
 try:
  if mode=='INSPECT':
   assert not s;N.clean_world();world=O.observe(U,V);V.C.equal(world,json.loads(gzip.decompress((H/'world-baseline.json.gz').read_bytes())),'Current saved AAA44 world');c=U.load_object(None,W.recipe()['component']);mi=c.get_material(0);assert mi.get_path_name()==proof['material'];parent=mi.get_editor_property('parent');sig,graph=W.graph_proof(N,parent);s=dict(pid=os.getpid(),before=world,after=copy.deepcopy(world),component=c.get_path_name(),material=mi.get_path_name(),parent=parent.get_path_name(),selected='Original',camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view());setattr(U,KEY,s);verify();N.write(H/'inspection.json',dict(material=s['material'],parent=s['parent'],signature=sig,graph=graph));(H/'world-before.json.gz').write_bytes(gzip.compress(json.dumps(world).encode(),mtime=0));r.update(result='LAGOON_VOLUME_INSPECTED',actors=593,material=s['material'],signature=sig)
  elif mode=='LOAD_SAVED':
   assert not s;N.clean_world();saved=json.loads((H/'saved-candidate.json').read_text());assert saved['pid']!=os.getpid();world=O.observe(U,V);before=json.loads(gzip.decompress((H/'world-before.json.gz').read_bytes()));V.C.equal(world,json.loads(gzip.decompress((H/'world-candidate.json.gz').read_bytes())),'Exact saved BedBounce01 world');initial=json.loads((H/'inspection.json').read_text());c=U.load_object(None,W.recipe()['component']);assert c.get_material(0).get_path_name()==initial['material'];check=runpy.run_path(str(H/'bed-bounce.py'))['verify'](N,H);N.write(out/'reopened-material-proof.json',check)
   for path,digest in saved['new_packages'].items():assert N.sha(content/path)==digest,path
   s=dict(pid=os.getpid(),before=before,after=world,component=c.get_path_name(),material=initial['material'],parent=initial['parent'],selected='BedBounce01',saved=True,saved_map_sha=saved['map_sha256'],camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view());setattr(U,KEY,s);select(True);r.update(saved,result='LAGOON_VOLUME_FRESH_EDITOR_VERIFIED',pid=os.getpid(),save_pid=saved['pid'],mode=mode);N.write(H/'saved-manifest.json',r)
  else:
   assert s and s['pid']==os.getpid();verify()
   if mode in ('HIDE_WATER','RESTORE_WATER'):
    assert s['selected'] in ('Original','SeabedOnly');c=U.find_object(None,s['component']);visible=mode=='RESTORE_WATER';c.get_owner().modify();c.modify();c.set_visibility(visible,False);expected=copy.deepcopy(s['before']);row=expected['actors'][c.get_owner().get_path_name()]['components'][c.get_path_name()];row['visible']=visible;row['observable_render_eligible']=visible;s.update(after=expected,selected='Original' if visible else 'SeabedOnly');verify();r.update(result='WATER_VISIBILITY_PREVIEW',visible=visible)
   elif mode=='INSPECT_BED':
    assert s['selected']=='Original';actor=next(a for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors() if a.get_actor_label()=='Island02_Continuous69_Diagnostic');c=actor.static_mesh_component;groups=[];materials={};E=U.MaterialEditingLibrary;R=N.module('probe_production_water')
    for slot in (1,3,4):
     mi=c.get_material(slot);path=mi.get_path_name();assert '/BeachOcclusion_V1Trial/' in path;groups.append(dict(actor=actor.get_path_name(),component=c.get_path_name(),slot=slot,material=path))
     if path not in materials:
      parent=mi.get_editor_property('parent');sig,g=W.graph_proof(N,parent);assert g['outputs']['MP_EMISSIVE_COLOR']['node'] is None;params={kind:{str(n):R.encode(getattr(E,'get_material_instance_'+kind+'_parameter_value')(mi,n)) for n in getattr(E,'get_'+kind+'_parameter_names')(mi)} for kind in ('scalar','vector','texture')};materials[path]=dict(parent=parent.get_path_name(),signature=sig,graph=g,parameters=params)
    assert len(materials)==2;N.write(H/'bed-inspection.json',dict(groups=groups,materials=materials));r.update(result='BED_MATERIALS_INSPECTED',bindings=3,parents=2)
   elif mode=='PREPARE_BOUNCE':r.update(runpy.run_path(str(H/'bed-bounce.py'))['prepare'](N,H,DEST));verify()
   elif mode in ('SELECT_BOUNCE','SELECT_ORIGINAL'):
    select(mode=='SELECT_BOUNCE');r.update(result='BED_BOUNCE_SELECTED',selected=s['selected'],bindings=3)
   elif mode=='TIMING_START':return runpy.run_path(str(H/'perf.py'))['start'](N,s,out,run_id,lambda:O.observe(U,V),select,True)
   elif mode=='MOTION_START':return runpy.run_path(str(H/'motion.py'))['start'](N,s,out,run_id,lambda:O.observe(U,V))
   elif mode.startswith('VIEW_'):
    views=json.loads((N.ROOT/'scripts/game/new_island_art_views.json').read_text())['views'];views.update(bowl_waterline=dict(position=[0,145,1.4],target=[0,238,20]),shelf_detail=dict(position=[4,217,2.2],target=[18,226,-.6]),interior_oblique=dict(position=[-24,116,68],target=[0,187,-3]));name={'VIEW_OVERHEAD':'lagoon_overhead','VIEW_BOWL':'bowl_waterline','VIEW_SHELF':'shelf_detail','VIEW_OBLIQUE':'interior_oblique','VIEW_BACK':'beach_to_water'}[mode];p=json.loads((H.with_name('massing-v035')/'runtime-config.json').read_text());p['review_cameras_local_m']=views;r.update(N.capture_view(p,out,name));r['selected']=s['selected']
   elif mode=='RESTORE':
    assert not s.get('saved');assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);s.update(after=copy.deepcopy(s['before']),selected='Original');verify();N.clean_world();r['result']='LAGOON_VOLUME_ORIGINAL_RESTORED'
   elif mode=='SAVE':
    assert s['selected']=='BedBounce01' and not s.get('saved');assert json.loads((H/'visual-review.json').read_text())['decision']=='retain_working_revision';N.write(out/'save-material-proof.json',runpy.run_path(str(H/'bed-bounce.py'))['verify'](N,H));mapfile=content/'SeaplaneVR/Maps/L_IslandJourney_V1.umap';backup=H/'JourneyBeforeLagoonVolume.umap.rollback';assert not backup.exists();backup.write_bytes(mapfile.read_bytes());assert N.sha(backup)==proof['map_sha256'];assert level.save_current_level();N.clean_world();saved={k:proof[k] for k in ('built_data_sha256','source_file','source_sha256','tree_source_sha256','tree_derivatives','grass_source_file','grass_source_sha256','actors','plants','pebbles','reef_stones','beach_grass','upper_grass','material','parent','signature')};bed=json.loads((H/'bounce-prepared.json').read_text());saved.update(result='LAGOON_VOLUME_SAVED_REOPEN_REQUIRED',pid=os.getpid(),map=N.MAP,map_sha256=N.sha(mapfile),prior_map_sha256=proof['map_sha256'],bed_materials=bed['materials'],material_bindings=3,all_other_observed_fields_exact=True,new_packages={p.relative_to(content).as_posix():N.sha(p) for p in (content/'SeaplaneVR/Islands/Island02/LagoonVolume_V1Trial').glob('*BedBounce01*.uasset')});assert len(saved['new_packages'])==4;s.update(saved=True,saved_map_sha=saved['map_sha256']);verify();N.write(H/'saved-candidate.json',saved);(H/'world-candidate.json.gz').write_bytes(gzip.compress(json.dumps(O.observe(U,V)).encode(),mtime=0));r.update(saved)
   elif mode=='CLOSE':
    assert s.get('saved') or s['selected']=='Original';N.clean_world();verify();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);r['result']='LAGOON_VOLUME_CLOSED';N.write(out/'result.json',r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
   else:raise ValueError(mode)
  N.write(out/'result.json',r);return json.dumps(r)
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
