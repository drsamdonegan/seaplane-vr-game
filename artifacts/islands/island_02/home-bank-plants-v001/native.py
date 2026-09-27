from pathlib import Path
import os,json,gzip,math,runpy,traceback,copy
H=Path(__file__).parent;P=H.with_name('home-low-shore-v001');KEY='_aaa219_bank_plants'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def stable(w):return runpy.run_path(str(H.with_name('two-island-art-v001')/'native.py'))['stable_world'](w)

def verify(s,w):
 a=copy.deepcopy(w)
 if s.get('applied'):
  for actor in a['actors'].values():
   if not actor['label'].startswith('HomeArt_Canopy_SM_Veg_small_tree'):continue
   for c in actor['components'].values():
    if not c.get('mesh'):continue
    c['mesh']={v:k for k,v in s['meshes'].items()}[c['mesh']]
    for key in ['materials','override_materials']:c[key]=[{v:k for k,v in s['materials'].items()}[m] for m in c[key]]
 assert stable(a)==stable(s['before']),'Out-of-scope scene change'
def main(N,mode,run_id):
 try:return operate(N,mode,run_id)
 except Exception:
  r=dict(mode=mode,error=traceback.format_exc());N.write(H/(run_id+'-failure.json'),r);return json.dumps(r)
def operate(N,mode,run_id):
 U=N.U;assert os.getpid()==read(H/'editor-owner-fix.json')['pid']
 if mode=='OPEN_FIX':mode='OPEN'
 if mode=='PIE_SURVEY':
  assert U.get_editor_subsystem(U.LevelEditorSubsystem).is_in_play_in_editor();world=U.EditorLevelLibrary.get_game_world();assert world;rows=[]
  for a in U.GameplayStatics.get_all_actors_of_class(world,U.Actor):
   if not a.get_actor_label().startswith('HomeArt_Canopy_SM_Veg_small_tree'):continue
   for c in a.get_components_by_class(U.HierarchicalInstancedStaticMeshComponent):
    center,extent,_=U.SystemLibrary.get_component_bounds(c)
    rows.append(dict(label=a.get_actor_label(),actor=a.get_path_name(),mesh=c.static_mesh.get_path_name(),instances=c.get_instance_count(),poses=[N.pose(c.get_instance_transform(i,True)) for i in range(c.get_instance_count())],bounds=[N.xyz(center-extent),N.xyz(center+extent)],visible=c.is_visible(),hidden=c.get_editor_property('hidden_in_game'),cull=list(c.get_cull_distances())))
  r=dict(mode=mode,result='SIMULATED_SCENERY_PLANTS_INSPECTED',rows=rows,flight_inputs=False,cvars={k:U.SystemLibrary.get_console_variable_string_value(k) for k in ['foliage.DensityScale','foliage.CullDistanceScale','foliage.MinimumScreenSize','foliage.ForceLOD','r.ViewDistanceScale']});N.write(H/'pie-survey.json',r);N.write(H/(run_id+'.json'),r);return json.dumps(dict(result=r['result'],groups=len(rows)))
 world=N.clean_world(mode=='OPEN');O=N.module('assign_production_cockpit');V=N.module('make_navigation_scene');ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);actors=U.get_editor_subsystem(U.EditorActorSubsystem);s=getattr(U,KEY,None);r=dict(mode=mode,pid=os.getpid())
 if mode=='INSPECT_REFRESH':
  w=O.observe(U,V);(H/'world-refreshed.json.gz').write_bytes(gzip.compress(json.dumps(w).encode(),mtime=0));N.write(H/(run_id+'.json'),dict(result='REFRESH_SCENE_INSPECTED'));return json.dumps(dict(result='REFRESH_SCENE_INSPECTED'))
 if mode=='OPEN':
  assert s is None;w=O.observe(U,V);expected=json.loads(gzip.decompress((P/'world-after.json.gz').read_bytes()));assert stable(w)==stable(expected)
  s=dict(before=w,camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view());setattr(U,KEY,s)
  (H/'world-before.json.gz').write_bytes(gzip.compress(json.dumps(w).encode(),mtime=0));r.update(result='CURRENT_SCENE_INSPECTED',actors=len(w['actors']))
 elif mode=='INSPECT_MESH_PARTIAL':
  sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem);src=U.load_asset(read(H/'material-survey.json')[0]['mesh']);dst=U.load_asset('/Game/SeaplaneVR/Islands/HomeBankPlants_V1/'+src.get_name()+'_Bounds01');assert dst
  fn=runpy.run_path(str(H/'prepare-bounds.py'))['mesh_fingerprint'];a=U.ProceduralMeshLibrary.get_section_from_static_mesh(src,0,0);b=U.ProceduralMeshLibrary.get_section_from_static_mesh(dst,0,0)
  r.update(result='PARTIAL_MESH_INSPECTED',source=fn(N,src),candidate=fn(N,dst),tangent_source=str(a[4][0]),tangent_copy=str(b[4][0]),tangent_export=a[4][0].export_text(),candidate_bounds=[N.xyz(dst.get_bounding_box().min),N.xyz(dst.get_bounding_box().max)])
  N.write(H/'partial-mesh-proof.json',r)
 elif mode=='INSPECT_PARTIAL':
  E=U.MaterialEditingLibrary;rows=[]
  for path in U.EditorAssetLibrary.list_assets('/Game/SeaplaneVR/Islands/HomeBankPlants_V1',False,False):
   mat=U.load_asset(path);rows.append(dict(path=path,cls=mat.get_class().get_name(),nodes=[dict(name=n.get_name(),cls=n.get_class().get_name(),pins=[str(x) for x in E.get_material_expression_input_names(n)]) for n in E.get_material_expressions(mat)]))
  N.write(H/'partial-bounds-material.json',rows);r.update(result='PARTIAL_UNASSIGNED_ASSETS_INSPECTED',assets=len(rows))
 elif mode in ['PREPARE_BOUNDS','RECOVER_PREPARE_BOUNDS']:
  assert s and not s.get('meshes');verify(s,O.observe(U,V));r.update(runpy.run_path(str(H/'prepare-bounds.py'))['run'](N,s,H,mode.startswith('RECOVER')))
 elif mode=='FINISH_MESH_BOUNDS':
  assert s and not s.get('meshes');verify(s,O.observe(U,V));r.update(runpy.run_path(str(H/'prepare-bounds.py'))['finish_meshes'](N,s,H))
 elif mode=='APPLY_BOUNDS':
  assert s.get('meshes') and not s.get('applied');verify(s,O.observe(U,V));groups=0
  for a in actors.get_all_level_actors():
   if not a.get_actor_label().startswith('HomeArt_Canopy_SM_Veg_small_tree'):continue
   for c in a.get_components_by_class(U.HierarchicalInstancedStaticMeshComponent):
    mats=[m.get_path_name() for m in c.get_materials()];a.modify();c.modify();assert c.set_static_mesh(U.load_asset(s['meshes'][c.static_mesh.get_path_name()]))
    for i,path in enumerate(mats):c.set_material(i,U.load_asset(s['materials'][path]))
    groups+=1
  assert groups==3;s['applied']=True;r.update(result='UNSAVED_HOME_BANK_BOUND_PREVIEW',groups=groups)
 elif mode=='SAVE_BOUNDS':
  assert s.get('applied') and not s.get('saved');assert read(H/'visual-review.json')['native_reviewed'];proof=read(H/'candidate-bounds-check.json');assert sum(x['instances'] for x in proof)==12
  before=O.observe(U,V);verify(s,before);mp=N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap';assert N.sha(mp)==read(H/'before.json')['map_sha256']
  backup=H/'JourneyBeforeBankPlants.umap.rollback';assert not backup.exists();backup.write_bytes(mp.read_bytes())
  for path,digest in read(H/'original-plant-assets.json').items():assert N.sha(N.ROOT/path)==digest
  assert U.EditorLoadingAndSavingUtils.save_map(world,N.MAP) and U.EditorLoadingAndSavingUtils.load_map(N.MAP);after=O.observe(U,V);assert stable(after)==stable(before);s.update(saved=True,after=after)
  (H/'world-after.json.gz').write_bytes(gzip.compress(json.dumps(after).encode(),mtime=0));packages={}
  for path in list(s['materials'].values())+list(s['meshes'].values()):
   p='unreal/SeaplaneVR/Content/'+path[6:].split('.')[0]+'.uasset';packages[p]=N.sha(N.ROOT/p)
  r.update(result='HOME_BANK_PLANTS_SAVED_REOPENED',map_sha256=N.sha(mp),packages=packages,actor_count=len(after['actors']),changed_mesh_bindings=3,changed_material_bindings=9,placements_exact=True,all_other_observed_scene_fields_exact=True,packaged_validation_pending=True,source_geometry='Original SmallPlants_V1 Blender source and all four native LOD geometries retained exactly; only bounds/material derivatives changed')
  N.write(H/'saved-manifest.json',r)
 elif mode=='CLOSE_SAVED':
  assert s.get('saved');verify(s,O.observe(U,V));N.clean_world();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);actors.clear_actor_selection_set();r['result']='SAVED_HOME_BANK_PLANTS_SESSION_CLOSED';N.write(H/(run_id+'.json'),r);U.SystemLibrary.execute_console_command(world,'QUIT_EDITOR');return json.dumps(r)
 elif mode=='RESTORE_PREVIEW':
  assert s.get('applied');assert N.sha(N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap')==read(H/'before.json')['map_sha256'];assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);s['applied']=False;r['result']='UNSAVED_PREVIEW_RESTORED_FROM_ORIGINAL_MAP'
 elif mode=='REBUILD_TREES':
  assert s.get('applied');verify(s,O.observe(U,V));U.SystemLibrary.execute_console_command(world,'foliage.RebuildFoliageTrees');r['result']='HISM_TREES_REBUILT_WITHOUT_TRANSFORM_ROUNDTRIP'
 elif mode=='REFRESH_BOUNDS':
  assert s.get('applied');helper=N.module('new_island_hism_review');count=0
  for a in actors.get_all_level_actors():
   if not a.get_actor_label().startswith('HomeArt_Canopy_SM_Veg_small_tree'):continue
   for c in a.get_components_by_class(U.HierarchicalInstancedStaticMeshComponent):
    helper.refresh(c,[c.get_instance_transform(i,True) for i in range(c.get_instance_count())]);count+=1
  assert count==3;r.update(result='THREE_PLANT_GROUPS_SAME_POSE_REFRESHED')
 elif mode=='BOUNDS_CHECK':
  assert s.get('applied');helper=N.module('new_island_hism_review');rows=[]
  for a in actors.get_all_level_actors():
   if not a.get_actor_label().startswith('HomeArt_Canopy_SM_Veg_small_tree'):continue
   for c in a.get_components_by_class(U.HierarchicalInstancedStaticMeshComponent):rows.append(helper.check(N,c,[c.get_instance_transform(i,True) for i in range(c.get_instance_count())]))
  N.write(H/'candidate-bounds-check.json',rows);r.update(result='TWELVE_PLANT_BOUNDS_PASS',groups=len(rows),spatial_queries=sum(len(x['spatial_queries']) for x in rows))
 elif mode=='MATERIAL_SURVEY':
  rows=[];sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem)
  for a in actors.get_all_level_actors():
   if not a.get_actor_label().startswith('HomeArt_Canopy_SM_Veg_small_tree'):continue
   for c in a.get_components_by_class(U.HierarchicalInstancedStaticMeshComponent):
    mesh=c.static_mesh;box=mesh.get_bounding_box();mats=[]
    for m in c.get_materials():
     mats.append(dict(path=m.get_path_name(),properties={k:str(m.get_editor_property(k)) for k in ['max_world_position_offset_displacement','dithered_lod_transition','used_with_instanced_static_meshes','two_sided','shading_model']},references=list(U.EditorAssetLibrary.find_package_referencers_for_asset(m.get_path_name(),True))))
    rows.append(dict(label=a.get_actor_label(),mesh=mesh.get_path_name(),mesh_bounds=[N.xyz(box.min),N.xyz(box.max)],screens=list(sub.get_lod_screen_sizes(mesh)),triangles=[mesh.get_num_triangles(i) for i in range(mesh.get_num_lods())],materials=mats,scales=[N.xyz(c.get_instance_transform(i,True).scale3d) for i in range(c.get_instance_count())],component_properties={k:str(c.get_editor_property(k)) for k in ['bounds_scale','evaluate_world_position_offset','world_position_offset_disable_distance','instance_lod_distance_scale']}))
  N.write(H/'material-survey.json',rows);r.update(result='FRESH_LOD_MATERIAL_BOUNDS_INSPECTED',groups=len(rows))
 elif mode=='SURVEY':
  rows=[];helper=N.module('new_island_hism_review')
  for a in actors.get_all_level_actors():
   if not (a.get_actor_label().startswith('HomeArt_') or a.get_actor_label().startswith('NAV_Veg_SM_Veg_small_tree') or a.get_actor_label().startswith('Island02_Canopy_SM_Veg_small_tree')):continue
   for c in a.get_components_by_class(U.HierarchicalInstancedStaticMeshComponent):
    row=dict(actor=a.get_path_name(),label=a.get_actor_label(),component=c.get_path_name(),cls=a.get_class().get_path_name(),mesh=c.static_mesh.get_path_name(),instances=c.get_instance_count(),poses=[N.pose(c.get_instance_transform(i,True)) for i in range(c.get_instance_count())],properties={},actor_properties={})
    for key in ['instance_start_cull_distance','instance_end_cull_distance','enable_density_scaling','can_enable_density_scaling','bounds_scale','cached_max_draw_distance','ld_max_draw_distance','never_distance_cull','allow_cull_distance_volume','visible','hidden_in_game','is_editor_only','num_built_instances','num_built_render_instances','built_instance_bounds','unbuilt_instance_bounds','instancing_random_seed']:
     try:
      value=c.get_editor_property(key);row['properties'][key]=value if isinstance(value,(bool,int,float,str)) else str(value)
     except Exception as e:row['properties'][key]=dict(unavailable=str(e))
    for key in ['is_editor_only_actor','hidden','tags']:
     try:row['actor_properties'][key]=str(a.get_editor_property(key))
     except Exception as e:row['actor_properties'][key]=dict(unavailable=str(e))
    center,extent,_=U.SystemLibrary.get_component_bounds(c);row['bounds']=[N.xyz(center-extent),N.xyz(center+extent)]
    if a.get_actor_label().startswith('HomeArt_Canopy_SM_Veg_small_tree'):
     try:row['bounds_check']=helper.check(N,c,[c.get_instance_transform(i,True) for i in range(c.get_instance_count())])
     except Exception as e:row['bounds_check']=dict(error=str(e))
    rows.append(row)
  N.write(H/'plant-survey.json',rows);r.update(result='HOME_PLANT_PROPERTIES_BOUNDS_INSPECTED',groups=len(rows))
 elif mode.startswith('POSE_'):
  v=read(H/'views.json')[mode[5:].lower()];p=v['position_cm'];d=[b-a for a,b in zip(p,v['target_cm'])];rot=U.Rotator(math.degrees(math.atan2(d[2],math.hypot(d[0],d[1]))),math.degrees(math.atan2(d[1],d[0])),0);ed.set_level_viewport_camera_info(U.Vector(*p),rot);level.editor_set_game_view(True);actors.clear_actor_selection_set();r['result']='BANK_PLANTS_VIEW_SET'
 elif mode=='CLOSE_READONLY':
  assert stable(O.observe(U,V))==stable(s['before']);N.clean_world();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);actors.clear_actor_selection_set();r['result']='READ_ONLY_PLANT_SESSION_CLOSED';N.write(H/(run_id+'.json'),r);U.SystemLibrary.execute_console_command(world,'QUIT_EDITOR');return json.dumps(r)
 else:raise ValueError(mode)
 if s:verify(s,O.observe(U,V))
 N.write(H/(run_id+'.json'),r);return json.dumps(r)
