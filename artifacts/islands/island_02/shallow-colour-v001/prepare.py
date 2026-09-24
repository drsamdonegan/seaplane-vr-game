"""Copied palette variants change explicit colour literals, never overwrite production."""
import json
DEST='/Game/SeaplaneVR/Islands/Island02/ShallowColour_V1Trial'
def run(N,H,name):
 U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');V=N.module('make_navigation_scene');cfg=json.loads((H/'variants.json').read_text(encoding='utf-8'))[name];source=cfg.get('_inspection','inspection.json');old=json.loads((H/source).read_text(encoding='utf-8'));cfg={k:v for k,v in cfg.items() if not k.startswith('_')}
 assert not (H/(name+'.json')).exists();assert not U.EditorAssetLibrary.does_asset_exist(DEST+'/M_'+name)
 original=U.load_asset(old['parent']);assert W.graph_proof(N,original)[0]==old['signature']
 mat=U.EditorAssetLibrary.duplicate_asset(old['parent'],DEST+'/M_'+name);assert mat
 nodes={n.get_name():n for n in E.get_material_expressions(mat)}
 expected=json.loads(json.dumps(old['graph']).replace(old['parent'],mat.get_path_name()))
 for node,code in cfg.items():
  nodes[node].set_editor_property('code',code)
  next(n for n in expected['nodes'] if n['node'].endswith(':'+node))['properties']['code']=code
 sig,graph=W.graph_proof(N,mat);V.C.equal(graph,expected,'Only declared custom code variants')
 def textures(m):return {n.get_name():n.get_editor_property('texture').get_path_name() if n.get_editor_property('texture') else None for n in E.get_material_expressions(m) if isinstance(n,(U.MaterialExpressionTextureObject,U.MaterialExpressionTextureSample))}
 before=textures(original);after=textures(mat);V.C.equal(before,after,'Every texture object/sample binding exact')
 errors=list(E.recompile_material(mat));assert not errors,errors;assert U.EditorAssetLibrary.save_loaded_asset(mat,False)
 mi=U.EditorAssetLibrary.duplicate_asset(old['material'],DEST+'/MI_'+name);assert mi;E.set_material_instance_parent(mi,mat);E.update_material_instance(mi);assert U.EditorAssetLibrary.save_loaded_asset(mi,False)
 stats=E.get_statistics(mi);statistics={k:int(stats.get_editor_property(k)) for k in ('num_pixel_shader_instructions','num_vertex_shader_instructions','num_samplers')}
 files={}
 for asset in (mat,mi):
  path=asset.get_path_name();f=N.ROOT/'unreal/SeaplaneVR/Content'/(path.split('.')[0][6:]+'.uasset');files[f.relative_to(N.ROOT).as_posix()]=N.sha(f)
 r=dict(result='SHALLOW_COLOUR_VARIANT_SAVED',name=name,parent=mat.get_path_name(),material=mi.get_path_name(),signature=sig,graph=graph,packages=files,statistics=statistics,compile_errors=errors,texture_bindings=after,source_inspection=source,production_accepted=False)
 N.write(H/(name+'.json'),r);return {k:v for k,v in r.items() if k not in ('graph','packages','texture_bindings')}
