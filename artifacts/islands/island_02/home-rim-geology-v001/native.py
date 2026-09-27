from pathlib import Path
import os,json,gzip,math,runpy,traceback,copy
H=Path(__file__).parent;P=H.with_name('home-rim-joins-v001');KEY='_aaa216_rim_geology'
DEST='/Game/SeaplaneVR/Islands/HomeUpperRim_V1'
ROCK='/Game/SeaplaneVR/Islands/HomeRefresh_V2/MI_HomeRockLight02.MI_HomeRockLight02'
NAMES={'Plateau':'NavRuntime_SM_NAV_Plateau_R','Coast':'HomeEastGeology03_render'}
MATCHES={'Plateau':['NavRuntime_SM_NAV_Plateau_R','NavRuntime_COLQ_SM_NAV_Plateau_R','NavRuntime_COLV_SM_NAV_Plateau_R'],'Coast':['HomeEastGeology03_render','HomeEastGeology03_COLQ','HomeEastGeology03_COLV']}
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def stable(w):return runpy.run_path(str(H.with_name('two-island-art-v001')/'native.py'))['stable_world'](w)
def verify(s,w):
 a=copy.deepcopy(w)
 if s.get('applied'):
  for t in s['targets']:
   for row in t['matches']:

    c=a['actors'][row['actor']]['components'][row['component']];old=s['before']['actors'][row['actor']]['components'][row['component']];assert c['mesh']==s['meshes'][t['key']];c['mesh']=old['mesh'];assert c['materials']==old['materials']+([ROCK] if t['key']=='Plateau' else []);c['materials']=old['materials'];assert c['override_materials']==old['materials']+([ROCK] if t['key']=='Plateau' else []);c['override_materials']=old['override_materials']
 for cp,row in s.get('root_controls',{}).items():
  now=a['actors'][row['actor']]['components'][cp];old=s['before']['actors'][row['actor']]['components'][cp];assert now['instance_transforms_sha256']==row['transforms_sha256']
  for idx,pose in row['poses'].items():
   assert now['instance_local_transforms'][idx]==pose;now['instance_local_transforms'][idx]=old['instance_local_transforms'][idx]
  assert now['instance_local_transforms']==old['instance_local_transforms'];now['instance_transforms_sha256']=old['instance_transforms_sha256']
 for cp,old in s.get('hidden',{}).items():
  ap,actor=next((ap,row) for ap,row in a['actors'].items() if cp in row['components'])
  for k in ['visible','observable_render_eligible']:actor['components'][cp][k]=s['before']['actors'][ap]['components'][cp][k]
 assert stable(a)==stable(s['before']),'Unexpected scene mutation'
 return dict(actors=len(a['actors']),render_mesh_bindings=2 if s.get('applied') else 0,collision_bindings=4 if s.get('applied') else 0,all_other_fields_exact=True)
def main(N,mode,run_id):
 try:return operate(N,mode,run_id)
 except Exception:
  r=dict(mode=mode,error=traceback.format_exc());N.write(H/(run_id+'-failure.json'),r);return json.dumps(r)
def operate(N,mode,run_id):
 U=N.U;assert os.getpid()==read(H/'editor-owner.json')['pid'];world=N.clean_world(mode=='OPEN')
 O=N.module('assign_production_cockpit');V=N.module('make_navigation_scene');actors=U.get_editor_subsystem(U.EditorActorSubsystem);ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);s=getattr(U,KEY,None);r=dict(mode=mode,pid=os.getpid())
 if mode=='OPEN':
  assert s is None;before=O.observe(U,V);expected=json.loads(gzip.decompress((P/'world-after.json.gz').read_bytes()));assert stable(before)==stable(expected);targets=[]
  for key,label in NAMES.items():
   ap,a=next((p,a) for p,a in before['actors'].items() if a['label']==label);cp,c=next((p,c) for p,c in a['components'].items() if c.get('mesh'));comp=U.find_object(None,cp);m=comp.static_mesh;b=m.get_bounding_box();centre,extent,_=U.SystemLibrary.get_component_bounds(comp);body=m.get_editor_property('body_setup');matches=[]
   for bp,br in before['actors'].items():
    for dp,dr in br['components'].items():
     if br['label'] in MATCHES[key] and dr.get('mesh'):matches.append(dict(actor=bp,label=br['label'],component=dp,facts=dr))
   targets.append(dict(key=key,label=label,actor=ap,component=cp,mesh=c['mesh'],materials=c['materials'],world_transform=c['world_transform'],local_bounds=[N.xyz(b.min),N.xyz(b.max)],world_bounds=[N.xyz(centre-extent),N.xyz(centre+extent)],triangles=m.get_num_triangles(0),matches=matches,trace_flag=str(body.get_editor_property('collision_trace_flag')),double_sided=body.get_editor_property('double_sided_geometry')))
  s=dict(before=before,targets=targets,camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),hidden={});setattr(U,KEY,s);(H/'world-before.json.gz').write_bytes(gzip.compress(json.dumps(before).encode(),mtime=0));N.write(H/'integration-inspection.json',dict(targets=targets));originals=read(H/'original-assets.json')
  for p,digest in originals.items():assert N.sha(N.ROOT/p)==digest,p
  N.write(H/'original-assets.json',originals);r.update(result='CURRENT_RIM_AND_COAST_INSPECTED',targets=[dict(key=t['key'],mesh=t['mesh'],bindings=len(t['matches']),bounds=t['world_bounds']) for t in targets])
 elif mode=='ADOPT_IMPORTED_PLATEAU':
  assert not s.get('applied') and 'Plateau' not in s['meshes'];m=U.load_asset(DEST+'/Clean_upper17');proof=next(r for r in read(H/'export-final.json')['meshes'] if r['key']=='Plateau');assert m.get_num_triangles(0)==proof['expected_render_triangles'];assert proof['float32_zero_area_faces']==26;t=next(t for t in s['targets'] if t['key']=='Plateau');materials=list(U.load_asset(t['mesh']).get_editor_property('static_materials'));materials.append(U.StaticMaterial(material_interface=U.load_asset(ROCK),material_slot_name='HomeCliff'));m.set_editor_property('static_materials',materials);s['meshes']['Plateau']=m.get_path_name();r.update(result='IMPORT_VERIFIED_WITH_EXACT_ZERO_AREA_REMOVAL',removed_triangles=26,mesh=m.get_path_name())
 elif mode=='INSPECT_IMPORT':
  m=U.load_asset(DEST+'/Clean_upper17');b=m.get_bounding_box();r.update(result='UNASSIGNED_IMPORT_INSPECTED',path=m.get_path_name(),triangles=m.get_num_triangles(0),sections=m.get_num_sections(0),bounds=[N.xyz(b.min),N.xyz(b.max)])
 elif mode.startswith('IMPORT_'):
  key=next(k for k in NAMES if k.upper()==mode[7:]);s.setdefault('meshes',{});assert key not in s['meshes'];proof=next(r for r in read(H/'export-final.json')['meshes'] if r['key']==key);p=Path(proof['file']);assert N.sha(p)==proof['sha256'];assert not U.EditorAssetLibrary.does_asset_exist(DEST+'/'+p.stem)
  I=N.module('import_navigation_runtime');I.common.enable_interchange_fbx();override,settings=I.pipeline(p);task=U.AssetImportTask();task.filename=str(p);task.destination_path=DEST;task.automated=True;task.save=False;task.replace_existing=False;task.options=override;U.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task]);U.InterchangeManager.get_interchange_manager_scripted().wait_until_all_tasks_done(False)
  assert len(task.imported_object_paths)==1;m=U.load_asset(task.imported_object_paths[0]);b=m.get_bounding_box();q=proof['bounds_cm'];expected=[q[0][0],-q[1][1],q[0][2],q[1][0],-q[0][1],q[1][2]];assert max(abs(a-b) for a,b in zip(N.xyz(b.min)+N.xyz(b.max),expected))<.15;assert m.get_num_triangles(0)==proof['expected_render_triangles']
  t=next(t for t in s['targets'] if t['key']==key);old=U.load_asset(t['mesh']);materials=list(old.get_editor_property('static_materials'));materials.extend([U.StaticMaterial(material_interface=U.load_asset(ROCK),material_slot_name='HomeCliff')] if key=='Plateau' else []);m.set_editor_property('static_materials',materials);s['meshes'][key]=m.get_path_name();r.update(result='IMPORTED_SHARED_NORMAL_MESH',key=key,mesh=m.get_path_name(),triangles=m.get_num_triangles(0))
 elif mode=='EXPORT_NATIVE_NORMALS':
  rows=[]
  for t in s['targets']:
   row=dict(key=t['key'],world_transform=t['world_transform'])
   for kind,path in [('old',t['mesh']),('new',s['meshes'][t['key']])]:
    mesh=U.load_asset(path);sections=[]
    for i in range(mesh.get_num_sections(0)):
     data=U.ProceduralMeshLibrary.get_section_from_static_mesh(mesh,0,i);sections.append(dict(vertices=[N.xyz(v) for v in data[0]],triangles=list(data[1]),normals=[N.xyz(n) for n in data[2]]))
    p=H/(t['key']+'-'+kind+'-final-native.json.gz');p.write_bytes(gzip.compress(json.dumps(sections).encode(),mtime=0));row[kind]=p.name
   rows.append(row)
  N.write(H/'native-normal-final-exports.json',rows);r.update(result='OLD_AND_NEW_NATIVE_GEOMETRY_NORMALS_EXPORTED')
 elif mode.startswith('LOD_'):
  key=next(k for k in NAMES if k.upper()==mode[4:]);m=U.load_asset(s['meshes'][key]);sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem);assert m.get_num_lods()==1;settings=U.Array(U.StaticMeshReductionSettings)
  for fraction in [1,.3,.1,.035,.012]:
   item=U.StaticMeshReductionSettings();item.percent_triangles=fraction;settings.append(item)
  opts=U.StaticMeshReductionOptions();opts.reduction_settings=settings;opts.auto_compute_lod_screen_size=False;assert sub.set_lods(m,opts)==5 and sub.set_lod_screen_sizes(m,[1,.6,.3,.15,.06]);r.update(result='FIVE_DISTANCE_LEVELS_CREATED',key=key,triangles=[m.get_num_triangles(i) for i in range(5)])
 elif mode=='APPLY':
  assert set(s['meshes'])==set(NAMES) and not s.get('applied');verify(s,O.observe(U,V));sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem)
  for t in s['targets']:
   m=U.load_asset(s['meshes'][t['key']]);assert m.get_num_lods()==5;old=U.load_asset(t['mesh']);body=m.get_editor_property('body_setup');query=next(r for r in t['matches'] if 'COLQ' in r['label']);ob=U.load_asset(query['facts']['mesh']).get_editor_property('body_setup')
   body.set_editor_property('collision_trace_flag',ob.get_editor_property('collision_trace_flag'));body.set_editor_property('double_sided_geometry',ob.get_editor_property('double_sided_geometry'))
   for i in range(m.get_num_sections(0)):sub.enable_section_collision(m,True,0,i)
   for row in t['matches']:

    c=U.find_object(None,row['component']);c.get_owner().modify();c.modify();c.set_static_mesh(m)
    for i,p in enumerate(row['facts']['materials']):c.set_material(i,U.load_asset(p))
    if t['key']=='Plateau':c.set_material(1,U.load_asset(ROCK))
  s['applied']=True;r.update(result='UPPER_COAST_RECONSTRUCTION_PREVIEW_APPLIED')
 elif mode=='ROOT_APPLY':
  assert s.get('applied') and not s.get('root_controls');proposal=read(H/'root-proposal.json');assert not proposal['failed'];verify(s,O.observe(U,V));controls={};actual_rows=[]
  for row in proposal['rows']:
   c=U.find_object(None,row['component']);c.get_owner().modify();c.modify();t=c.get_instance_transform(row['instance'],False);t.translation=U.Vector(*row['new_transform'][:3]);assert c.update_instance_transform(row['instance'],t,False,True,True)
  after=O.observe(U,V)
  for row in proposal['rows']:
   c=after['actors'][row['actor']]['components'][row['component']];pose=c['instance_local_transforms'][row['instance']];assert math.dist(pose[:3],row['new_transform'][:3])<.02;controls.setdefault(row['component'],dict(actor=row['actor'],transforms_sha256=c['instance_transforms_sha256'],poses={}));controls[row['component']]['poses'][row['instance']]=pose;actual_rows.append(dict(row,actual_transform=pose))
  s['root_controls']=controls;N.write(H/'root-actual.json',dict(result='ROOT_POSES_APPLIED_READ_BACK',rows=actual_rows,blender_source_pending=True));r.update(result='EDGE_TREES_RESEATED_ON_CURRENT_TERRAIN',moved_trees=len(actual_rows))
 elif mode=='ROOT_PLAN':
  assert s.get('applied');r.update(runpy.run_path(str(H/'root-plan-native.py'))['main'](N,s,world))
 elif mode=='CONTACTS':
  assert s.get('applied');r.update(runpy.run_path(str(H/'contacts-native.py'))['main'](N,s,world))
 elif mode.startswith('HIDE_'):
  key=mode[5:];assert not s['hidden'];t=next(t for t in s['targets'] if t['key'].upper()==key);c=U.find_object(None,t['component']);s['hidden'][t['component']]=c.get_editor_property('visible');c.set_visibility(False);r['result']='TEMPORARY_RENDER_VISIBILITY_DIAGNOSTIC'
 elif mode=='RESTORE_VISIBLE':
  assert s['hidden']
  for cp,old in s['hidden'].items():U.find_object(None,cp).set_visibility(old)
  s['hidden']={};r['result']='ORIGINAL_VISIBILITY_RESTORED'
 elif mode.startswith('POSE_'):
  v=read(H/'views.json')[mode[5:].lower()];p=v['position_cm'];d=[b-a for a,b in zip(p,v['target_cm'])];rot=U.Rotator(math.degrees(math.atan2(d[2],math.hypot(d[0],d[1]))),math.degrees(math.atan2(d[1],d[0])),0);ed.set_level_viewport_camera_info(U.Vector(*p),rot);level.editor_set_game_view(True);actors.clear_actor_selection_set();r['result']='SCENERY_CAMERA_SET'
 elif mode=='SAVE':
  assert s.get('applied') and not s.get('saved');proof=read(H/'visual-review.json');assert proof['reviewed'] and proof['native_accepted_for_delivery'];assert read(H/'contacts-final.json')['failed']==0;source=read(H/'source-final.json');assert N.sha(Path(source['source']))==source['sha256'];after=O.observe(U,V);delta=verify(s,after);paths=[]
  for path in s['meshes'].values():
   assert U.EditorAssetLibrary.save_loaded_asset(U.load_asset(path),False);paths.append('unreal/SeaplaneVR/Content/'+path[6:].split('.')[0]+'.uasset')
  assert U.EditorLoadingAndSavingUtils.save_map(world,N.MAP) and U.EditorLoadingAndSavingUtils.load_map(N.MAP);persisted=O.observe(U,V);assert stable(persisted)==stable(after);N.clean_world();s.update(saved=True,after=persisted);(H/'world-after.json.gz').write_bytes(gzip.compress(json.dumps(persisted).encode(),mtime=0))
  for p,digest in read(H/'original-assets.json').items():assert N.sha(N.ROOT/p)==digest,p
  r.update(result='RECONSTRUCTED_RIM_SAVED_REOPENED',world_delta=delta,map_sha256=N.sha(N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap'),packages={p:N.sha(N.ROOT/p) for p in paths},source_blends={Path(source['source']).name:source['sha256']},render_bindings=2,collision_bindings_changed=4,root_source_pending=bool(s.get('root_controls')),root_instances=sum(len(x['poses']) for x in s.get('root_controls',{}).values()));N.write(H/'saved-manifest.json',r)
 elif mode=='CLOSE_SAVED':
  assert s.get('saved') and stable(O.observe(U,V))==stable(s['after']);N.clean_world();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);actors.clear_actor_selection_set();r['result']='SAVED_RIM_SESSION_CLOSED';N.write(H/(run_id+'.json'),r);U.SystemLibrary.execute_console_command(world,'QUIT_EDITOR');return json.dumps(r)
 elif mode in ('CLOSE_TRIAL','CLOSE_TRIAL_RESUME'):
  assert not s.get('saved'),'Saved revisions must be restored explicitly from a chosen checkpoint'
  if mode=='CLOSE_TRIAL':assert s.get('applied');verify(s,O.observe(U,V))
  else:assert not s.get('applied') and not s.get('saved') and not s.get('root_controls')
  for cp,row in s.get('root_controls',{}).items():
   c=U.find_object(None,cp)
   for idx in row['poses']:
    old=s['before']['actors'][row['actor']]['components'][cp]['instance_local_transforms'][idx];t=c.get_instance_transform(idx,False);t.translation=U.Vector(*old[:3]);assert c.update_instance_transform(idx,t,False,True,True)
  s['root_controls']={}
  for t in s['targets']:
   for row in t['matches']:
    c=U.find_object(None,row['component']);c.set_static_mesh(U.load_asset(row['facts']['mesh']));c.set_editor_property('override_materials',[U.load_asset(p) if p else None for p in row['facts']['override_materials']])
  s['applied']=False;verify(s,O.observe(U,V));assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);verify(s,O.observe(U,V))
  for path in s['meshes'].values():
   assert path.startswith(DEST+'/');assert U.EditorAssetLibrary.delete_asset(path),path
  world=N.clean_world();r['result']='UNSAVED_NORMAL_TRIAL_REMOVED_BASELINE_RESTORED';N.write(H/(run_id+'.json'),r);U.SystemLibrary.execute_console_command(world,'QUIT_EDITOR');return json.dumps(r)
 elif mode=='CLOSE_READONLY':
  assert not s['hidden'];verify(s,O.observe(U,V));N.clean_world();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);actors.clear_actor_selection_set();r['result']='READONLY_RIM_SESSION_CLOSED';N.write(H/(run_id+'.json'),r);U.SystemLibrary.execute_console_command(world,'QUIT_EDITOR');return json.dumps(r)
 else:raise ValueError(mode)
 r['world_delta']=verify(s,O.observe(U,V));N.write(H/(run_id+'.json'),r);return json.dumps(r)
