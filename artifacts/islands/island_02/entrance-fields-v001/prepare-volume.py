"""Versioned radiance-only trial, distinct from prior transparency/refraction studies."""
import json
DEST='/Game/SeaplaneVR/Islands/Island02/EntranceFields_V1Trial'
def run(N,H,recover=False):
 U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');V=N.module('make_navigation_scene');old=json.loads((H/'inspection.json').read_text());assert not (H/'volume-candidate.json').exists();assert U.EditorAssetLibrary.does_asset_exist(DEST+'/M_EntranceVolume01')==recover;assert W.graph_proof(N,U.load_asset(old['parent']))[0]==old['signature']
 mat=U.load_asset(DEST+'/M_EntranceVolume01') if recover else U.EditorAssetLibrary.duplicate_asset(old['parent'],DEST+'/M_EntranceVolume01');assert mat;g=N.module('build_forest_floor_materials').Graph(mat);nodes={n.get_name():n for n in E.get_material_expressions(mat)}
 if recover:
  candidates=[x for x in E.get_material_expressions(mat) if isinstance(x,U.MaterialExpressionCustom) and x.get_editor_property('description')=='Measured refracted entrance depth for volume radiance only'];assert len(candidates)==1;depth=candidates[0];depth.set_editor_property('code',(H/'volume-path.hlsl').read_text())
 else:
  depth=g.custom('Measured refracted entrance depth for volume radiance only',(H/'volume-path.hlsl').read_text(),dict(Old=nodes['MaterialExpressionCustom_19'],UV=nodes['MaterialExpressionCustom_18'],Bed=nodes['MaterialExpressionTextureSample_1'],BedTex=nodes['MaterialExpressionTextureObject_3'],Eye=nodes['MaterialExpressionCameraPositionWS_2'],P=nodes['MaterialExpressionWorldPosition_5']),2)
 expected=json.loads(json.dumps(old['graph']).replace(old['parent'],mat.get_path_name()))
 for name in ('MaterialExpressionCustom_13','MaterialExpressionCustom_20'):
  g.link(depth,nodes[name],'D');row=next(n for n in expected['nodes'] if n['node'].endswith(':'+name));i=row['input_pin_names'].index('D');row['input_nodes_in_native_order'][i]=depth.get_path_name();row['input_source_outputs'][i]['node']=depth.get_path_name()
 sig,graph=W.graph_proof(N,mat);known={n['node'] for n in expected['nodes']};expected['nodes'] += [n for n in graph['nodes'] if n['node'] not in known];expected['nodes'].sort(key=lambda n:n['node']);V.C.equal(graph,expected,'Only two volume-colour depth inputs plus one new depth expression')
 errors=list(E.recompile_material(mat));assert not errors,errors;assert U.EditorAssetLibrary.save_loaded_asset(mat,False)
 mi=U.EditorAssetLibrary.duplicate_asset(old['material'],DEST+'/MI_EntranceVolume01');assert mi;E.set_material_instance_parent(mi,mat);E.update_material_instance(mi);assert U.EditorAssetLibrary.save_loaded_asset(mi,False);stats=E.get_statistics(mi)
 statistics={k:int(stats.get_editor_property(k)) for k in ('num_pixel_shader_instructions','num_vertex_shader_instructions','num_samplers')};assert statistics['num_samplers']<=16
 files={}
 for path in (mat.get_path_name(),mi.get_path_name()):
  f=N.ROOT/'unreal/SeaplaneVR/Content'/(path.split('.')[0][6:]+'.uasset');files[f.relative_to(N.ROOT).as_posix()]=N.sha(f)
 r=dict(result='ENTRANCE_VOLUME_CANDIDATE_SAVED',parent=mat.get_path_name(),material=mi.get_path_name(),signature=sig,graph=graph,packages=files,statistics=statistics,compile_errors=errors,production_accepted=False,scope='Refracted bathymetric path supplies two volume-colour inputs only in the deep entrance. Existing opacity/refraction/physical waves/geometry/reflection equations exact. Height-field approximation, not a new physical water model.')
 N.write(H/'volume-candidate.json',r);return {k:v for k,v in r.items() if k not in ('graph','packages')}
