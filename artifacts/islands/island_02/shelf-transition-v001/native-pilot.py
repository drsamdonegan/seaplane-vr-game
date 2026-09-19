"""Inspect the saved shoreline and isolate the shelf seam without changing production assets."""
from pathlib import Path
import json,gzip,copy,os,traceback,array,gc,runpy
H=Path(__file__).parent;P=H.with_name('shore-integration-v001');KEY='_island02_shelf_transition1'

def main(N,mode,run_id):
 U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');R=N.module('probe_production_water');ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);observe=lambda:O.observe(U,V);record=json.loads((P/'saved-manifest.json').read_text());content=N.ROOT/'unreal/SeaplaneVR/Content';s=getattr(U,KEY,None)
 if mode in ('MOTION_STATUS','MOTION_CANCEL'):
  assert s and s.get('motion',{}).get('run_id')==run_id
  if mode.endswith('CANCEL') and s['motion']['active']:s['motion']['finish']('Explicit cancellation')
  return json.dumps(s['motion']['record'])
 assert not s or not s.get('motion',{}).get('active')
 out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',mode=mode,pid=os.getpid(),whole_goal_accepted=False)
 def verify():
  assert s and s['pid']==os.getpid();N.clean_world(False);V.C.equal(observe(),s['after'],'Only declared local shelf diagnostic');assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1.umap')==s.get('saved_map_sha',record['map_sha256']);assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData.uasset')==record['built_data_sha256']
 try:
  if mode=='INSPECT':
   assert not s;N.clean_world();world=observe();V.C.equal(world,json.loads(gzip.decompress((P/'world-candidate.json.gz').read_bytes())),'Saved StoneDepth01 world');groups=json.loads((P/'groups.json').read_text());group=next(x for x in groups if x['mesh'].endswith('SM_Island02_BeachFoot02.SM_Island02_BeachFoot02'));c=U.find_object(None,group['component']);mesh=c.static_mesh
   s=dict(pid=os.getpid(),before=world,after=copy.deepcopy(world),camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),group=group,materials={},selected='Original');setattr(U,KEY,s)
   for src in group['materials']:
    if src in s['materials']:continue
    obj=U.load_asset(src);instance=isinstance(obj,U.MaterialInstanceConstant);mat=obj.get_editor_property('parent') if instance else obj;sig,g=W.graph_proof(N,mat);s['materials'][src]=dict(parent=mat.get_path_name(),instance=instance,signature=sig,graph=g)
   N.write(H/'materials.json',s['materials']);N.write(H/'group.json',group);(H/'world-before.json.gz').write_bytes(gzip.compress(json.dumps(world).encode(),mtime=0))
   r.update(result='SHELF_TRANSITION_INSPECTED',group=group,mesh_lod0_total_triangles=mesh.get_num_triangles(0),sections=[dict(index=i,role=str(x.material_slot_name)) for i,x in enumerate(mesh.get_editor_property('static_materials'))],transform=R.encode(c.get_world_transform()),view_mode=str(U.AutomationLibrary.get_editor_active_viewport_view_mode()),api={key:getattr(U.AutomationLibrary,key).__doc__ for key in dir(U.AutomationLibrary) if 'viewport' in key or 'view_mode' in key},debug_api=U.SystemLibrary.draw_debug_line.__doc__);N.write(H/'inspection.json',r);verify()
  elif mode=='LOAD_SAVED':
   assert not s;N.clean_world();proof=json.loads((H/'saved-candidate.json').read_text());world=observe();V.C.equal(world,json.loads(gzip.decompress((H/'world-candidate.json.gz').read_bytes())),'Fresh saved shelf fairing world');s=dict(pid=os.getpid(),before=json.loads(gzip.decompress((H/'world-before.json.gz').read_bytes())),after=world,camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),group=json.loads((H/'group.json').read_text()),reefs=json.loads((H/'reef-groups.json').read_text()),selected='Fairing01',saved=True,saved_map_sha=proof['map_sha256']);setattr(U,KEY,s);verify()
   for path,digest in proof['new_packages'].items():assert N.sha(content/path)==digest,path
   r.update(runpy.run_path(str(H/'scope-proof.py'))['verify'](N,s,H));r.update(proof,result='SHELF_FAIRING_FRESH_EDITOR_VERIFIED',pid=os.getpid(),save_pid=proof['pid']);N.write(H/'saved-manifest.json',r)
  elif mode=='RECOVER_OVERRIDE':
   assert s and s['selected']=='SlopeTest01';actual=observe();group=s['group'];row=actual['actors'][group['actor']]['components'][group['component']];expected=s['after']['actors'][group['actor']]['components'][group['component']];assert row['override_materials'][2]==group['materials'][2] and expected['override_materials'][2] is None;row['override_materials'][2]=None;V.C.equal(actual,s['after'],'Only accidental explicit default-material override differs');c=U.find_object(None,group['component']);c.set_editor_property('override_materials',[U.load_asset(x) if x else None for x in expected['override_materials']]);verify();r.update(result='SHELF_DEFAULT_OVERRIDE_RESTORED',scope='Recovered slot2 from explicit identical material to its original inherited null binding; no disk map save')
  elif mode=='RECOVER_RESTORE':
   assert s and s['selected']=='Fairing01';actual=observe();maximum=0.
   for group in s['reefs']:
    row=actual['actors'][group['actor']]['components'][group['component']];base=s['before']['actors'][group['actor']]['components'][group['component']]
    for a,b in zip(row['instance_local_transforms'],base['instance_local_transforms']):maximum=max(maximum,max(abs(x-y) for x,y in zip(a,b)))
    assert maximum<1e-10
    for key in ('instance_local_transforms','instance_transforms_sha256'):row[key]=base[key]
   V.C.equal(actual,s['before'],'Only numeric instance decomposition roundoff after restore');assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);N.clean_world();V.C.equal(observe(),s['before'],'Exact original restored from saved map');s.update(after=copy.deepcopy(s['before']),selected='Original');verify();r.update(result='SHELF_ORIGINAL_EXACTLY_RELOADED',maximum_roundoff=maximum,reason='Restoring transforms through getter/setter decomposed rotation/scale at floating point precision; reload avoids cumulative changes')
  else:
   verify()
   if mode=='MOTION_START':return runpy.run_path(str(H/'motion.py'))['start'](N,s,out,run_id,observe)
   elif mode=='SCOPE_PROOF':r.update(runpy.run_path(str(H/'scope-proof.py'))['verify'](N,s,H))
   elif mode=='SAVE':
    assert s['selected']=='Fairing01' and not s.get('saved');assert json.loads((H/'visual-review.json').read_text())['decision']=='retain_working_revision';assert json.loads((H/'collision-proof.json').read_text())['result']=='SHELF_FAIRING1_COLLISION_PASS';r.update(runpy.run_path(str(H/'scope-proof.py'))['verify'](N,s,H));mapfile=content/'SeaplaneVR/Maps/L_IslandJourney_V1.umap';backup=H/'JourneyBeforeShelfFairing.umap.rollback';assert not backup.exists();backup.write_bytes(mapfile.read_bytes());assert N.sha(backup)==record['map_sha256'];assert level.save_current_level();N.clean_world();source=json.loads((H/'source-manifest.json').read_text());folder=content/'SeaplaneVR/Islands/Island02/ShelfTransition_V1Trial';names=['SM_Island02_ShelfFairing01','T_ShelfFairing01_Bathymetry','M_ShelfFairing01_Water','MI_ShelfFairing01_Water'];proof=dict(result='SHELF_FAIRING_SAVED_REOPEN_REQUIRED',pid=os.getpid(),map=N.MAP,map_sha256=N.sha(mapfile),prior_map_sha256=record['map_sha256'],built_data_sha256=record['built_data_sha256'],source_sha256=source['sha256'],source_file=source['source'],tree_source_sha256=record['tree_source_sha256'],actors=593,plants=1162,pebbles=1855,reef_stones=599,new_packages={(folder/(name+'.uasset')).relative_to(content).as_posix():N.sha(folder/(name+'.uasset')) for name in names});s.update(saved=True,saved_map_sha=proof['map_sha256']);verify();N.write(H/'saved-candidate.json',proof);(H/'world-candidate.json.gz').write_bytes(gzip.compress(json.dumps(observe()).encode(),mtime=0));r.update(proof)
   elif mode=='COLLISION_PROOF':
    r.update(runpy.run_path(str(H/'collision-proof.py'))['run'](N,s,H,observe));verify()
   elif mode in ('INSPECT_FAIRING','IMPORT_FAIRING','DUMP_CANDIDATE','DUMP_COLORS','PREPARE_WATER','APPLY_FAIRING','RESTORE_FAIRING'):
    r.update(runpy.run_path(str(H/'candidate-native.py'))['run'](N,s,H,mode,out,observe,verify))
   elif mode.startswith('DUMP_'):
    section=int(mode.removeprefix('DUMP_'));assert section in (0,1,3,4);mesh=U.load_asset(s['group']['mesh']);values=U.ProceduralMeshLibrary.get_section_from_static_mesh(mesh,0,section);files={}
    for label,typ,items in [('positions','f',(v for p in values[0] for v in (p.x,p.y,p.z))),('normals','f',(v for p in values[2] for v in (p.x,p.y,p.z))),('uv','f',(v for p in values[3] for v in (p.x,p.y))),('indices','I',values[1])]:
     path=out/(label+'.bin');payload=array.array(typ,items)
     with path.open('wb') as stream:payload.tofile(stream)
     files[label]=dict(path=str(path),sha256=N.sha(path),bytes=path.stat().st_size);del payload
    r.update(result='SHELF_RENDER_SECTION_DUMPED',mesh=mesh.get_path_name(),section=section,role=str(mesh.get_editor_property('static_materials')[section].material_slot_name),vertices=len(values[0]),triangles=len(values[1])//3,files=files);N.write(H/('section'+str(section)+'.json'),r);del values;gc.collect();verify()
   elif mode=='PREPARE':
    s.setdefault('variants',{});r.update(runpy.run_path(str(H/'prepare.py'))['run'](N,s,H,'/Game/SeaplaneVR/Islands/Island02/ShelfTransition_V1Trial'));verify()
   elif mode.startswith('SELECT_'):
    name=mode.removeprefix('SELECT_');mapping={} if name=='Original' else s['variants'][name];expected=copy.deepcopy(s['before']);group=s['group'];c=U.find_object(None,group['component']);c.get_owner().modify();c.modify()
    base=s['before']['actors'][group['actor']]['components'][group['component']];row=expected['actors'][group['actor']]['components'][group['component']]
    c.set_editor_property('override_materials',[U.load_asset(mapping.get(x,x)) if x else None for x in base['override_materials']])
    for key in ('materials','override_materials'):row[key]=[mapping.get(x,x) for x in base[key]]
    s.update(after=expected,selected=name);verify();r.update(result='SHELF_DIAGNOSTIC_SELECTED',selected=name)
   elif mode in ('DEBUG_EDGES','DEBUG_CREASES'):
    p=json.loads((H.with_name('massing-v035')/'runtime-config.json').read_text());edges=json.loads((H/('debug-edges.json' if mode=='DEBUG_EDGES' else 'debug-creases.json')).read_text());assert len(edges)<1500
    for row in edges:U.SystemLibrary.draw_debug_line(ed.get_editor_world(),N.local_world(p,row['points'][0]),N.local_world(p,row['points'][1]),U.LinearColor(*row['color']),duration=120,thickness=1.5)
    r.update(result='SHELF_BOUNDARIES_DRAWN',edges=len(edges),scope='Transient diagnostic lines,120second lifetime, no asset or actor changes');verify()
   elif mode=='CLEAR_EDGES':
    U.SystemLibrary.flush_persistent_debug_lines(ed.get_editor_world());r.update(result='SHELF_BOUNDARIES_CLEARED');verify()
   elif mode in ('DIAG_UNLIT','RESTORE_VIEW_MODE'):
    if mode=='DIAG_UNLIT':
     assert 'view_mode_before' not in s;s['view_mode_before']=U.AutomationLibrary.get_editor_active_viewport_view_mode();U.AutomationLibrary.set_editor_active_viewport_view_mode(U.ViewModeIndex.VMI_UNLIT)
    else:U.AutomationLibrary.set_editor_active_viewport_view_mode(s.pop('view_mode_before'))
    r.update(result='SHELF_DIAGNOSTIC_VIEW_MODE',view_mode=str(U.AutomationLibrary.get_editor_active_viewport_view_mode()));verify()
   elif mode in ('VIEW_REEF','VIEW_BROAD','VIEW_BEACH'):
    p=json.loads((H.with_name('massing-v035')/'runtime-config.json').read_text());p['review_cameras_local_m']={'reef_close':dict(position=[30,208,3.2],target=[37,217,-1]),'reef_broad':dict(position=[-4,181,14],target=[30,217,-1]),'beach_detail':dict(position=[7,225,3.4],target=[-23,234,2])};name={'VIEW_REEF':'reef_close','VIEW_BROAD':'reef_broad','VIEW_BEACH':'beach_detail'}[mode];r.update(N.capture_view(p,out,name))
   elif mode=='CLOSE':
    assert (s['selected']=='Original' or s.get('saved')) and 'view_mode_before' not in s;verify();U.SystemLibrary.flush_persistent_debug_lines(ed.get_editor_world());assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);N.clean_world();V.C.equal(observe(),s['after'],'Saved world after reload');ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);r.update(result='SHELF_TRANSITION_CLOSED');N.write(out/'result.json',r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
   else:raise ValueError(mode)
  N.write(out/'result.json',r);return json.dumps(r)
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
