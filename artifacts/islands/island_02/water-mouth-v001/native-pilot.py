"""Independent submerged entrance apron trial via serial official Unreal MCP."""
from pathlib import Path
import json,gzip,copy,os,traceback,array,runpy
H=Path(__file__).parent;KEY='_island02_water_mouth1';DEST='/Game/SeaplaneVR/Islands/Island02/BedApron_V1Trial';NAME='SM_Island02_EntranceApron01'
def main(N,mode,run_id):
 U=N.U;V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');W=N.module('new_island_water_native');E=U.MaterialEditingLibrary
 ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);actors=U.get_editor_subsystem(U.EditorActorSubsystem);sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem)
 observe=lambda:O.observe(U,V);s=getattr(U,KEY,None);proof=json.loads((H/'baseline.json').read_text())['saved'];source=json.loads((H/'source-manifest.json').read_text());content=N.ROOT/'unreal/SeaplaneVR/Content';p=json.loads((H.with_name('massing-v035')/'runtime-config.json').read_text())
 assert sum(json.loads(x.read_text(encoding='utf-8-sig'))['pid']==os.getpid() for x in (N.ROOT/'gates/mcp').glob('aaa62-water-mouth-native-*/editor-process.json'))==1
 if mode in ('MOTION_STATUS','MOTION_CANCEL'):
  assert s and s['motion']['run_id']==run_id
  if mode.endswith('CANCEL') and s['motion']['active']:s['motion']['finish']('Explicit cancellation')
  return json.dumps(s['motion']['record'])
 assert not s or not s.get('motion',{}).get('active')
 out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',pid=os.getpid(),mode=mode,whole_goal_accepted=False)
 def verify():
  N.clean_world(False);V.C.equal(observe(),s['after'],'Declared apron trial only');assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1.umap')==proof['map_sha256'];assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData.uasset')==proof['built_data_sha256'];assert W.graph_proof(N,U.load_asset(proof['parent']))[0]==proof['signature']
 def select_water(name):
  path=proof['material'] if name=='Baseline' else json.loads((H/'water-manifest.json').read_text())['candidates'][name]['material'];c=U.find_object(None,s['water']);c.get_owner().modify();c.modify();c.set_material(0,U.load_asset(path));row=s['after']['actors'][c.get_owner().get_path_name()]['components'][s['water']]
  for k in ('materials','override_materials'):row[k]=[path]
  verify();s['water_selected']=name;return path
 try:
  if mode=='INSPECT':
   assert not s;N.clean_world();world=observe();V.C.equal(world,json.loads(gzip.decompress((H/'world-baseline.json.gz').read_bytes())),'Delivered AAA58 world')
   terrain=next((ak,ck) for ak,a in world['actors'].items() if a['label']=='Island02_Continuous69_Diagnostic' for ck,c in a['components'].items() if c.get('mesh'));c=U.find_object(None,terrain[1]);water=U.find_object(None,W.recipe()['component']);assert water.get_material(0).get_path_name()==proof['material']
   s=dict(pid=os.getpid(),before=world,after=copy.deepcopy(world),camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),terrain=terrain[1],material=c.static_mesh.get_material(3).get_path_name(),selected='Original',water=water.get_path_name());setattr(U,KEY,s);verify();r.update(result='ENTRANCE_APRON_NATIVE_INSPECTED',terrain=terrain,material=s['material'],actors=len(world['actors']));N.write(H/'native-inspection.json',r)
  else:
   assert s and s['pid']==os.getpid();verify()
   if mode.startswith('CONTROL_'):
    r.update(runpy.run_path(str(H/'controls.py'))['prepare'](N,s,out,mode.removeprefix('CONTROL_')));verify()
   elif mode=='IMPORT':
    assert not U.EditorAssetLibrary.does_asset_exist(DEST+'/'+NAME);assert N.sha(Path(source['fbx']))==source['fbx_sha256'];I=N.module('import_s21');I.FBX=source['fbx'];I.DEST=DEST;override,pipeline=I.get_fbx_pipeline();N.write(out/'pipeline.json',pipeline);I.import_fbx(override);mesh=U.load_asset(DEST+'/'+NAME);assert mesh and mesh.get_num_sections(0)==1
    old=U.find_object(None,s['terrain']).static_mesh;sub.set_lod_build_settings(mesh,0,sub.get_lod_build_settings(old,0))
    for key in ('collision_trace_flag','double_sided_geometry'):mesh.get_editor_property('body_setup').set_editor_property(key,old.get_editor_property('body_setup').get_editor_property(key))
    mesh.set_material(0,U.load_asset(s['material']));U.EditorAssetLibrary.set_metadata_tag(mesh,'SeaplaneVR.SourceFbxSha256',source['fbx_sha256']);assert U.EditorAssetLibrary.save_loaded_asset(mesh,False)
    values=U.ProceduralMeshLibrary.get_section_from_static_mesh(mesh,0,0);files={}
    for label,typ,items in [('positions','f',(q for v in values[0] for q in (v.x,v.y,v.z))),('normals','f',(q for v in values[2] for q in (v.x,v.y,v.z))),('uv','f',(q for v in values[3] for q in (v.x,v.y))),('indices','I',values[1])]:
     path=out/(label+'.bin');data=array.array(typ,items)
     with path.open('wb') as stream:data.tofile(stream)
     files[label]=dict(path=str(path),sha256=N.sha(path))
    r.update(result='ENTRANCE_APRON_IMPORTED_UNASSIGNED',mesh=mesh.get_path_name(),triangles=mesh.get_num_triangles(0),files=files,material=s['material']);N.write(H/'native-import.json',r);verify()
   elif mode=='APPLY':
    assert s['selected']=='Original';assert json.loads((H/'native-fidelity.json').read_text())['result']=='APRON_NATIVE_FIDELITY_PASS';mesh=U.load_asset(DEST+'/'+NAME)
    a=actors.spawn_actor_from_class(U.StaticMeshActor,N.local_world(p,[0,0,0]),U.Rotator(pitch=0,yaw=p['world_transform']['yaw_deg'],roll=0));a.set_actor_label('Island02_EntranceApron01_TRIAL');a.set_folder_path(U.Name('SeaplaneVR/Island02/UnderwaterShelf'));c=a.static_mesh_component;c.set_static_mesh(mesh);c.set_collision_profile_name(U.Name('BlockAll'));c.set_editor_property('cast_shadow',False)
    s['apron']=a.get_path_name();world=observe();original=copy.deepcopy(world);original['actors'].pop(s['apron']);V.C.equal(original,s['before'],'Every existing actor exact');s.update(after=world,selected='Apron01');verify();r.update(result='ENTRANCE_APRON_APPLIED_UNSAVED',actor=s['apron'],existing_actors_exact=593)
   elif mode.startswith('MOTION_'):
    key=mode.removeprefix('MOTION_').lower();s['review_config']=json.loads((H/'motion-configs.json').read_text())[key];s['review_name']=key;return runpy.run_path(str(H/'motion.py'))['start'](N,s,out,run_id,observe)
   elif mode=='COLLISION':
    assert s.get('apron');P=N.module('probe_journey_spawn');apron=U.find_object(None,s['apron']);ignored=[a for a in actors.get_all_level_actors() if a!=apron];rows=[]
    for row in json.loads((H/'collision-samples.json').read_text()):
     x,y,z=row;start=N.local_world(p,[x,y,.2]);end=N.local_world(p,[x,y,-60]);hit=P.hit_record(U,U.SystemLibrary.line_trace_single_by_profile(ed.get_editor_world(),start,end,U.Name('PhysicsActor'),True,ignored,U.DrawDebugTrace.NONE,False));assert hit['blocking_hit'];error=abs(hit['impact_point_cm'][2]-z*100);assert error<.15,(row,hit,error)
     scene=P.hit_record(U,U.SystemLibrary.line_trace_single_by_profile(ed.get_editor_world(),start,end,U.Name('PhysicsActor'),True,[],U.DrawDebugTrace.NONE,False));assert scene['blocking_hit'] and scene['impact_point_cm'][2]<-600
     rows.append(dict(source=row,apron=hit,scene=scene,error_cm=error))
    r.update(result='APRON_NATIVE_COLLISION_PASS',samples=len(rows),maximum_error_cm=max(x['error_cm'] for x in rows),minimum_route_depth_m=min(-x['scene']['impact_point_cm'][2]/100 for x in rows),scope='Complex vertical traces along centre and +/-5m lanes; not played taxi or complete aircraft swept-volume validation.');N.write(H/'collision-proof.json',dict(**r,rows=rows));verify()
   elif mode=='PREPARE_WATER':r.update(runpy.run_path(str(H/'water.py'))['prepare'](N,s,out));verify()
   elif mode=='REFINE_WATER':r.update(runpy.run_path(str(H/'water.py'))['refine'](N,s,out));verify()
   elif mode=='REFINE_WATER08':r.update(runpy.run_path(str(H/'water.py'))['refine'](N,s,out,'Grazing08','.30,.45'));verify()
   elif mode.startswith('WATER_'):
    r.update(result='APRON_WATER_SELECTED',material=select_water(mode.removeprefix('WATER_')))
   elif mode=='TIMING_START':return runpy.run_path(str(H/'perf.py'))['start'](N,s,out,run_id,observe,select_water,True)
   elif mode=='VIEW_HOME':r.update(W.home_view(N,out));r['selected']=s.get('water_selected','Baseline')
   elif mode.startswith('VIEW_'):
    name=mode.removeprefix('VIEW_').lower();p['review_cameras_local_m']=dict(shore=dict(position=[12,236,4],target=[10,222,-1]),shallows=dict(position=[8,215,3],target=[0,201,-1]),inner=dict(position=[0,108,2.6],target=[0,237,3.2]),overhead=dict(position=[0,175,95],target=[0,175,0]),mouth=dict(position=[0,70,2.6],target=[0,-180,10]),exit=dict(position=[0,104,2.6],target=[0,-180,10]),exit_far=dict(position=[0,145,2.6],target=[0,-180,10]),arch=dict(position=[0,-28,2.6],target=[0,115,7]),aerial=dict(position=[0,345,125],target=[0,165,20]),bed=dict(position=[0,92,-2],target=[0,10,-15]));r.update(N.capture_view(p,out,name));r['selected']=s.get('water_selected','Baseline')
   elif mode=='RESTORE':
    assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);s.update(after=copy.deepcopy(s['before']),selected='Original');s.pop('apron',None);verify();N.clean_world();r['result']='ENTRANCE_APRON_ORIGINAL_RESTORED'
   elif mode=='VERIFY_ASSETS':
    assert s['selected']=='Original';N.clean_world();mesh=U.load_asset(DEST+'/'+NAME);assert mesh and mesh.get_num_triangles(0)==source['triangles'];assert mesh.get_material(0).get_path_name()==s['material'];assert U.EditorAssetLibrary.get_metadata_tag(mesh,'SeaplaneVR.SourceFbxSha256')==source['fbx_sha256'];records=json.loads((H/'water-manifest.json').read_text())
    for row in records['candidates'].values():
     mat=U.load_asset(row['parent']);mi=U.load_asset(row['material']);assert mi.get_editor_property('parent')==mat;sig,g=W.graph_proof(N,mat);assert sig==row['signature'];V.C.equal(g,row['graph'],'Saved trial graph exact')
    packages={f.relative_to(content).as_posix():N.sha(f) for f in (content/'SeaplaneVR/Islands/Island02/WaterMouth_V1Trial').glob('*.uasset')};r.update(result='APRON_TRIAL_ASSETS_VERIFIED_UNASSIGNED',candidates=len(records['candidates']),packages=packages,source_sha256=source['source_sha256']);N.write(H/('assets-verified-'+str(os.getpid())+'.json'),r);verify()
   elif mode=='CLOSE':
    assert s['selected']=='Original';N.clean_world();verify();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);r['result']='ENTRANCE_APRON_NATIVE_CLOSED';N.write(out/'result.json',r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
   else:raise ValueError(mode)
  N.write(out/'result.json',r);return json.dumps(r)
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
