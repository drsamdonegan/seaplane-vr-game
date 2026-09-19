"""Blend exact existing sand and limestone graphs on an isolated contact section."""
import json
def prepare(N,H,DEST):
 U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');G=N.module('build_forest_floor_materials').Graph;facts=json.loads((H/'inspection.json').read_text())['material_data'];name='M_BeachContactBlend01';asset=DEST+'/'+name
 assert not U.EditorAssetLibrary.does_asset_exist(asset)
 originals={k:U.load_asset(facts[k]['parent']) for k in ['0','1']}
 for k in ['0','1']:assert W.graph_proof(N,originals[k])[0]==facts[k]['signature']
 mat=U.EditorAssetLibrary.duplicate_asset(originals['0'].get_path_name(),asset);assert mat;before={n.get_name():n for n in E.get_material_expressions(mat)};copies={}
 for row in facts['1']['graph']['nodes']:
  src=U.find_object(None,row['node']);copies[row['node']]=E.duplicate_material_expression(mat,None,src);assert copies[row['node']]
 assert len(E.get_material_expressions(mat))==len(before)+len(copies)
 assert all(U.find_object(None,mat.get_path_name()+':'+name)==n for name,n in before.items())
 for row in facts['1']['graph']['nodes']:
  for pin,edge in zip(row['input_pin_names'],row['input_source_outputs']):
   if edge['node']:
    assert edge['status']=='NATIVE_HELPER_RETURN';assert E.connect_material_expressions(copies[edge['node']],edge['output'] or '',copies[row['node']],'' if pin=='None' else pin)
 g=G(mat);vc=g.node('VertexColor');mask=g.node('ComponentMask',r=True,g=False,b=False,a=False);g.link(vc,mask,'')
 def output(which,prop):
  row=facts[which]['graph']['outputs'][prop]
  if not row['node']:return None,''
  return (before[row['node'].split(':')[-1]] if which=='0' else copies[row['node']]),row['output'] or ''
 for prop in ['BASE_COLOR','ROUGHNESS','SPECULAR']:
  rock,rpin=output('0','MP_'+prop);sand,spin=output('1','MP_'+prop);assert rock and sand;g.out(g.lerp(sand,rock,mask,spin,rpin),prop)
 rock,rpin=output('0','MP_NORMAL');sand,spin=output('1','MP_NORMAL');world=g.node('Transform',transform_source_type=U.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_TANGENT,transform_type=U.MaterialVectorCoordTransform.TRANSFORM_WORLD);g.link(sand,world,'Input',spin)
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
 N.write(H/'material-blend.json',r);return {k:v for k,v in r.items() if k not in ['graph','source_node_map']}
