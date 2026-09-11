"""Select UE5.8's built-in PCF branch for this translucent water material only.

ForwardShadowingCommon.ush defaults FILTER_DIRECTIONAL_LIGHT_SHADOWING to zero.
Material custom defines precede its inclusion by BasePassPixelShader.usf. No engine
shader, global renderer setting, optical parameter or displacement is modified.
"""
import unreal as U
E=U.MaterialEditingLibrary

def inspect(p,S,F):
    S.require(len(p['targets'])==1 and p['targets'][0]['component']==p['component'],'Exact current water component')
    mi=U.load_asset(p['source']);mat=mi.get_editor_property('parent')
    S.require(mat.get_path_name()==p['parent'],'Current saved foam parent')
    node=E.get_material_property_input_node(mat,U.MaterialProperty.MP_ROUGHNESS)
    S.require(isinstance(node,U.MaterialExpressionCustom) and node.get_editor_property('description')=='Water and foam roughness','Inspected reachable custom expression')
    S.require(not list(node.get_editor_property('additional_defines')),'No existing defines to replace')
    return dict(parent=mat.get_path_name(),roughness_code=node.get_editor_property('code'),lighting_mode=str(mat.get_editor_property('translucency_lighting_mode')),scalars={str(n):float(E.get_material_instance_scalar_parameter_value(mi,n)) for n in E.get_scalar_parameter_names(mi)})

def main(p,S,F):
    before=inspect(p,S,F);dest=p['destination']
    S.require(not U.EditorAssetLibrary.list_assets(dest,True,False),'Fresh isolated material')
    mat=U.EditorAssetLibrary.duplicate_asset(p['parent'],dest+'/M_ShallowWater');S.require(mat,'Copy saved water parent')
    node=E.get_material_property_input_node(mat,U.MaterialProperty.MP_ROUGHNESS)
    define=U.CustomDefine();define.set_editor_property('define_name','FILTER_DIRECTIONAL_LIGHT_SHADOWING');define.set_editor_property('define_value','1')
    node.set_editor_property('additional_defines',[define])
    S.require(node.get_editor_property('code')==before['roughness_code'],'No roughness code change')
    errors=E.recompile_material(mat);S.require(errors is not None and not list(errors),'Compile filtered water: '+str(errors))
    S.require(U.EditorAssetLibrary.save_loaded_asset(mat,False),'Save isolated filtered parent')
    mi=U.EditorAssetLibrary.duplicate_asset(p['source'],dest+'/MI_ShallowWater');S.require(mi,'Copy saved water instance')
    E.set_material_instance_parent(mi,mat);E.update_material_instance(mi)
    after={str(n):float(E.get_material_instance_scalar_parameter_value(mi,n)) for n in E.get_scalar_parameter_names(mi)}
    S.require(after==before['scalars'],'Exact existing water scalars')
    S.require(U.EditorAssetLibrary.save_loaded_asset(mi,False),'Save filtered instance')
    stats=E.get_statistics(mat)
    return dict(before=before,define=dict(name='FILTER_DIRECTIONAL_LIGHT_SHADOWING',value='1'),compile_errors=list(errors),statistics={k:int(stats.get_editor_property(k)) for k in ['num_pixel_shader_instructions','num_samplers']})
