"""Serial arrival scene integration; preserve every parent actor except jetty materials."""
from pathlib import Path
import json,gzip,os,traceback,copy,math,runpy
H=Path(__file__).parent;P=H.with_name('ground-dressing-v001');B=Path('D:/SeaplaneVR-Authoring/new-island/art-native')
DEST='/Game/SeaplaneVR/Islands/Island02/ArrivalCamp_V1Trial';MAP=DEST+'/L_Island02ArrivalCamp01';KEY='_island02_arrival_camp1';PREFIX='Island02_Camp_'
def main(N,mode,run_id):
 U=N.U;E=U.MaterialEditingLibrary;V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');J=N.module('new_island_jetty_native');ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);sub=U.get_editor_subsystem(U.EditorActorSubsystem);observe=lambda:O.observe(U,V);prior=json.loads((P/'study-manifest.json').read_text());s=getattr(U,KEY,None);canonical=N.MAP;content=N.ROOT/'unreal/SeaplaneVR/Content'
 if mode in ('MOTION_STATUS','PERF_STATUS','MOTION_CANCEL'):
  assert s and s.get('motion',{}).get('run_id')==run_id
  if mode=='MOTION_CANCEL' and s['motion']['active']:s['motion']['finish']('Explicit cancellation')
  return json.dumps(s['motion']['record'])
 assert not s or not s.get('motion',{}).get('active'),'Editor review callback still active'
 out=B/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',mode=mode,pid=os.getpid(),whole_goal_accepted=False)
 def clean():
  assert not level.is_in_play_in_editor() and not U.EditorLoadingAndSavingUtils.get_dirty_content_packages()
  dirty={x.get_path_name() for x in U.EditorLoadingAndSavingUtils.get_dirty_map_packages()};assert dirty<=({s['active_map']} if s and s.get('applied') else set()),dirty
 def verify():
  assert s and s['pid']==os.getpid() and ed.get_editor_world().get_outermost().get_path_name()==s['active_map'];V.C.equal(observe(),s['after'],'Current arrival world');clean()
 def normalize(w):return json.loads(json.dumps(w).replace(MAP,prior['map']).replace('.L_Island02ArrivalCamp01:','.L_Island02GroundDressing01:'))
 def original_only(w):
  w=copy.deepcopy(w);w['actors']={k:a for k,a in w['actors'].items() if not a['label'].startswith(PREFIX)}
  # Restore only the explicitly inspected jetty component material array fields.
  for k,a in w['actors'].items():
   if a['label']=='Island02_BarrelJetty':
    for ck,c in a['components'].items():
     for field in ['materials','override_materials']:
      if field in c:c[field]=s['before']['actors'][k]['components'][ck][field]
  return w
 def packages():return {p.relative_to(content).as_posix():N.sha(p) for p in (content/DEST[6:]).rglob('*') if p.suffix in ('.umap','.uasset')}
 def jetty():
  actors=J.owned_actors();assert len(actors)==1;a=actors[0];R=N.module('probe_production_water');props={k:R.encode(a.get_editor_property(k)) for k in J.properties(J.config())};return dict(properties=props,pose=J.pose_record(a,J.config()),contacts=J.contacts(ed.get_editor_world(),a))
 try:
  if mode=='SAVE_PENDING':
   assert s and not s['applied'];V.C.equal(observe(),s['before'],'Unplaced import world unchanged');analysis=json.loads((H/'import-geometry-analysis.json').read_text());pending=json.loads((H/'pending-import.json').read_text());assert len(pending)==1
   for path,row in pending.items():
    mesh=U.load_asset(path);proof=analysis[mesh.get_name()];assert mesh.get_num_triangles(0)==proof['native_triangles']==proof['meaningful_triangles'] and proof['max_vertex_error_cm']<.005 and proof['max_source_vertex_omission_cm']<.005;assert N.sha(H/(mesh.get_name()+'.fbx'))==proof['source_fbx_sha256'];assert U.EditorAssetLibrary.save_loaded_asset(mesh,False)
   clean();r.update(result='ARRIVAL_CAMP_VERIFIED_NONDEGENERATE_IMPORT_SAVED')
  elif mode=='INSPECT_PENDING':
   assert s and not s['applied'];V.C.equal(observe(),s['before'],'World unchanged during import');assets={}
   for path in U.EditorAssetLibrary.list_assets(DEST,True,False):
    a=U.load_asset(path)
    if isinstance(a,U.StaticMesh):
     vertices=[];sections=[]
     for i in range(a.get_num_sections(0)):
      data=U.ProceduralMeshLibrary.get_section_from_static_mesh(a,0,i);vertices.extend([[v.x,v.y,v.z] for v in data[0]]);sections.append(dict(vertices=[[v.x,v.y,v.z] for v in data[0]],indices=list(data[1])))
     assets[path]=dict(triangles=a.get_num_triangles(0),vertices=vertices,sections=sections)
   r.update(result='ARRIVAL_CAMP_PENDING_INSPECTED',dirty=[a.get_path_name() for a in U.EditorLoadingAndSavingUtils.get_dirty_content_packages()],meshes={k:dict(triangles=v['triangles'],vertices=len(v['vertices'])) for k,v in assets.items()});N.write(H/'pending-import.json',assets)
  elif mode=='OPEN':
   N.clean_world();assert not s;before=observe()
   for k,d in prior['retained_packages'].items():assert N.sha(content/k)==d,k
   assert U.EditorLoadingAndSavingUtils.load_map(prior['map']);after=observe();V.C.equal(after,json.loads(gzip.decompress((P/'study-world.json.gz').read_bytes())),'Saved GroundDressing01 exact')
   s=dict(pid=os.getpid(),canonical=before,before=after,after=after,active_map=prior['map'],applied=False);setattr(U,KEY,s);verify();s['jetty']=jetty();r.update(result='ARRIVAL_CAMP_PARENT_OPENED',actors=len(after['actors']))
  else:
   verify();N.MAP=s['active_map']
   if mode=='INSPECT':
    facts=J.inspect(ed.get_editor_world(),J.config());facts['physical']=s['jetty'];facts['source']=json.loads((H/'source-manifest.json').read_text());facts['jetty_observation']={k:a for k,a in s['before']['actors'].items() if a['label']=='Island02_BarrelJetty'};N.write(H/'native-inspection.json',facts);r.update(result='ARRIVAL_CAMP_JETTY_INSPECTED')
   elif mode=='MATERIALS':
    assert (H/'native-inspection.json').exists() and not U.EditorAssetLibrary.list_assets(DEST,True,False)
    made=runpy.run_path(str(H/'materials.py'))['create'](N,DEST);N.write(H/'material-proof.json',dict(materials={k:v.get_path_name() for k,v in made.items()},shader_errors=[],projection='Component local; follows anchored jetty transforms'));r.update(result='ARRIVAL_CAMP_MATERIALS_PREPARED',materials=len(made))
   elif mode=='REFINE':
    assert s['applied'];changes=runpy.run_path(str(H/'materials.py'))['refine'](N,DEST);V.C.equal(observe(),s['after'],'Surface refinement preserves complete world');N.write(H/'material-refinement.json',changes);r.update(result='ARRIVAL_CAMP_SURFACES_REFINED')
   elif mode=='IMPORT':
    source=json.loads((H/'source-manifest.json').read_text());assert N.sha(H/'placements.json')==source['placements_sha256'];p=json.loads((H/'placements.json').read_text());I=N.module('import_navigation_runtime');I.common.DEST=DEST;I.common.enable_interchange_fbx();sm=U.get_editor_subsystem(U.StaticMeshEditorSubsystem);facts={}
    for name,expected in p['meshes'].items():
     f=H/(name+'.fbx');assert N.sha(f)==source['exports'][f.name];analysis=json.loads((H/'import-geometry-analysis.json').read_text())[name];assert analysis['source_fbx_sha256']==N.sha(f)
     if U.EditorAssetLibrary.does_asset_exist(DEST+'/'+name):
      mesh=U.load_asset(DEST+'/'+name);pending=json.loads((H/'pending-import.json').read_text());assert mesh.get_path_name() in pending and analysis['native_triangles']==analysis['meaningful_triangles']
     else:
      override,settings=I.pipeline(f);task=U.AssetImportTask();task.filename,task.destination_path,task.automated,task.save,task.options=str(f),DEST,True,False,override;U.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task]);U.InterchangeManager.get_interchange_manager_scripted().wait_until_all_tasks_done(False);assert len(task.imported_object_paths)==1;mesh=U.load_asset(task.imported_object_paths[0]);assert mesh.get_name()==name
     roles=[]
     for i,slot in enumerate(mesh.get_editor_property('static_materials')):
      role=str(slot.get_editor_property('material_slot_name')).removeprefix('CoveCamp_');assert role in expected['roles'];roles.append(role);mat=U.load_asset(DEST+'/M_CoveArrival_'+role);assert mat;mesh.set_material(i,mat);sm.enable_section_collision(mesh,True,0,i)
     assert set(roles)==set(expected['roles']);body=mesh.get_editor_property('body_setup');body.set_editor_property('collision_trace_flag',U.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE);body.set_editor_property('double_sided_geometry',True);bb=mesh.get_bounding_box();bounds=[[bb.min.x,bb.min.y,bb.min.z],[bb.max.x,bb.max.y,bb.max.z]];assert max(abs(x-y) for a,b in zip(bounds,expected['bounds_cm']) for x,y in zip(a,b))<.02,(name,bounds,expected['bounds_cm']);assert mesh.get_num_triangles(0)==analysis['meaningful_triangles'];assert U.EditorAssetLibrary.save_loaded_asset(mesh,False);facts[name]=dict(path=mesh.get_path_name(),triangles=mesh.get_num_triangles(0),bounds_cm=bounds,material_roles=roles,collision='ComplexAsSimple')
    N.write(H/'import-proof.json',facts);r.update(result='ARRIVAL_CAMP_THREE_MESHES_IMPORTED',triangles=sum(a['triangles'] for a in facts.values()))
   elif mode=='APPLY':
    assert not s['applied'];config=json.loads((H.with_name('massing-v035')/'runtime-config.json').read_text());p=json.loads((H/'placements.json').read_text());a=J.owned_actors()[0]
    for c in a.get_components_by_class(U.StaticMeshComponent):
     for i,slot in enumerate(c.static_mesh.get_editor_property('static_materials')):
      role=str(slot.get_editor_property('material_slot_name')).removeprefix('Island02Jetty_');mat=U.load_asset(DEST+'/M_CoveArrival_'+role);assert mat;c.set_material(i,mat)
    for name,row in p['meshes'].items():
     actor=sub.spawn_actor_from_class(U.StaticMeshActor,N.local_world(config,row['position_m']),U.Rotator(pitch=0,yaw=config['world_transform']['yaw_deg'],roll=0));actor.set_actor_label(PREFIX+name);actor.set_folder_path(U.Name('SeaplaneVR/Island02/ArrivalCamp'));actor.set_editor_property('tags',[U.Name('island02:arrival-camp-v001')]);c=actor.static_mesh_component;c.set_static_mesh(U.load_asset(DEST+'/'+name));c.set_collision_profile_name('BlockAll');c.set_editor_property('mobility',U.ComponentMobility.STATIC)
    after=observe();s.update(after=after,applied=True);V.C.equal(original_only(after),s['before'],'All parent actors exact except jetty materials');V.C.equal(jetty(),s['jetty'],'Jetty physics and contacts exact');r.update(result='ARRIVAL_CAMP_AND_JETTY_APPLIED',actors=len(after['actors']))
   elif mode in ('PERF_START','MOTION_START'):
    assert s['applied'];return runpy.run_path(str(H/('perf.py' if mode=='PERF_START' else 'motion.py')))['start'](N,s,out,run_id,observe)
   elif mode.startswith('VIEW_'):
    config=json.loads((H.with_name('massing-v035')/'runtime-config.json').read_text());views=json.loads((N.ROOT/'scripts/game/new_island_art_views.json').read_text())['views'];views.update(json.loads((H.with_name('cliff-cage-v063')/'native-config.json').read_text())['camera_overrides']);views.update(camp_close=dict(position=[10,228,3.2],target=[14,234,2.7]),camp_arrival=dict(position=[-9,215,2.8],target=[9,236,4]),jetty_close=dict(position=[4,219,1.55],target=[0,220,.15]),jetty_deck=dict(position=[.7,211,2.1],target=[0,222,.45]),beach_detail=dict(position=[7,225,3.4],target=[-23,234,2.0]));name={'VIEW_CAMP':'camp_close','VIEW_ARRIVAL':'camp_arrival','VIEW_JETTY':'jetty_close','VIEW_DECK':'jetty_deck','VIEW_WHOLE':'whole_island','VIEW_SAND':'beach_detail','VIEW_ARCH':'arch_passage'}[mode];config['review_cameras_local_m']=views;r.update(N.capture_view(config,out,name));r['view_definition']=views[name]
   elif mode=='SAVE':
    assert s['applied'] and not U.EditorAssetLibrary.does_asset_exist(MAP);assert json.loads((H/'visual-review.json').read_text())['decision']=='retain_working_revision';assert U.EditorLoadingAndSavingUtils.save_map(ed.get_editor_world(),MAP);assert U.EditorLoadingAndSavingUtils.load_map(MAP);after=observe();V.C.equal(normalize(after),s['after'],'Saved reopened full arrival world exact');V.C.equal(original_only(normalize(after)),s['before'],'All parent actors preserved except material bindings');s.update(active_map=MAP,after=after);physical=jetty();physical=json.loads(json.dumps(physical).replace(MAP,prior['map']).replace('.L_Island02ArrivalCamp01:','.L_Island02GroundDressing01:'));V.C.equal(physical,s['jetty'],'Saved jetty physics and contact exact');pkgs=packages();record=dict(result='ARRIVAL_CAMP_SAVED_REOPENED',map=MAP,map_sha256=pkgs[MAP[6:]+'.umap'],prior_map=prior['map'],retained_packages=pkgs,source_sha256=json.loads((H/'source-manifest.json').read_text())['sha256'],actors=len(after['actors']),production_promoted=False,whole_goal_accepted=False);(H/'study-world.json.gz').write_bytes(gzip.compress(json.dumps(after).encode()));N.write(H/'study-manifest.json',record);r.update(record)
   elif mode=='RESTORE':
    assert U.EditorLoadingAndSavingUtils.load_map(prior['map']);V.C.equal(observe(),s['before'],'GroundDressing01 restored');s.update(active_map=prior['map'],after=s['before'],applied=False);r.update(result='ARRIVAL_CAMP_PARENT_RESTORED')
   elif mode=='CLOSE':
    assert not s['applied'];assert U.EditorLoadingAndSavingUtils.load_map(canonical);N.MAP=canonical;V.C.equal(observe(),s['canonical'],'Canonical restored');clean();setattr(U,KEY,None);r.update(result='ARRIVAL_CAMP_SESSION_CLOSED')
   else:raise ValueError(mode)
  N.write(out/'result.json',r);return json.dumps(r)
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
 finally:N.MAP=canonical
