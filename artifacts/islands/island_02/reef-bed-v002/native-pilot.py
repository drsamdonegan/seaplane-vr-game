"""A separate terrain-fitted scanned bedrock pilot, through serial official Unreal MCP."""
from pathlib import Path
import json,gzip,copy,os,runpy,traceback
H=Path(__file__).parent;KEY='_island02_reef_bed2';DEST='/Game/SeaplaneVR/Islands/Island02/ReefBed_V2Trial'
def main(N,mode,run_id):
 U=N.U;V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');F=N.module('place_foliage_rollout');W=N.module('new_island_water_native');E=U.MaterialEditingLibrary;ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);actors=U.get_editor_subsystem(U.EditorActorSubsystem);observe=lambda:O.observe(U,V);proof=json.loads((H/'baseline.json').read_text())['saved'];cfg=json.loads((H/'recipe.json').read_text());content=N.ROOT/'unreal/SeaplaneVR/Content';s=getattr(U,KEY,None);owners=[json.loads(p.read_text(encoding='utf-8-sig')) for p in (N.ROOT/'gates/mcp').glob('aaa47-reef-bed-*/editor-process.json')];assert sum(o['pid']==os.getpid() for o in owners)==1
 if mode in ('MOTION_STATUS','MOTION_CANCEL'):
  assert s and s.get('motion',{}).get('run_id')==run_id
  if mode.endswith('_CANCEL') and s['motion']['active']:s['motion']['finish']('Explicit cancellation')
  return json.dumps(s['motion']['record'])
 assert not s or not s.get('motion',{}).get('active')
 out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',pid=os.getpid(),mode=mode,whole_goal_accepted=False)
 def verify():
  N.clean_world(False);V.C.equal(observe(),s['after'],'Only declared new bedrock HISM');assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1.umap')==s.get('saved_map_sha',proof['map_sha256']);assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData.uasset')==proof['built_data_sha256'];assert W.graph_proof(N,U.load_asset(proof['parent']))[0]==proof['signature']
  for path,digest in s['asset_pins'].items():assert N.sha(content/path)==digest,path
 def poses():
  source=json.loads((H/'source-manifest.json').read_text());assert N.sha(H/'placements.json')==source['placements_sha256'] and N.sha(Path(source['source']))==source['sha256'];p=json.loads((H.with_name('massing-v035')/'runtime-config.json').read_text());q=U.Rotator(pitch=0,yaw=p['world_transform']['yaw_deg'],roll=0).quaternion();return [U.Transform(N.local_world(p,x['position_m']),(q*U.Quat(*x['quaternion_xyzw'])).rotator(),U.Vector(*x['scale'])) for x in json.loads((H/'placements.json').read_text())['rows']]
 def scope():
  world=observe();old=copy.deepcopy(world)
  if s.get('group'):
   row=s['group'];a=U.find_object(None,row['actor']);c=F.live_hism(a);assert c.get_path_name()==row['component'] and c.static_mesh.get_path_name()==cfg['mesh'] and c.get_material(0).get_path_name()==s['material'];assert c.get_collision_enabled()==U.CollisionEnabled.NO_COLLISION and not c.get_editor_property('generate_overlap_events') and not c.get_editor_property('cast_shadow');assert int(c.get_editor_property('instancing_random_seed'))==cfg['seed'];assert int(c.get_editor_property('instance_end_cull_distance'))==cfg['cull_end_cm'];F.actor_primitive_scope(a);errors=N.module('place_groundcover').verify_generated_poses([F.observed_pose(c.get_instance_transform(i,True)) for i in range(c.get_instance_count())],[F.observed_pose(t) for t in poses()]);old['actors'].pop(row['actor'])
  else:errors={}
  V.C.equal(old,s['before'],'Every original593 actor and field exact');s['after']=world;return dict(result='FRACTURED_BED_SCOPE_PASS',original_actors=593,added_actors=1 if s.get('group') else 0,poses=errors,old_reef_stones_exact=599,non_colliding=True)
 try:
  if mode=='INSPECT':
   assert not s;N.clean_world();world=observe();V.C.equal(world,json.loads(gzip.decompress((H/'world-baseline.json.gz').read_bytes())),'Current AAA45 world');mesh=U.load_asset(cfg['mesh']);assert mesh and mesh.get_num_lods()==4;material=mesh.get_material(0);sig,graph=W.graph_proof(N,material);assets={mesh.get_path_name(),material.get_path_name()}
   for node in graph['nodes']:
    t=node.get('properties',{}).get('texture')
    if isinstance(t,str) and t.startswith('/Game/'):assets.add(t)
   pins={path.split('.')[0][6:]+'.uasset':N.sha(content/(path.split('.')[0][6:]+'.uasset')) for path in assets};buffers=[]
   for lod in range(4):
    assert mesh.get_num_sections(lod)==1;v,i,n,uv,t=U.ProceduralMeshLibrary.get_section_from_static_mesh(mesh,lod,0);buffers.append(dict(lod=lod,vertices=[N.xyz(x) for x in v],indices=list(i),normals=[N.xyz(x) for x in n],uv=[[x.x,x.y] for x in uv]))
   (H/'native-mesh-buffers.json.gz').write_bytes(gzip.compress(json.dumps(buffers).encode(),mtime=0));s=dict(pid=os.getpid(),before=world,after=world,asset_pins=pins,camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),selected='Original');setattr(U,KEY,s);N.write(H/'native-inspection.json',dict(mesh=mesh.get_path_name(),material=material.get_path_name(),signature=sig,graph=graph,asset_pins=pins,triangles=[mesh.get_num_triangles(i) for i in range(4)],sections=[mesh.get_num_sections(i) for i in range(4)]));(H/'world-before.json.gz').write_bytes(gzip.compress(json.dumps(world).encode(),mtime=0));verify();r.update(result='FRACTURED_BED_NATIVE_INSPECTED',material=material.get_path_name(),signature=sig,triangles=[mesh.get_num_triangles(i) for i in range(4)])
  else:
   assert s and s['pid']==os.getpid();verify()
   if mode=='MESH_SETTINGS':
    mesh=U.load_asset(cfg['mesh']);sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem);rows=[]
    for lod in range(4):
     settings=sub.get_lod_build_settings(mesh,lod);rows.append(dict(lod=lod,settings={k:settings.get_editor_property(k) for k in ('recompute_normals','recompute_tangents','use_mikk_t_space','use_high_precision_tangent_basis','use_full_precision_u_vs')}))
    r.update(result='SCAN_MESH_SETTINGS_INSPECTED',lods=rows);N.write(H/'native-mesh-settings.json',r)
   elif mode=='PREPARE_MATERIAL':
    assert not s.get('material');r.update(runpy.run_path(str(H/'material.py'))['prepare'](N,H,DEST));s['material']=r['material'];verify()
   elif mode=='REFINE_FILL':
    assert s.get('group') and s['selected']=='ReefBed02' and not s.get('fill_refined');m=U.load_asset(s['material']);prior=json.loads((H/'material-prepared.json').read_text());sig,g=W.graph_proof(N,m);assert sig==prior['signature'];node=next(x for x in E.get_material_expressions(m) if isinstance(x,U.MaterialExpressionCustom) and x.get_editor_property('description')=='Underwater ambient fill preserves scanned relief');old=node.get_editor_property('code');assert old=='return C*0.5*smoothstep(30,180,-P.z);';new='return C*0.1*smoothstep(30,180,-P.z);';node.set_editor_property('code',new);errors=list(E.recompile_material(m));assert not errors;assert U.EditorAssetLibrary.save_loaded_asset(m,False);sig,after=W.graph_proof(N,m);wanted=copy.deepcopy(prior['graph']);matches=[x for x in wanted['nodes'] if x.get('properties',{}).get('code')==old];assert len(matches)==1;matches[0]['properties']['code']=new;V.C.equal(after,wanted,'Only underwater ambient fraction0.5 to0.1');s['fill_refined']=True;r.update(result='FRACTURED_BED_FILL_REFINED',material=s['material'],signature=sig,graph=after,ambient_fraction=.1,compile_errors=errors,native_cycle=3);N.write(H/'fill-refined.json',r);verify()
   elif mode=='APPLY':
    assert not s.get('group') and s.get('material');assert json.loads((H/'mesh-fidelity.json').read_text())['result']=='ALL_FOUR_LOD_SCAN_FIDELITY_PASS';mesh=U.load_asset(cfg['mesh']);bp=U.EditorAssetLibrary.load_blueprint_class(F.c.BP);a=actors.spawn_actor_from_class(bp,U.Vector(),U.Rotator());a.set_actor_label('Island02_ReefBed02_Ledge');a.set_editor_property('tags',[U.Name('island02:reef-bed-v002')]);a.set_folder_path(U.Name('SeaplaneVR/Island02/UnderwaterShelf'));roles=[str(x.get_editor_property('imported_material_slot_name')) for x in mesh.get_editor_property('static_materials')];F.populate_hism(a,dict(derivative_mesh_proposed=cfg['mesh'],material_mapping={k:s['material'] for k in roles}),dict(cast_shadow=False,instancing_seed=cfg['seed'],start_cull_distance_cm=cfg['cull_start_cm'],end_cull_distance_cm=cfg['cull_end_cm']),poses(),[]);c=F.live_hism(a);s['group']=dict(actor=a.get_path_name(),component=c.get_path_name(),mesh=cfg['mesh'],material=s['material'],count=c.get_instance_count());r.update(scope());s['selected']='ReefBed02';verify();N.write(H/'native-placement-proof.json',dict(group=s['group'],**r))
   elif mode=='SCOPE_PROOF':r.update(scope());verify();(out/'world-observed.json.gz').write_bytes(gzip.compress(json.dumps(observe()).encode(),mtime=0))
   elif mode.startswith('VIEW_'):
    views=json.loads((N.ROOT/'scripts/game/new_island_art_views.json').read_text())['views'];views.update(interior_oblique=dict(position=[-24,116,68],target=[0,187,-3]),reef_bed=dict(position=[-22,173,13],target=[-43,176,-7]),reef_near=dict(position=[-34,166,4.5],target=[-43,175,-6.8]),bowl_waterline=dict(position=[0,145,1.4],target=[0,238,20]),shelf_detail=dict(position=[4,217,2.2],target=[18,226,-.6]));name={'VIEW_OBLIQUE':'interior_oblique','VIEW_BED':'reef_bed','VIEW_NEAR':'reef_near','VIEW_BOWL':'bowl_waterline','VIEW_OVERHEAD':'lagoon_overhead','VIEW_SHELF':'shelf_detail','VIEW_BEACH':'beach_to_water'}[mode];p=json.loads((H.with_name('massing-v035')/'runtime-config.json').read_text());p['review_cameras_local_m']=views;r.update(N.capture_view(p,out,name));r['selected']=s['selected']
   elif mode=='RESTORE':
    assert not s.get('saved');assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);s.update(after=copy.deepcopy(s['before']),group=None,selected='Original');verify();N.clean_world();r['result']='FRACTURED_BED_ORIGINAL_RESTORED'
   elif mode=='CLOSE':
    assert not s.get('group') or s.get('saved');N.clean_world();verify();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);r['result']='FRACTURED_BED_CLOSED';N.write(out/'result.json',r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
   else:raise ValueError(mode)
  N.write(out/'result.json',r);return json.dumps(r)
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
