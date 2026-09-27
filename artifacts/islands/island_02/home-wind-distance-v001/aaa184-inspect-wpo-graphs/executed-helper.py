"""Serial home-instance inspection and finite diagnostic visibility comparisons."""
from pathlib import Path
import json,gzip,re,os,runpy,traceback,shutil,copy
H=Path(__file__).parent;KEY='_home_wind_184'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def normal(v):return json.loads(re.sub(r'0x[0-9A-Fa-f]+','ADDR',json.dumps(v)))
def main(N,mode,run_id):
 U=N.U;ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem)
 V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');P=N.module('probe_production_water')
 assert os.getpid()==read(N.ROOT/'gates/mcp/aaa184-home-wind-native-1/editor-process.json')['pid']
 s=getattr(U,KEY,None)
 if mode in ('STATUS','CANCEL'):
  assert s and s.get('timing')
  if mode=='CANCEL' and s['timing']['active']:s['timing']['finish']('Explicit cancellation')
  return json.dumps(s['timing']['record'])
 assert not s or not s.get('timing',{}).get('active')
 N.clean_world(mode=='OPEN');out=H/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes())
 result=dict(mode=mode,pid=os.getpid())
 def observe():return normal(O.observe(U,V))
 def verify():
  N.clean_world(False);V.C.equal(observe(),s.get('after',s['before']),'Only declared home bounds material assignments')
  assert N.sha(N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap')==s.get('saved_map_sha',read(H.with_name('home-render-cost-v001')/'baseline.json')['map_sha256'])
 try:
  if mode=='OPEN':
   assert not s
   actual=observe();expected=normal(json.loads(gzip.decompress((H.with_name('sky-streak-v001')/'production-world.json.gz').read_bytes())))
   V.C.equal(actual,expected,'Delivered H182 world exact before home cost diagnosis')
   sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem);groups={'canopy':[],'other_instances':[]};meshes={}
   for row in read(H.with_name('home-render-cost-v001')/'visible-home-instances.json'):
    c=U.find_object(None,row['component']);mesh=c.static_mesh;assert mesh.get_path_name()==row['mesh']
    group='canopy' if row['label'].startswith('NAV_Veg_') else 'other_instances';props={}
    for key in ('forced_lod_model','instance_start_cull_distance','instance_end_cull_distance','cast_shadow','cast_dynamic_shadow','bounds_scale','min_lod','override_min_lod','evaluate_world_position_offset'):
     try:props[key]=P.encode(c.get_editor_property(key))
     except Exception:pass
    groups[group].append(dict(row,path=row['component'],visible=c.is_visible(),lod_scale=c.get_lod_distance_scale() if isinstance(c,U.HierarchicalInstancedStaticMeshComponent) else None,properties=props))
    if row['mesh'] not in meshes:
     meshes[row['mesh']]=dict(triangles=[mesh.get_num_triangles(i) for i in range(mesh.get_num_lods())],screen_sizes=list(sub.get_lod_screen_sizes(mesh)),minimum_lod_platforms={str(k):v for k,v in mesh.get_minimum_lod_for_platforms().items()})
   assert len(groups['canopy'])==21 and sum(r['instances'] for r in groups['canopy'])==4695
   s=dict(before=actual,groups=groups,camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view());setattr(U,KEY,s)
   N.write(H/'native-inventory.json',dict(groups=groups,meshes=meshes));result.update(result='HOME_INSTANCE_RENDER_STATE_INSPECTED',groups={k:len(v) for k,v in groups.items()},meshes=len(meshes));verify()
  elif mode=='INSPECT_ROOTS':
   assert s;verify();groups=s['groups']
   E=U.MaterialEditingLibrary;materials={};custom=[]
   for row in groups['canopy']:
    c=U.find_object(None,row['path']);values=[float(v) for v in c.get_editor_property('per_instance_sm_custom_data')]
    custom.append(dict(path=row['path'],num_custom_data_floats=c.get_editor_property('num_custom_data_floats'),values_count=len(values),nonzero_values=sum(v!=0 for v in values),max_absolute_value=max([abs(v) for v in values],default=0)))
    for path in row['materials']:
     if path in materials:continue
     mat=U.load_asset(path);nodes=[]
     for node in E.get_material_expressions(mat):
      cls=node.get_class().get_name()
      if cls=='MaterialExpressionPerInstanceCustomData':nodes.append(dict(node=node.get_name(),cls=cls,index=node.get_editor_property('data_index'),default=node.get_editor_property('const_default_value'),input_nodes=[n.get_path_name() if n else None for n in E.get_inputs_for_material_expression(mat,node)]))
      elif cls=='MaterialExpressionCustom':nodes.append(dict(node=node.get_name(),cls=cls,code=node.get_editor_property('code')))
     materials[path]=dict(nodes=nodes,max_displacement=mat.get_editor_property('max_world_position_offset_displacement'),always_evaluate_wpo=mat.get_editor_property('always_evaluate_world_position_offset'))
   N.write(H/'root-inspection.json',dict(custom_data=custom,materials=materials))
   result.update(result='ROOT_CUSTOM_DATA_AND_MATERIALS_INSPECTED',materials=len(materials),groups=len(custom));verify()
  elif mode=='PREPARE_ROOT_MATERIALS':
   assert s and not s.get('root_candidates');verify();E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');cfg=read(H/'config.json');materials=read(H/'root-inspection.json')['materials'];candidates={};proof={}
   for path,metadata in materials.items():
    if not metadata['always_evaluate_wpo']:continue
    original=U.load_asset(path);assert original.get_editor_property('always_evaluate_world_position_offset')
    signature,graph=W.graph_proof(N,original);dest=cfg['asset_directory']+'/'+path.split('.')[-1]+'_Distance01'
    assert not U.EditorAssetLibrary.does_asset_exist(dest)
    mat=U.EditorAssetLibrary.duplicate_asset(path,dest);assert mat
    mat.set_editor_property('always_evaluate_world_position_offset',False)
    errors=list(E.recompile_material(mat));assert not errors,errors
    assert U.EditorAssetLibrary.save_loaded_asset(mat,False)
    actual_signature,actual_graph=W.graph_proof(N,mat);assert actual_signature==signature
    assert mat.get_editor_property('max_world_position_offset_displacement')==metadata['max_displacement']
    candidates[path]=mat.get_path_name();proof[path]=dict(candidate=mat.get_path_name(),graph_signature=signature,compile_errors=errors,source_always_evaluate=True,candidate_always_evaluate=False)
    N.write(H/'root-candidates.json',dict(candidates=candidates,proof=proof))
   assert len(candidates)==6;s['root_candidates']=candidates;verify();result.update(result='HOME_ROOT_MATERIALS_PREPARED_UNASSIGNED',materials=len(candidates))
  elif mode=='PREPARE_BOUNDS':
   assert s and not s.get('bounds_candidates');verify();E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');materials=read(H/'root-inspection.json')['materials'];candidates={};proof={}
   for path,metadata in materials.items():
    if not metadata['always_evaluate_wpo']:continue
    original=U.load_asset(path);signature,graph=W.graph_proof(N,original);dest='/Game/SeaplaneVR/Islands/Island02/HomeWindBounds_V1/'+path.split('.')[-1]+'_Bounds01'
    assert not U.EditorAssetLibrary.does_asset_exist(dest)
    mat=U.EditorAssetLibrary.duplicate_asset(path,dest);assert mat
    mat.set_editor_property('max_world_position_offset_displacement',10.)
    errors=list(E.recompile_material(mat));assert not errors,errors
    assert U.EditorAssetLibrary.save_loaded_asset(mat,False)
    assert W.graph_proof(N,mat)[0]==signature
    assert mat.get_editor_property('always_evaluate_world_position_offset')==metadata['always_evaluate_wpo']
    candidates[path]=mat.get_path_name();proof[path]=dict(candidate=mat.get_path_name(),graph_signature=signature,compile_errors=errors,max_displacement_before=metadata['max_displacement'],max_displacement_after=10,always_evaluate_wpo=metadata['always_evaluate_wpo'])
    N.write(H/'bounds-candidates.json',dict(candidates=candidates,proof=proof))
   assert len(candidates)==6;s['bounds_candidates']=candidates;verify();result.update(result='HOME_ROOT_BOUNDS_PREPARED_UNASSIGNED',materials=len(candidates))
  elif mode in ('TIMING_CANDIDATE','TIMING_BOUNDS'):
   assert s and s.get('root_candidates');verify();rows=[]
   for row in s['groups']['canopy']:
    c=U.find_object(None,row['path']);assert c.get_editor_property('world_position_offset_disable_distance')==0
    rows.append(dict(path=row['path'],materials=[c.get_material(i).get_path_name() for i in range(c.get_num_materials())],wind=c.get_editor_property('evaluate_world_position_offset'),shadow=c.get_editor_property('cast_shadow'),disable_distance=0))
   s['detail_before']=rows;N.write(out/'detail-before.json',rows)
   def detail_verify():
    verify()
    for row in rows:
     c=U.find_object(None,row['path'])
     assert c.get_editor_property('world_position_offset_disable_distance')==row['disable_distance']
     assert c.get_editor_property('evaluate_world_position_offset')==row['wind'] and c.get_editor_property('cast_shadow')==row['shadow']
   return runpy.run_path(str(H/('perf-bounds.py' if mode=='TIMING_BOUNDS' else 'perf-candidate.py')))['start'](N,s,out,run_id,detail_verify)
  elif mode=='INSPECT_WPO_GRAPHS':
   assert s;verify();W=N.module('new_island_water_native');proof={}
   for path,metadata in read(H/'root-inspection.json')['materials'].items():
    if metadata['always_evaluate_wpo']:
     signature,graph=W.graph_proof(N,U.load_asset(path));proof[path]=dict(signature=signature,graph=graph)
   assert len(proof)==6;N.write(H/'original-root-graphs.json',proof);result.update(result='SIX_ORIGINAL_ROOT_GRAPHS_INSPECTED');verify()
  elif mode=='SELECT_ORIGINAL':
   assert s and s.get('after') and not s.get('saved_map_sha');verify()
   for row in s['groups']['canopy']:
    c=U.find_object(None,row['path'])
    for i,path in enumerate(row['materials']):c.set_material(i,U.load_asset(path))
   s.pop('after');verify();result.update(result='ORIGINAL_HOME_MATERIALS_RESTORED')
  elif mode=='SELECT_BOUNDS':
   assert s and s.get('bounds_candidates') and not s.get('after');verify();expected=copy.deepcopy(s['before']);changes=[]
   for row in s['groups']['canopy']:
    c=U.find_object(None,row['path']);assert c.get_editor_property('num_custom_data_floats')==0 and not list(c.get_editor_property('per_instance_sm_custom_data'))
    assert c.get_editor_property('world_position_offset_disable_distance')==0 and c.get_editor_property('evaluate_world_position_offset')
    for i,path in enumerate(row['materials']):
     if path in s['bounds_candidates']:
      dest=s['bounds_candidates'][path];assert c.get_material(i).get_path_name()==path;c.set_material(i,U.load_asset(dest));changes.append(dict(component=row['path'],slot=i,before=path,after=dest))
    dest=expected['actors'][c.get_owner().get_path_name()]['components'][row['path']]
    for field in ('materials','override_materials'):dest[field]=[s['bounds_candidates'].get(path,path) for path in dest[field]]
   assert len(changes)==21;s['after']=expected;verify();N.write(H/'bounds-assignments.json',changes);result.update(result='HOME_TIGHT_BOUNDS_PREVIEW',slots=len(changes),saved=False)
  elif mode=='SAVE_BOUNDS':
   assert read(H/'decision.json')['production_accepted'], 'Tight bounds rejected after settled aerial review; preserve H182'
   assert s and s.get('after') and not s.get('saved_map_sha');verify();world=ed.get_editor_world();file=N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap';built=file.with_name('L_IslandJourney_V1_BuiltData.uasset');built_before=N.sha(built)
   rollback=H/'JourneyBeforeHomeBounds.umap.rollback';assert not rollback.exists();shutil.copyfile(file,rollback)
   assert U.EditorLoadingAndSavingUtils.save_map(world,N.MAP);s['saved_map_sha']=N.sha(file)
   assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);N.clean_world();verify();assert N.sha(built)==built_before
   for row in s['groups']['canopy']:
    c=U.find_object(None,row['path']);assert c.get_editor_property('world_position_offset_disable_distance')==0 and c.get_editor_property('evaluate_world_position_offset') and c.get_editor_property('cast_shadow')
   packages={};sources={}
   for src,dest in s['bounds_candidates'].items():
    mat=U.load_asset(dest);assert mat.get_editor_property('max_world_position_offset_displacement')==10 and mat.get_editor_property('always_evaluate_world_position_offset')
    for path,records in ((src,sources),(dest,packages)):
     p=N.ROOT/'unreal/SeaplaneVR/Content'/(path.split('.')[0][6:]+'.uasset');records[p.relative_to(N.ROOT).as_posix()]=N.sha(p)
   (H/'production-world.json.gz').write_bytes(gzip.compress(json.dumps(observe()).encode(),mtime=0))
   record=dict(result='HOME_BOUNDS_SAVED_REOPENED',map_sha256=s['saved_map_sha'],rollback_sha256=N.sha(rollback),built_data_sha256=built_before,packages=packages,source_packages=sources,actors=625,changed_slots=21,plants=4695,cutoff_distance_cm=0,wind_enabled=True,shadows_enabled=True,scope='Six home-only root material copies reduce maximum WPO bounds to10cm. Existing home root custom data identity; actual breeze length<=sqrt(90)cm. All graphs, geometry, instances and other scene fields preserved.')
   N.write(H/'production-manifest.json',record);result.update(result=record['result'],map_sha256=s['saved_map_sha'])
  elif mode.startswith('POSE_'):
   assert s;verify();name=mode[5:].lower()
   v=next(v for v in read(N.ROOT/'gates/journey-package/runtime-home-refresh-review-1/review-plan.json')['views'] if v['name']==name)
   p=U.Vector(*v['position_cm']);pitch,yaw,roll=v['rotation_deg'];rot=U.Rotator(pitch=pitch,yaw=yaw,roll=roll)
   ed.set_level_viewport_camera_info(p,rot);level.editor_set_game_view(True);level.editor_invalidate_viewports();result.update(result='POSE_SET',position_cm=N.xyz(p),rotation=[pitch,yaw,roll])
  elif mode=='TIMING_DETAIL':
   assert s;verify();rows=[]
   proof=read(H/'root-inspection.json')
   assert all(r['num_custom_data_floats']==0 and r['values_count']==0 for r in proof['custom_data'])
   assert all(n['default']==0 for m in proof['materials'].values() for n in m['nodes'] if 'default' in n)
   for row in s['groups']['canopy']:
    c=U.find_object(None,row['path'])
    rows.append(dict(path=row['path'],wind=c.get_editor_property('evaluate_world_position_offset'),shadow=c.get_editor_property('cast_shadow'),disable_distance=c.get_editor_property('world_position_offset_disable_distance')))
   s['detail_before']=rows;N.write(out/'detail-before.json',rows)
   def detail_verify():
    verify()
    for row in rows:
     c=U.find_object(None,row['path'])
     assert c.get_editor_property('evaluate_world_position_offset')==row['wind']
     assert c.get_editor_property('cast_shadow')==row['shadow']
     assert c.get_editor_property('world_position_offset_disable_distance')==row['disable_distance']
   return runpy.run_path(str(H/'perf-detail.py'))['start'](N,s,out,run_id,detail_verify)
  elif mode=='CLOSE':
   assert s;verify();assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);N.clean_world();verify()
   ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);result.update(result='HOME_BOUNDS_SAVED_CLOSED' if s.get('saved_map_sha') else 'HOME_DIAGNOSIS_UNCHANGED_CLOSED');N.write(out/'result.json',result)
   U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(result)
  else:raise ValueError(mode)
  N.write(out/'result.json',result);return json.dumps(result)
 except Exception:result.update(error=traceback.format_exc());N.write(out/'result.json',result);raise
