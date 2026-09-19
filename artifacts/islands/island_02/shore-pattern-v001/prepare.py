import json
def run(N,s,H,DEST):
 U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');V=N.module('make_navigation_scene');cfg=json.loads((H/'config.json').read_text());proof={};mapping={}
 for src,row in cfg['materials'].items():
  original=U.load_asset(row['parent']);assert W.graph_proof(N,original)[0]==row['signature'];name=original.get_name()+'_Pattern01';assert not U.EditorAssetLibrary.does_asset_exist(DEST+'/'+name);m=U.EditorAssetLibrary.duplicate_asset(row['parent'],DEST+'/'+name);assert m;normal=E.create_material_expression(m,U.MaterialExpressionVertexNormalWS,-1400,2400)
  for change in row['nodes']:
   n=U.find_object(None,m.get_path_name()+':'+change['node']);assert n.get_editor_property('code')==change['before'];inputs=list(n.get_editor_property('inputs'));inp=U.CustomInput();inp.set_editor_property('input_name',U.Name('N'));inputs.append(inp);n.set_editor_property('inputs',inputs);assert E.connect_material_expressions(normal,'',n,'N');n.set_editor_property('code',change['after'])
  errors=list(E.recompile_material(m));assert not errors,errors;assert U.EditorAssetLibrary.save_loaded_asset(m,False);mi=U.EditorAssetLibrary.duplicate_asset(src,DEST+'/'+U.load_asset(src).get_name()+'_Pattern01');assert mi;E.set_material_instance_parent(mi,m);E.update_material_instance(mi);assert U.EditorAssetLibrary.save_loaded_asset(mi,False)
  sig,g=W.graph_proof(N,m);normalized=json.loads(json.dumps(g).replace(m.get_path_name(),row['parent']));normalized['nodes']=[n for n in normalized['nodes'] if n['node']!=row['parent']+':'+normal.get_name()]
  for change in row['nodes']:
   n=next(n for n in normalized['nodes'] if n['node'].endswith(':'+change['node']));n['properties']['code']=change['before'];assert n['input_pin_names'].pop()=='N';n['input_nodes_in_native_order'].pop();n['input_source_outputs'].pop()
  V.C.equal(normalized,s['materials'][src]['graph'],'Only declared bed mask code and vertex-normal inputs differ');mapping[src]=mi.get_path_name();proof[src]=dict(material=mi.get_path_name(),parent=m.get_path_name(),signature=sig,graph=g,normal_node=normal.get_name(),compile_errors=errors)
 s['candidates']=mapping;N.write(H/'prepared.json',dict(materials=mapping,proof=proof,config=cfg));return dict(result='SHORE_PATTERN_PREPARED_UNASSIGNED',materials=len(mapping))
