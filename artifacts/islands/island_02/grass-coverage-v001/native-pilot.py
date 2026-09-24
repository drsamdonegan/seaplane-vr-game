"""Source-aware beach grass coverage study, serial Unreal MCP only."""
from pathlib import Path
import json,gzip,copy,os,runpy,traceback
H=Path(__file__).parent;P=H.with_name('beach-grass-v001');KEY='_island02_grass_coverage1';DEST='/Game/SeaplaneVR/Islands/Island02/GrassCoverage_V1Trial'
def main(N,mode,run_id):
 U=N.U;V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');F=N.module('place_foliage_rollout');W=N.module('new_island_water_native');R=N.module('probe_production_water');E=U.MaterialEditingLibrary
 ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);actors=U.get_editor_subsystem(U.EditorActorSubsystem);observe=lambda:O.observe(U,V);record=json.loads((P/'saved-manifest.json').read_text());s=getattr(U,KEY,None);content=N.ROOT/'unreal/SeaplaneVR/Content'
 if mode in ('MOTION_STATUS','MOTION_CANCEL','PERF_STATUS','PERF_CANCEL'):
  assert s and s.get('motion',{}).get('run_id')==run_id
  if mode.endswith('_CANCEL') and s['motion']['active']:s['motion']['finish']('Explicit cancellation')
  return json.dumps(s['motion']['record'])
 assert not s or not s.get('motion',{}).get('active')
 out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',mode=mode,pid=os.getpid(),whole_goal_accepted=False)
 def verify():
  assert s and s['pid']==os.getpid();N.clean_world(False);expected=copy.deepcopy(s['after'])
  if s.get('capture_actor'):expected['actors'][s['capture_actor']]=s['capture_world']
  V.C.equal(observe(),expected,'Only explicitly owned beach grass and offline reflection changes');assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1.umap')==s.get('saved_map_sha',record['map_sha256']);assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData.uasset')==record['built_data_sha256']
 def stable_new_billboards(world):
  world=copy.deepcopy(world)
  for row in json.loads((H/'split-proof.json').read_text())['groups']:
   a=world['actors'][row['actor']];assert a['label']=='Island02_BeachGrass_'+row['variant'];paths=[k for k,c in a['components'].items() if c['class']=='/Script/Engine.BillboardComponent'];assert len(paths)==1 and paths[0].split('.')[-1] in ('BillboardComponent_6','BillboardComponent_1');c=a['components'][paths[0]];assert c['hidden_in_game'] and c['collision_profile']=='NoCollision' and not c['cast_shadow'];a['components'][row['actor']+'.VerifiedEditorBillboard']=a['components'].pop(paths[0])
  return world
 def scoped():
  expected=json.loads(gzip.decompress((H/'world-split.json.gz').read_bytes()))
  for row in s['beach_groups']:
   c=expected['actors'][row['actor']]['components'][row['component']];c['materials']=c['override_materials']=[s['candidates'][s['selected']]]
  if s.get('water'):
   w=s['water'];c=U.find_object(None,w['component']);target=expected['actors'][c.get_owner().get_path_name()]['components'][w['component']];target['materials']=target['override_materials']=[w['candidate']]
   sig0,g0=W.graph_proof(N,U.load_asset(w['parent']));sig1,g1=W.graph_proof(N,U.load_asset(w['candidate_parent']));oldcube='/Game/SeaplaneVR/Islands/Island02/BeachGrass_V1Trial/T_LagoonReflection06.T_LagoonReflection06'
   def norm(g):return json.loads(json.dumps(g).replace(g['material'],'MATERIAL'))
   assert norm(g0)==json.loads(json.dumps(norm(g1)).replace(w['cube'],oldcube))
   for kind in ['scalar','vector','texture']:
    values=[]
    for path in [w['original'],w['candidate']]:
     asset=U.load_asset(path);values.append({str(n):R.encode(getattr(E,'get_material_instance_'+kind+'_parameter_value')(asset,n)) for n in getattr(E,'get_'+kind+'_parameter_names')(asset)})
    V.C.equal(*values,'Unchanged water '+kind+' parameters')
  V.C.equal(stable_new_billboards(observe()),stable_new_billboards(expected),'Original split world except five beach materials and cube binding; five inert billboard names normalized');assert len(expected['actors'])==589
  original=next(iter(json.loads((H/'inspection.json').read_text())['materials'].items()));assert W.graph_proof(N,U.load_asset(original[0]))[0]==original[1]['signature']
  proof=dict(result='GRASS_COVERAGE_SCOPE_VERIFIED',actors=589,beach=283,canopy_exact=4606,selected=s['selected'],original_grass_material_exact=True,source_sha256=record['source_sha256'],source_file=record['source_file']);N.write(H/'scope-proof.json',proof);return proof
 try:
  if mode=='INSPECT_SAVED_DELTA':
   assert not s;N.clean_world();world=observe();(H/'world-reopen-observed.json.gz').write_bytes(gzip.compress(json.dumps(world).encode(),mtime=0));r.update(result='GRASS_REOPEN_DELTA_INSPECTED',actors=len(world['actors']),scene_mutated=False)
  elif mode=='LOAD_SAVED':
   assert not s;N.clean_world();proof=json.loads((H/'saved-candidate.json').read_text());world=observe();oldworld=json.loads(gzip.decompress((H/'world-candidate.json.gz').read_bytes()));primitives=[F.actor_primitive_scope(U.find_object(None,row['actor'])) for row in json.loads((H/'split-proof.json').read_text())['groups']];V.C.equal(stable_new_billboards(world),stable_new_billboards(oldworld),'Fresh saved GrassCoverage01 world; only verified inert billboard names normalized')
   s=dict(pid=os.getpid(),before=json.loads(gzip.decompress((H/'world-before.json.gz').read_bytes())),after=world,camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),applied=True,saved=True,saved_map_sha=proof['map_sha256'],selected=proof['selected'],beach_groups=json.loads((H/'split-proof.json').read_text())['groups'],candidates=json.loads((H/'prepared.json').read_text())['materials'],water=json.loads((H/'reflection.json').read_text()));setattr(U,KEY,s);verify();r.update(scoped())
   for path,digest in proof['new_packages'].items():assert N.sha(content/path)==digest,path
   r.update(proof,result='GRASS_COVERAGE_FRESH_EDITOR_VERIFIED',pid=os.getpid(),save_pid=proof['pid'],save_normalization='Five proven inert editor-only BillboardComponent_6 names became BillboardComponent_1. Complete property payloads and runtime HISM data retained.',primitive_proofs=primitives);N.write(H/'saved-manifest.json',r)
   backup=H/'world-presave.json.gz'
   if not backup.exists():backup.write_bytes((H/'world-candidate.json.gz').read_bytes())
   (H/'world-candidate.json.gz').write_bytes(gzip.compress(json.dumps(world).encode(),mtime=0))
  elif mode=='INSPECT':
   N.clean_world();assert not s;world=observe();V.C.equal(world,json.loads(gzip.decompress((P/'world-candidate.json.gz').read_bytes())),'Current BeachGrass01 saved world');facts=json.loads((P/'inspection.json').read_text())
   s=dict(pid=os.getpid(),before=world,after=world,camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),applied=False,rows=facts['rows']);setattr(U,KEY,s);verify();textures={};meshes={};materials={};groups=[]
   for row in s['rows']:
    c=U.find_object(None,row['component']);assert c.get_instance_count()==row['count'];assert str(c.get_collision_enabled())==row['collision'];mat=c.get_material(0);mesh=c.static_mesh
    groups.append(dict(label=row['label'],component=row['component'],count=c.get_instance_count(),beach=len(row['beach']),custom_floats=c.get_editor_property('num_custom_data_floats'),custom_data_length=len(c.get_editor_property('per_instance_sm_custom_data')),lod_distance_scale=c.get_lod_distance_scale(),cull_start=c.get_editor_property('instance_start_cull_distance'),cull_end=c.get_editor_property('instance_end_cull_distance'),cast_shadow=c.get_editor_property('cast_shadow')))
    if mesh.get_path_name() not in meshes:meshes[mesh.get_path_name()]=dict(triangles=[mesh.get_num_triangles(i) for i in range(mesh.get_num_lods())],screens=list(U.get_editor_subsystem(U.StaticMeshEditorSubsystem).get_lod_screen_sizes(mesh)))
    if mat.get_path_name() not in materials:
     sig,g=W.graph_proof(N,mat);materials[mat.get_path_name()]=dict(signature=sig,graph=g,properties={k:R.encode(mat.get_editor_property(k)) for k in ['blend_mode','two_sided','shading_model','opacity_mask_clip_value','dithered_lod_transition']})
     for node in E.get_material_expressions(mat):
      if not isinstance(node,U.MaterialExpressionTextureSample):continue
      tex=node.get_editor_property('texture');props={}
      for k in ['srgb','compression_settings','mip_gen_settings','filter','lod_group','lod_bias','do_scale_mips_for_alpha_coverage','alpha_coverage_thresholds','adjust_min_alpha','adjust_max_alpha','flip_green_channel','virtual_texture_streaming']:
       try:props[k]=R.encode(tex.get_editor_property(k))
       except Exception as error:props[k]=dict(unavailable=str(error))
      textures[tex.get_path_name()]=dict(properties=props,sampler_source=R.encode(node.get_editor_property('sampler_source')),sampler_type=R.encode(node.get_editor_property('sampler_type')))
   report=dict(result='GRASS_COVERAGE_CURRENT_STATE_INSPECTED',pid=os.getpid(),groups=groups,textures=textures,meshes=meshes,materials=materials,renderer={k:U.SystemLibrary.get_console_variable_int_value(k) for k in ['r.ForwardShading','r.MSAACount','r.AntiAliasingMethod']});N.write(H/'inspection.json',report);(H/'world-before.json.gz').write_bytes(gzip.compress(json.dumps(world).encode(),mtime=0));r.update(result=report['result'],groups=groups,textures=textures,renderer=report['renderer'])
  else:
   verify()
   if mode.startswith('VIEW_'):
    p=json.loads((H.with_name('massing-v035')/'runtime-config.json').read_text());views=dict(contact_close=dict(position=[-25,232,2.7],target=[-25,235,2]),pebble_close=dict(position=[-22,228,3],target=[-25,232,1.5]),grass_mid=dict(position=[-18,225,3.1],target=[-25,234,1.6]),beach_broad=dict(position=[0,207,6],target=[0,237,2]),beach_to_water=dict(position=[7,239,2.8],target=[0,135,8]));name={'VIEW_CONTACT':'contact_close','VIEW_CLOSE':'pebble_close','VIEW_MID':'grass_mid','VIEW_BROAD':'beach_broad','VIEW_BEACH':'beach_to_water'}[mode];p['review_cameras_local_m']=views;r.update(N.capture_view(p,out,name));r['view_definition']=views[name]
   elif mode=='INSPECT_PARTIAL':
    edge=U.load_asset(DEST+'/M_BeachGrassEdge01');assert edge;sig,graph=W.graph_proof(N,edge);N.write(H/'partial-edge-graph.json',graph);r.update(result='GRASS_PARTIAL_GRAPH_INSPECTED',signature=sig,nodes=[dict(node=n.get_name(),class_name=n.get_class().get_name(),inputs=list(E.get_material_expression_input_names(n))) for n in E.get_material_expressions(edge)])
   elif mode in ('PREPARE','RECOVER_PREPARE'):
    assert not s.get('candidates');source=next(iter(json.loads((H/'inspection.json').read_text())['materials']));original=U.load_asset(source);paths={}
    assert not U.EditorAssetLibrary.does_asset_exist(DEST+'/M_BeachGrassCoverage01')
    if mode=='PREPARE':
     assert not U.EditorAssetLibrary.does_asset_exist(DEST+'/M_BeachGrassEdge01');edge=U.EditorAssetLibrary.duplicate_asset(source,DEST+'/M_BeachGrassEdge01')
    else:edge=U.load_asset(DEST+'/M_BeachGrassEdge01');assert (H/'partial-edge-graph.json').exists()
    assert edge
    samples={n.get_editor_property('texture').get_name().removeprefix('T_ShoreGrass_'):n for n in E.get_material_expressions(edge) if isinstance(n,U.MaterialExpressionTextureSample)}
    colour=E.get_material_property_input_node(edge,U.MaterialProperty.MP_BASE_COLOR);assert isinstance(colour,U.MaterialExpressionMultiply) and set(samples)=={'Base','Normal','Rough','Alpha'}
    if mode=='PREPARE':
     floor=E.create_material_expression(edge,U.MaterialExpressionMax,-650,-180);floor.set_editor_property('const_b',.05);divide=E.create_material_expression(edge,U.MaterialExpressionDivide,-430,-120);clamp=E.create_material_expression(edge,U.MaterialExpressionSaturate,-240,-120)
    else:
     nodes=list(E.get_material_expressions(edge));assert len(nodes)==12;floor=next(n for n in nodes if isinstance(n,U.MaterialExpressionMax));divide=next(n for n in nodes if isinstance(n,U.MaterialExpressionDivide));clamp=next(n for n in nodes if isinstance(n,U.MaterialExpressionSaturate))
    assert E.connect_material_expressions(samples['Alpha'],'R',floor,'A') and E.connect_material_expressions(samples['Base'],'RGB',divide,'A') and E.connect_material_expressions(floor,'',divide,'B') and E.connect_material_expressions(divide,'',clamp,'') and E.connect_material_expressions(clamp,'',colour,'A')
    errors=list(E.recompile_material(edge));assert not errors,errors;assert U.EditorAssetLibrary.save_loaded_asset(edge,False);paths['edge']=edge.get_path_name()
    alpha=U.EditorAssetLibrary.duplicate_asset(samples['Alpha'].get_editor_property('texture').get_path_name(),DEST+'/T_BeachGrassAlpha01');assert alpha;alpha.set_editor_property('do_scale_mips_for_alpha_coverage',True);alpha.set_editor_property('alpha_coverage_thresholds',U.Vector4(.64,0,0,0));assert U.EditorAssetLibrary.save_loaded_asset(alpha,False)
    coverage=U.EditorAssetLibrary.duplicate_asset(edge.get_path_name(),DEST+'/M_BeachGrassCoverage01');assert coverage;mask=E.get_material_property_input_node(coverage,U.MaterialProperty.MP_OPACITY_MASK);assert isinstance(mask,U.MaterialExpressionMultiply)
    sample=E.create_material_expression(coverage,U.MaterialExpressionTextureSample,-660,1350);sample.set_editor_property('texture',alpha);sample.set_editor_property('sampler_type',U.MaterialSamplerType.SAMPLERTYPE_LINEAR_GRAYSCALE);assert E.connect_material_expressions(sample,'R',mask,'A')
    errors=list(E.recompile_material(coverage));assert not errors,errors;assert U.EditorAssetLibrary.save_loaded_asset(coverage,False)
    paths.update(coverage=coverage.get_path_name(),original=source);s['candidates']=paths;verify();r.update(result='GRASS_COVERAGE_CANDIDATES_PREPARED_UNASSIGNED',materials=paths,coverage_texture=alpha.get_path_name(),threshold=.64);N.write(H/'prepared.json',r)
   elif mode=='PREPARE_BOOST':
    assert s['applied'] and s.get('candidates');path=DEST+'/M_BeachGrassSoft01';assert not U.EditorAssetLibrary.does_asset_exist(path)
    mat=U.EditorAssetLibrary.duplicate_asset(s['candidates']['coverage'],path);mask=E.get_material_property_input_node(mat,U.MaterialProperty.MP_OPACITY_MASK);assert isinstance(mask,U.MaterialExpressionMultiply)
    gain=E.create_material_expression(mat,U.MaterialExpressionMultiply,-180,1300);gain.set_editor_property('const_b',1.65);assert E.connect_material_expressions(mask,'',gain,'A');assert E.connect_material_property(gain,'',U.MaterialProperty.MP_OPACITY_MASK)
    errors=list(E.recompile_material(mat));assert not errors,errors;assert U.EditorAssetLibrary.save_loaded_asset(mat,False);s['candidates']['soft']=mat.get_path_name();N.write(H/'prepared.json',dict(materials=s['candidates'],mask_gain=1.65));verify();r.update(result='GRASS_SOFT_CANDIDATE_PREPARED_UNASSIGNED',material=mat.get_path_name())
   elif mode=='SPLIT_BEACH':
    from collections import Counter
    assert not s['applied'] and s.get('candidates');expected=copy.deepcopy(s['before']);created=[];proof={};bp=U.EditorAssetLibrary.load_blueprint_class(F.c.BP);assert bp
    for row in s['rows']:
     old=U.find_object(None,row['component']);indices=[x['index'] for x in row['beach']];ids=set(indices);prior=expected['actors'][row['actor']]['components'][row['component']];beach=[prior['instance_local_transforms'][i] for i in indices];canopy=[v for i,v in enumerate(prior['instance_local_transforms']) if i not in ids]
     variant=row['label'][-1];a=actors.spawn_actor_from_class(bp,U.Vector(),U.Rotator());a.set_actor_label('Island02_BeachGrass_'+variant);a.set_editor_property('tags',[U.Name('island02:beach-grass-coverage-v001')]);a.set_folder_path(U.Name('SeaplaneVR/Island02/CoastalGround'))
     mesh=old.static_mesh;roles=[str(x.get_editor_property('imported_material_slot_name')) for x in mesh.get_editor_property('static_materials')];spec=dict(derivative_mesh_proposed=mesh.get_path_name(),material_mapping={name:s['candidates']['original'] for name in roles});settings=dict(cast_shadow=False,instancing_seed=190926,start_cull_distance_cm=6500,end_cull_distance_cm=8500);transforms=[]
     for v in beach:
      t=U.Transform();t.translation=U.Vector(*v[:3]);t.rotation=U.Quat(*v[3:7]);t.scale3d=U.Vector(*v[7:]);transforms.append(t)
     steps=[];F.populate_hism(a,spec,settings,transforms,steps);c=F.live_hism(a);c.set_lod_distance_scale(old.get_lod_distance_scale());actual=[F.observed_pose(c.get_instance_transform(i,True)) for i in range(c.get_instance_count())];errors=N.module('place_groundcover').verify_generated_poses(actual,beach)
     old.get_owner().modify();old.modify()
     for i in sorted(indices,reverse=True):assert old.remove_instance(i)
     remaining=[F.observed_pose(old.get_instance_transform(i,False)) for i in range(old.get_instance_count())];assert Counter(map(tuple,remaining))==Counter(map(tuple,canopy));assert not old.get_editor_property('per_instance_sm_custom_data')
     prior['instance_count']=len(remaining);prior['instance_local_transforms']=remaining;prior['instance_transforms_sha256']=V.C.digest(remaining)
     created.append(dict(actor=a.get_path_name(),component=c.get_path_name(),variant=variant,count=len(beach),source_names=[x['name'] for x in row['beach']],mesh=mesh.get_path_name(),material=s['candidates']['original']));proof[variant]=dict(canopy_exact=len(canopy),beach=len(beach),beach_roundtrip_error=errors)
    actual=observe()
    for row in created:expected['actors'][row['actor']]=actual['actors'][row['actor']]
    V.C.equal(actual,expected,'Five beach groups partitioned, every canopy pose preserved exactly');s.update(after=expected,applied=True,beach_groups=created,split_world=copy.deepcopy(expected));verify();N.write(H/'split-proof.json',dict(result='GRASS_BEACH_PARTITION_VERIFIED',groups=created,proof=proof,actors=len(expected['actors'])));(H/'world-split.json.gz').write_bytes(gzip.compress(json.dumps(expected).encode(),mtime=0));r.update(result='GRASS_BEACH_SPLIT_WITH_ORIGINAL_MATERIAL',groups=5,beach=283,canopy=4606,actors=len(expected['actors']))
   elif mode.startswith('SELECT_'):
    assert s['applied'];key=mode.removeprefix('SELECT_').lower();material=s['candidates'][key];expected=copy.deepcopy(s['after'])
    for row in s['beach_groups']:
     c=U.find_object(None,row['component']);c.modify();c.set_material(0,U.load_asset(material));target=expected['actors'][row['actor']]['components'][row['component']];target['materials']=target['override_materials']=[material]
    s.update(after=expected,selected=key);verify();r.update(result='GRASS_COVERAGE_SELECTED',candidate=key,material=material,beach=283)
   elif mode in ('MOTION_START','PERF_START'):return runpy.run_path(str(H/('motion.py' if mode=='MOTION_START' else 'perf.py')))['start'](N,s,out,run_id,observe)
   elif mode in ('PREPARE_REFLECTION','CAPTURE_REFLECTION','SAVE_REFLECTION'):r.update(runpy.run_path(str(H/'reflection.py'))['run'](N,s,mode,H,DEST,observe));verify()
   elif mode=='SAVE':
    assert s['applied'] and s.get('water') and not s.get('saved') and not s.get('capture_actor');assert json.loads((H/'visual-review.json').read_text())['decision']=='retain_working_revision';r.update(scoped());mapfile=content/'SeaplaneVR/Maps/L_IslandJourney_V1.umap';backup=H/'JourneyBeforeGrassCoverage.umap.rollback';assert not backup.exists();backup.write_bytes(mapfile.read_bytes());assert N.sha(backup)==record['map_sha256'];water=U.find_object(None,s['water']['component']);water.get_owner().modify();water.modify();assert level.save_current_level();N.clean_world()
    proof=dict(result='GRASS_COVERAGE_SAVED_REOPEN_REQUIRED',pid=os.getpid(),map=N.MAP,map_sha256=N.sha(mapfile),prior_map_sha256=record['map_sha256'],built_data_sha256=record['built_data_sha256'],source_sha256=record['source_sha256'],source_file=record['source_file'],tree_source_sha256=record['tree_source_sha256'],actors=589,plants=1162,pebbles=1855,selected=s['selected'],new_packages={p.relative_to(content).as_posix():N.sha(p) for p in (content/'SeaplaneVR/Islands/Island02/GrassCoverage_V1Trial').glob('*.uasset')});s.update(saved=True,saved_map_sha=proof['map_sha256']);verify();N.write(H/'saved-candidate.json',proof);(H/'world-candidate.json.gz').write_bytes(gzip.compress(json.dumps(observe()).encode(),mtime=0));r.update(proof)
   elif mode=='CLOSE':
    assert not s['applied'] or s.get('saved');N.clean_world();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);r['result']='GRASS_COVERAGE_CLOSED';N.write(out/'result.json',r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
   else:raise ValueError(mode)
  N.write(out/'result.json',r);return json.dumps(r)
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
