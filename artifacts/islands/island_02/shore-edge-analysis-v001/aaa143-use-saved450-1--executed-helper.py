"""Integrate already verified bank geometry, stone contacts and matching water atlas."""
from pathlib import Path
import json,gzip,re,os,copy,traceback,runpy
H=Path(__file__).parent;P=H.with_name('canopy-distance-delivery-v001');KEY='_island02_shore_edge1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def norm(x):return json.loads(re.sub(r'0x[0-9A-Fa-f]+','ADDR',json.dumps(x)))
def main(N,mode,run_id):
 U=N.U;V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);observe=lambda:O.observe(U,V);s=getattr(U,KEY,None)
 assert read(N.ROOT/'gates/mcp/aaa143-shore-edge-native-1/editor-process.json')['pid']==os.getpid()
 if mode in ('MOTION_STATUS','MOTION_CANCEL'):
  assert s and s.get('motion',{}).get('run_id')==run_id
  if mode=='MOTION_CANCEL' and s['motion']['active']:s['motion']['finish']('Explicit cancellation')
  return json.dumps(s['motion']['record'])
 assert not s or not s.get('motion',{}).get('active')
 out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',mode=mode,pid=os.getpid(),whole_goal_accepted=False)
 def verify():
  N.clean_world(False);V.C.equal(norm(observe()),norm(s['after']),'Declared integrated changes only');assert N.sha(N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap')==(s.get('map_sha') or read((H if (H/'production-manifest.json').exists() else P)/'production-manifest.json')['map_sha256'])
 try:
  if mode=='OPEN':
   assert not s;N.clean_world();actual=observe();canonical=H if (H/'production-manifest.json').exists() else P;V.C.equal(norm(actual),norm(json.loads(gzip.decompress((canonical/'production-world.json.gz').read_bytes()))),'Current canonical625world exact');actor=next(a for a in actual['actors'].values() if a['label']=='Island02_Continuous69_Diagnostic');cp=next(k for k,c in actor['components'].items() if c.get('mesh'))
   if canonical==H:
    saved=read(H/'production-manifest.json')
    for file,digest in saved['packages'].items():assert N.sha(N.ROOT/file)==digest
    assert U.load_asset(saved['mesh']).get_num_triangles(0)==3045530
    water=read(H/'water-manifest.json');assert N.module('new_island_water_native').graph_proof(N,U.load_asset(water['parent']))[0]==water['graph_signature']
   saved=read(canonical/'production-manifest.json')
   for file,digest in read(H/'candidate-packages.json')['packages'].items():
    assert N.sha(N.ROOT/file)==digest
    assert U.load_asset('/Game/'+file.split('/Content/')[1].removesuffix('.uasset'))
   for file,digest in saved['packages'].items():assert N.sha(N.ROOT/file)==digest
   s=dict(pid=os.getpid(),before=actual,after=copy.deepcopy(actual),camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),terrain=cp,selected='Original');setattr(U,KEY,s);r.update(result='INTEGRATED_BANK_OPENED',actors=len(actual['actors']),canonical=str(canonical));N.write(H/('fresh-inspection-'+str(os.getpid())+'.json' if canonical==H else 'native-inspection.json'),r)
  else:
   assert s and s['pid']==os.getpid();verify()
   if mode in ('INSPECT_TRANSFER','APPLY','RESTORE','SCOPE_PROOF'):r.update(runpy.run_path(str(H/'candidate-native.py'))['run'](N,s,H,mode,out,observe,verify))
   elif mode=='CHECK_BERTH':r.update(runpy.run_path(str(H/'berth-native.py'))['run'](N,s,H,out))
   elif mode=='PROMOTE':raise ValueError('Native trial only; promotion requires reviewed delivery stage')
   elif mode=='PERF_START':
    seq=[0]
    def select(value):
     target='ShoreGrade01' if value else 'Original'
     if s['selected']==target:return
     seq[0]+=1;step=out/('select-'+str(seq[0]));step.mkdir();verify();runpy.run_path(str(H/'candidate-native.py'))['run'](N,s,H,'APPLY' if value else 'RESTORE',step,observe,verify)
    return runpy.run_path(str(H/'perf.py'))['start'](N,s,out,run_id,lambda:norm(observe()),select,True)
   elif mode.startswith('MOTION_START_'):
    assert s['selected']=='ShoreGrade01';s['motion_kind']=mode.removeprefix('MOTION_START_').lower();return runpy.run_path(str(H/'motion.py'))['start'](N,s,out,run_id,observe)
   elif mode=='USE_SAVED450':
    m=read(H/'depth-balance-manifest.json');W=runpy.run_path(str(H/'water-native.py'));R=N.module('probe_production_water');g=read(H/'group.json');row=s['after']['actors'][g['actor']]['components'][g['component']];c=U.find_object(None,g['component'])
    for slot,record in [(1,m['records'][0]),(3,m['records'][0]),(4,m['records'][1])]:
     mi=U.load_asset(record['candidate']);assert W['parameters'](U,R,mi)==record['after'];c.set_material(slot,mi);row['materials'][slot]=mi.get_path_name();row['override_materials'][slot]=mi.get_path_name()
    r.update(result='SAVED_DEPTH450_INSTANCES_SELECTED',scope='Same saved parameters as reviewed transient trial; map unsaved.')
   elif mode=='INSPECT_DEPTH_SAVE':
    W=runpy.run_path(str(H/'water-native.py'));R=N.module('probe_production_water');records=[]
    for name in ['MI_DepthBalance01Beach','MI_DepthBalance01Volume']:
     path='/Game/SeaplaneVR/Islands/Island02/ShoreDepthBalance_V1Trial/'+name;mi=U.load_asset(path);records.append(dict(path=path,exists=bool(mi),parameters=W['parameters'](U,R,mi) if mi else None))
    r.update(result='DEPTH_SAVE_INSPECTED',records=records,dirty=[p.get_path_name() for p in U.EditorLoadingAndSavingUtils.get_dirty_content_packages()]);N.write(H/'partial-save-inspected.json',r)
   elif mode=='SAVE_DEPTH450':r.update(runpy.run_path(str(H/'save-depth.py'))['run'](N,s,out))
   elif mode=='DEPTH450':
    assert s['selected']=='ShoreGrade01';c=U.find_object(None,s['terrain']);g=read(H/'group.json');row=s['after']['actors'][g['actor']]['components'][g['component']];s['depth_mids']=[]
    for slot in (1,3,4):
     mid=c.create_dynamic_material_instance(slot,c.get_material(slot),U.Name('ShoreEdgeDepth450_'+str(slot)));assert mid;mid.set_scalar_parameter_value('SandDeepDepth',450.0);s['depth_mids'].append(mid);row['materials'][slot]=mid.get_path_name();row['override_materials'][slot]=mid.get_path_name()
    r.update(result='TRANSIENT_DEPTH450_SELECTED',scope='Only inherited SandDeepDepth changed from850 to450cm in sediment slots1/3/4. Geometry, absorption depth and surface water retained. No asset saved.')
   elif mode=='EDGE_CAMERA':
    m=read(H.with_name('shore-grade-native-v001')/'aaa142-bank-motion-1--native-020.json');v=m['cameraLocation'];rot=m['cameraRotation'];ed.set_level_viewport_camera_info(U.Vector(v['x'],v['y'],v['z']),U.Rotator(pitch=rot['pitch'],yaw=rot['yaw'],roll=rot['roll']));level.editor_set_game_view(True);level.editor_invalidate_viewports();r.update(result='EXACT_SAVED_CAMERA_SELECTED',camera=m)
   elif mode=='HIDE_WATER':
    q=read(H/'water-inspection.json');c=U.find_object(None,q['component']);assert c.is_visible();c.set_visibility(False,False);row=s['after']['actors'][q['actor']]['components'][q['component']];row['visible']=False;row['observable_render_eligible']=False;r.update(result='WATER_HIDDEN_FOR_GEOMETRY_DIAGNOSIS',scope='Transient only; restore reloads complete saved map.')
   elif mode.startswith('VIEW_'):
    name=mode.removeprefix('VIEW_').lower();p=read(H.with_name('massing-v035')/'runtime-config.json');p['review_cameras_local_m']=read(H/'views.json');r.update(N.capture_view(p,out,name));r['selected']=s['selected']
   elif mode=='CLOSE':
    assert s['selected']=='Original';assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);verify();N.clean_world();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);r['result']='INTEGRATED_BANK_RESTORED_CLOSED';N.write(out/'result.json',r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
   else:raise ValueError(mode)
  verify();N.write(out/'result.json',r);return json.dumps(r)
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
