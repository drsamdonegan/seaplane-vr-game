import json
def run(N,s,H,DEST):
 U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');V=N.module('make_navigation_scene');cfg=json.loads((H/'config.json').read_text());mapping={};proof={}
 for src,row in cfg['materials'].items():
  original=U.load_asset(row['parent']);assert W.graph_proof(N,original)[0]==row['signature'];name=original.get_name()+'_'+cfg['name'];assert not U.EditorAssetLibrary.does_asset_exist(DEST+'/'+name)
  m=U.EditorAssetLibrary.duplicate_asset(row['parent'],DEST+'/'+name);assert m
  for change in row['nodes']:
   n=U.find_object(None,m.get_path_name()+':'+change['node']);assert n.get_editor_property('code')==change['before'];n.set_editor_property('code',change['after'])
  errors=list(E.recompile_material(m));assert not errors,errors;assert U.EditorAssetLibrary.save_loaded_asset(m,False)
  mi=U.EditorAssetLibrary.duplicate_asset(src,DEST+'/'+U.load_asset(src).get_name()+'_'+cfg['name']);E.set_material_instance_parent(mi,m);E.update_material_instance(mi);assert U.EditorAssetLibrary.save_loaded_asset(mi,False)
  sig,g=W.graph_proof(N,m);normal=json.loads(json.dumps(g).replace(m.get_path_name(),row['parent']))
  for change in row['nodes']:
   n=next(n for n in normal['nodes'] if n['node'].endswith(':'+change['node']));assert n['properties']['code']==change['after'];n['properties']['code']=change['before']
  V.C.equal(normal,s['materials'][src]['graph'],'Only declared sediment weight code changes; cliff branch and all connections exact')
  mapping[src]=mi.get_path_name();proof[src]=dict(material=mi.get_path_name(),parent=m.get_path_name(),signature=sig,graph=g,compile_errors=errors)
 s['candidates']=mapping;s.setdefault('variants',{})['Pattern03']=mapping
 N.write(H/'prepared3.json',dict(materials=mapping,proof=proof,config=cfg));return dict(result='SEDIMENT_MOSAIC_PREPARED_UNASSIGNED',materials=len(mapping),nodes_changed=2,compile_errors=[])
