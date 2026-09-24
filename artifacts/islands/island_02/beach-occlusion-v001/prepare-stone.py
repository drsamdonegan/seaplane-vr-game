"""Restrained lower-hemisphere shading for the dry stones; no new texture sample."""
def run(N,s,H,DEST):
 U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');V=N.module('make_navigation_scene');src=next(p for p in s['materials'] if '/M_BeachPebble03.' in p);row=s['materials'][src];assert W.graph_proof(N,U.load_asset(src))[0]==row['signature'];path=DEST+'/M_BeachPebble03_Contact01';assert not U.EditorAssetLibrary.does_asset_exist(path);m=U.EditorAssetLibrary.duplicate_asset(src,path);assert m
 normal=E.create_material_expression(m,U.MaterialExpressionVertexNormalWS,-800,2400);factor=E.create_material_expression(m,U.MaterialExpressionCustom,-500,2400);factor.set_editor_property('output_type',U.CustomMaterialOutputType.CMOT_FLOAT1);factor.set_editor_property('code','return lerp(.65,1.0,smoothstep(-.25,.6,N.z));');factor.set_editor_property('description','Restrained ground-facing diffuse attenuation; upper stone faces unchanged');pin=U.CustomInput();pin.set_editor_property('input_name',U.Name('N'));factor.set_editor_property('inputs',[pin]);assert E.connect_material_expressions(normal,'',factor,'N')
 old=E.get_material_property_input_node(m,U.MaterialProperty.MP_BASE_COLOR);port=E.get_material_property_input_node_output_name(m,U.MaterialProperty.MP_BASE_COLOR);mult=E.create_material_expression(m,U.MaterialExpressionMultiply,-200,2400);assert E.connect_material_expressions(old,port,mult,'A');assert E.connect_material_expressions(factor,'',mult,'B');assert E.connect_material_property(mult,'',U.MaterialProperty.MP_BASE_COLOR)
 errors=list(E.recompile_material(m));assert not errors,errors;assert U.EditorAssetLibrary.save_loaded_asset(m,False);sig,g=W.graph_proof(N,m)
 import json
 norm=json.loads(json.dumps(g).replace(m.get_path_name(),src));nodes={n['node']:n for n in norm['nodes']}
 for n in row['graph']['nodes']:V.C.equal(nodes[n['node']],n,'Original pebble nodes exact')
 V.C.equal(norm['settings'],row['graph']['settings'],'Original pebble settings exact')
 for prop,value in row['graph']['outputs'].items():
  if prop!='MP_BASE_COLOR':V.C.equal(norm['outputs'][prop],value,'Original pebble outputs exact')
 s['stone_material']=m.get_path_name();r=dict(result='STONE_CONTACT_SHADING_PREPARED',material=m.get_path_name(),source=src,signature=sig,graph=g,compile_errors=errors,scope='Artistic .65..1 lower-hemisphere diffuse response; not additional physical AO bake. Upper faces, normal, roughness, texture grain, random tone and geometry unchanged.');N.write(H/'stone-prepared.json',r);return {k:v for k,v in r.items() if k!='graph'}
