import json
def run(N,s,H,DEST):
 U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');V=N.module('make_navigation_scene');cfg=json.loads((H/'config3.json').read_text());proof={};mapping={}
 s.setdefault('variants',{})['Pattern01']=s['candidates'].copy()
 for src,row in cfg['materials'].items():
  original=U.load_asset(row['parent']);assert W.graph_proof(N,original)[0]==row['signature'];name=original.get_name()+'_Pattern03';assert not U.EditorAssetLibrary.does_asset_exist(DEST+'/'+name);m=U.EditorAssetLibrary.duplicate_asset(row['parent'],DEST+'/'+name);assert m
  normal=E.create_material_expression(m,U.MaterialExpressionVertexNormalWS,-1800,2600);weight=E.create_material_expression(m,U.MaterialExpressionCustom,-1400,2600);weight.set_editor_property('output_type',U.CustomMaterialOutputType.CMOT_FLOAT1);weight.set_editor_property('description','Coherent submerged sand pocket weight');weight.set_editor_property('code',cfg['weight_code'])
  def add_inputs(n,rows):
   inputs=list(n.get_editor_property('inputs'))
   for item in rows:
    inp=U.CustomInput();inp.set_editor_property('input_name',U.Name(item['name']));inputs.append(inp)
   n.set_editor_property('inputs',inputs)
   for item in rows:
    source=weight if item['source']=='weight' else normal if item['source']=='normal' else U.find_object(None,m.get_path_name()+':'+item['source']);assert source;assert E.connect_material_expressions(source,item['output'],n,item['name'])
  add_inputs(weight,[dict(name='P',source=row['position'],output='XYZ'),dict(name='N',source='normal',output='')])
  for change in row['nodes']:
   n=U.find_object(None,m.get_path_name()+':'+change['node']);assert n.get_editor_property('code')==change['before'];add_inputs(n,change['inputs']);n.set_editor_property('code',change['after'])
  errors=list(E.recompile_material(m));assert not errors,errors;assert U.EditorAssetLibrary.save_loaded_asset(m,False);mi=U.EditorAssetLibrary.duplicate_asset(src,DEST+'/'+U.load_asset(src).get_name()+'_Pattern03');assert mi;E.set_material_instance_parent(mi,m);E.update_material_instance(mi);assert U.EditorAssetLibrary.save_loaded_asset(mi,False)
  sig,g=W.graph_proof(N,m);normalized=json.loads(json.dumps(g).replace(m.get_path_name(),row['parent']));normalized['nodes']=[n for n in normalized['nodes'] if n['node'].split(':')[-1] not in (normal.get_name(),weight.get_name())]
  for change in row['nodes']:
   n=next(n for n in normalized['nodes'] if n['node'].endswith(':'+change['node']));n['properties']['code']=change['before'];count=len(change['inputs'])
   for key in ('input_pin_names','input_nodes_in_native_order','input_source_outputs'):n[key]=n[key][:-count]
  V.C.equal(normalized,s['materials'][src]['graph'],'Only declared sand code and inputs differ');mapping[src]=mi.get_path_name();proof[src]=dict(material=mi.get_path_name(),parent=m.get_path_name(),signature=sig,graph=g,normal_node=normal.get_name(),weight_node=weight.get_name(),compile_errors=errors)
 s['variants']['Pattern03']=mapping;N.write(H/'prepared3.json',dict(materials=mapping,proof=proof,config=cfg));return dict(result='SHORE_PATTERN03_PREPARED_UNASSIGNED',materials=len(mapping))
