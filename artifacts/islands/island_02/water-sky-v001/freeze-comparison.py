"""Same-time comparison only, to separate capture changes from animated ripple phase."""
import json
def prepare(N,s,H,DEST):
 U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');rows={}
 for name,source in [('Old',s['material']),('New',s['candidate'])]:
  old=U.load_asset(source);parent=old.get_editor_property('parent');path=DEST+'/M_Frozen'+name;assert not U.EditorAssetLibrary.does_asset_exist(path);m=U.EditorAssetLibrary.duplicate_asset(parent.get_path_name(),path);sig,graph=W.graph_proof(N,m);times={n['node'] for n in graph['nodes'] if n['class']=='MaterialExpressionTime'};constant=E.create_material_expression(m,U.MaterialExpressionConstant);constant.set_editor_property('r',42);bindings=[]
  for n in graph['nodes']:
   for pin,src in zip(n['input_pin_names'],n['input_nodes_in_native_order']):
    if src in times:assert E.connect_material_expressions(constant,'',U.find_object(None,n['node']),pin);bindings.append([n['node'],pin,src])
  assert len(bindings)==7;errors=list(E.recompile_material(m));assert not errors;assert U.EditorAssetLibrary.save_loaded_asset(m,False);mi=U.EditorAssetLibrary.duplicate_asset(source,DEST+'/MI_Frozen'+name);assert mi;E.set_material_instance_parent(mi,m);E.update_material_instance(mi);assert U.EditorAssetLibrary.save_loaded_asset(mi,False);actual=U.find_object(None,m.get_path_name()+':'+s['cube_node']).get_editor_property('texture').get_path_name();wanted=s['cube'] if name=='Old' else json.loads((H/'reflection.json').read_text())['cube'];assert actual==wanted;sig,after=W.graph_proof(N,m);assert not any(src in times for n in after['nodes'] for src in n['input_nodes_in_native_order']);rows[name]=dict(material=mi.get_path_name(),parent=m.get_path_name(),signature=sig,graph=after,fixed_time_bindings=bindings,cube=actual,compile_errors=errors)
 # Both comparator graphs differ only in package names and the directly checked cube.
 a,b=rows['Old'],rows['New'];assert json.loads(json.dumps(a['graph']).replace(a['parent'],b['parent']))==b['graph'];N.write(H/'frozen-comparison.json',dict(result='SAME_TIME_CUBE_COMPARATORS_SAVED',seconds=42,materials=rows));return dict(result='SAME_TIME_CUBE_COMPARATORS_SAVED',seconds=42)
