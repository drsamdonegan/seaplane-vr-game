"""One copied lagoon-only sun lobe, using the live authored daylight and measured visibility."""
import json, math
DEST='/Game/SeaplaneVR/Islands/Island02/WaterSun_V1Trial'

def run(N,H,name):
 assert name=='WaterSun01'
 U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');V=N.module('make_navigation_scene')
 old=json.loads((H/'inspection.json').read_text());assert not (H/(name+'.json')).exists()
 retry=U.EditorAssetLibrary.does_asset_exist(DEST+'/M_'+name)
 original=U.load_asset(old['parent']);assert W.graph_proof(N,original)[0]==old['signature']
 light=U.find_object(None,old['sun_component']);direction=N.xyz(-light.get_forward_vector())
 temperature=U.LinearColor(1,1,1,1)
 if light.get_editor_property('use_temperature'):temperature.set_temperature(light.get_editor_property('temperature'))
 color=light.get_light_color();brightness=float(light.get_editor_property('intensity'))
 radiance=[brightness*getattr(color,c)*getattr(temperature,c) for c in ('r','g','b')]
 radius=math.radians(float(light.get_editor_property('light_source_angle'))*.5)
 recipe=dict(sun_to_light=direction,radiance=radiance,temperature_rgb=[temperature.r,temperature.g,temperature.b],intensity=brightness,source_radius_radians=radius,scope='Static authored daylight GGX approximation; main-terrain visibility atlas, no dynamic object shadows. Finite-source and pixel-normal variance broaden the lobe. Not a general dynamic-light replacement.')
 N.write(H/'recipe.json',recipe)
 mat=U.load_asset(DEST+'/M_'+name) if retry else U.EditorAssetLibrary.duplicate_asset(old['parent'],DEST+'/M_'+name);assert mat
 nodes={n.get_name():n for n in E.get_material_expressions(mat)};node=nodes['MaterialExpressionCustom_27'];before=next(row['properties']['code'] for row in old['graph']['nodes'] if row['node'].endswith(':MaterialExpressionCustom_27'))
 needle='return E+reflected*brdf*M;';assert before.count(needle)==1
 extra=(H/'sun-lobe.hlsl').read_text().replace('SUN_DIRECTION',','.join(format(x,'.12g') for x in direction)).replace('SUN_RADIANCE',','.join(format(x,'.12g') for x in radiance)).replace('SUN_RADIUS_SQUARED',format(math.tan(radius)**2,'.12g'))
 code=before.replace(needle,extra)
 if retry:
  failure=json.loads((__import__('pathlib').Path('D:/SeaplaneVR-Authoring/new-island/art-native/aaa157-prepare-water-sun01-1/result.json')).read_text());assert failure['pid']==__import__('os').getpid() and 'U.CustomInput' in failure['error']
  partial=json.loads(json.dumps(old['graph']).replace(old['parent'],mat.get_path_name()))
  for row in partial['nodes']:
   if row['node']==node.get_path_name():row['properties']['code']=code
  partial_wired=json.loads(json.dumps(partial))
  for row in partial_wired['nodes']:
   if row['node']==node.get_path_name():
    row['input_pin_names'].append('SunVisibility');src=nodes['MaterialExpressionTextureObject_4'].get_path_name();row['input_nodes_in_native_order'].append(src);row['input_source_outputs'].append(dict(node=src,output='',status='NATIVE_HELPER_RETURN'))
  assert W.graph_proof(N,mat)[1] in (partial,partial_wired),'Unexpected partial graph'
 node.set_editor_property('code',code)
 inputs=list(node.get_editor_property('inputs'))
 if len(inputs)==8:
  pin=U.CustomInput();pin.set_editor_property('input_name','SunVisibility');inputs.append(pin);node.set_editor_property('inputs',inputs)
 assert len(inputs)==9
 assert E.connect_material_expressions(nodes['MaterialExpressionTextureObject_4'],'',node,'SunVisibility')
 (H/(name+'.hlsl')).write_text(code.rstrip()+'\n')
 expected=json.loads(json.dumps(old['graph']).replace(old['parent'],mat.get_path_name()))
 for row in expected['nodes']:
  if row['node']==node.get_path_name():
   row['properties']['code']=code;row['input_pin_names'].append('SunVisibility');src=nodes['MaterialExpressionTextureObject_4'].get_path_name();row['input_nodes_in_native_order'].append(src);row['input_source_outputs'].append(dict(node=src,output='',status='NATIVE_HELPER_RETURN'))
 sig,graph=W.graph_proof(N,mat);V.C.equal(graph,expected,'Only Custom27 direct-sun addition and existing visibility input; other graph/settings exact')
 bindings={}
 original_nodes={n.get_name():n for n in E.get_material_expressions(original)}
 for key,n in nodes.items():
  if n.get_class().get_name().startswith(('MaterialExpressionTextureObject','MaterialExpressionTextureSample')):
   a=n.get_editor_property('texture');b=original_nodes[key].get_editor_property('texture');assert a==b,key;bindings[key]=a.get_path_name() if a else None
 assert len(bindings)==11
 errors=list(E.recompile_material(mat));assert not errors,errors;assert U.EditorAssetLibrary.save_loaded_asset(mat,False)
 mi=U.EditorAssetLibrary.duplicate_asset(old['material'],DEST+'/MI_'+name);assert mi;E.set_material_instance_parent(mi,mat);E.update_material_instance(mi);assert U.EditorAssetLibrary.save_loaded_asset(mi,False)
 params={}
 for key in ('scalar_parameter_values','vector_parameter_values','texture_parameter_values'):
  a=[v.export_text() for v in U.load_asset(old['material']).get_editor_property(key)];b=[v.export_text() for v in mi.get_editor_property(key)];V.C.equal(a,b,'Preserved instance '+key);params[key]=a
 stats=E.get_statistics(mi);statistics={k:int(stats.get_editor_property(k)) for k in ('num_pixel_shader_instructions','num_vertex_shader_instructions','num_samplers')};assert statistics['num_samplers']<=16
 files={}
 for asset in (mat,mi):
  f=N.ROOT/'unreal/SeaplaneVR/Content'/(asset.get_path_name().split('.')[0][6:]+'.uasset');files[f.relative_to(N.ROOT).as_posix()]=N.sha(f)
 r=dict(result='LOCAL_WATER_SUN_SAVED_UNASSIGNED',name=name,parent=mat.get_path_name(),material=mi.get_path_name(),signature=sig,graph=graph,packages=files,statistics=statistics,compile_errors=errors,instance_parameters=params,texture_bindings=bindings,recipe=recipe,production_accepted=False)
 N.write(H/(name+'.json'),r);return {k:v for k,v in r.items() if k not in ('graph','packages','instance_parameters','texture_bindings')}
