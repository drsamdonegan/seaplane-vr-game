"""Blend exact existing sand and limestone graphs on an isolated contact section."""
import json
def prepare(N,H,DEST):
 U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');G=N.module('build_forest_floor_materials').Graph;facts=json.loads((H/'inspection.json').read_text())['material_data'];name='M_BeachContactBlend01';asset=DEST+'/'+name
 originals={k:U.load_asset(facts[k]['parent']) for k in ['0','1']}
 for k in ['0','1']:assert W.graph_proof(N,originals[k])[0]==facts[k]['signature']
 if U.EditorAssetLibrary.does_asset_exist(asset):
  assert not (H/'material-blend.json').exists();failure=json.loads((__import__('pathlib').Path('D:/SeaplaneVR-Authoring/new-island/art-native/aaa22-beach-foot-blend-prepare-1')/'result.json').read_text());assert 'Connect Input' in failure['error']
  mat=U.load_asset(asset);sig,partial=W.graph_proof(N,mat);N.write(H/'blend-partial-before-recovery.json',dict(signature=sig,graph=partial,scope='Unassigned newly created material after invalid Transform input name; original assets/world unchanged.'))
 else:mat=U.EditorAssetLibrary.duplicate_asset(originals['0'].get_path_name(),asset)
 assert mat
 # UE5.8 DeleteAll iterates the same expression array it removes from; use a snapshot.
 for node in list(E.get_material_expressions(mat)):E.delete_material_expression(mat,node)
 assert len(E.get_material_expressions(mat))==0;maps={}
 for which in ['0','1']:
  mapping={};maps[which]=mapping
  for row in facts[which]['graph']['nodes']:
   mapping[row['node']]=E.duplicate_material_expression(mat,None,U.find_object(None,row['node']));assert mapping[row['node']]
  for row in facts[which]['graph']['nodes']:
   for pin,edge in zip(row['input_pin_names'],row['input_source_outputs']):
    if edge['node']:
     assert edge['status']=='NATIVE_HELPER_RETURN';assert E.connect_material_expressions(mapping[edge['node']],edge['output'] or '',mapping[row['node']],'' if pin=='None' else pin)
 before={key.split(':')[-1]:value for key,value in maps['0'].items()};copies=maps['1'];assert len(E.get_material_expressions(mat))==len(before)+len(copies)
 shared=[]
 for node in E.get_material_expressions(mat):
  if isinstance(node,U.MaterialExpressionTextureSample):
   texture=node.get_editor_property('texture');assert str(texture.get_editor_property('address_x')).endswith('TA_WRAP: 0>') and str(texture.get_editor_property('address_y')).endswith('TA_WRAP: 0>')
   node.set_editor_property('sampler_source',U.SamplerSourceMode.SSM_WRAP_WORLD_GROUP_SETTINGS);shared.append(node.get_path_name())
 g=G(mat);vc=g.node('VertexColor');mask=g.node('ComponentMask',r=True,g=False,b=False,a=False);g.link(vc,mask,'')
 def output(which,prop):
  row=facts[which]['graph']['outputs'][prop]
  if not row['node']:return None,''
  return (before[row['node'].split(':')[-1]] if which=='0' else copies[row['node']]),row['output'] or ''
 for prop in ['BASE_COLOR','ROUGHNESS','SPECULAR']:
  rock,rpin=output('0','MP_'+prop);sand,spin=output('1','MP_'+prop);assert rock and sand;g.out(g.lerp(sand,rock,mask,spin,rpin),prop)
 rock,rpin=output('0','MP_NORMAL');sand,spin=output('1','MP_NORMAL');world=g.node('Transform',transform_source_type=U.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_TANGENT,transform_type=U.MaterialVectorCoordTransform.TRANSFORM_WORLD);g.link(sand,world,'',spin)
 normal=g.custom('Continuous beach contact world normal','if(M<=0)return A;if(M>=1)return B;return normalize(lerp(A,B,M));',dict(A=world,B=rock,M=mask),3);g.out(normal,'NORMAL')
 # Original sand uses vertex alpha for cavity; RGB is unused by both parent graphs.
 mat.set_editor_property('tangent_space_normal',False);errors=list(E.recompile_material(mat));assert not errors,errors;assert U.EditorAssetLibrary.save_loaded_asset(mat,False)
 mi=U.EditorAssetLibrary.duplicate_asset(facts['1']['material'],DEST+'/MI_BeachContactBlend01');assert mi;E.set_material_instance_parent(mi,mat)
 for which in ['0','1']:
  for k,v in facts[which]['scalar'].items():E.set_material_instance_scalar_parameter_value(mi,k,v)
  for k,v in facts[which]['vector'].items():E.set_material_instance_vector_parameter_value(mi,k,U.LinearColor(*v))
  for k,v in facts[which]['texture'].items():E.set_material_instance_texture_parameter_value(mi,k,U.load_asset(v))
 E.update_material_instance(mi);assert U.EditorAssetLibrary.save_loaded_asset(mi,False)
 sig,graph=W.graph_proof(N,mat);stats=E.get_statistics(mat);r=dict(result='BEACH_FOOT1_BLEND_PREPARED_UNASSIGNED',material=mi.get_path_name(),parent=mat.get_path_name(),compile_errors=errors,signature=sig,graph=graph,source_node_map={k:v.get_path_name() for k,v in copies.items()},statistics={k:int(stats.get_editor_property(k)) for k in ['num_pixel_shader_instructions','num_vertex_shader_instructions','num_samplers']},scope='New contact section only. Vertex R blends exact existing graph outputs; alpha cavity channel preserved. Original material assets unchanged. Visual/native vertex mask verification pending.')
 r['shared_wrap_samples']=shared;r['sampler_scope']='Texture samples use shared wrap/filter from world texture group to fit SM5 sampler limit; texture objects and source assets untouched.'
 N.write(H/'material-blend.json',r);return {k:v for k,v in r.items() if k not in ['graph','source_node_map','shared_wrap_samples']}
