"""Versioned analytic root deformation; original meshes, poses and upper plants retained."""
from pathlib import Path
import json,copy,gzip,struct,math
H=Path(__file__).parent;S=H.with_name('root-contact-v001')
DEST='/Game/SeaplaneVR/Islands/Island02/RootContact_V1Trial';STUDY=DEST+'/L_Island02RootContact01'

def main(N,s,mode,out,prior):
 U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');V=N.module('make_navigation_scene');R=N.module('probe_production_water');O=N.module('assign_production_cockpit');observe=lambda:O.observe(U,V);content=N.ROOT/'unreal/SeaplaneVR/Content';old=json.loads((H/'inspection.json').read_text());mapping=json.loads((S/'native-instance-map.json').read_text());proofpath=H/'material-proof.json';proof=json.loads(proofpath.read_text()) if proofpath.exists() else {}
 def packages():return {p.relative_to(content).as_posix():N.sha(p) for p in (content/DEST[6:]).iterdir() if p.suffix in ('.uasset','.umap')}
 def graph(mat):
  R.NODE_PROPERTIES.update(MaterialExpressionPerInstanceCustomData=('data_index','const_default_value'),MaterialExpressionTransform=('transform_source_type','transform_type'))
  return W.graph_proof(N,mat)
 def stats(mat):
  x=E.get_statistics(mat);return {k:R.encode(getattr(x,k)) for k in ('num_vertex_shader_instructions','num_pixel_shader_instructions','num_samplers','num_vertex_texture_samples','num_pixel_texture_samples') if hasattr(x,k)}
 def custom_data():
  result={}
  for key,c in old['components'].items():
   target=key.replace(prior['map'],s['active_map']).replace('.'+prior['map'].rsplit('/',1)[1]+':','.'+s['active_map'].rsplit('/',1)[1]+':');live=U.find_object(None,target)
   values=[float(x) for x in live.get_editor_property('per_instance_sm_custom_data')];expected=[0.]*(c['instances']*2)
   for r in mapping['rows']:
    if r['component']==key:
     for j,k in enumerate(('width_delta','depth_local_cm')):expected[r['index']*2+j]=struct.unpack('f',struct.pack('f',r[k]))[0]
   assert live.get_editor_property('num_custom_data_floats')==2
   assert values==expected,key;result[target]=dict(floats=2,values=values,sha256=V.C.digest(values))
   if (H/'velocity-retained.json').exists():assert live.get_editor_property('world_position_offset_writes_velocity') is False
  if (H/'lod-retained.json').exists():
   for ck,d in json.loads((H/'lod-retained.json').read_text()).items():
    target=ck.replace(prior['map'],s['active_map']).replace('.'+prior['map'].rsplit('/',1)[1]+':','.'+s['active_map'].rsplit('/',1)[1]+':');live=U.find_object(None,target);assert float(live.get_editor_property('instance_lod_distance_scale'))==d['retained_scale']
   for data in proof.values():
    if data.get('active',True):assert float(U.load_asset(data['material']).get_editor_property('max_world_position_offset_displacement'))==data['max_displacement_cm']
  return result
 if mode in ('PREPARE_ONE','PREPARE'):
  assert not s['applied']
  for i,(path,data) in enumerate(old['materials'].items()):
   if path in proof:assert graph(U.load_asset(proof[path]['material']))[0]==proof[path]['signature'];continue
   if mode=='PREPARE_ONE' and proof:break
   source=U.load_asset(path);assert W.graph_proof(N,source)[0]==data['signature'];assert not data['graph']['outputs']['MP_WORLD_POSITION_OFFSET']['node'];assert data['settings']['tangent_space_normal'];dest=DEST+f'/M_Root{i+1:02}';assert not U.EditorAssetLibrary.does_asset_exist(dest);mat=U.EditorAssetLibrary.duplicate_asset(path,dest);assert mat;added=[]
   def node(cls,**properties):
    x=E.create_material_expression(mat,getattr(U,cls));added.append(x.get_path_name())
    for k,v in properties.items():x.set_editor_property(k,v)
    return x
   def connect(a,b,pin,output=''):
    pins=[str(x) for x in E.get_material_expression_input_names(b)]
    if pin=='Input' and len(pins)==1:pin='' if pins[0]=='None' else pins[0]
    assert E.connect_material_expressions(a,output,b,pin),(b.get_name(),pin,pins)
   def custom(code,inputs):
    x=node('MaterialExpressionCustom',code=code,output_type=U.CustomMaterialOutputType.CMOT_FLOAT3);entries=[]
    for key in inputs:q=U.CustomInput();q.set_editor_property('input_name',U.Name(key));entries.append(q)
    x.set_editor_property('inputs',entries)
    for key,(a,output) in inputs.items():connect(a,x,key,output)
    return x
   def transform(a,source,destination,output=''):
    x=node('MaterialExpressionTransform',transform_source_type=getattr(U.MaterialVectorCoordTransformSource,'TRANSFORMSOURCE_'+source),transform_type=getattr(U.MaterialVectorCoordTransform,'TRANSFORM_'+destination));connect(a,x,'Input',output);return x
   P=node('MaterialExpressionPreSkinnedPosition');width=node('MaterialExpressionPerInstanceCustomData',data_index=0,const_default_value=0.);depth=node('MaterialExpressionPerInstanceCustomData',data_index=1,const_default_value=0.)
   offset=custom((H/'root-offset.hlsl').read_text(),dict(P=(P,''),WidthDelta=(width,''),Depth=(depth,'')));worldoffset=transform(offset,'INSTANCE','WORLD');assert E.connect_material_property(worldoffset,'',U.MaterialProperty.MP_WORLD_POSITION_OFFSET)
   # Vertex interpolation is explicit for the analytic Jacobian's source position.
   PP=node('MaterialExpressionVertexInterpolator');connect(P,PP,'Input')
   oldnormal=data['graph']['outputs']['MP_NORMAL'];normal=U.find_object(None,oldnormal['node'].replace(path,mat.get_path_name()));assert normal
   wn=transform(normal,'TANGENT','WORLD',oldnormal['output']);axes=[];tangents=[]
   for axis in ((1,0,0),(0,1,0),(0,0,1)):
    constant=node('MaterialExpressionConstant3Vector',constant=U.LinearColor(*axis,1));axes.append(transform(constant,'INSTANCE','WORLD'));tangents.append(transform(constant,'TANGENT','WORLD'))
   inputs=dict(P=(PP,''),WidthDelta=(width,''),Depth=(depth,''),Original=(normal,oldnormal['output']),WorldNormal=(wn,''))
   inputs.update({k:(a,'') for k,a in zip(('A','B','C'),axes)});inputs.update({k:(a,'') for k,a in zip(('TangentX','TangentY','TangentZ'),tangents)})
   normalout=custom((H/'root-normal.hlsl').read_text(),inputs);assert E.connect_material_property(normalout,'',U.MaterialProperty.MP_NORMAL)
   # Declared maximum also expands HISM visibility/shadow bounds. No crown displacement.
   mat.set_editor_property('max_world_position_offset_displacement',600.);mat.set_editor_property('always_evaluate_world_position_offset',True)
   errors=E.recompile_material(mat);assert errors is not None and not list(errors),str(errors)
   signature,g=graph(mat);expected=json.loads(json.dumps(data['graph']).replace(path,mat.get_path_name()));filtered=copy.deepcopy(g);filtered['nodes']=[n for n in filtered['nodes'] if n['node'] not in added]
   for prop in ('MP_NORMAL','MP_WORLD_POSITION_OFFSET'):expected['outputs'][prop]=filtered['outputs'][prop]
   V.C.equal(filtered,expected,'Only declared root nodes/output substitutions')
   for prop,before in data['extra_outputs'].items():
    actual=dict(node=R.encode(E.get_material_property_input_node(mat,getattr(U.MaterialProperty,prop))),output=E.get_material_property_input_node_output_name(mat,getattr(U.MaterialProperty,prop)));assert actual==json.loads(json.dumps(before).replace(path,mat.get_path_name()))
   assert U.EditorAssetLibrary.save_loaded_asset(mat,False);proof[path]=dict(material=mat.get_path_name(),signature=signature,graph=g,added_nodes=added,compile_errors=list(errors),before_stats=stats(source),after_stats=stats(mat),max_displacement_cm=600,source_signature=data['signature']);N.write(proofpath,proof)
  V.C.equal(observe(),s['before'],'Material preparation leaves world exact');N.write(H/'native-packages.json',dict(packages=packages(),assigned=False));return dict(result='ROOT_CONTACT1_MATERIALS_PREPARED',count=len(proof))
 assert len(proof)==22
 for path,data in proof.items():
  if data.get('active',True):assert graph(U.load_asset(data['material']))[0]==data['signature'],path
 if mode in ('INSPECT_VELOCITY','STATIC_VELOCITY'):
  values={};previous=json.loads((H/'velocity-inspection.json').read_text()) if mode=='STATIC_VELOCITY' else {}
  for ck in old['components']:
   target=ck.replace(prior['map'],s['active_map']).replace('.L_Island02LagoonLight01:','.L_Island02RootContact01:');c=U.find_object(None,target);values[ck]=bool(c.get_editor_property('world_position_offset_writes_velocity'))
   if mode=='STATIC_VELOCITY':assert values[ck]==previous[ck];c.modify();c.set_editor_property('world_position_offset_writes_velocity',False,U.PropertyAccessChangeNotifyMode.NEVER);c.set_lod_distance_scale(float(c.get_editor_property('instance_lod_distance_scale')));assert c.get_editor_property('world_position_offset_writes_velocity') is False
  N.write(H/('velocity-inspection.json' if mode=='INSPECT_VELOCITY' else 'velocity-retained.json'),values);V.C.equal(observe(),s['after'],'Static root velocity toggle preserves observed world');return dict(result='ROOT_CONTACT1_VELOCITY_INSPECTED' if mode=='INSPECT_VELOCITY' else 'ROOT_CONTACT1_STATIC_ROOT_VELOCITY_DISABLED')
 if mode=='OPTIMIZE_BINDINGS':
  assert s['applied'];geo=json.loads((H/'geometry-readback.json').read_text());active=set();expected=copy.deepcopy(s['after']);N.write(H/'prepared-all-materials.json',proof)
  for ck,c in old['components'].items():
   required={section['material_slot'] for lod in geo['meshes'][c['mesh']]['lods'] for section in lod['sections'] if section['affected_height_vertices']};live=U.find_object(None,ck);row=expected['actors'][live.get_owner().get_path_name()]['components'][ck]
   for b in old['bindings']:
    if b['component']!=ck:continue
    if b['slot'] in required:active.add(b['material']);continue
    live.modify();live.set_material(b['slot'],U.load_asset(b['material']));row['materials'][b['slot']]=b['material']
   row['override_materials']=[R.encode(m) for m in live.get_editor_property('override_materials')]
  actual=observe();V.C.equal(actual,expected,'Unchanged upper sections retain original materials');s['after']=actual
  for path,data in proof.items():
   data['active']=path in active
   if not data['active']:assert U.EditorAssetLibrary.delete_asset(data['material'])
  N.write(proofpath,proof);return dict(result='ROOT_CONTACT1_ONLY_SIX_ROOT_MATERIALS_RETAINED',active=len(active))
 if mode=='SCAN_GEOMETRY':
  sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem);meshes={};components={}
  for ck,c in old['components'].items():
   mesh=U.load_asset(c['mesh']);levels=[];maxrw=0.;maxw=0.
   for lod in range(sub.get_lod_count(mesh)):
    sections=[]
    for section in range(mesh.get_num_sections(lod)):
     vertices,indices,normals,uv,tangents=U.ProceduralMeshLibrary.get_section_from_static_mesh(mesh,lod,section);count=0;sectionrw=0.;sectionw=0.
     for p in vertices:
      if p.z>=65.:continue
      t=max(0.,min(1.,(p.z-3.)/62.));w=1-t*t*(3-2*t);sectionrw=max(sectionrw,math.hypot(p.x,p.y)*w);sectionw=max(sectionw,w);count+=1
     maxrw=max(maxrw,sectionrw);maxw=max(maxw,sectionw);sections.append(dict(section=section,material_slot=sub.get_lod_material_slot(mesh,lod,section),vertices=len(vertices),affected_height_vertices=count,max_radius_times_weight_cm=sectionrw))
    levels.append(dict(lod=lod,sections=sections))
   bounds=mesh.get_bounds();rows=[r for r in mapping['rows'] if r['component']==ck];scales=[(min(r['transform'][7+j] for r in rows)+max(r['transform'][7+j] for r in rows))*.5 for j in range(3)];radius=min(float(bounds.sphere_radius)*max(scales),math.sqrt(sum((x*y)**2 for x,y in zip((bounds.box_extent.x,bounds.box_extent.y,bounds.box_extent.z),scales))));limit=0.
   for row in rows:
    assert abs(row['transform'][3])+abs(row['transform'][4])<1e-6
    scale=row['transform'][7:10];limit=max(limit,math.hypot(abs(row['width_delta'])*maxrw*max(scale[:2]),row['depth_local_cm']*maxw*scale[2]))
   meshes[c['mesh']]=dict(lods=levels,max_radius_times_weight_cm=maxrw,max_weight=maxw);components[ck]=dict(max_displacement_norm_cm=limit,scaled_radius_cm=radius);N.write(H/'geometry-readback-progress.json',dict(meshes=len(meshes)))
  record=dict(result='ALL_NATIVE_LODS_ROOT_BOUND_MEASURED',meshes=meshes,components=components,maximum_displacement_norm_cm=max(c['max_displacement_norm_cm'] for c in components.values()));N.write(H/'geometry-readback.json',record);return dict(result=record['result'],maximum_displacement_norm_cm=record['maximum_displacement_norm_cm'])
 if mode=='MEASURED_BOUNDS':
  assert s['applied'];geo=json.loads((H/'geometry-readback.json').read_text());lod=json.loads((H/'lod-retained.json').read_text());limits={}
  for path,data in proof.items():
   if not data.get('active',True):limits[path]=0.;continue
   limit=math.ceil(max(geo['components'][b['component']]['max_displacement_norm_cm'] for b in old['bindings'] if b['material']==path)+2.);limits[path]=limit;mat=U.load_asset(data['material']);mat.set_editor_property('max_world_position_offset_displacement',float(limit));errors=E.recompile_material(mat);assert errors is not None and not list(errors);assert U.EditorAssetLibrary.save_loaded_asset(mat,False);data['max_displacement_cm']=limit
  for ck,d in lod.items():
   radius=geo['components'][ck]['scaled_radius_cm'];limit=max(limits[b['material']] for b in old['bindings'] if b['component']==ck);scale=radius/(radius+limit);live=U.find_object(None,ck);live.modify();live.set_lod_distance_scale(scale);d.update(scaled_radius_cm=radius,compensated_scale=scale,retained_scale=float(live.get_editor_property('instance_lod_distance_scale')),max_displacement_cm=limit)
  N.write(H/'lod-retained.json',lod);N.write(proofpath,proof);return dict(result='ROOT_CONTACT1_MEASURED_BOUNDS_AND_LOD_COMPENSATION')
 if mode=='INSPECT_LOD':
  lod={}
  for ck,c in old['components'].items():
   live=U.find_object(None,ck);mesh=U.load_asset(c['mesh']);bounds=mesh.get_bounds();rows=[r['transform'][7:10] for r in mapping['rows'] if r['component']==ck];scales=[(min(t[j] for t in rows)+max(t[j] for t in rows))*.5 for j in range(3)];radius=float(bounds.sphere_radius)*max(scales);lod[ck]=dict(original_scale=float(live.get_editor_property('instance_lod_distance_scale')),sphere_radius_cm=float(bounds.sphere_radius),average_scale=scales,scaled_radius_cm=radius,compensated_scale=radius/(radius+600.),api=hasattr(live,'set_lod_distance_scale'))
  N.write(H/'lod-inspection.json',lod);return dict(result='ROOT_CONTACT1_LOD_SETTINGS_INSPECTED',groups=len(lod))
 if mode=='COMPENSATE_LOD':
  assert s['applied'];lod=json.loads((H/'lod-inspection.json').read_text())
  for ck,d in lod.items():
   live=U.find_object(None,ck);assert float(live.get_editor_property('instance_lod_distance_scale'))==d['original_scale']==1.;live.modify();live.set_lod_distance_scale(d['compensated_scale']);d['retained_scale']=float(live.get_editor_property('instance_lod_distance_scale'))
  for data in proof.values():
   mat=U.load_asset(data['material']);mat.set_editor_property('max_world_position_offset_displacement',600.);errors=E.recompile_material(mat);assert errors is not None and not list(errors);assert U.EditorAssetLibrary.save_loaded_asset(mat,False)
  V.C.equal(observe(),s['after'],'All geometry/placements/materials unchanged by LOD compensation');N.write(H/'lod-retained.json',lod);return dict(result='ROOT_CONTACT1_EXPANDED_BOUNDS_ORIGINAL_LOD_DISTANCES')
 if mode=='BOUNDS_ZERO':
  assert s['applied'];settings={}
  for data in proof.values():
   mat=U.load_asset(data['material']);settings[mat.get_path_name()]=float(mat.get_editor_property('max_world_position_offset_displacement'));mat.set_editor_property('max_world_position_offset_displacement',0.);errors=E.recompile_material(mat);assert errors is not None and not list(errors);assert U.EditorAssetLibrary.save_loaded_asset(mat,False)
  N.write(H/'bounds-isolation.json',dict(previous=settings,cvars={k:U.SystemLibrary.get_console_variable_int_value(k) for k in ('foliage.MaxTrianglesToRender','foliage.ForceLOD','r.ForceLOD')}));return dict(result='ROOT_CONTACT1_BOUND_EXPANSION_ISOLATED')
 if mode=='APPLY':
  assert not s['applied'];expected=copy.deepcopy(s['before'])
  for ck,c in old['components'].items():
   live=U.find_object(None,ck);assert live.get_editor_property('num_custom_data_floats')==0;assert not list(live.get_editor_property('per_instance_sm_custom_data'));live.modify();live.set_num_custom_data_floats(2)
   for row in mapping['rows']:
    if row['component']!=ck:continue
    for j,key in enumerate(('width_delta','depth_local_cm')):assert live.set_custom_data_value(row['index'],j,row[key],row['index']==c['instances']-1 and j==1)
   for b in old['bindings']:
    if b['component']==ck:live.set_material(b['slot'],U.load_asset(proof[b['material']]['material']))
   row=expected['actors'][live.get_owner().get_path_name()]['components'][ck];row['materials']=[proof[p]['material'] for p in row['materials']];row['override_materials']=[R.encode(m) for m in live.get_editor_property('override_materials')];row['instance_custom_data_sha256']=V.C.digest([float(v) for v in live.get_editor_property('per_instance_sm_custom_data')])
  actual=observe();V.C.equal(actual,expected,'Only tree materials and root custom data change');s.update(after=actual,applied=True);N.write(H/'custom-data.json',custom_data());(H/'world-after.json.gz').write_bytes(gzip.compress(json.dumps(actual).encode()));return dict(result='ROOT_CONTACT1_231_ROOTS_APPLIED',changed=231,plants=822)
 if mode in ('SAVE','RESAVE'):
  assert s['applied'];review=json.loads((H/'visual-review.json').read_text());assert review['decision']=='retain_working_revision';custom_data();assert (mode=='RESAVE')==U.EditorAssetLibrary.does_asset_exist(STUDY);assert U.EditorLoadingAndSavingUtils.save_map(U.get_editor_subsystem(U.UnrealEditorSubsystem).get_editor_world(),STUDY);assert U.EditorLoadingAndSavingUtils.load_map(STUDY);actual=observe();normalize=lambda x:json.loads(json.dumps(x).replace(STUDY,prior['map']).replace('.L_Island02RootContact01:','.L_Island02LagoonLight01:'));V.C.equal(actual if mode=='RESAVE' else normalize(actual),s['after'],'Saved reopened root world exact');s['sun_component']=s['sun_component'].replace(prior['map'],STUDY).replace('.L_Island02LagoonLight01:','.L_Island02RootContact01:');s.update(active_map=STUDY,after=actual);custom_data();pkgs=packages();assert len(pkgs)==7;(H/'study-world.json.gz').write_bytes(gzip.compress(json.dumps(actual).encode()));record=dict(result='ROOT_CONTACT1_SAVED_REOPENED',map=STUDY,map_sha256=pkgs[STUDY[6:]+'.umap'],source_sha256=N.sha(S/'DriftwoodCove_RootContacts.blend'),prior_map=prior['map'],retained_packages=pkgs,changed_roots=231,plants=822,production_promoted=False,whole_goal_accepted=False);N.write(H/'study-manifest.json',record);N.write(H/'native-packages.json',dict(packages=pkgs,assigned=True));return record
 if mode=='RESTORE':
  assert s['applied'];previous=s['active_map'];assert U.EditorLoadingAndSavingUtils.load_map(prior['map']);V.C.equal(observe(),s['before'],'Accepted LagoonLight01 restored');s['sun_component']=s['sun_component'].replace(previous,prior['map']).replace('.L_Island02RootContact01:','.L_Island02LagoonLight01:');s.update(active_map=prior['map'],after=s['before'],applied=False);return dict(result='ROOT_CONTACT1_BASELINE_RESTORED')
 raise ValueError(mode)
