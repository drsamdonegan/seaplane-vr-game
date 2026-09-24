"""Unlit, unit-opacity views of the actual production water fields; diagnostic only."""
import json
DEST='/Game/SeaplaneVR/Islands/Island02/EntranceFields_V1Trial'
def run(N,H):
 U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');V=N.module('make_navigation_scene');old=json.loads((H/'inspection.json').read_text());assert not (H/'diagnostics.json').exists();assert not U.EditorAssetLibrary.does_asset_exist(DEST+'/M_EntranceFields01');assert W.graph_proof(N,U.load_asset(old['parent']))[0]==old['signature']
 mat=U.EditorAssetLibrary.duplicate_asset(old['parent'],DEST+'/M_EntranceFields01');assert mat;g=N.module('build_forest_floor_materials').Graph(mat);nodes={n.get_name():n for n in E.get_material_expressions(mat)}
 param=g.node('ScalarParameter',parameter_name=U.Name('EntranceDiagnosticMode'),default_value=0)
 field=g.custom('Entrance attribution fields; not a water candidate',(H/'fields.hlsl').read_text(),dict(Mode=param,D=nodes['MaterialExpressionCustom_3'],Raw=nodes['MaterialExpressionCustom_0'],UV=nodes['MaterialExpressionCustom_18'],Bed=nodes['MaterialExpressionTextureSample_1'],A=nodes['MaterialExpressionCustom_22'],Light=E.get_material_property_input_node(mat,U.MaterialProperty.MP_EMISSIVE_COLOR),Reflection=nodes['MaterialExpressionCustom_25']),3)
 mat.set_editor_property('shading_model',U.MaterialShadingModel.MSM_UNLIT);g.out(field,'EMISSIVE_COLOR');g.out(g.node('Constant',r=1),'OPACITY');g.out(g.node('Constant',r=1),'REFRACTION')
 errors=list(E.recompile_material(mat));assert not errors,errors;E.get_statistics(mat);assert U.EditorAssetLibrary.save_loaded_asset(mat,False);signature,graph=W.graph_proof(N,mat)
 oldnodes={n['node'].split(':')[-1]:n for n in old['graph']['nodes']};newnodes={n['node'].split(':')[-1]:n for n in graph['nodes']}
 for name,node in oldnodes.items():V.C.equal(newnodes[name],json.loads(json.dumps(node).replace(old['parent'],mat.get_path_name())),'Original field expression retained '+name)
 names=['WEIGHT','COLUMN','RAY','OPACITY','LIGHT','ATLAS','REFLECTION'];instances={}
 for i,name in enumerate(names):
  mi=U.EditorAssetLibrary.duplicate_asset(old['material'],DEST+'/MI_EntranceField_'+name);assert mi;E.set_material_instance_parent(mi,mat);E.set_material_instance_scalar_parameter_value(mi,'EntranceDiagnosticMode',float(i));assert E.get_material_instance_scalar_parameter_value(mi,'EntranceDiagnosticMode')==float(i);E.update_material_instance(mi);E.get_statistics(mi);assert U.EditorAssetLibrary.save_loaded_asset(mi,False);instances[name]=mi.get_path_name()
 paths=[mat.get_path_name()]+list(instances.values());files={}
 for path in paths:
  f=N.ROOT/'unreal/SeaplaneVR/Content'/(path.split('.')[0][6:]+'.uasset');files[f.relative_to(N.ROOT).as_posix()]=N.sha(f)
 r=dict(result='ENTRANCE_DIAGNOSTICS_SAVED',parent=mat.get_path_name(),signature=signature,graph=graph,instances=instances,packages=files,compile_errors=errors,production_accepted=False,scope='Original node expressions exact; unlit unit-opacity/no-refraction debug displays. World offset retained. Diagnostic only.')
 N.write(H/'diagnostics.json',r);return {k:v for k,v in r.items() if k not in ('graph','packages')}
