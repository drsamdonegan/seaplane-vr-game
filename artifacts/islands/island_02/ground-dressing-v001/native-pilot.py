"""Add source-authored coastal understorey and pebbles to the retained island."""
from pathlib import Path
import json,gzip,os,traceback,copy,math,runpy
H=Path(__file__).parent;P=H.with_name('root-native-v001');B=Path('D:/SeaplaneVR-Authoring/new-island/art-native')
DEST='/Game/SeaplaneVR/Islands/Island02/GroundDressing_V1Trial';MAP=DEST+'/L_Island02GroundDressing01';KEY='_island02_ground_dressing1';PREFIX='Island02_Dressing_'
def main(N,mode,run_id):
 U=N.U;E=U.MaterialEditingLibrary;V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');F=N.module('place_foliage_rollout');ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);sub=U.get_editor_subsystem(U.EditorActorSubsystem);observe=lambda:O.observe(U,V);prior=json.loads((P/'study-manifest.json').read_text());s=getattr(U,KEY,None);canonical=N.MAP;content=N.ROOT/'unreal/SeaplaneVR/Content'
 if mode in ('MOTION_STATUS','MOTION_CANCEL'):
  assert s and s.get('motion',{}).get('run_id')==run_id
  if mode=='MOTION_CANCEL' and s['motion']['active']:s['motion']['finish']('Explicit cancellation')
  return json.dumps(s['motion']['record'])
 out=B/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',mode=mode,pid=os.getpid(),whole_goal_accepted=False)
 def clean():
  assert not level.is_in_play_in_editor() and not U.EditorLoadingAndSavingUtils.get_dirty_content_packages()
  dirty={x.get_path_name() for x in U.EditorLoadingAndSavingUtils.get_dirty_map_packages()};assert dirty<=({s['active_map']} if s and s.get('applied') else set()),dirty
 def verify():
  assert s and s['pid']==os.getpid() and ed.get_editor_world().get_outermost().get_path_name()==s['active_map'];V.C.equal(observe(),s['after'],'Current dressing world');clean()
 def strip(w):
  w=copy.deepcopy(w);w['actors']={k:a for k,a in w['actors'].items() if not a['label'].startswith(PREFIX)};return w
 def normalize(w):return json.loads(json.dumps(w).replace(MAP,prior['map']).replace('.L_Island02GroundDressing01:','.L_Island02RootContact01:'))
 def stable_new_billboard(w):
  w=copy.deepcopy(w)
  for key,a in list(w['actors'].items()):
   if not a['label'].startswith(PREFIX):continue
   paths=[k for k,c in a['components'].items() if c['class']=='/Script/Engine.BillboardComponent'];assert len(paths)==1
   w['actors'][key]=json.loads(json.dumps(a).replace(paths[0],key+'.EditorOnlyBillboard'))
  return w
 def packages():return {p.relative_to(content).as_posix():N.sha(p) for p in (content/DEST[6:]).rglob('*') if p.suffix in ('.umap','.uasset')}
 try:
  if mode=='OPEN':
   N.clean_world();assert not s
   before=observe()
   for k,d in prior['retained_packages'].items():assert N.sha(content/k)==d,k
   assert U.EditorLoadingAndSavingUtils.load_map(prior['map']);after=observe();V.C.equal(after,json.loads(gzip.decompress((P/'study-world.json.gz').read_bytes())),'Saved RootContact01 exact')
   s=dict(pid=os.getpid(),canonical=before,before=after,after=after,active_map=prior['map'],applied=False);setattr(U,KEY,s);verify();r.update(result='GROUND_DRESSING_PARENT_OPENED',actors=len(after['actors']))
  elif mode=='COMPLETE_SAVE':
   assert s and ed.get_editor_world().get_outermost().get_path_name()==MAP;actual=observe()
   for actor in sub.get_all_level_actors():
    if actor.get_actor_label().startswith(PREFIX):F.actor_primitive_scope(actor)
   V.C.equal(stable_new_billboard(normalize(actual)),stable_new_billboard(s['after']),'Full saved world exact allowing only new inert billboard names');V.C.equal(strip(normalize(actual)),s['before'],'Every original actor exact');s.update(active_map=MAP,after=actual);clean();pkgs=packages();assert len(pkgs)==7
   record=dict(result='GROUND_DRESSING_SAVED_REOPENED',map=MAP,map_sha256=pkgs[MAP[6:]+'.umap'],prior_map=prior['map'],retained_packages=pkgs,source_sha256=json.loads((H/'source-manifest.json').read_text())['sha256'],counts=json.loads((H/'placements.json').read_text())['counts'],actors=len(actual['actors']),save_normalization='Only nine new verified inert editor BillboardComponent_6 names become BillboardComponent_1 on reopen. Full runtime HISM data and all original actor observations exact.',production_promoted=False,whole_goal_accepted=False);(H/'study-world.json.gz').write_bytes(gzip.compress(json.dumps(actual).encode()));N.write(H/'study-manifest.json',record);r.update(record)
  elif mode=='INSPECT_SAVE':
   assert s and ed.get_editor_world().get_outermost().get_path_name()==MAP;actual=observe();V.C.equal(strip(normalize(actual)),s['before'],'Original world exact after save');(H/'pre-save-world.json.gz').write_bytes(gzip.compress(json.dumps(s['after']).encode()));(H/'post-save-world.json.gz').write_bytes(gzip.compress(json.dumps(actual).encode()));r.update(result='GROUND_DRESSING_SAVED_INVENTORY_INSPECTED',before={a['label']:{k:c['class'] for k,c in a['components'].items()} for a in s['after']['actors'].values() if a['label'].startswith(PREFIX)},after={a['label']:{k:c['class'] for k,c in a['components'].items()} for a in actual['actors'].values() if a['label'].startswith(PREFIX)});N.write(H/'save-inspection.json',r)
  elif mode=='INSPECT_PENDING':
   assert s and not s['applied'];V.C.equal(observe(),s['before'],'World unchanged during asset prepare')
   r.update(result='GROUND_DRESSING_PENDING_INSPECTED',assets=[dict(path=p,asset_class=U.load_asset(p).get_class().get_name()) for p in U.EditorAssetLibrary.list_assets(DEST,True,False)],dirty=[p.get_path_name() for p in U.EditorLoadingAndSavingUtils.get_dirty_content_packages()]);N.write(H/'pending-import.json',r)
  elif mode=='DISCARD_PREPARE':
   assert s and not s['applied'];V.C.equal(observe(),s['before'],'Unassigned prepare world unchanged');pending=json.loads((H/'pending-import.json').read_text());paths=U.EditorAssetLibrary.list_assets(DEST,True,False);assert set(paths)=={a['path'] for a in pending['assets']}
   for path in paths:assert U.EditorAssetLibrary.delete_asset(path),path
   clean();r.update(result='GROUND_DRESSING_UNASSIGNED_PREPARE_DISCARDED')
  elif mode=='PERF_STATUS':
   assert s and s.get('motion',{}).get('run_id')==run_id;r.update(s['motion']['record'])
  else:
   assert not s.get('motion',{}).get('active'),'Profiling callback active'
   verify();N.MAP=s['active_map']
   if mode=='INSPECT':
    A=N.module('import_groundcover');I=N.module('import_navigation_runtime');p=json.loads((N.ROOT/'scripts/game/environment_groundcover.json').read_text());manifest=json.loads((N.ROOT/p['source_directory']/'manifest.json').read_text());facts=A.asset_facts(p,manifest,I);facts['blueprint']=F.blueprint_primitive_scope();facts['grass_packages']={p.relative_to(content).as_posix():N.sha(p) for p in (content/'SeaplaneVR/Environment/Groundcover_V1').glob('*.uasset')};facts['source']=json.loads((H/'source-manifest.json').read_text());facts['canonical_map']=canonical;N.write(H/'native-inspection.json',facts);r.update(result='GROUND_DRESSING_ASSETS_INSPECTED',meshes=len(facts['meshes']),material=facts['material'])
   elif mode=='PREPARE':
    assert not s['applied'] and not U.EditorAssetLibrary.list_assets(DEST,True,False);assert (H/'native-inspection.json').exists();source=json.loads((H/'source-manifest.json').read_text());assert N.sha(H/'placements.json')==source['placements_sha256']
    mat=U.AssetToolsHelpers.get_asset_tools().create_asset('M_CovePebble01',DEST,U.Material,U.MaterialFactoryNew());mat.set_editor_property('used_with_instanced_static_meshes',True)
    base=E.create_material_expression(mat,U.MaterialExpressionConstant3Vector,-480,0);base.set_editor_property('constant',U.LinearColor(.47,.43,.34,1));rand=E.create_material_expression(mat,U.MaterialExpressionPerInstanceRandom,-600,220);variation=E.create_material_expression(mat,U.MaterialExpressionMultiply,-420,220);variation.set_editor_property('const_b',.22);offset=E.create_material_expression(mat,U.MaterialExpressionAdd,-220,200);offset.set_editor_property('const_b',.80);colour=E.create_material_expression(mat,U.MaterialExpressionMultiply,0,0)
    assert E.connect_material_expressions(rand,'',variation,'A') and E.connect_material_expressions(variation,'',offset,'A') and E.connect_material_expressions(base,'',colour,'A') and E.connect_material_expressions(offset,'',colour,'B') and E.connect_material_property(colour,'',U.MaterialProperty.MP_BASE_COLOR)
    rough=E.create_material_expression(mat,U.MaterialExpressionConstant,-180,380);rough.set_editor_property('r',.78);assert E.connect_material_property(rough,'',U.MaterialProperty.MP_ROUGHNESS);errors=E.recompile_material(mat);assert errors is not None and not list(errors),errors;assert U.EditorAssetLibrary.save_loaded_asset(mat,False)
    I=N.module('import_navigation_runtime');I.common.DEST=DEST;I.common.enable_interchange_fbx();sm=U.get_editor_subsystem(U.StaticMeshEditorSubsystem);rows={}
    for name,digest in source['pebble_exports'].items():
     f=H/name;assert N.sha(f)==digest;override,settings=I.pipeline(f);task=U.AssetImportTask();task.filename,task.destination_path,task.automated,task.save,task.options=str(f),DEST,True,False,override;U.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task]);U.InterchangeManager.get_interchange_manager_scripted().wait_until_all_tasks_done(False);assert len(task.imported_object_paths)==1
     mesh=U.load_asset(task.imported_object_paths[0])
     if mesh.get_name()!=f.stem:
      assert U.EditorAssetLibrary.rename_asset(mesh.get_path_name(),DEST+'/'+f.stem);mesh=U.load_asset(DEST+'/'+f.stem)
     mesh.set_material(0,mat);sm.enable_section_collision(mesh,False,0,0);sm.remove_collisions(mesh);assert mesh.get_num_triangles(0)==168;bb=mesh.get_bounding_box();assert 20<bb.max.x-bb.min.x<40 and 10<bb.max.z-bb.min.z<20
     assert U.EditorAssetLibrary.save_loaded_asset(mesh,False);rows[name]=dict(path=mesh.get_path_name(),triangles=mesh.get_num_triangles(0),bounds_cm=[[bb.min.x,bb.min.y,bb.min.z],[bb.max.x,bb.max.y,bb.max.z]])
    N.write(H/'import-proof.json',rows);N.write(H/'prepared-packages.json',packages());r.update(result='GROUND_DRESSING_PEBBLES_PREPARED',packages=len(packages()))
   elif mode=='APPLY':
    assert not s['applied'];records=json.loads((H/'placements.json').read_text());p=json.loads((H.with_name('massing-v035')/'runtime-config.json').read_text());groups={};worldq=U.Rotator(pitch=0,yaw=p['world_transform']['yaw_deg'],roll=0).quaternion();step={}
    for row in records['rows']:groups.setdefault((row['kind'],row['variant']),[]).append(row)
    blueprint=U.EditorAssetLibrary.load_blueprint_class(F.c.BP);assert blueprint
    for (kind,variant),rows in sorted(groups.items()):
     name=kind+'_'+variant;actor=sub.spawn_actor_from_class(blueprint,U.Vector(),U.Rotator());actor.set_actor_label(PREFIX+name);actor.set_editor_property('tags',[U.Name('island02:ground-dressing-v001')]);actor.set_folder_path(U.Name('SeaplaneVR/Island02/CoastalGround'))
     mesh=U.load_asset(('/Game/SeaplaneVR/Environment/Groundcover_V1/SM_ShoreGrass_'+variant) if kind=='grass' else DEST+'/SM_CovePebble_'+variant);material='/Game/SeaplaneVR/Environment/Groundcover_V1/M_ShoreGrass.M_ShoreGrass' if kind=='grass' else DEST+'/M_CovePebble01.M_CovePebble01';roles=[str(a.get_editor_property('imported_material_slot_name')) for a in mesh.get_editor_property('static_materials')];spec=dict(derivative_mesh_proposed=mesh.get_path_name(),material_mapping={role:material for role in roles});settings=dict(cast_shadow=kind=='pebble',instancing_seed=190926,start_cull_distance_cm=6500 if kind=='grass' else 5500,end_cull_distance_cm=8500 if kind=='grass' else 7500)
     transforms=[U.Transform(N.local_world(p,row['position_m']),(worldq*U.Quat(*row['quaternion_xyzw'])).rotator(),U.Vector(*row['scale'])) for row in rows]
     steps=[];F.populate_hism(actor,spec,settings,transforms,steps);c=F.live_hism(actor);actual=[F.observed_pose(c.get_instance_transform(i,True)) for i in range(len(rows))];wanted=[F.observed_pose(t) for t in transforms];err=N.module('place_groundcover').verify_generated_poses(actual,wanted);step[name]=dict(count=len(rows),errors=err,steps=steps,poses=actual,settings=settings)
    after=observe();V.C.equal(strip(after),s['before'],'Only dressing actors added');s.update(after=after,applied=True);N.write(H/'placement-proof.json',step);r.update(result='GROUND_DRESSING_APPLIED',groups=len(groups),instances=len(records['rows']),counts=records['counts'])
   elif mode=='REFINE':
    assert s['applied'];original='/Game/SeaplaneVR/Environment/Groundcover_V1/M_ShoreGrass';path=DEST+'/M_CoveGrass01';assert not U.EditorAssetLibrary.does_asset_exist(path);mat=U.EditorAssetLibrary.duplicate_asset(original,path);assert mat
    mat.set_editor_property('opacity_mask_clip_value',.28);colour=E.get_material_property_input_node(mat,U.MaterialProperty.MP_BASE_COLOR);assert isinstance(colour,U.MaterialExpressionMultiply);colour.set_editor_property('const_b',.75);errors=E.recompile_material(mat);assert errors is not None and not list(errors),errors;assert U.EditorAssetLibrary.save_loaded_asset(mat,False)
    for actor in sub.get_all_level_actors():
     if actor.get_actor_label().startswith(PREFIX+'grass_'):
      c=F.live_hism(actor);c.set_material(0,mat);c.set_lod_distance_scale(.4)
    stone=U.load_asset(DEST+'/M_CovePebble01');base=E.get_material_property_input_node(stone,U.MaterialProperty.MP_BASE_COLOR);assert isinstance(base,U.MaterialExpressionMultiply)
    pos=E.create_material_expression(stone,U.MaterialExpressionWorldPosition,-650,-260);noise=E.create_material_expression(stone,U.MaterialExpressionCustom,-380,-250);noise.set_editor_property('output_type',U.CustomMaterialOutputType.CMOT_FLOAT3);inp=U.CustomInput();inp.set_editor_property('input_name','P');noise.set_editor_property('inputs',[inp]);code='struct N { float h(float3 p) {return frac(sin(dot(p,float3(127.1,311.7,74.7)))*43758.5453);} float n(float3 p){float3 i=floor(p),f=frac(p);f=f*f*(3-2*f);return lerp(lerp(lerp(h(i),h(i+float3(1,0,0)),f.x),lerp(h(i+float3(0,1,0)),h(i+float3(1,1,0)),f.x),f.y),lerp(lerp(h(i+float3(0,0,1)),h(i+float3(1,0,1)),f.x),lerp(h(i+float3(0,1,1)),h(i+1),f.x),f.y),f.z);}};N v;float a=v.n(P/5);float b=v.n(P/0.5);return float3(.26,.24,.20)*(.55+.6*a+.15*b);';noise.set_editor_property('code',code);assert E.connect_material_expressions(pos,'',noise,'P');assert E.connect_material_expressions(noise,'',base,'A');errors=E.recompile_material(stone);assert errors is not None and not list(errors),errors;assert U.EditorAssetLibrary.save_loaded_asset(stone,False)
    s['after']=observe();V.C.equal(strip(s['after']),s['before'],'Refinement preserves original world');N.write(H/'native-art-refinement.json',dict(grass_clip=.28,grass_value=.75,grass_lod_distance_scale=.4,stone_colour_noise=code,source_geometry_poses_unchanged=True));r.update(result='GROUND_DRESSING_SURFACES_REFINED')
   elif mode=='SCALE_GRASS':
    assert s['applied'];records=json.loads((H/'placements.json').read_text());p=json.loads((H.with_name('massing-v035')/'runtime-config.json').read_text());worldq=U.Rotator(pitch=0,yaw=p['world_transform']['yaw_deg'],roll=0).quaternion();proof={}
    for row in records['rows']:
     if row['kind']=='grass':row['scale']=[x*(3.0 if row['zone']=='beach' else 2.4) for x in row['scale']]
    for actor in sub.get_all_level_actors():
     if not actor.get_actor_label().startswith(PREFIX+'grass_'):continue
     variant=actor.get_actor_label()[-1];rows=[r for r in records['rows'] if r['kind']=='grass' and r['variant']==variant];transforms=[U.Transform(N.local_world(p,r['position_m']),(worldq*U.Quat(*r['quaternion_xyzw'])).rotator(),U.Vector(*r['scale'])) for r in rows];c=F.live_hism(actor);c.clear_instances();c.add_instances(transforms,False,True,False);c.set_bounds_scale(1);proof[variant]=N.module('place_groundcover').verify_generated_poses([F.observed_pose(c.get_instance_transform(i,True)) for i in range(len(rows))],[F.observed_pose(t) for t in transforms])
    stone=U.load_asset(DEST+'/M_CovePebble01');noise=next(n for n in E.get_material_expressions(stone) if isinstance(n,U.MaterialExpressionCustom));code=noise.get_editor_property('code').replace('float3(.26,.24,.20)*(.55+.6*a+.15*b)','float3(.40,.36,.28)*(.70+.3*a+.1*b)');noise.set_editor_property('code',code);errors=E.recompile_material(stone);assert errors is not None and not list(errors);assert U.EditorAssetLibrary.save_loaded_asset(stone,False)
    N.write(H/'placements-retained.json',records);N.write(H/'retained-pose-proof.json',proof);N.write(H/'native-art-refinement.json',dict(grass_clip=.28,grass_value=.75,grass_lod_distance_scale=.4,grass_beach_scale_multiplier=3,grass_canopy_scale_multiplier=2.4,stone_colour_noise=code,requires_source_scale_sync=True));s['after']=observe();V.C.equal(strip(s['after']),s['before'],'Art scale preserves original world');r.update(result='GROUND_DRESSING_GRASS_ART_SCALE_APPLIED')
   elif mode in ('PERF_START','MOTION_START'):
    assert s['applied'];return runpy.run_path(str(H/('perf.py' if mode=='PERF_START' else 'motion.py')))['start'](N,s,out,run_id,observe)
   elif mode.startswith('VIEW_'):
    p=json.loads((H.with_name('massing-v035')/'runtime-config.json').read_text());views=json.loads((N.ROOT/'scripts/game/new_island_art_views.json').read_text())['views'];views.update(json.loads((H.with_name('cliff-cage-v063')/'native-config.json').read_text())['camera_overrides']);views.update(canopy_detail=dict(position=[77,196,72],target=[65,224,48]),beach_detail=dict(position=[7,225,3.4],target=[-23,234,2.0]),ground_detail=dict(position=[74,220,43],target=[69,225,40]))
    views['grass_close']=dict(position=[-16,229,3.0],target=[-22,232,1.5])
    site=json.loads((H/'placements.json').read_text())['rows'][0]['position_m'];views['understorey']=dict(position=[site[0]+3,site[1]-5,site[2]+3],target=[site[0],site[1],site[2]+.15])
    name=dict(VIEW_CANOPY='canopy_detail',VIEW_BEACH='beach_to_water',VIEW_SAND='beach_detail',VIEW_GROUND='ground_detail',VIEW_WHOLE='whole_island',VIEW_ARCH='arch_passage',VIEW_GRASS='grass_close',VIEW_UNDERSTOREY='understorey')[mode];p['review_cameras_local_m']=views;r.update(N.capture_view(p,out,name));r['view_definition']=views[name]
   elif mode=='SAVE':
    assert s['applied'] and not U.EditorAssetLibrary.does_asset_exist(MAP);assert json.loads((H/'visual-review.json').read_text())['decision']=='retain_working_revision';assert U.EditorLoadingAndSavingUtils.save_map(ed.get_editor_world(),MAP);assert U.EditorLoadingAndSavingUtils.load_map(MAP);after=observe()
    for actor in sub.get_all_level_actors():
     if actor.get_actor_label().startswith(PREFIX):F.actor_primitive_scope(actor)
    V.C.equal(stable_new_billboard(normalize(after)),stable_new_billboard(s['after']),'Saved reopened full dressing world, inert editor billboard names normalized');s.update(active_map=MAP,after=after);V.C.equal(strip(normalize(after)),s['before'],'All original actors exact after save');pkgs=packages();assert len(pkgs)==7
    record=dict(result='GROUND_DRESSING_SAVED_REOPENED',map=MAP,map_sha256=pkgs[MAP[6:]+'.umap'],prior_map=prior['map'],retained_packages=pkgs,source_sha256=json.loads((H/'source-manifest.json').read_text())['sha256'],counts=json.loads((H/'placements.json').read_text())['counts'],production_promoted=False,whole_goal_accepted=False);(H/'study-world.json.gz').write_bytes(gzip.compress(json.dumps(after).encode()));N.write(H/'study-manifest.json',record);r.update(record)
   elif mode=='RESTORE':
    assert U.EditorLoadingAndSavingUtils.load_map(prior['map']);V.C.equal(observe(),s['before'],'RootContact01 restored');s.update(active_map=prior['map'],after=s['before'],applied=False);r.update(result='GROUND_DRESSING_PARENT_RESTORED')
   elif mode=='CLOSE':
    assert not s['applied'];assert U.EditorLoadingAndSavingUtils.load_map(canonical);N.MAP=canonical;V.C.equal(observe(),s['canonical'],'Canonical restored');clean();setattr(U,KEY,None);r.update(result='GROUND_DRESSING_SESSION_CLOSED')
   else:raise ValueError(mode)
  N.write(out/'result.json',r);return json.dumps(r)
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
 finally:N.MAP=canonical
