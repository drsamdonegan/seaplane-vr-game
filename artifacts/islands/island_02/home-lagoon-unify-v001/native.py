"""Serial native inspection and integration of the home lagoon finish."""
from pathlib import Path
import os,json,gzip,math,runpy,copy
H=Path(__file__).parent;OWNER=None;KEY='_aaa207_unify'
DEST='/Game/SeaplaneVR/Islands/HomeLagoonUnited_V1'
NAMES={'Beach02A':'SM_CliffStructure_02A','Pier02B':'SM_ContinuousCliff_02B','Rear03':'SM_CliffMass_Rear03','East01':'SM_CliffMass_01','West04':'SM_CliffMass_04','Backing':'NavRuntime_COLV_SM_NAV_InteriorCliff_02'}
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def stable(w):return runpy.run_path(str(H.with_name('two-island-art-v001')/'native.py'))['stable_world'](w)
def verify(s,w):
 a=copy.deepcopy(w)
 if s.get('capture_actor'):a['actors'].pop(s['capture_actor'].get_path_name())
 if s.get('applied'):
  for t in s['targets']:
   for row in t['matches']:
    c=a['actors'][row['actor']]['components'][row['component']];old=s['before']['actors'][row['actor']]['components'][row['component']];assert c['mesh']==s['meshes'][t['key']];c['mesh']=old['mesh'];assert c['materials']==old['materials']
 if s.get('cleaned'):
  for row in s['cleanup']:
   c=a['actors'][row['actor']]['components'][row['component']];old=s['before']['actors'][row['actor']]['components'][row['component']]
   # HISM removal may swap the last instance into an erased slot. Preserve the
   # exact multiset of retained poses; array ordering is not a scenery change.
   assert sorted(map(tuple,c['instance_local_transforms']))==sorted(map(tuple,row['retained']))
   for k in ['instance_local_transforms','instance_transforms_sha256','instance_count']:c[k]=old[k]
 if s.get('water'):
  row=s['water'];c=a['actors'][row['actor']]['components'][row['component']];old=s['before']['actors'][row['actor']]['components'][row['component']];assert c['materials']==[row['new']] and c['override_materials']==[row['new']];c['materials']=old['materials'];c['override_materials']=old['override_materials']
 if stable(a)!=stable(s['before']):
  (H/'unexpected-world.json.gz').write_bytes(gzip.compress(json.dumps(a).encode(),mtime=0));raise AssertionError('World changed outside intended meshes and dressing removals')
 return dict(actors=len(w['actors']),mesh_bindings=sum(len(t['matches']) for t in s['targets']) if s.get('applied') else 0,removed_dressing=sum(len(r['indices']) for r in s.get('cleanup',[])) if s.get('cleaned') else 0,water_material_bindings=1 if s.get('water') else 0,all_other_fields_exact=True)
def main(N,mode,run_id):
 U=N.U;assert os.getpid()==OWNER;world=N.clean_world(mode=='OPEN');actors=U.get_editor_subsystem(U.EditorActorSubsystem);ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem)
 O=N.module('assign_production_cockpit');V=N.module('make_navigation_scene');s=getattr(U,KEY,None);r=dict(mode=mode,pid=os.getpid())
 if mode=='OPEN':
  assert s is None;before=O.observe(U,V);expected=json.loads(gzip.decompress((H.with_name('home-shore-foot-v001')/'world-after.json.gz').read_bytes()));assert stable(before)==stable(expected)
  targets=[]
  for key,label in NAMES.items():
   ap,a=next((p,a) for p,a in before['actors'].items() if a['label']==label);cp,c=next((p,c) for p,c in a['components'].items() if c.get('mesh'));m=U.load_asset(c['mesh']);matches=[]
   for bp,b in before['actors'].items():
    for dp,d in b['components'].items():
     if d.get('mesh')==c['mesh']:matches.append(dict(actor=bp,label=b['label'],component=dp,facts=d))
   targets.append(dict(key=key,label=label,actor=ap,component=cp,mesh=c['mesh'],materials=c['materials'],transform=c['world_transform'],triangles=m.get_num_triangles(0),matches=matches))
  timber=[];dressing=[]
  for a in actors.get_all_level_actors():
   label=a.get_actor_label()
   if not (label.startswith('SM_Pier_') or label.startswith('HomeArt_Dressing_')):continue
   for c in a.get_components_by_class(U.StaticMeshComponent):
    m=c.static_mesh
    if not m:continue
    b=m.get_bounding_box();row=dict(actor=a.get_path_name(),label=label,component=c.get_path_name(),mesh=m.get_path_name(),local_bounds=N.xyz(b.min)+N.xyz(b.max))
    (timber if label.startswith('SM_Pier_') else dressing).append(row)
  s=dict(before=before,targets=targets,timber=timber,dressing=dressing,meshes={},camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view());setattr(U,KEY,s)
  if (H/'native-draft.json').exists():
   for key,path in read(H/'native-draft.json')['meshes'].items():
    m=U.load_asset(path);proof=next(r for r in read(H/'export.json')['meshes'] if r['key']==key);assert m.get_num_triangles(0)==proof['triangles'];s['meshes'][key]=path
  (H/'world-before.json.gz').write_bytes(gzip.compress(json.dumps(before).encode(),mtime=0));N.write(H/'inspection.json',dict(targets=targets,timber=timber,dressing=dressing));r.update(result='SIX_NATIVE_GEOMETRIES_AND_APPROACH_INSPECTED',actors=len(before['actors']),walls=[dict(key=t['key'],triangles=t['triangles'],bindings=len(t['matches'])) for t in targets],timber=len(timber),dressing=len(dressing))
 elif mode.startswith('GEOMETRY_'):
  key=mode[9:];t=next(t for t in s['targets'] if t['key'].upper()==key);m=U.load_asset(t['mesh']);sections=[]
  for i in range(m.get_num_sections(0)):
   d=U.ProceduralMeshLibrary.get_section_from_static_mesh(m,0,i);sections.append(dict(vertices=[N.xyz(v) for v in d[0]],triangles=list(d[1])))
  p=H/(t['key']+'-mesh.json.gz');p.write_bytes(gzip.compress(json.dumps(dict(metadata=t,sections=sections)).encode(),mtime=0));r.update(result='NATIVE_GEOMETRY_CAPTURED',file=p.name,sha256=N.sha(p))
 elif mode=='INSPECT_IMPORTS':
  r['imports']=[]
  for proof in read(H/'export.json')['meshes']:
   path=DEST+'/'+Path(proof['file']).stem;m=U.load_asset(path)
   if not m:continue
   b=m.get_bounding_box();r['imports'].append(dict(key=proof['key'],registered=proof['key'] in s['meshes'],triangles=m.get_num_triangles(0),expected=proof['triangles'],bounds=N.xyz(b.min)+N.xyz(b.max),expected_bounds=proof['bounds_cm']))
 elif mode=='CLOSE_DRAFT':
  assert stable(O.observe(U,V))==stable(s['before']) and not s.get('applied');paths=list(s['meshes'].values())+[DEST+'/HomeUnited_East01_01.HomeUnited_East01_01']
  for path in paths:assert U.EditorAssetLibrary.save_loaded_asset(U.load_asset(path),False)
  N.write(H/'native-draft.json',dict(meshes=s['meshes'],held_east_triangles=578269,reason='Two source facets collapse at float centimetre precision; no scene binding changed'));N.clean_world();r['result']='DRAFT_IMPORTS_SAVED_MAP_UNCHANGED';N.write(H/(run_id+'.json'),r);U.SystemLibrary.execute_console_command(world,'QUIT_EDITOR');return json.dumps(r)
 elif mode.startswith('IMPORT_'):
  key=next(k for k in NAMES if k.upper()==mode[7:]);assert key not in s['meshes'];proof=next(r for r in read(H/'export.json')['meshes'] if r['key']==key);p=Path(proof['file']);assert N.sha(p)==proof['sha256'];exists=U.EditorAssetLibrary.does_asset_exist(DEST+'/'+p.stem)
  if exists:assert key=='East01' and U.load_asset(DEST+'/'+p.stem).get_num_triangles(0)==578269 and read(H/'precision.json')['result']=='TWO_FLOAT_PRECISION_FACETS_REPAIRED'
  I=N.module('import_navigation_runtime');I.common.enable_interchange_fbx();override,settings=I.pipeline(p);task=U.AssetImportTask();task.filename=str(p);task.destination_path=DEST;task.automated=True;task.save=False;task.replace_existing=exists;task.options=override;U.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task]);U.InterchangeManager.get_interchange_manager_scripted().wait_until_all_tasks_done(False)
  assert len(task.imported_object_paths)==1;m=U.load_asset(task.imported_object_paths[0]);b=m.get_bounding_box();q=proof['bounds_cm'];expected=[q[0][0],-q[1][1],q[0][2],q[1][0],-q[0][1],q[1][2]];assert max(abs(a-b) for a,b in zip(N.xyz(b.min)+N.xyz(b.max),expected))<.15;assert m.get_num_triangles(0)==proof['triangles']
  t=next(t for t in s['targets'] if t['key']==key);old=U.load_asset(t['mesh']);m.set_editor_property('static_materials',old.get_editor_property('static_materials'));s['meshes'][key]=m.get_path_name();r.update(result='IMPORTED_EXACT_CM_GEOMETRY',key=key,mesh=m.get_path_name(),triangles=m.get_num_triangles(0))
 elif mode.startswith('LOD_'):
  key=next(k for k in NAMES if k.upper()==mode[4:]);assert key!='Backing';m=U.load_asset(s['meshes'][key]);sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem);assert m.get_num_lods()==1;settings=U.Array(U.StaticMeshReductionSettings)
  for fraction in [1,.4,.15,.05,.015]:
   item=U.StaticMeshReductionSettings();item.percent_triangles=fraction;settings.append(item)
  opts=U.StaticMeshReductionOptions();opts.reduction_settings=settings;opts.auto_compute_lod_screen_size=False;assert sub.set_lods(m,opts)==5 and sub.set_lod_screen_sizes(m,[1,.6,.3,.15,.06]);r.update(result='FIVE_NATIVE_DISTANCE_LEVELS_CREATED',key=key,triangles=[m.get_num_triangles(i) for i in range(5)])
 elif mode=='APPLY':
  assert set(s['meshes'])==set(NAMES) and not s.get('applied');verify(s,O.observe(U,V));sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem)
  for t in s['targets']:
   m=U.load_asset(s['meshes'][t['key']]);assert m.get_num_lods()==(1 if t['key']=='Backing' else 5);old=U.load_asset(t['mesh']);body=m.get_editor_property('body_setup');ob=old.get_editor_property('body_setup')
   body.set_editor_property('collision_trace_flag',ob.get_editor_property('collision_trace_flag'));body.set_editor_property('double_sided_geometry',ob.get_editor_property('double_sided_geometry'))
   for i in range(m.get_num_sections(0)):sub.enable_section_collision(m,True,0,i)
   for row in t['matches']:
    c=U.find_object(None,row['component']);c.get_owner().modify();c.modify();c.set_static_mesh(m)
  s['applied']=True;r.update(result='SIX_SHARED_CLIFF_AND_BACKING_MESHES_APPLIED',world_delta=verify(s,O.observe(U,V)))
 elif mode=='CLEANUP_INSPECT':
  assert not s.get('cleaned');bounds=[]
  for row in s['timber']:
   if '_Section_' not in row['label']:continue
   c=U.find_object(None,row['component']);b=row['local_bounds'];tr=c.get_world_transform();corners=[tr.transform_location(U.Vector(x,y,z)) for x in (b[0],b[3]) for y in (b[1],b[4]) for z in (b[2],b[5])];bounds.append(dict(label=row['label'],min=[min(getattr(p,k) for p in corners) for k in 'xyz'],max=[max(getattr(p,k) for p in corners) for k in 'xyz']))
  cleanup=[]
  for row in s['dressing']:
   c=U.find_object(None,row['component']);old=s['before']['actors'][row['actor']]['components'][row['component']];b=row['local_bounds'];indices=[];matches=[]
   for i in range(c.get_instance_count()):
    tr=c.get_instance_transform(i,True);corners=[tr.transform_location(U.Vector(x,y,z)) for x in (b[0],b[3]) for y in (b[1],b[4]) for z in (b[2],b[5])];lo=[min(getattr(p,k) for p in corners) for k in 'xyz'];hi=[max(getattr(p,k) for p in corners) for k in 'xyz'];hit=[q['label'] for q in bounds if all(lo[j]<q['max'][j]+2 and hi[j]>q['min'][j]-2 for j in range(3))]
    if hit:indices.append(i);matches.append(dict(index=i,surfaces=hit,bounds=[lo,hi]))
   if indices:cleanup.append(dict(actor=row['actor'],component=row['component'],label=row['label'],indices=indices,matches=matches,retained=[t for i,t in enumerate(old['instance_local_transforms']) if i not in indices]))
  s['cleanup']=cleanup;N.write(H/'dressing-cleanup.json',dict(timber=bounds,groups=cleanup));r.update(result='BUILT_SURFACE_DRESSING_OVERLAPS_INSPECTED',groups=[dict(label=r['label'],count=len(r['indices'])) for r in cleanup])
 elif mode=='CLEANUP_APPLY':
  assert s.get('cleanup') and not s.get('cleaned');verify(s,O.observe(U,V))
  for row in s['cleanup']:
   c=U.find_object(None,row['component']);c.get_owner().modify();c.modify();assert c.remove_instances(sorted(row['indices'],reverse=True))
  s['cleaned']=True;r.update(result='INAPPROPRIATE_DRESSING_REMOVED_FROM_TIMBER',world_delta=verify(s,O.observe(U,V)))
 elif mode=='CONTACT':
  assert s.get('applied');Q=N.module('probe_journey_spawn');rays=read(H/'contact-rays.json');hits=[]
  for t in s['targets']:
   for row in t['matches']:
    if not ('NavRuntime_COL' in row['label'] or row['label']=='SM_ContinuousCliff_02B'):continue
    target=row['actor'];ignored=[a for a in actors.get_all_level_actors() if a.get_path_name()!=target]
    for ray in rays[t['key']]:
     hit=Q.hit_record(U,U.SystemLibrary.line_trace_single_by_profile(world,U.Vector(*ray['start_cm']),U.Vector(*ray['end_cm']),U.Name('BlockAll'),True,ignored,U.DrawDebugTrace.NONE,False));assert hit['blocking_hit'] and hit['actor']==target,(target,ray,hit);error=math.dist(hit['impact_point_cm'],ray['expected_cm']);assert error<.2,(target,error);hits.append(error)
  s['contacts']=True;r.update(result='SHARED_CLIFF_STATIC_CONTACTS_PASS',rays=len(hits),max_error_cm=max(hits),flight_tests=False)
 elif mode=='REFLECTION_INSPECT':
     assert s and s.get('applied');E=U.MaterialEditingLibrary;a=next(a for a in actors.get_all_level_actors() if a.get_actor_label()=='GEN_Sea');c=a.get_component_by_class(U.StaticMeshComponent);mi=c.get_material(0);mat=mi.get_editor_property('parent');nodes=[]
     for n in E.get_material_expressions(mat):
         if isinstance(n,U.MaterialExpressionTextureObject):nodes.append(dict(node=n.get_path_name(),texture=n.get_editor_property('texture').get_path_name()))
     rt=U.load_asset('/Game/SeaplaneVR/Islands/HomeShoreFoot_V1/RT_HomeLagoon04');r.update(result='CURRENT_HOME_WATER_REFLECTION_INSPECTED',actor=a.get_path_name(),component=c.get_path_name(),material=mi.get_path_name(),parent=mat.get_path_name(),textures=nodes,rt=rt.get_path_name(),rt_size=rt.get_editor_property('size_x'))
     assert mi.get_name()=='MI_HomeWater04' and any(n['texture'].split('.')[-1]=='T_HomeLagoon04' for n in nodes);s['water_inspection']=r.copy();N.write(H/'water-inspection.json',r)
 elif mode=='REFLECTION_PREPARE':
     assert s.get('water_inspection') and not s.get('capture_actor');rt=U.EditorAssetLibrary.duplicate_asset(s['water_inspection']['rt'],DEST+'/RT_HomeLagoon05');assert rt;assert U.EditorAssetLibrary.save_loaded_asset(rt,False)
     a=actors.spawn_actor_from_class(U.SceneCaptureCube,U.Vector(0,-12000,100),U.Rotator(pitch=0,yaw=0,roll=0));a.set_actor_label('HomeArt_OfflineCapture207');c=a.get_component_by_class(U.SceneCaptureComponentCube)
     for key,value in dict(capture_every_frame=False,capture_on_movement=False,capture_rotation=False,max_view_distance_override=90000.0,lod_distance_factor=1.0,texture_target=rt).items():c.set_editor_property(key,value)
     hidden=[]
     for actor in actors.get_all_level_actors():
         label=actor.get_actor_label()
         if label=='GEN_Sea' or any(t in label.lower() for t in ('aircraft','seaplane','floatplane','cockpit')):
             for comp in actor.get_components_by_class(U.PrimitiveComponent):c.hide_component(comp);hidden.append(comp.get_path_name())
     s.update(capture_actor=a,capture_component=c,rt=rt,water_assets=[rt.get_path_name()]);N.write(H/'reflection-recipe.json',dict(position_cm=[0,-12000,100],hidden=hidden,target=rt.get_path_name()));r['result']='CURRENT_HOME_SCENERY_CAPTURE_PREPARED'
 elif mode=='REFLECTION_CAPTURE':
     assert s.get('capture_actor');s['capture_component'].capture_scene();r['result']='CURRENT_HOME_SCENERY_CAPTURED'
 elif mode=='REFLECTION_SAVE':
     E=U.MaterialEditingLibrary;assert s.get('capture_actor') and not s.get('water');cube=U.RenderingLibrary.render_target_create_static_texture_cube_editor_only(s['rt'],DEST+'/T_HomeLagoon05',U.TextureCompressionSettings.TC_HDR_COMPRESSED,U.TextureMipGenSettings.TMGS_SIMPLE_AVERAGE);assert cube;assert U.EditorAssetLibrary.save_loaded_asset(cube,False)
     assert actors.destroy_actor(s.pop('capture_actor'));s.pop('capture_component');inspection=s['water_inspection'];c=U.find_object(None,inspection['component']);old=c.get_material(0);assert old.get_path_name()==inspection['material'];mat=U.EditorAssetLibrary.duplicate_asset(inspection['parent'],DEST+'/M_HomeWater05');assert mat
     nodes=[n for n in E.get_material_expressions(mat) if isinstance(n,U.MaterialExpressionTextureObject) and n.get_editor_property('texture') and n.get_editor_property('texture').get_name()=='T_HomeLagoon04'];assert len(nodes)==1;nodes[0].set_editor_property('texture',cube)
     errors=list(E.recompile_material(mat));assert not errors,errors;assert U.EditorAssetLibrary.save_loaded_asset(mat,False);mi=U.EditorAssetLibrary.duplicate_asset(old.get_path_name(),DEST+'/MI_HomeWater05');assert mi;E.set_material_instance_parent(mi,mat);E.update_material_instance(mi);assert U.EditorAssetLibrary.save_loaded_asset(mi,False)
     s['water']=dict(actor=c.get_owner().get_path_name(),component=c.get_path_name(),old=old.get_path_name(),new=mi.get_path_name());c.get_owner().modify();c.modify();c.set_material(0,mi);s['water_assets'] += [x.get_path_name() for x in [cube,mat,mi]];N.write(H/'water-binding.json',s['water']);r.update(result='CURRENT_HOME_GEOLOGY_AND_PLANT_REFLECTION_SAVED',compile_errors=errors)
 elif mode=='SAVE':
  assert s.get('contacts') and s.get('cleaned');after=O.observe(U,V);delta=verify(s,after)
  for path in list(s['meshes'].values())+s.get('water_assets',[]):assert U.EditorAssetLibrary.save_loaded_asset(U.load_asset(path),False)
  assert U.EditorLoadingAndSavingUtils.save_map(world,N.MAP) and U.EditorLoadingAndSavingUtils.load_map(N.MAP);persisted=O.observe(U,V);assert stable(persisted)==stable(after);N.clean_world();s.update(saved=True,after=persisted);(H/'world-after.json.gz').write_bytes(gzip.compress(json.dumps(persisted).encode(),mtime=0))
  paths=['unreal/SeaplaneVR/Content/'+p[6:].split('.')[0]+'.uasset' for p in list(s['meshes'].values())+s.get('water_assets',[])];r.update(result='UNITED_HOME_CLIFFS_AND_CLEAN_APPROACH_SAVED_REOPENED',world_delta=delta,map_sha256=N.sha(N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap'),packages={p:N.sha(N.ROOT/p) for p in paths},source_blends={'HomeLagoonUnited.blend':N.sha(H/'HomeLagoonUnited.blend')});N.write(H/'saved-manifest.json',r)
 elif mode=='CLOSE_SAVED':
  assert s.get('saved') and stable(O.observe(U,V))==stable(s['after']);N.clean_world();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);actors.clear_actor_selection_set();r['result']='SAVED_UNITED_CLIFF_SESSION_CLOSED';N.write(H/(run_id+'.json'),r);U.SystemLibrary.execute_console_command(world,'QUIT_EDITOR');return json.dumps(r)
 elif mode.startswith('POSE_'):
  v=read(H/'views.json')[mode[5:].lower()];p=v['position_cm'];d=[b-a for a,b in zip(p,v['target_cm'])];rot=U.Rotator(math.degrees(math.atan2(d[2],math.hypot(d[0],d[1]))),math.degrees(math.atan2(d[1],d[0])),0);ed.set_level_viewport_camera_info(U.Vector(*p),rot);level.editor_set_game_view(True);actors.clear_actor_selection_set();r['result']='SCENERY_CAMERA_SET'
 elif mode=='CLOSE_READONLY':
  assert stable(O.observe(U,V))==stable(s['before']);N.clean_world();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);r['result']='READ_ONLY_SESSION_CLOSED';N.write(H/(run_id+'.json'),r);U.SystemLibrary.execute_console_command(world,'QUIT_EDITOR');return json.dumps(r)
 else:raise ValueError(mode)
 verify(s,O.observe(U,V));N.write(H/(run_id+'.json'),r);return json.dumps(r)
