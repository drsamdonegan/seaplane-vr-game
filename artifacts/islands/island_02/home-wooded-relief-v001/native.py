"""Serial Unreal MCP: bounded unsaved terrain/woodland comparison."""
from pathlib import Path
import os,json,gzip,copy,math,runpy,traceback
H=Path(__file__).parent;KEY='_aaa227_wooded_relief'
DEST='/Game/SeaplaneVR/Islands/HomeWoodedRelief_V1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def stable(w):return runpy.run_path(str(H.with_name('two-island-art-v001')/'native.py'))['stable_world'](w)
def verify(s,w):
 expected=copy.deepcopy(s['before'])
 if s.get('applied'):
  for row in s['bindings']:expected['actors'][row['actor']]['components'][row['component']]['mesh']=s['candidate']
  for cp,row in s['instance_controls'].items():
   current=w['actors'][row['actor']]['components'][cp]
   for key in ['instance_local_transforms','instance_transforms_sha256','instance_custom_data_sha256']:
    assert current[key]==row[key];expected['actors'][row['actor']]['components'][cp][key]=row[key]
  for ap,row in s['rock_controls'].items():
   assert w['actors'][ap]==row;expected['actors'][ap]=row
 assert stable(w)==stable(expected),'Unexpected scene change'
def main(N,mode,run_id):
 try:return operate(N,mode,run_id)
 except Exception:
  r=dict(mode=mode,error=traceback.format_exc());N.write(H/(run_id+'-failure.json'),r);return json.dumps(r)
def operate(N,mode,run_id):
 U=N.U;assert os.getpid()==read(H/'editor-owner.json')['pid'];world=N.clean_world(mode=='OPEN');O=N.module('assign_production_cockpit');V=N.module('make_navigation_scene');ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);actors=U.get_editor_subsystem(U.EditorActorSubsystem);s=getattr(U,KEY,None);r=dict(mode=mode,pid=os.getpid())
 if mode=='OPEN':
  assert s is None;w=O.observe(U,V);assert stable(w)==stable(json.loads(gzip.decompress((H/'world-baseline.json.gz').read_bytes())));source=read(H/'source-manifest.json');assert N.sha(Path(source['source']))==source['sha256'];exp=read(H/'export-manifest.json');assert N.sha(Path(exp['fbx']))==exp['fbx_sha256'];bindings=[row for row in read(H/'terrain-bindings.json') if 'Clean_upper17.' in row['mesh']];assert len(bindings)==3;mesh=U.load_asset(bindings[0]['mesh']);sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem);dressing=read(H/source.get('dressing_file','dressing-proposal.json'));assert N.sha(H/source.get('dressing_file','dressing-proposal.json'))==source['dressing_proposal_sha256'];groups={};originals={}
  for row in bindings:
   c=w['actors'][row['actor']]['components'][row['component']];assert c['mesh']==row['mesh'] and c['world_transform']==row['transform'] and c['materials']==row['materials'];path='unreal/SeaplaneVR/Content/'+c['mesh'][6:].split('.')[0]+'.uasset';originals[path]=N.sha(N.ROOT/path)
  for row in dressing['rows']:
   c=U.find_object(None,row['component']);old=w['actors'][row['actor']]['components'][row['component']];assert old['instance_local_transforms'][row['index']]==row['old_transform'] and old['mesh']==row['mesh'] and old['materials']==row['materials'];cp=row['component']
   if cp not in groups:groups[cp]=dict(actor=row['actor'],component=cp,mesh=old['mesh'],materials=old['materials'],custom_floats=c.get_editor_property('num_custom_data_floats'),custom_data=list(c.get_editor_property('per_instance_sm_custom_data')))
   if row['custom_floats']==2:assert groups[cp]['custom_floats']==2 and groups[cp]['custom_data'][2*row['index']:2*row['index']+2]==row['original_custom_data']
  for row in dressing['static_rocks']:assert w['actors'][row['actor']]['transform']==row['old_transform']
  s=dict(before=w,camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),bindings=bindings,dressing=dressing,groups=groups);setattr(U,KEY,s);N.write(H/'original-assets.json',originals);N.write(H/'native-groups.json',list(groups.values()));N.write(H/'native-inspection.json',dict(result='CURRENT_GROUND_AND_DRESSING_INSPECTED',actors=len(w['actors']),bindings=bindings,triangles=[mesh.get_num_triangles(i) for i in range(mesh.get_num_lods())],sections=mesh.get_num_sections(0),screens=list(sub.get_lod_screen_sizes(mesh)),groups=len(groups),dressing_instances=len(dressing['rows']),static_rocks=len(dressing['static_rocks'])));r.update(result='CURRENT_GROUND_AND_DRESSING_INSPECTED',actors=len(w['actors']),groups=len(groups))
 elif mode=='REFRESH':
  U.SystemLibrary.execute_console_command(world,'ModelContextProtocol.RefreshTools');r['result']='REFRESHED_RECONNECT_CLIENT'
 elif mode=='IMPORT':
  verify(s,O.observe(U,V));exp=read(H/'export-manifest.json');assert not s.get('candidate') and N.sha(Path(exp['fbx']))==exp['fbx_sha256'] and not U.EditorAssetLibrary.does_asset_exist(DEST+'/'+exp['mesh']);I=N.module('import_navigation_runtime');I.common.enable_interchange_fbx();override,settings=I.pipeline(Path(exp['fbx']));N.write(H/'import-pipeline.json',settings);task=U.AssetImportTask();task.filename=exp['fbx'];task.destination_path=DEST;task.automated=True;task.save=False;task.replace_existing=False;task.options=override;U.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task]);U.InterchangeManager.get_interchange_manager_scripted().wait_until_all_tasks_done(False);assert len(task.imported_object_paths)==1;mesh=U.load_asset(task.imported_object_paths[0]);N.write(H/'partial-import.json',dict(path=mesh.get_path_name(),name=mesh.get_name(),triangles=mesh.get_num_triangles(0)));assert mesh.get_name()==exp['mesh'] and mesh.get_num_triangles(0)==exp['triangles'];sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem);old=U.load_asset(s['bindings'][0]['mesh']);sub.set_lod_build_settings(mesh,0,sub.get_lod_build_settings(old,0));mesh.set_editor_property('static_materials',old.get_editor_property('static_materials'))
  for key in ['collision_trace_flag','double_sided_geometry']:mesh.get_editor_property('body_setup').set_editor_property(key,old.get_editor_property('body_setup').get_editor_property(key))
  for i in range(mesh.get_num_sections(0)):sub.enable_section_collision(mesh,True,0,i)
  mesh.set_editor_property('lod_for_collision',old.get_editor_property('lod_for_collision'));s['candidate']=mesh.get_path_name();assert U.EditorAssetLibrary.save_loaded_asset(mesh,False);r.update(result='UNASSIGNED_GROUND_IMPORTED',candidate=s['candidate'],triangles=mesh.get_num_triangles(0));N.write(H/'import01.json',r)
 elif mode=='USE_EXISTING':
  assert not s.get('candidate');row=read(H/'import01.json');path='unreal/SeaplaneVR/Content/'+row['candidate'][6:].split('.')[0]+'.uasset';assert N.sha(N.ROOT/path)==read(H/'existing-candidate.json')['sha256'];m=U.load_asset(row['candidate']);assert m.get_num_triangles(0)==read(H/'export-manifest.json')['triangles'];s['candidate']=m.get_path_name();r.update(result='EXISTING_VERIFIED_GROUND_REUSED',candidate=s['candidate'])
 elif mode=='INSPECT_PARTIAL':
  assert not s.get('applied');after=O.observe(U,V);(H/'partial-apply-world.json.gz').write_bytes(gzip.compress(json.dumps(after).encode(),mtime=0));errors=[]
  for row in s['dressing']['rows']:
   p=after['actors'][row['actor']]['components'][row['component']]['instance_local_transforms'][row['index']];errors.append(dict(component=row['component'],index=row['index'],position_cm=math.dist(p[:3],row['new_transform'][:3]),rotation_scale_delta=max(abs(a-b) for a,b in zip(p[3:],row['old_transform'][3:])),observed=p,expected=row['new_transform']))
  N.write(H/'partial-apply-errors.json',errors);r.update(result='PARTIAL_APPLICATION_INSPECTED',maximum_position_error_cm=max(x['position_cm'] for x in errors),maximum_rotation_scale_delta=max(x['rotation_scale_delta'] for x in errors));N.write(H/(run_id+'.json'),r);return json.dumps(r)
 elif mode in ['APPLY','VERIFY_PARTIAL']:
  assert s.get('candidate') and not s.get('applied')
  if mode=='APPLY':
   verify(s,O.observe(U,V))
   for row in s['bindings']:
    c=U.find_object(None,row['component']);c.get_owner().modify();c.modify();c.set_static_mesh(U.load_asset(s['candidate']))
   for row in s['dressing']['rows']:
    c=U.find_object(None,row['component']);c.get_owner().modify();c.modify();t=c.get_instance_transform(row['index'],False);t.translation=U.Vector(*row['new_transform'][:3]);assert c.update_instance_transform(row['index'],t,False,True,True)
    for j,value in enumerate(row.get('custom_after',[])):assert c.set_custom_data_value(row['index'],j,value,True)
   for row in s['dressing']['static_rocks']:
    a=U.find_object(None,row['actor']);a.modify();a.set_actor_location(U.Vector(*row['new_transform'][:3]),False,False)
  after=O.observe(U,V);controls={};rock_controls={}
  for row in s['dressing']['rows']:
   c=after['actors'][row['actor']]['components'][row['component']];p=c['instance_local_transforms'][row['index']];assert math.dist(p[:3],row['new_transform'][:3])<.02 and max(abs(a-b) for a,b in zip(p[3:],row['old_transform'][3:]))<1e-12;controls[row['component']]=dict(actor=row['actor'],instance_local_transforms=c['instance_local_transforms'],instance_transforms_sha256=c['instance_transforms_sha256'],instance_custom_data_sha256=c['instance_custom_data_sha256'])
  for cp,row in controls.items():
   old=copy.deepcopy(s['before']['actors'][row['actor']]['components'][cp]);wanted=old['instance_local_transforms'];moving={r['index']:r for r in s['dressing']['rows'] if r['component']==cp}
   for i,p in enumerate(row['instance_local_transforms']):
    if i not in moving:assert wanted[i]==p
   c=U.find_object(None,cp);g=s['groups'][cp];expected=list(g['custom_data']);assert c.get_editor_property('num_custom_data_floats')==g['custom_floats']
   for i,m in moving.items():
    if m.get('custom_after'):expected[i*2:i*2+2]=m['custom_after']
   assert list(c.get_editor_property('per_instance_sm_custom_data'))==expected
  for row in s['dressing']['static_rocks']:
   now=after['actors'][row['actor']];old=copy.deepcopy(s['before']['actors'][row['actor']]);assert math.dist(now['transform'][:3],row['new_transform'][:3])<.02 and now['transform'][3:]==old['transform'][3:];old['transform']=now['transform']
   for key in ['world_transform','relative_transform']:
    q=now['components'][row['component']][key];p=old['components'][row['component']][key];assert q[:2]==p[:2] and q[3:]==p[3:];assert abs((q[2]-p[2])-(row['new_transform'][2]-row['old_transform'][2]))<.02;old['components'][row['component']][key]=q
   assert now==old;rock_controls[row['actor']]=now
  s.update(applied=True,instance_controls=controls,rock_controls=rock_controls);N.write(H/'preview-controls.json',dict(result='UNSAVED_WOODED_RELIEF_PREVIEW',instances=controls,rocks=rock_controls,root_fit_pending=True));r.update(result='UNSAVED_WOODED_RELIEF_PREVIEW',instances=len(s['dressing']['rows']),static_rocks=len(rock_controls))
 elif mode=='DUMP':
  verify(s,O.observe(U,V));m=U.load_asset(s['candidate']);rows=[]
  for index in range(m.get_num_sections(0)):
   q=U.ProceduralMeshLibrary.get_section_from_static_mesh(m,0,index);data=dict(section=index,vertices=[N.xyz(p) for p in q[0]],triangles=list(q[1]),normals=[N.xyz(p) for p in q[2]],uvs=[[p.x,p.y] for p in q[3]]);path=H/('native-ground02-section-%d.json.gz'%index);path.write_bytes(gzip.compress(json.dumps(data).encode(),mtime=0));rows.append(dict(section=index,file=path.name,sha256=N.sha(path),triangles=len(q[1])//3))
  N.write(H/'native-dump02.json',dict(mesh=s['candidate'],sections=rows));r.update(result='GROUND_RENDER_GEOMETRY_EXPORTED',sections=len(rows),triangles=sum(q['triangles'] for q in rows))
 elif mode=='ROOT_INPUTS':
  verify(s,O.observe(U,V));sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem);meshes={};groups=list(s['groups'].values())
  for g in groups:
   if g['mesh'] in meshes:continue
   c=U.find_object(None,g['component']);m=c.static_mesh;lods=[]
   for lod in range(m.get_num_lods()):
    sections=[]
    for j in range(m.get_num_sections(lod)):
     slot=sub.get_lod_material_slot(m,lod,j)
     if slot!=0:continue
     data=U.ProceduralMeshLibrary.get_section_from_static_mesh(m,lod,j);sections.append(dict(index=j,slot=slot,vertices=[N.xyz(v) for v in data[0]],triangles=list(data[1]),normals=[N.xyz(v) for v in data[2]],uvs=[[v.x,v.y] for v in data[3]]))
    if sections:lods.append(dict(lod=lod,sections=sections))
   name='current-root-%02d.json.gz'%len(meshes);p=H/name;p.write_bytes(gzip.compress(json.dumps(dict(mesh=g['mesh'],lods=lods)).encode(),mtime=0));mat=c.get_material(0);meshfile=N.ROOT/('unreal/SeaplaneVR/Content/'+g['mesh'][6:].split('.')[0]+'.uasset');materialfile=N.ROOT/('unreal/SeaplaneVR/Content/'+mat.get_path_name()[6:].split('.')[0]+'.uasset');meshes[g['mesh']]=dict(file=name,sha256=N.sha(p),mesh_file=str(meshfile),mesh_sha256=N.sha(meshfile),material=mat.get_path_name(),material_file=str(materialfile),material_sha256=N.sha(materialfile),max_wpo_cm=mat.get_editor_property('max_world_position_offset_displacement'))
  N.write(H/'root-inputs.json',dict(result='CURRENT_ROOT_GEOMETRY_EXPORTED',groups=groups,meshes=meshes,proposal_sha256=N.sha(H/'dressing-proposal.json')));r.update(result='CURRENT_ROOT_GEOMETRY_EXPORTED',meshes=len(meshes),groups=len(groups))
 elif mode=='LOD':
  verify(s,O.observe(U,V));mesh=U.load_asset(s['candidate']);old=U.load_asset(s['bindings'][0]['mesh']);sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem);assert mesh.get_num_lods()==1 and old.get_num_lods()==5;screens=list(sub.get_lod_screen_sizes(old));build=[sub.get_lod_build_settings(old,i) for i in range(5)];settings=[]
  N.write(H/'lod-before.json',dict(screens=screens,build=[x.export_text() for x in build],triangles=[old.get_num_triangles(i) for i in range(5)]))
  for fraction,screen in zip([1,.4,.15,.05,.015],screens):
   q=U.StaticMeshReductionSettings();q.percent_triangles=fraction;q.screen_size=screen;settings.append(q)
  opts=U.StaticMeshReductionOptions();opts.reduction_settings=settings;opts.auto_compute_lod_screen_size=False;assert sub.set_lods(mesh,opts)==5
  for i in range(5):
   if sub.get_lod_build_settings(mesh,i).export_text()!=build[i].export_text():sub.set_lod_build_settings(mesh,i,build[i])
  assert sub.set_lod_screen_sizes(mesh,screens);assert U.EditorAssetLibrary.save_loaded_asset(mesh,False);r.update(result='FIVE_WOODED_RELIEF_LODS_SAVED',triangles=[mesh.get_num_triangles(i) for i in range(5)],screens=list(sub.get_lod_screen_sizes(mesh)));N.write(H/'lod-build.json',r)
 elif mode=='CONTACTS':
  assert s.get('applied');verify(s,O.observe(U,V));Q=N.module('probe_journey_spawn');rays=read(H/'contact-rays.json');hits=[];allactors=list(actors.get_all_level_actors())
  for row in s['bindings']:
   if not row['label'].startswith('NavRuntime_COL'):continue
   ignored=[a for a in allactors if a.get_path_name()!=row['actor']]
   for ray in rays['rows']:
    p=ray['expected_cm'];hit=Q.hit_record(U,U.SystemLibrary.line_trace_single_by_profile(world,U.Vector(p[0],p[1],15000),U.Vector(p[0],p[1],1000),U.Name('BlockAll'),True,ignored,U.DrawDebugTrace.NONE,False));assert hit['blocking_hit'] and hit['actor']==row['actor'],(ray,hit);error=math.dist(hit['impact_point_cm'],p);assert error<.2,(ray,error)
    if 'soil_point_cm' in ray:assert ray['soil_point_cm'][2]-hit['impact_point_cm'][2]<-2.7
    hits.append(error)
  for p,d in read(H/'root-inputs.json')['meshes'].items():
   assert N.sha(Path(d['mesh_file']))==d['mesh_sha256'] and N.sha(Path(d['material_file']))==d['material_sha256'],p
  r.update(result='WOODED_RELIEF_STATIC_CONTACTS_PASS',rays=len(hits),maximum_error_cm=max(hits),roots=rays['root_count'],all_root_chart_samples=rays['all_root_chart_samples'],flight_tests=False);N.write(H/'contacts-final.json',r);s['qualified']=True
 elif mode=='SAVE':
  assert s.get('applied') and s.get('qualified') and not s.get('saved');proof=read(H/'visual-review.json');assert proof['reviewed'] and proof['native_accepted_for_delivery'];assert read(H/'native-fidelity.json')['result']=='WOODED_RELIEF_RENDER_SOURCE_FIDELITY_PASS';source=read(H/'source-manifest.json');assert N.sha(Path(source['source']))==source['sha256'] and N.sha(H/source['dressing_file'])==source['dressing_proposal_sha256'];mesh=U.load_asset(s['candidate']);assert mesh.get_num_lods()==5
  before=O.observe(U,V);verify(s,before);assert U.EditorAssetLibrary.save_loaded_asset(mesh,False);assert U.EditorLoadingAndSavingUtils.save_map(world,N.MAP) and U.EditorLoadingAndSavingUtils.load_map(N.MAP);after=O.observe(U,V);assert stable(before)==stable(after);N.clean_world();s.update(saved=True,after=after);(H/'world-after.json.gz').write_bytes(gzip.compress(json.dumps(after).encode(),mtime=0));path='unreal/SeaplaneVR/Content/'+s['candidate'][6:].split('.')[0]+'.uasset'
  for p,d in read(H/'original-assets.json').items():assert N.sha(N.ROOT/p)==d,p
  r.update(result='WOODED_RELIEF_SAVED_REOPENED',map_sha256=N.sha(N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap'),packages={path:N.sha(N.ROOT/path)},source_blends={Path(source['source']).name:source['sha256']},actor_count=len(after['actors']),changed_mesh_bindings=3,dressing_translations=len(s['dressing']['rows']),static_rock_translations=3,all_other_scene_fields_exact=True,flight_tests=False);N.write(H/'saved-manifest.json',r)
 elif mode=='CLOSE_SAVED':
  assert s.get('saved') and stable(O.observe(U,V))==stable(s['after']);N.clean_world();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);actors.clear_actor_selection_set();r['result']='SAVED_WOODED_RELIEF_SESSION_CLOSED';N.write(H/(run_id+'.json'),r);U.SystemLibrary.execute_console_command(world,'QUIT_EDITOR');return json.dumps(r)
 elif mode=='RESTORE':
  assert s.get('applied');verify(s,O.observe(U,V));assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);s['applied']=False;r['result']='SAVED_H225_RESTORED'
 elif mode.startswith('POSE_'):
  v=read(H/'views.json')[mode[5:].lower()];p=v['position_cm'];d=[b-a for a,b in zip(p,v['target_cm'])];ed.set_level_viewport_camera_info(U.Vector(*p),U.Rotator(math.degrees(math.atan2(d[2],math.hypot(d[0],d[1]))),math.degrees(math.atan2(d[1],d[0])),0));level.editor_set_game_view(True);actors.clear_actor_selection_set();r['result']='RELIEF_CAMERA_SET'
 elif mode=='CLOSE_READONLY':
  assert not s.get('applied');verify(s,O.observe(U,V));N.clean_world();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);r['result']='RELIEF_SESSION_CLOSED';N.write(H/(run_id+'.json'),r);U.SystemLibrary.execute_console_command(world,'QUIT_EDITOR');return json.dumps(r)
 else:raise ValueError(mode)
 if s:verify(s,O.observe(U,V))
 N.write(H/(run_id+'.json'),r);return json.dumps(r)
