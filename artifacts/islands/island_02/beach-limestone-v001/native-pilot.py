"""Read-only beach inspection and bounded successor limestone review through Unreal MCP."""
from pathlib import Path
import json,gzip,re,os,copy,traceback,runpy
H=Path(__file__).parent;P=H.with_name('beach-light-delivery-v001');KEY='_island02_beach_limestone1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def norm(w):return json.loads(re.sub(r'0x[0-9A-Fa-f]+','ADDR',json.dumps(w)))
def main(N,mode,run_id):
 U=N.U;E=U.MaterialEditingLibrary;V=N.module('make_navigation_scene');W=N.module('new_island_water_native');O=N.module('assign_production_cockpit');R=N.module('probe_production_water');observe=lambda:norm(O.observe(U,V));ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);s=getattr(U,KEY,None)
 if mode in ('MOTION_STATUS','MOTION_CANCEL'):
  assert s and s.get('motion',{}).get('run_id')==run_id
  if mode=='MOTION_CANCEL' and s['motion']['active']:s['motion']['finish']('Explicit cancellation')
  return json.dumps(s['motion']['record'])
 assert not s or not s.get('motion',{}).get('active')
 out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',mode=mode,pid=os.getpid(),whole_goal_accepted=False)
 def verify():
  N.clean_world(False);V.C.equal(observe(),s['after'],'Exact625actor beach baseline');assert N.sha(N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap')==read(P/'production-manifest.json')['map_sha256'];assert not U.EditorLoadingAndSavingUtils.get_dirty_content_packages()
 def select(enabled,revision=2,contact=False):
  imports={x['variant']:x['mesh'] for x in read(H/('import02-proof.json' if revision==2 else 'import-proof.json'))['meshes']};expected=copy.deepcopy(s['before']);count=0
  for g in s['groups']:
   if not g['label'].startswith('Island02_Dressing_pebble_'):continue
   c=U.find_object(None,g['component']);path=imports[g['label'][-1]] if enabled else g['mesh']
   if c.static_mesh.get_path_name()!=path:assert c.set_static_mesh(U.load_asset(path))
   expected['actors'][g['actor']]['components'][g['component']]['mesh']=path;count+=c.get_instance_count();assert c.get_collision_enabled()==U.CollisionEnabled.NO_COLLISION
  assert count==1855
  if (H/'contact-candidate.json').exists():
   actor=next(k for k,a in expected['actors'].items() if a['label']=='Island02_Continuous69_Diagnostic');cp=next(k for k,c in expected['actors'][actor]['components'].items() if c.get('mesh'));c=U.find_object(None,cp)
   for i in (1,3):
    path=read(H/'contact-candidate.json')['material'] if enabled and contact else s['before']['actors'][actor]['components'][cp]['materials'][i];c.set_material(i,U.load_asset(path))
    for key in ('materials','override_materials'):expected['actors'][actor]['components'][cp][key][i]=path
  s.update(after=expected,selected=enabled,candidate_revision=revision if enabled else 0,contact_selected=enabled and contact);verify()
 def select_pair(enabled):select(enabled,2,True)
 try:
  if mode=='OPEN':
   assert not s;N.clean_world();w=observe();V.C.equal(w,norm(json.loads(gzip.decompress((P/'production-world.json.gz').read_bytes()))),'Current saved625actor world');s=dict(pid=os.getpid(),before=w,after=copy.deepcopy(w),camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),groups=[],materials={});setattr(U,KEY,s)
   for actor,a in w['actors'].items():
    if not a['label'].startswith(('Island02_Dressing_pebble_','Island02_BeachGrass_','Island02_BeachTalus')):continue
    for path,c in a['components'].items():
     if not c.get('mesh'):continue
     s['groups'].append(dict(actor=actor,component=path,label=a['label'],mesh=c['mesh'],materials=c['materials'],instances=c.get('instance_count')))
     for src in c['materials']:
      if src in s['materials']:continue
      asset=U.load_asset(src);mi=isinstance(asset,U.MaterialInstanceConstant);mat=asset.get_editor_property('parent') if mi else asset;sig,graph=W.graph_proof(N,mat);params={}
      if mi:
       for kind in ('scalar','vector','texture'):params[kind]={str(n):R.encode(getattr(E,'get_material_instance_'+kind+'_parameter_value')(asset,n)) for n in getattr(E,'get_'+kind+'_parameter_names')(asset)}
      s['materials'][src]=dict(parent=mat.get_path_name(),signature=sig,graph=graph,parameters=params)
   assert len([g for g in s['groups'] if g['label'].startswith('Island02_Dressing_pebble_')])==4
   N.write(H/'groups.json',s['groups']);N.write(H/'materials.json',s['materials']);(H/'world-before.json.gz').write_bytes(gzip.compress(json.dumps(w).encode(),mtime=0));r.update(result='BEACH_LIMESTONE_CURRENT_INSPECTED',groups=len(s['groups']),materials=len(s['materials']));N.write(H/'inspection.json',r)
  elif mode=='FINISH_GROUND_DIAGNOSTIC':
   V.C.equal(observe(),s['after'],'World unchanged by unassigned material diagnostic');path='/Game/SeaplaneVR/Islands/Island02/BeachLimestone_V2Trial/MI_NoContactDiagnostic';mi=U.load_asset(path);src=read(H/'ground-materials.json')['1']['material'];original=U.load_asset(src);assert float(E.get_material_instance_scalar_parameter_value(mi,'BeachContactAO'))==0;assert float(E.get_material_instance_scalar_parameter_value(original,'BeachContactAO'))==read(out.parent/'aaa100-ground-partial-1/result.json')['source_contact_value'];assert [p.get_path_name() for p in U.EditorLoadingAndSavingUtils.get_dirty_content_packages()]==[path];assert U.EditorAssetLibrary.save_loaded_asset(mi,False)
   N.write(H/'ground-diagnostic.json',dict(material=mi.get_path_name(),source=src,original_contact_ao=float(E.get_material_instance_scalar_parameter_value(original,'BeachContactAO')),diagnostic_contact_ao=0,scope='Diagnostic only; never promote no-contact-shading ground. Setter returned false but native readback verified the applied0 value before save.'));r.update(result='GROUND_CONTACT_DIAGNOSTIC_SAVED')
  elif mode=='INSPECT_PARTIAL_GROUND':
   V.C.equal(observe(),s['after'],'World exact after partial diagnostic');mi=U.load_asset('/Game/SeaplaneVR/Islands/Island02/BeachLimestone_V2Trial/MI_NoContactDiagnostic');original=U.load_asset(read(H/'ground-materials.json')['1']['material']);r.update(result='PARTIAL_GROUND_INSPECTED',scalar_names=[str(n) for n in E.get_scalar_parameter_names(original)],source_contact_value=float(E.get_material_instance_scalar_parameter_value(original,'BeachContactAO')),copy_contact_value=float(E.get_material_instance_scalar_parameter_value(mi,'BeachContactAO')),setter_doc=E.set_material_instance_scalar_parameter_value.__doc__,dirty=[p.get_path_name() for p in U.EditorLoadingAndSavingUtils.get_dirty_content_packages()]);N.write(out/'result.json',r);return json.dumps(r)
  else:
   assert s and s['pid']==os.getpid();verify()
   if mode=='IMPORT':r.update(runpy.run_path(str(H/'import.py'))['run'](N,H,'/Game/SeaplaneVR/Islands/Island02/BeachLimestone_V1Trial'))
   elif mode=='IMPORT_SCANNED':r.update(runpy.run_path(str(H/'import-scan.py'))['run'](N,H,'/Game/SeaplaneVR/Islands/Island02/BeachLimestone_V2Trial'))
   elif mode in ('SELECT_CANDIDATE','SELECT_SCANNED','SELECT_ORIGINAL'):
    select(mode!='SELECT_ORIGINAL',2 if mode=='SELECT_SCANNED' else 1);r.update(result='BEACH_LIMESTONE_PREVIEW_SELECTED',candidate_revision=s['candidate_revision'])
   elif mode=='INSPECT_GROUND':
    world=observe();a=next(a for a in world['actors'].values() if a['label']=='Island02_Continuous69_Diagnostic');c=next(c for c in a['components'].values() if c.get('mesh'));rows={}
    for index in (1,3):
     src=c['materials'][index];mi=U.load_asset(src);mat=mi.get_editor_property('parent') if isinstance(mi,U.MaterialInstanceConstant) else mi;sig,graph=W.graph_proof(N,mat);rows[str(index)]=dict(material=src,parent=mat.get_path_name(),signature=sig,graph=graph)
    N.write(H/'ground-materials.json',rows);r.update(result='CURRENT_GROUND_CONTACT_INSPECTED',materials=[v['material'] for v in rows.values()])
   elif mode=='PREPARE_GROUND_DIAGNOSTIC':
    src=read(H/'ground-materials.json')['1']['material'];mi=U.load_asset(src);dest='/Game/SeaplaneVR/Islands/Island02/BeachLimestone_V2Trial/MI_NoContactDiagnostic';assert not U.EditorAssetLibrary.does_asset_exist(dest);copy_mi=U.EditorAssetLibrary.duplicate_asset(src,dest);assert copy_mi
    before=float(E.get_material_instance_scalar_parameter_value(mi,'BeachContactAO'));E.set_material_instance_scalar_parameter_value(copy_mi,'BeachContactAO',0);assert float(E.get_material_instance_scalar_parameter_value(copy_mi,'BeachContactAO'))==0;assert U.EditorAssetLibrary.save_loaded_asset(copy_mi,False)
    assert float(E.get_material_instance_scalar_parameter_value(copy_mi,'BeachContactAO'))==0;assert float(E.get_material_instance_scalar_parameter_value(mi,'BeachContactAO'))==before
    N.write(H/'ground-diagnostic.json',dict(material=copy_mi.get_path_name(),source=src,original_contact_ao=before,diagnostic_contact_ao=0,scope='Diagnostic only; never promote a no-contact-shading ground material.'))
    r.update(result='GROUND_CONTACT_DIAGNOSTIC_SAVED')
   elif mode in ('GROUND_NO_AO','GROUND_RESTORE'):
    expected=copy.deepcopy(s['after']);actor=next(k for k,a in expected['actors'].items() if a['label']=='Island02_Continuous69_Diagnostic');cp=next(k for k,c in expected['actors'][actor]['components'].items() if c.get('mesh'));c=U.find_object(None,cp)
    for i in (1,3):
     path=read(H/'ground-diagnostic.json')['material'] if mode=='GROUND_NO_AO' else s['before']['actors'][actor]['components'][cp]['materials'][i];c.set_material(i,U.load_asset(path))
     for key in ('materials','override_materials'):expected['actors'][actor]['components'][cp][key][i]=path
    s['after']=expected;s['ground_diagnostic']=mode=='GROUND_NO_AO';r.update(result='GROUND_DIAGNOSTIC_SELECTED',diagnostic=s['ground_diagnostic'])
   elif mode=='VERIFY_CANDIDATE':
    runpy.run_path(str(H/'verify-native.py'))['run'](N,H);record=read(H/'contact-candidate.json');assert W.graph_proof(N,U.load_asset(record['parent']))[0]==record['signature']
    for row in record['packages']:assert N.sha(N.ROOT/row['path'])==row['sha256']
    for asset in (record['parent'],record['material']):E.get_statistics(U.load_asset(asset))
    r.update(result='SCANNED_BEACH_CANDIDATE_VERIFIED',meshes=4,material_graph=record['signature']);N.write(H/('asset-verification-'+str(os.getpid())+'.json'),r)
   elif mode=='PREPARE_CONTACT':r.update(runpy.run_path(str(H/'prepare-contact.py'))['prepare'](N))
   elif mode=='SELECT_COMBINED':
    select_pair(True);r.update(result='SCANNED_GEOMETRY_AND_CONTACT_SELECTED')
   elif mode=='TIMING_START':return runpy.run_path(str(H/'perf.py'))['start'](N,s,out,run_id,observe,select_pair,True)
   elif mode=='MOTION_START_WATERLINE':
    s['motion_kind']='waterline';return runpy.run_path(str(H/'motion.py'))['start'](N,s,out,run_id,observe)
   elif mode.startswith('VIEW_'):
    name=mode.removeprefix('VIEW_').lower();p=read(H.with_name('massing-v035')/'runtime-config.json');p['review_cameras_local_m']=read(H/'views.json');r.update(N.capture_view(p,out,name));r['candidate_revision']=s.get('candidate_revision',0)
   elif mode=='CLOSE':
    if s.get('selected'):
     assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);s.update(after=copy.deepcopy(s['before']),selected=False)
    verify();N.clean_world();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);r['result']='BEACH_LIMESTONE_INSPECTION_CLOSED';N.write(out/'result.json',r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
   else:raise ValueError(mode)
  verify();N.write(out/'result.json',r);return json.dumps(r)
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
