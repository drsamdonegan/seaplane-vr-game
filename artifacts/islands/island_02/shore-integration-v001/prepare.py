import json
def run(N,s,H,DEST):
 U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');V=N.module('make_navigation_scene');cfg=json.loads((H/'config.json').read_text());name=cfg['name'];assert name not in s['variants'];mapping={};proof={}
 for src,change in cfg['materials'].items():
  original=s['materials'][src];assert W.graph_proof(N,U.load_asset(original['parent']))[0]==original['signature'];parent=original['parent'];path=DEST+'/'+parent.split('.')[-1]+'_'+name;assert not U.EditorAssetLibrary.does_asset_exist(path);mat=U.EditorAssetLibrary.duplicate_asset(parent,path);assert mat;nodes={x.get_name():x for x in E.get_material_expressions(mat)}
  for patch in change['patches']:
   n=nodes[patch['node']];assert n.get_editor_property(patch['property'])==patch['before'];n.set_editor_property(patch['property'],patch['after'])
   if patch.get('inputs'):
    inputs=list(n.get_editor_property('inputs'))
    for row in patch['inputs']:
     i=U.CustomInput();i.set_editor_property('input_name',U.Name(row['name']));inputs.append(i)
    n.set_editor_property('inputs',inputs)
    for row in patch['inputs']:assert E.connect_material_expressions(nodes[row['source']],row.get('output',''),n,row['name'])
  errors=list(E.recompile_material(mat));assert not errors,errors;assert U.EditorAssetLibrary.save_loaded_asset(mat,False);sig,g=W.graph_proof(N,mat)
  normalized=json.loads(json.dumps(g).replace(mat.get_path_name(),parent));patches={p['node']:p for p in change['patches']};actual={x['node'].split(':')[-1]:x for x in normalized['nodes']}
  for row in original['graph']['nodes']:
   key=row['node'].split(':')[-1]
   if key not in patches:V.C.equal(actual[key],row,'Every unpatched node exact')
  for key in ('settings','outputs'):V.C.equal(normalized[key],original['graph'][key],'Material settings and output bindings exact')
  if original['instance']:
   target=DEST+'/'+src.split('.')[-1]+'_'+name;assert not U.EditorAssetLibrary.does_asset_exist(target);obj=U.EditorAssetLibrary.duplicate_asset(src,target);assert obj;E.set_material_instance_parent(obj,mat);E.update_material_instance(obj);assert U.EditorAssetLibrary.save_loaded_asset(obj,False)
  else:obj=mat
  mapping[src]=obj.get_path_name();proof[src]=dict(material=obj.get_path_name(),parent=mat.get_path_name(),signature=sig,graph=g,compile_errors=errors)
 s['variants'][name]=mapping;N.write(H/(name+'-prepared.json'),dict(materials=mapping,proof=proof,config=cfg));return dict(result='SHORE_INTEGRATION_PREPARED',variant=name,materials=mapping)
