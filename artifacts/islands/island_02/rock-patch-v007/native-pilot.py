"""Serial Unreal MCP: isolated import and reversible one-sector visual comparison."""
from pathlib import Path
import gc,gzip,json,os,re,math,traceback
STATE='_island02_rock_patch_v7_trial'
EXPECTED_MAP='77b3bdf87843677445d481ddfaec8e445bdd762433f454182ee4e8437c1b9386'
DEST='/Game/SeaplaneVR/Islands/Island02/RockPatch_V7'
NATIVE_NAME='SM_Island02_Sector_08_StitchedVolume'

def main(N,mode,run_id):
 assert mode in ('INSPECT','IMPORT','APPLY','RESTORE','VIEW_DETAIL') and re.fullmatch('[a-z0-9-]{1,70}',run_id)
 U=N.U;directory=N.ROOT/'artifacts/islands/island_02/rock-patch-v007'
 out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False)
 p=json.loads((N.ROOT/'scripts/game/new_island_massing_v25.json').read_text())
 export=json.loads((directory/'export-manifest.json').read_text());row=export
 map_file=N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap'
 def observe():return N.module('assign_production_cockpit').observe(U,N.module('make_navigation_scene'))
 def target():
  actors=[a for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors()
   if 'island_02' in [str(t) for t in a.tags] and isinstance(a,U.StaticMeshActor)
   and a.static_mesh_component.static_mesh and a.static_mesh_component.static_mesh.get_name()==row['name']]
  assert len(actors)==1;return actors[0]
 result={'mode':mode,'pid':os.getpid(),'result':'FAIL','author_sha256':N.sha(Path(__file__))}
 try:
  assert N.sha(map_file)==EXPECTED_MAP
  if mode=='VIEW_DETAIL':
   N.clean_world(False)
   p['review_cameras_local_m']={'rock_detail':{'position':[-12,206,4],'target':[-15,244,24]}}
   result.update(N.capture_view(p,out,'rock_detail'))
   result['view_definition']=p['review_cameras_local_m']['rock_detail']
  elif mode=='RESTORE':
   state=getattr(U,STATE,None);assert state and state['pid']==os.getpid()
   assert N.packages()==state['packages']
   N.module('make_navigation_scene').C.equal(observe(),state['after'],'Owned patch preview before restoration')
   dirty=[x.get_path_name() for x in list(U.EditorLoadingAndSavingUtils.get_dirty_content_packages())+list(U.EditorLoadingAndSavingUtils.get_dirty_map_packages())]
   assert all(x==N.MAP for x in dirty)
   gc.collect();assert U.EditorLoadingAndSavingUtils.load_map(str(map_file))
   N.clean_world();N.module('make_navigation_scene').C.equal(observe(),state['before'],'Exact saved world restored')
   assert N.packages()==state['packages'] and N.sha(map_file)==EXPECTED_MAP
   setattr(U,STATE,None);result.update(result='ROCK_PATCH_EXACT_WORLD_RESTORED',map_sha256=EXPECTED_MAP)
  else:
   assert not getattr(U,STATE,None);N.clean_world()
   assert N.sha(directory/'DriftwoodCove_RockPatch.blend')==row['source_sha256']
   assert N.sha(directory/(row['name']+'.fbx'))==row['fbx_sha256']
   assert N.sha(directory/'native-expectations.json')==row['expectations_sha256']
   roots=json.loads((directory/'source-scope-root-review.json').read_text().removesuffix('\\n'))
   geometry=json.loads((directory/'geometry-review.json').read_text())
   assert not roots['failed_roots'] and roots['root_count']==822 and geometry['proper_segment_intersections']==0 and not geometry['missing_outside_triangles']
   actor=target();old_mesh=actor.static_mesh_component.static_mesh
   assert old_mesh.get_path_name()==p['native_directory']+'/'+row['name']+'.'+row['name']
   if mode=='INSPECT':
    result['retained_geometry']=N.verify_destination(p)
    result['preservation'],before=N.preserve_home(p,True)
    N.write(out/'target-before.json',before['actors'][actor.get_path_name()])
    result.update(result='ROCK_PATCH_INSPECTED',target_actor=actor.get_path_name(),target_mesh=old_mesh.get_path_name(),source=row['source_sha256'])
   elif mode=='IMPORT':
    before=N.packages();before_world=observe();path=DEST+'/'+NATIVE_NAME
    if not U.EditorAssetLibrary.does_asset_exist(path):
     I=N.module('import_s21');I.FBX=str(directory/(row['name']+'.fbx'));I.DEST=DEST
     override,settings=I.get_fbx_pipeline();I.import_fbx(override)
    mesh=U.load_asset(path);assert isinstance(mesh,U.StaticMesh)
    imported=Path(mesh.get_editor_property('asset_import_data').get_first_filename())
    assert imported.resolve()==(directory/(row['name']+'.fbx')).resolve()
    old_slots=list(old_mesh.get_editor_property('static_materials'));slots=list(mesh.get_editor_property('static_materials'))
    assert [str(s.material_slot_name) for s in slots]==[str(s.material_slot_name) for s in old_slots]
    body=mesh.get_editor_property('body_setup');body.set_editor_property('collision_trace_flag',U.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE);body.set_editor_property('double_sided_geometry',True)
    sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem);build=sub.get_lod_build_settings(mesh,0)
    for key,value in dict(generate_lightmap_u_vs=False,recompute_normals=False,recompute_tangents=False,use_full_precision_u_vs=True).items():build.set_editor_property(key,value)
    sub.set_lod_build_settings(mesh,0,build)
    for i,s in enumerate(old_slots):mesh.set_material(i,s.material_interface)
    U.EditorAssetLibrary.set_metadata_tag(mesh,'SeaplaneVR.IslandId','island_02')
    U.EditorAssetLibrary.set_metadata_tag(mesh,'SeaplaneVR.SourceFbxSha256',row['fbx_sha256'])
    assert U.EditorAssetLibrary.save_loaded_asset(mesh,False)
    result['geometry']=N.verify_mesh(mesh,row,directory)
    after=N.packages();owned_mesh=DEST.removeprefix('/Game/')+'/'+NATIVE_NAME+'.uasset'
    assert all(after.get(k)==v for k,v in before.items() if k!=owned_mesh)
    added=sorted(set(after)-set(before));assert all(k.startswith(DEST.removeprefix('/Game/')+'/') for k in added)
    N.clean_world();N.module('make_navigation_scene').C.equal(observe(),before_world,'Import preserves entire world')
    result.update(result='ROCK_PATCH_IMPORTED_UNBOUND',new_packages=added,mesh=path)
   else:
    mesh=U.load_asset(DEST+'/'+NATIVE_NAME);assert mesh
    assert U.EditorAssetLibrary.get_metadata_tag(mesh,'SeaplaneVR.SourceFbxSha256')==row['fbx_sha256']
    result['geometry']=N.verify_mesh(mesh,row,directory)
    before=observe();state={'pid':os.getpid(),'before':before,'packages':N.packages()};setattr(U,STATE,state)
    N.write(out/'packages-before.json',state['packages']);(out/'world-before.json.gz').write_bytes(gzip.compress(json.dumps(before).encode()))
    try:
     c=actor.static_mesh_component;materials=list(c.get_materials())
     with U.ScopedEditorTransaction('Preview one reconstructed limestone section'):
      c.set_static_mesh(mesh)
      for i,material in enumerate(materials):c.set_material(i,material)
     after=observe();key=actor.get_path_name()
     for name,value in before['actors'].items():
      if name!=key:N.module('make_navigation_scene').C.equal(after['actors'][name],value,'Unchanged actor '+name)
     N.module('make_navigation_scene').C.equal(after['world_defaults'],before['world_defaults'],'Unchanged world defaults')
     normalized=json.loads(json.dumps(after['actors'][key]).replace(mesh.get_path_name(),old_mesh.get_path_name()))
     N.module('make_navigation_scene').C.equal(normalized,before['actors'][key],'Only the target mesh reference may change')
     world=N.clean_world(False);routes=N.route_queries(world,p);assert not any(x['hit']['blocking_hit'] for x in routes)
     N.write(out/'route-sweeps.json',routes);result['route_sweeps']=len(routes)
     contacts=[];H=N.module('probe_journey_spawn')
     rays=json.loads((directory/'source-contact-rays.json').read_text())
     assert rays['source_array_sha256']==N.sha(directory/'joined-surface.npz')
     for q in rays['rays']:
      hit=U.SystemLibrary.line_trace_single_by_profile(world,N.local_world(p,q['start_m']),N.local_world(p,q['end_m']),U.Name('PhysicsActor'),True,[],U.DrawDebugTrace.NONE,False)
      r=H.hit_record(U,hit);error=math.dist(r['impact_point_cm'],N.xyz(N.local_world(p,q['hit_m']))) if r['blocking_hit'] else None
      contacts.append({'label':q['label'],'hit':r,'error_cm':error});assert error is not None and error<2
     N.write(out/'patch-contacts.json',contacts);result['contacts']=len(contacts);result['maximum_contact_error_cm']=max(x['error_cm'] for x in contacts)
     C=N.module('new_island_canopy_placement');result['canopy']=C.verify(N,C.recipe(),out)
     result['jetty']=N.module('new_island_jetty_native').verify_optional(world,out)
     result['preservation'],after=N.preserve_home(p,True)
     assert N.packages()==state['packages'] and N.sha(map_file)==EXPECTED_MAP
     result.update(result='ROCK_PATCH_APPLIED_UNSAVED',changed_actors=1,restore_required=True)
    finally:
     state['after']=observe();(out/'world-preview.json.gz').write_bytes(gzip.compress(json.dumps(state['after']).encode()))
  N.write(out/'result.json',result);return json.dumps(result)
 except Exception:
  result['error']=traceback.format_exc();result['restore_required']=bool(getattr(U,STATE,None));N.write(out/'result.json',result);raise
