"""Serial native integration of the saved smooth root source."""
from pathlib import Path
import json,gzip,os,runpy,traceback
H=Path(__file__).parent;P=H.with_name('lagoon-light-v001');S=H.with_name('root-contact-v001');B=Path('D:/SeaplaneVR-Authoring/new-island/art-native');KEY='_island02_root_contact1'

def main(N,mode,run_id):
 U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');R=N.module('probe_production_water');observe=lambda:O.observe(U,V);ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);canonical=N.MAP;prior=json.loads((P/'study-manifest.json').read_text());s=getattr(U,KEY,None);content=N.ROOT/'unreal/SeaplaneVR/Content';light=runpy.run_path(str(H.with_name('lagoon-water-v001')/'caustic-study.py'))['light_state']
 def clean():
  assert not level.is_in_play_in_editor() and not U.EditorLoadingAndSavingUtils.get_dirty_content_packages()
  dirty={x.get_path_name() for x in U.EditorLoadingAndSavingUtils.get_dirty_map_packages()};assert dirty<=({s['active_map']} if s and s.get('applied') else set()),dirty
 def verify():
  assert s and s['pid']==os.getpid() and ed.get_editor_world().get_outermost().get_path_name()==s['active_map'];V.C.equal(observe(),s['after'],'Current root world exact');V.C.equal(light(U,s['sun_component']),s['sun_before'],'Accepted caustic sunlight exact');clean()
 if mode in ('MOTION_STATUS','MOTION_CANCEL'):
  assert s and s['pid']==os.getpid() and s.get('motion',{}).get('run_id')==run_id
  if mode=='MOTION_CANCEL' and s['motion']['active']:s['motion']['finish']('Explicit cancellation')
  return json.dumps(s['motion']['record'])
 assert not s or not s.get('motion',{}).get('active'),'Motion callback active'
 out=B/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',mode=mode,pid=os.getpid(),whole_goal_accepted=False)
 try:
  if mode=='OPEN':
   N.clean_world();assert not s;before=observe();V.C.equal(before,json.loads(gzip.decompress((B/'aaa03-continuous69-inspect-1/world-before.json.gz').read_bytes())),'Canonical before root study')
   for k,d in prior['retained_packages'].items():assert N.sha(content/k)==d,k
   assert U.EditorLoadingAndSavingUtils.load_map(prior['map']);after=observe();V.C.equal(after,json.loads(gzip.decompress((P/'study-world.json.gz').read_bytes())),'Saved LagoonLight01 exact')
   sun=next(a for a in after['actors'].values() if a['label']=='Sun');sc=next(k for k,c in sun['components'].items() if c['class'].endswith('.DirectionalLightComponent'));s=dict(pid=os.getpid(),canonical=before,before=after,after=after,active_map=prior['map'],applied=False,sun_component=sc,sun_before=light(U,sc));setattr(U,KEY,s);verify();(H/'world-before.json.gz').write_bytes(gzip.compress(json.dumps(after).encode()));N.write(H/'sun-before.json',s['sun_before']);r.update(result='ROOT_CONTACT1_CURRENT_MAP_OPENED',map=prior['map'])
  elif mode=='RECOVER_SAVED':
   assert s and s['applied'] and s['active_map'].endswith('/L_Island02RootContact01');assert not U.EditorLoadingAndSavingUtils.get_dirty_content_packages();(out/'world-failure.json.gz').write_bytes(gzip.compress(json.dumps(observe()).encode()));r['property_api']=U.Object.set_editor_property.__doc__;r['notify_enum']=[k for k in dir(U.PropertyAccessChangeNotifyMode) if k.isupper()];assert U.EditorLoadingAndSavingUtils.load_map(s['active_map']);verify();r.update(result='ROOT_CONTACT1_SAVED_REVISION_RESTORED')
  elif mode in ('INSPECT_PENDING','DISCARD_PENDING'):
   assert s and not s['applied'];V.C.equal(observe(),s['before'],'Unassigned failure preserves world');path='/Game/SeaplaneVR/Islands/Island02/RootContact_V1Trial/M_Root01';mat=U.load_asset(path);assert mat;dirty=[p.get_path_name() for p in U.EditorLoadingAndSavingUtils.get_dirty_content_packages()];assert set(dirty)<={path},dirty
   if mode=='INSPECT_PENDING':r.update(result='PENDING_MATERIAL_INSPECTED',dirty=dirty,nodes=[dict(name=n.get_name(),class_name=n.get_class().get_name(),inputs=[str(x) for x in E.get_material_expression_input_names(n)]) for n in E.get_material_expressions(mat)])
   else:assert U.EditorAssetLibrary.delete_asset(path);r.update(result='UNASSIGNED_PARTIAL_MATERIAL_DISCARDED')
  else:
   verify();N.MAP=s['active_map']
   if mode=='INSPECT':
    assert not s['applied'];bindings=[];materials={};components={};meshes={};unavailable={}
    for ak,a in s['before']['actors'].items():
     if not a['label'].startswith('Island02_Canopy_'):continue
     for ck,c in a['components'].items():
      if 'instance_count' not in c:continue
      live=U.find_object(None,ck);extra={}
      for key in ['num_custom_data_floats','per_instance_sm_custom_data','evaluate_world_position_offset','world_position_offset_disable_distance','bounds_scale','instance_start_cull_distance','instance_end_cull_distance']:
       try:extra[key]=R.encode(live.get_editor_property(key))
       except Exception as error:unavailable[ck+'/'+key]=str(error)
      components[ck]=dict(label=a['label'],mesh=c['mesh'],instances=c['instance_count'],collision=c['collision_enabled'],properties=extra,api={k:hasattr(live,k) for k in ['set_num_custom_data_floats','set_custom_data_value']})
      if c['mesh'] not in meshes:
       mesh=U.load_asset(c['mesh']);props={}
       for key in ['positive_bounds_extension','negative_bounds_extension','extended_bounds','nanite_settings']:
        try:props[key]=R.encode(mesh.get_editor_property(key))
        except Exception as error:unavailable[c['mesh']+'/'+key]=str(error)
       meshes[c['mesh']]=dict(properties=props)
      for slot,path in enumerate(c['materials']):
       bindings.append(dict(actor=ak,component=ck,label=a['label'],slot=slot,material=path))
       if path in materials:continue
       mat=U.load_asset(path);assert isinstance(mat,U.Material),path;signature,g=W.graph_proof(N,mat);extra={}
       for key in ['max_world_position_offset_displacement','always_evaluate_world_position_offset','used_with_instanced_static_meshes','tangent_space_normal','two_sided','shading_model']:
        try:extra[key]=R.encode(mat.get_editor_property(key))
        except Exception as error:unavailable[path+'/'+key]=str(error)
       materials[path]=dict(material=path,signature=signature,graph=g,settings=extra,extra_outputs={prop:dict(node=R.encode(E.get_material_property_input_node(mat,getattr(U.MaterialProperty,prop))),output=E.get_material_property_input_node_output_name(mat,getattr(U.MaterialProperty,prop))) for prop in ('MP_OPACITY_MASK','MP_SUBSURFACE_COLOR')})
    classes=['MaterialExpressionPreSkinnedLocalPosition','MaterialExpressionPreSkinnedPosition','MaterialExpressionPerInstanceCustomData','MaterialExpressionTransform','MaterialExpressionVertexInterpolator'];api={k:hasattr(U,k) for k in classes};enums={k:[n for n in dir(getattr(U,k)) if n.startswith('TRANSFORM')] for k in ['MaterialVectorCoordTransformSource','MaterialVectorCoordTransform']}
    N.write(H/'inspection.json',dict(components=components,materials=materials,bindings=bindings,meshes=meshes,api=api,enums=enums,unavailable=unavailable));r.update(result='ROOT_CONTACT1_NATIVE_INPUTS_INSPECTED',groups=len(components),materials=len(materials),bindings=len(bindings),api=api)
   elif mode in ('MOTION_START','PERF_START'):
    helper=H/('motion.py' if mode=='MOTION_START' else 'perf.py');(out/'executed-motion.py').write_bytes(helper.read_bytes());return runpy.run_path(str(helper))['start'](N,s,out,run_id,observe)
   elif mode.startswith('VIEW_'):
    p=json.loads((H.with_name('massing-v035')/'runtime-config.json').read_text());views=json.loads((N.ROOT/'scripts/game/new_island_art_views.json').read_text())['views'];views.update(json.loads((H.with_name('cliff-cage-v063')/'native-config.json').read_text())['camera_overrides']);views['canopy_detail']=dict(position=[77,196,72],target=[65,224,48])
    if mode.startswith('VIEW_ROOT'):
     i=int(mode[9:]);name=f'root_{i:04}';source=json.loads((S/(('before-' if i==131 else 'smooth-before-')+f'{i:04}.json')).read_text());views[name]=dict(position=[v*(-1 if j==1 else 1) for j,v in enumerate(source['camera'])],target=[v*(-1 if j==1 else 1) for j,v in enumerate(source['aim'])])
    else:name=dict(VIEW_BEACH='beach_to_water',VIEW_OVERHEAD='lagoon_overhead',VIEW_WHOLE='whole_island',VIEW_CANOPY='canopy_detail',VIEW_ARCH='arch_passage')[mode]
    p['review_cameras_local_m']=views;r.update(N.capture_view(p,out,name));r['view_definition']=views[name]
   elif mode=='CLOSE':
    assert not s['applied'];assert U.EditorLoadingAndSavingUtils.load_map(canonical);N.MAP=canonical;clean();V.C.equal(observe(),s['canonical'],'Canonical after roots');setattr(U,KEY,None);r.update(result='ROOT_CONTACT1_CANONICAL_RESTORED')
   else:
    helper=H/'material-study.py';(out/'executed-study.py').write_bytes(helper.read_bytes());r.update(runpy.run_path(str(helper))['main'](N,s,mode,out,prior))
  N.write(out/'result.json',r);return json.dumps(r)
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
 finally:N.MAP=canonical
