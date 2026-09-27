"""Serial inspection of the actual home crest, adjoining terrain and backings."""
from pathlib import Path
import os,json,gzip,math,runpy,copy
H=Path(__file__).parent;OWNER=None;KEY='_aaa209_crest'
DEST='/Game/SeaplaneVR/Islands/HomeCrest_V1'
NAMES={'Pier':'SM_ContinuousCliff_02B','East':'SM_CliffMass_01','Backing':'NavRuntime_COLV_SM_NAV_InteriorCliff_02','Plateau':'NavRuntime_SM_NAV_Plateau_R'}
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def stable(w):return runpy.run_path(str(H.with_name('two-island-art-v001')/'native.py'))['stable_world'](w)
def verify(s,w):
 a=copy.deepcopy(w)
 if s.get('capture_actor'):a['actors'].pop(s['capture_actor'].get_path_name())
 if s.get('applied'):
  for t in s['targets']:
   for row in t['matches']:
    c=a['actors'][row['actor']]['components'][row['component']];old=s['before']['actors'][row['actor']]['components'][row['component']];assert c['mesh']==s['meshes'][t['key']];c['mesh']=old['mesh'];assert c['materials']==old['materials']
 if s.get('roots_applied'):
  for row in s['roots']:
   c=a['actors'][row['actor']]['components'][row['component']];current=c['instance_local_transforms'][row['index']]
   assert max(abs(x-y) for x,y in zip(current,row['new_local']))<.002,(row['label'],row['index'],current,row['new_local']);c['instance_local_transforms'][row['index']]=row['old_local']
  for row in s['roots']:
   c=a['actors'][row['actor']]['components'][row['component']];old=s['before']['actors'][row['actor']]['components'][row['component']];assert c['instance_local_transforms']==old['instance_local_transforms'];c['instance_transforms_sha256']=old['instance_transforms_sha256']
 if s.get('water'):
  row=s['water'];c=a['actors'][row['actor']]['components'][row['component']];old=s['before']['actors'][row['actor']]['components'][row['component']];assert c['materials']==[row['new']] and c['override_materials']==[row['new']];c['materials']=old['materials'];c['override_materials']=old['override_materials']
 if stable(a)!=stable(s['before']):
  (H/'unexpected-world.json.gz').write_bytes(gzip.compress(json.dumps(a).encode(),mtime=0));raise AssertionError('World changed outside intended meshes and dressing removals')
 return dict(actors=len(w['actors']),mesh_bindings=sum(len(t['matches']) for t in s['targets']) if s.get('applied') else 0,root_translations=len(s['roots']) if s.get('roots_applied') else 0,water_material_bindings=1 if s.get('water') else 0,all_other_fields_exact=True)

def main(N,mode,run_id):
 U=N.U;assert os.getpid()==OWNER;world=N.clean_world(mode=='OPEN');actors=U.get_editor_subsystem(U.EditorActorSubsystem);ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem)
 O=N.module('assign_production_cockpit');V=N.module('make_navigation_scene');s=getattr(U,KEY,None);r=dict(mode=mode,pid=os.getpid())
 if mode=='OPEN':
  assert s is None;before=O.observe(U,V);expected=json.loads(gzip.decompress((H.with_name('home-rim-v001')/'world-after.json.gz').read_bytes()));assert stable(before)==stable(expected);targets=[]
  for key,label in NAMES.items():
   ap,a=next((p,a) for p,a in before['actors'].items() if a['label']==label);cp,c=next((p,c) for p,c in a['components'].items() if c.get('mesh'));comp=U.find_object(None,cp);m=comp.static_mesh;b=m.get_bounding_box();centre,extent,radius=U.SystemLibrary.get_component_bounds(comp);body=m.get_editor_property('body_setup');matches=[]
   for bp,br in before['actors'].items():
    for dp,dr in br['components'].items():
     if dr.get('mesh')==c['mesh']:matches.append(dict(actor=bp,label=br['label'],component=dp,facts=dr))
   targets.append(dict(key=key,label=label,actor=ap,component=cp,mesh=c['mesh'],materials=c['materials'],world_transform=c['world_transform'],local_bounds=[N.xyz(b.min),N.xyz(b.max)],world_bounds=[N.xyz(centre-extent),N.xyz(centre+extent)],triangles=m.get_num_triangles(0),matches=matches,trace_flag=str(body.get_editor_property('collision_trace_flag')),double_sided=body.get_editor_property('double_sided_geometry')))
  s=dict(before=before,targets=targets,meshes={},roots=read(H/'root-adjustments.json')['rows'],camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view());setattr(U,KEY,s);(H/'world-before.json.gz').write_bytes(gzip.compress(json.dumps(before).encode(),mtime=0));N.write(H/'inspection.json',dict(actors=len(before['actors']),targets=targets));paths=['unreal/SeaplaneVR/Content/'+t['mesh'][6:].split('.')[0]+'.uasset' for t in targets];N.write(H/'original-assets.json',{p:N.sha(N.ROOT/p) for p in paths});r.update(result='CURRENT_CREST_TERRAIN_AND_BACKINGS_INSPECTED',targets=[dict(key=t['key'],label=t['label'],mesh=t['mesh'],triangles=t['triangles'],bindings=len(t['matches']),bounds=t['world_bounds']) for t in targets])
 elif mode.startswith('IMPORT_'):
  key=next(k for k in NAMES if k.upper()==mode[7:]);assert key not in s['meshes'];proof=next(r for r in read(H/'export.json')['meshes'] if r['key']==key);p=Path(proof['file']);assert N.sha(p)==proof['sha256'];exists=U.EditorAssetLibrary.does_asset_exist(DEST+'/'+p.stem)
  assert not exists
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
  s['applied']=True;r.update(result='FOUR_CREST_TERRAIN_ASSETS_APPLIED',world_delta=verify(s,O.observe(U,V)))
 elif mode=='ROOTS':
  assert s.get('applied') and not s.get('roots_applied')
  for row in s['roots']:
   c=U.find_object(None,row['component']);c.get_owner().modify();c.modify();t=c.get_instance_transform(row['index'],False);t.translation=U.Vector(*row['new_local'][:3]);assert c.update_instance_transform(row['index'],t,False,True,True)
  s['roots_applied']=True;r.update(result='CREST_PLANTS_FOLLOW_THEIR_ORIGINAL_SUPPORT',world_delta=verify(s,O.observe(U,V)))
 elif mode=='CONTACT':
  assert s.get('applied') and s.get('roots_applied');Q=N.module('probe_journey_spawn');rays=read(H/'contact-rays.json');errors=[];reversed_rays=0
  for t in s['targets']:
   for row in t['matches']:
    c=U.find_object(None,row['component'])
    if c.get_collision_enabled()==U.CollisionEnabled.NO_COLLISION:continue
    target=row['actor'];ignored=[a for a in actors.get_all_level_actors() if a.get_path_name()!=target];samples=list(rays[t['key']])
    for plant in s['roots']:
     if plant['key']!=t['key']:continue
     p=U.Vector(*plant['support_cm']);n=U.Vector(*plant['support_normal_native']);samples.append(dict(start_cm=N.xyz(p+n*8),end_cm=N.xyz(p-n*8),expected_cm=N.xyz(p)))
    for ray in samples:
     start=U.Vector(*ray['start_cm']);end=U.Vector(*ray['end_cm']);hit=Q.hit_record(U,U.SystemLibrary.line_trace_single_by_profile(world,start,end,U.Name('BlockAll'),True,ignored,U.DrawDebugTrace.NONE,False))
     if not hit['blocking_hit'] or math.dist(hit['impact_point_cm'],ray['expected_cm'])>=.2:
      hit=Q.hit_record(U,U.SystemLibrary.line_trace_single_by_profile(world,end,start,U.Name('BlockAll'),True,ignored,U.DrawDebugTrace.NONE,False));reversed_rays+=1
     assert hit['blocking_hit'] and hit['actor']==target,(target,ray,hit);error=math.dist(hit['impact_point_cm'],ray['expected_cm']);assert error<.2,(target,error,ray,hit);errors.append(error)
  s['contacts']=True;r.update(result='CREST_TERRAIN_AND_PLANT_STATIC_CONTACTS_PASS',rays=len(errors),max_error_cm=max(errors),reverse_rays=reversed_rays,flight_tests=False)
 elif mode=='REFLECTION_INSPECT':
     assert s and s.get('applied');E=U.MaterialEditingLibrary;a=next(a for a in actors.get_all_level_actors() if a.get_actor_label()=='GEN_Sea');c=a.get_component_by_class(U.StaticMeshComponent);mi=c.get_material(0);mat=mi.get_editor_property('parent');nodes=[]
     for n in E.get_material_expressions(mat):
         if isinstance(n,U.MaterialExpressionTextureObject):nodes.append(dict(node=n.get_path_name(),texture=n.get_editor_property('texture').get_path_name()))
     rt=U.load_asset('/Game/SeaplaneVR/Islands/HomeRim_V1/RT_HomeLagoon06');r.update(result='CURRENT_HOME_WATER_REFLECTION_INSPECTED',actor=a.get_path_name(),component=c.get_path_name(),material=mi.get_path_name(),parent=mat.get_path_name(),textures=nodes,rt=rt.get_path_name(),rt_size=rt.get_editor_property('size_x'))
     assert mi.get_name()=='MI_HomeWater06' and any(n['texture'].split('.')[-1]=='T_HomeLagoon06' for n in nodes);s['water_inspection']=r.copy();N.write(H/'water-inspection.json',r)
 elif mode=='REFLECTION_PREPARE':
     assert s.get('water_inspection') and not s.get('capture_actor');rt=U.EditorAssetLibrary.duplicate_asset(s['water_inspection']['rt'],DEST+'/RT_HomeLagoon07');assert rt;assert U.EditorAssetLibrary.save_loaded_asset(rt,False)
     a=actors.spawn_actor_from_class(U.SceneCaptureCube,U.Vector(0,-12000,100),U.Rotator(pitch=0,yaw=0,roll=0));a.set_actor_label('HomeArt_OfflineCapture209');c=a.get_component_by_class(U.SceneCaptureComponentCube)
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
     E=U.MaterialEditingLibrary;assert s.get('capture_actor') and not s.get('water');cube=U.RenderingLibrary.render_target_create_static_texture_cube_editor_only(s['rt'],DEST+'/T_HomeLagoon07',U.TextureCompressionSettings.TC_HDR_COMPRESSED,U.TextureMipGenSettings.TMGS_SIMPLE_AVERAGE);assert cube;assert U.EditorAssetLibrary.save_loaded_asset(cube,False)
     assert actors.destroy_actor(s.pop('capture_actor'));s.pop('capture_component');inspection=s['water_inspection'];c=U.find_object(None,inspection['component']);old=c.get_material(0);assert old.get_path_name()==inspection['material'];mat=U.EditorAssetLibrary.duplicate_asset(inspection['parent'],DEST+'/M_HomeWater07');assert mat
     nodes=[n for n in E.get_material_expressions(mat) if isinstance(n,U.MaterialExpressionTextureObject) and n.get_editor_property('texture') and n.get_editor_property('texture').get_name()=='T_HomeLagoon06'];assert len(nodes)==1;nodes[0].set_editor_property('texture',cube)
     errors=list(E.recompile_material(mat));assert not errors,errors;assert U.EditorAssetLibrary.save_loaded_asset(mat,False);mi=U.EditorAssetLibrary.duplicate_asset(old.get_path_name(),DEST+'/MI_HomeWater07');assert mi;E.set_material_instance_parent(mi,mat);E.update_material_instance(mi);assert U.EditorAssetLibrary.save_loaded_asset(mi,False)
     s['water']=dict(actor=c.get_owner().get_path_name(),component=c.get_path_name(),old=old.get_path_name(),new=mi.get_path_name());c.get_owner().modify();c.modify();c.set_material(0,mi);s['water_assets'] += [x.get_path_name() for x in [cube,mat,mi]];N.write(H/'water-binding.json',s['water']);r.update(result='CURRENT_HOME_GEOLOGY_AND_PLANT_REFLECTION_SAVED',compile_errors=errors)
 elif mode=='SAVE':
  assert s.get('contacts') and s.get('roots_applied') and s.get('water');after=O.observe(U,V);delta=verify(s,after)
  for path in list(s['meshes'].values())+s.get('water_assets',[]):assert U.EditorAssetLibrary.save_loaded_asset(U.load_asset(path),False)
  assert U.EditorLoadingAndSavingUtils.save_map(world,N.MAP) and U.EditorLoadingAndSavingUtils.load_map(N.MAP);persisted=O.observe(U,V);assert stable(persisted)==stable(after);N.clean_world();s.update(saved=True,after=persisted);(H/'world-after.json.gz').write_bytes(gzip.compress(json.dumps(persisted).encode(),mtime=0))
  paths=['unreal/SeaplaneVR/Content/'+p[6:].split('.')[0]+'.uasset' for p in list(s['meshes'].values())+s.get('water_assets',[])];r.update(result='HOME_NATURAL_CREST_SAVED_REOPENED',world_delta=delta,map_sha256=N.sha(N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap'),packages={p:N.sha(N.ROOT/p) for p in paths},source_blends={'HomeNaturalCrest.blend':N.sha(H/'HomeNaturalCrest.blend')});N.write(H/'saved-manifest.json',r)
 elif mode=='CLOSE_SAVED':
  assert s.get('saved') and stable(O.observe(U,V))==stable(s['after']);N.clean_world();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);actors.clear_actor_selection_set();r['result']='SAVED_HOME_CREST_SESSION_CLOSED';N.write(H/(run_id+'.json'),r);U.SystemLibrary.execute_console_command(world,'QUIT_EDITOR');return json.dumps(r)
 elif mode.startswith('GEOMETRY_'):
  key=mode[9:];t=next(t for t in s['targets'] if t['key'].upper()==key);m=U.load_asset(t['mesh']);sections=[]
  for i in range(m.get_num_sections(0)):
   d=U.ProceduralMeshLibrary.get_section_from_static_mesh(m,0,i);sections.append(dict(vertices=[N.xyz(v) for v in d[0]],triangles=list(d[1]),material_index=m.get_section_info_map().get(0,i).material_index if hasattr(m,'get_section_info_map') else i))
  p=H/(t['key']+'-mesh.json.gz');p.write_bytes(gzip.compress(json.dumps(dict(metadata=t,sections=sections)).encode(),mtime=0));r.update(result='CURRENT_CREST_GEOMETRY_CAPTURED',key=t['key'],file=p.name,sha256=N.sha(p))
 elif mode.startswith('POSE_'):
  v=read(H/'views.json')[mode[5:].lower()];p=v['position_cm'];d=[b-a for a,b in zip(p,v['target_cm'])];rot=U.Rotator(math.degrees(math.atan2(d[2],math.hypot(d[0],d[1]))),math.degrees(math.atan2(d[1],d[0])),0);ed.set_level_viewport_camera_info(U.Vector(*p),rot);level.editor_set_game_view(True);actors.clear_actor_selection_set();r['result']='SCENERY_CAMERA_SET'
 elif mode=='CLOSE_READONLY':
  assert stable(O.observe(U,V))==stable(s['before']);N.clean_world();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);actors.clear_actor_selection_set();r['result']='READ_ONLY_CREST_SESSION_CLOSED';N.write(H/(run_id+'.json'),r);U.SystemLibrary.execute_console_command(world,'QUIT_EDITOR');return json.dumps(r)
 else:raise ValueError(mode)
 verify(s,O.observe(U,V));N.write(H/(run_id+'.json'),r);return json.dumps(r)
