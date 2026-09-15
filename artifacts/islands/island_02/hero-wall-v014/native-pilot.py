"""Serial Unreal MCP: four cliff sections plus27declared plant translations; preview only."""

from pathlib import Path

import gc,gzip,json,os,re,math,traceback

STATE='_island02_hero_wall_v14_trial'

EXPECTED_MAP='77b3bdf87843677445d481ddfaec8e445bdd762433f454182ee4e8437c1b9386'

DEST='/Game/SeaplaneVR/Islands/Island02/HeroWall_V14'



def validated_plants(N,directory,export):

 C=N.module('new_island_canopy_placement');p=C.recipe();terrain,base=C.source(N,p)

 assert N.sha(directory/'plant-manifest.json')==export['plants_sha256']

 r=json.loads((directory/'plant-manifest.json').read_text());assert r['source_sha256']==export['source_sha256']

 assert r['count']==base['count']==822 and r['counts']==base['counts'] and not r['failed_roots']

 changes={x['id']:x for x in r['changes']};assert sorted(changes)==[51, 68, 131, 133, 154, 156, 160, 166, 192, 209, 274, 282, 365, 409, 430, 482, 483, 489, 513, 554, 560, 563, 565, 589, 626, 749, 799]

 assert [x['id'] for x in r['placements']]==list(range(822))

 for before,after in zip(base['placements'],r['placements']):

  if before['id'] not in changes:assert before==after

  else:

   delta=changes[before['id']];assert delta['before']==before and delta['after']==after

   assert all(before[k]==after[k] for k in before if k not in ('location_m','ground_z_m','root_relief_m','bounds_m'))

   assert math.dist([before['location_m'][i]+delta['delta_m'][i] for i in range(3)],after['location_m'])<1e-8

  assert after['ground_z_m']>=p['distribution']['minimum_height_m'] and after['root_relief_m']<=p['distribution']['maximum_root_relief_m']

  assert abs(after['ground_z_m']-after['location_m'][2]-p['distribution']['root_sink_m'])<1e-6

  assert not any(all(after['bounds_m'][0][a]<=q['high'][a] and after['bounds_m'][1][a]>=q['low'][a] for a in range(3)) for q in p['protected_prisms_m'])

 for key in changes:

  a=r['placements'][key]

  for b in r['placements']:

   if a['id']!=b['id']:assert math.dist(a['location_m'][:2],b['location_m'][:2])+1e-6>=p['distribution']['spacing_factor']*(a['radius_m']+b['radius_m'])

 return C,p,terrain,r,changes



def main(N,mode,run_id):
 if mode.startswith('COST_'):
  import importlib.util
  path=Path(__file__).parent/'cost.py';spec=importlib.util.spec_from_file_location('_hero_v14_cost',path);M=importlib.util.module_from_spec(spec);spec.loader.exec_module(M);return M.main(N,mode,run_id)

 if mode in ('MOTION_START','MOTION_STATUS','MOTION_CANCEL'):
  import importlib.util
  path=Path(__file__).parent/'motion.py';spec=importlib.util.spec_from_file_location('_hero_v14_motion',path);M=importlib.util.module_from_spec(spec);spec.loader.exec_module(M);return M.main(N,mode,run_id)
 assert mode in ('INSPECT','IMPORT','APPLY','CHECK','RESTORE','VIEW_INNER','VIEW_DETAIL','VIEW_AERIAL') and re.fullmatch('[a-z0-9-]{1,70}',run_id)

 U=N.U;directory=N.ROOT/'artifacts/islands/island_02/hero-wall-v014';out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False)

 p=json.loads((N.ROOT/'scripts/game/new_island_massing_v25.json').read_text());export=json.loads((directory/'export-manifest.json').read_text());rows=export['meshes']

 map_file=N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap';V=N.module('make_navigation_scene')

 def observe():return N.module('assign_production_cockpit').observe(U,V)

 def target(row):

  found=[a for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors() if a.get_actor_label()=='Island02_'+row['name'] and isinstance(a,U.StaticMeshActor)]

  assert len(found)==1 and 'island_02' in [str(t) for t in found[0].tags];return found[0]

 result={'mode':mode,'pid':os.getpid(),'result':'FAIL','author_sha256':N.sha(Path(__file__))}

 try:

  assert N.sha(map_file)==EXPECTED_MAP

  if mode.startswith('VIEW_'):

   N.clean_world(False);views=json.loads((N.ROOT/'scripts/game/new_island_art_views.json').read_text())['views'];views['rock_detail']={'position':[-12,206,4],'target':[-15,244,24]}

   name={'VIEW_INNER':'inner_wall','VIEW_DETAIL':'rock_detail','VIEW_AERIAL':'whole_island'}[mode];p['review_cameras_local_m']=views

   result.update(N.capture_view(p,out,name));result['view_definition']=views[name]

  elif mode=='CHECK':

   state=getattr(U,STATE,None);assert state and state['pid']==os.getpid() and N.packages()==state['packages']

   V.C.equal(observe(),state['after'],'Owned preview before deferred check');before=state['before']

   C,cp,terrain,plants,changes=validated_plants(N,directory,export);F=N.module('place_foliage_rollout')

   substitutions={DEST+'/'+row['native_name']+'.'+row['native_name']:p['native_directory']+'/'+row['name']+'.'+row['name'] for row in rows};plant_components={}

   for a in C.actors(N):

    name=a.get_actor_label().removeprefix('Island02_Canopy_');c=F.live_hism(a);indices=[i for i,row in enumerate([x for x in plants['placements'] if x['prototype']==name]) if row['id'] in changes]

    if indices:plant_components[c.get_path_name()]=indices

   result['canopy']=C.verify_rows(N,cp,out,terrain,plants)

   after=observe();normalized=json.loads(json.dumps(after))

   for a in normalized['actors'].values():

    for key,c in a['components'].items():

     if c.get('mesh') in substitutions:c['mesh']=substitutions[c['mesh']]

     if key in plant_components:

      old=before['actors'][a['components'][key]['actor']]['components'][key]

      for i in plant_components[key]:c['instance_local_transforms'][i]=old['instance_local_transforms'][i]

      c['instance_transforms_sha256']=V.C.digest(c['instance_local_transforms'])

   V.C.equal(normalized,before,'Only the four declared mesh references and27verified plant translations may change')

   world=N.clean_world(False);routes=N.route_queries(world,p);N.write(out/'route-sweeps.json',routes);assert not any(x['hit']['blocking_hit'] for x in routes);result['route_sweeps']=len(routes)

   H=N.module('probe_journey_spawn');contacts=[];rays=json.loads((directory/'source-contact-rays.json').read_text());assert rays['source_sha256']==export['source_sha256']

   for q in rays['rays']:

    r=H.hit_record(U,U.SystemLibrary.line_trace_single_by_profile(world,N.local_world(p,q['start_m']),N.local_world(p,q['end_m']),U.Name('PhysicsActor'),True,[],U.DrawDebugTrace.NONE,False));error=math.dist(r['impact_point_cm'],N.xyz(N.local_world(p,q['hit_m']))) if r['blocking_hit'] else None

    contacts.append({'label':q['label'],'hit':r,'error_cm':error});assert error is not None and error<2

   N.write(out/'cliff-contacts.json',contacts);result['contacts']=len(contacts);result['maximum_contact_error_cm']=max(x['error_cm'] for x in contacts)

   result['jetty']=N.module('new_island_jetty_native').verify_optional(world,out);result['preservation'],after=N.preserve_home(p,True)

   assert N.packages()==state['packages'] and N.sha(map_file)==EXPECTED_MAP;result.update(result='HERO_APPLIED_UNSAVED',terrain_mesh_changes=len(rows),plant_translations=len(changes),restore_required=True)



  elif mode=='RESTORE':

   state=getattr(U,STATE,None);assert state and state['pid']==os.getpid() and N.packages()==state['packages']

   V.C.equal(observe(),state['after'],'Owned preview before restoration')

   dirty=[x.get_path_name() for x in list(U.EditorLoadingAndSavingUtils.get_dirty_content_packages())+list(U.EditorLoadingAndSavingUtils.get_dirty_map_packages())];assert all(x==N.MAP for x in dirty)

   gc.collect();assert U.EditorLoadingAndSavingUtils.load_map(str(map_file));N.clean_world();V.C.equal(observe(),state['before'],'Exact saved world restored')

   assert N.packages()==state['packages'] and N.sha(map_file)==EXPECTED_MAP

   C=N.module('new_island_canopy_placement');result['canopy']=C.verify(N,C.recipe(),out)

   setattr(U,STATE,None);result.update(result='HERO_EXACT_WORLD_RESTORED',map_sha256=EXPECTED_MAP)

  else:

   assert not getattr(U,STATE,None);N.clean_world();assert N.sha(directory/'DriftwoodCove_HeroWall.blend')==export['source_sha256']

   assert N.sha(directory/'native-expectations.json')==export['expectations_sha256'] and N.sha(directory/'source-contact-rays.json')==export['contacts_sha256']

   for row in rows:assert N.sha(directory/(row['name']+'.fbx'))==row['fbx_sha256']

   root_review=json.loads((directory/'source-scope-root-review.json').read_text());geo=json.loads((directory/'geometry-review.json').read_text())

   assert root_review['candidate_sha256']==geo['source_sha256']==export['source_sha256'] and not root_review['failed_roots'] and root_review['root_count']==822

   assert all(not x['proper_intersections'] and not x['zero_area_triangles'] for x in geo['records'])

   C,cp,terrain,plants,changes=validated_plants(N,directory,export)

   for row in rows:assert target(row).static_mesh_component.static_mesh.get_path_name()==p['native_directory']+'/'+row['name']+'.'+row['name']

   if mode=='INSPECT':

    result['geometry']=N.verify_destination(p);result['canopy']=C.verify(N,cp,out);result['preservation'],before=N.preserve_home(p,True)

    N.write(out/'world-before.json',before);result.update(result='HERO_INSPECTED',source_sha256=export['source_sha256'],plant_moves=len(changes))

   elif mode=='IMPORT':

    before=N.packages();before_world=observe();imported_rows=[];owned=[]

    for row in rows:

     old_mesh=target(row).static_mesh_component.static_mesh;path=DEST+'/'+row['native_name'];owned.append(DEST.removeprefix('/Game/')+'/'+row['native_name']+'.uasset')

     if not U.EditorAssetLibrary.does_asset_exist(path):

      I=N.module('import_s21');I.FBX=str(directory/(row['name']+'.fbx'));I.DEST=DEST;override,settings=I.get_fbx_pipeline();I.import_fbx(override)

     mesh=U.load_asset(path);assert isinstance(mesh,U.StaticMesh)

     assert Path(mesh.get_editor_property('asset_import_data').get_first_filename()).resolve()==(directory/(row['name']+'.fbx')).resolve()

     old_slots=list(old_mesh.get_editor_property('static_materials'));slots=list(mesh.get_editor_property('static_materials'));assert [str(s.material_slot_name) for s in slots]==[str(s.material_slot_name) for s in old_slots]

     body=mesh.get_editor_property('body_setup');body.set_editor_property('collision_trace_flag',U.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE);body.set_editor_property('double_sided_geometry',True)

     sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem);build=sub.get_lod_build_settings(mesh,0)

     for key,value in dict(generate_lightmap_u_vs=False,recompute_normals=False,recompute_tangents=False,use_full_precision_u_vs=True).items():build.set_editor_property(key,value)

     sub.set_lod_build_settings(mesh,0,build)

     for i,s in enumerate(old_slots):mesh.set_material(i,s.material_interface)

     U.EditorAssetLibrary.set_metadata_tag(mesh,'SeaplaneVR.IslandId','island_02');U.EditorAssetLibrary.set_metadata_tag(mesh,'SeaplaneVR.SourceFbxSha256',row['fbx_sha256']);assert U.EditorAssetLibrary.save_loaded_asset(mesh,False)

     imported_rows.append(N.verify_mesh(mesh,row,directory))

    after=N.packages();assert all(after.get(k)==v for k,v in before.items() if k not in owned);added=sorted(set(after)-set(before));assert all(k.startswith(DEST.removeprefix('/Game/')+'/') for k in added)

    N.clean_world();V.C.equal(observe(),before_world,'Imports preserve entire world');result.update(result='HERO_IMPORTED_UNBOUND',new_packages=added,geometry=imported_rows)

   else:

    result['geometry']=[]

    for row in rows:

     mesh=U.load_asset(DEST+'/'+row['native_name']);assert mesh and U.EditorAssetLibrary.get_metadata_tag(mesh,'SeaplaneVR.SourceFbxSha256')==row['fbx_sha256'];result['geometry'].append(N.verify_mesh(mesh,row,directory))

    before=observe();state={'pid':os.getpid(),'before':before,'packages':N.packages()};setattr(U,STATE,state);N.write(out/'packages-before.json',state['packages']);(out/'world-before.json.gz').write_bytes(gzip.compress(json.dumps(before).encode()))

    try:

     substitutions={};plant_components={};F=N.module('place_foliage_rollout')

     with U.ScopedEditorTransaction('Preview complete rear cliff face with supported plants'):

      for row in rows:

       a=target(row);c=a.static_mesh_component;old=c.static_mesh.get_path_name();mesh=U.load_asset(DEST+'/'+row['native_name']);materials=list(c.get_materials());c.set_static_mesh(mesh)

       for i,material in enumerate(materials):c.set_material(i,material)

       substitutions[mesh.get_path_name()]=old

      for a in C.actors(N):

       name=a.get_actor_label().removeprefix('Island02_Canopy_');c=F.live_hism(a);expected=[x for x in plants['placements'] if x['prototype']==name];indices=[]

       for i,row in enumerate(expected):

        if row['id'] in changes:

         assert c.update_instance_transform(i,C.transform(N,terrain,row),True,True,True);indices.append(i)

       if indices:plant_components[c.get_path_name()]=indices

     result.update(result='HERO_PREVIEW_AWAITING_SETTLED_CHECK',terrain_mesh_changes=len(rows),plant_translations=len(changes),restore_required=True,next_mode='CHECK')

    finally:

     state['after']=observe();(out/'world-preview.json.gz').write_bytes(gzip.compress(json.dumps(state['after']).encode()))

  N.write(out/'result.json',result);return json.dumps(result)

 except Exception:

  result['error']=traceback.format_exc();result['restore_required']=bool(getattr(U,STATE,None));N.write(out/'result.json',result);raise

