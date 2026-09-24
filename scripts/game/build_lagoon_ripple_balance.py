"""Balance the legacy normals and shorten crossing wavelets in sheltered water."""
import unreal as U
E=U.MaterialEditingLibrary

def inspect(p,S,F):
    W=F.module('_ripple_balance_source','build_water_wavelets_finish.py');r=W.inspect(p,S,F)
    mat=U.load_asset(p['parent']);nodes=E.get_material_expressions(mat)
    n=[n for n in nodes if isinstance(n,U.MaterialExpressionCustom) and n.get_editor_property('description')=='Crossing sheltered wavelets']
    S.require(len(n)==1 and n[0].get_editor_property('code')==W.wave_code(p['previous_settings']),'Exact saved wavelet layer')
    outer=E.get_material_property_input_node(mat,U.MaterialProperty.MP_NORMAL)
    S.require(outer.get_editor_property('description')=='Gentle waves arriving at the shore' and n[0] in E.get_inputs_for_material_expression(mat,outer),'Wavelet layer feeds current shore waves')
    r['wavelet_code']=n[0].get_editor_property('code');r['outer_shore_code']=outer.get_editor_property('code')
    return r

def main(p,S,F):
    before=inspect(p,S,F);W=F.module('_ripple_balance_build','build_water_wavelets_finish.py');dest=p['destination']
    S.require(not U.EditorAssetLibrary.list_assets(dest,True,False),'Fresh water material comparison')
    mat=U.EditorAssetLibrary.duplicate_asset(p['parent'],dest+'/M_ShallowWater');S.require(mat,'Duplicate current water parent')
    n=next(n for n in E.get_material_expressions(mat) if isinstance(n,U.MaterialExpressionCustom) and n.get_editor_property('description')=='Crossing sheltered wavelets')
    props=['BASE_COLOR','NORMAL','OPACITY','ROUGHNESS','SPECULAR','EMISSIVE_COLOR','REFRACTION','WORLD_POSITION_OFFSET']
    outputs={k:E.get_material_property_input_node(mat,getattr(U.MaterialProperty,'MP_'+k)) for k in props}
    all_custom={q.get_name():q.get_editor_property('code') for q in E.get_material_expressions(mat) if isinstance(q,U.MaterialExpressionCustom)}
    code=W.wave_code(p['settings']);n.set_editor_property('code',code)
    errors=E.recompile_material(mat);S.require(errors is not None and not list(errors),'Compile revised normal balance')
    S.require(all(E.get_material_property_input_node(mat,getattr(U.MaterialProperty,'MP_'+k))==v for k,v in outputs.items()),'All output connections preserved')
    expected=dict(all_custom);expected[n.get_name()]=code
    S.require({q.get_name():q.get_editor_property('code') for q in E.get_material_expressions(mat) if isinstance(q,U.MaterialExpressionCustom)}==expected,'Only one normal expression changed')
    S.require(U.EditorAssetLibrary.save_loaded_asset(mat,False),'Save revised parent')
    mi=U.EditorAssetLibrary.duplicate_asset(p['input_material'],dest+'/MI_ShallowWater');S.require(mi,'Duplicate current instance')
    E.set_material_instance_parent(mi,mat);E.update_material_instance(mi)
    S.require({str(q):float(E.get_material_instance_scalar_parameter_value(mi,q)) for q in E.get_scalar_parameter_names(mi)}==before['scalars'],'Every water scalar preserved')
    S.require(U.EditorAssetLibrary.save_loaded_asset(mi,False),'Save revised instance')
    return dict(previous_code=before['wavelet_code'],code=code,compile_errors=list(errors),scope='One existing normal weight; irregular wave packets, gentle shore waves, foam, optics, physical displacement and all world geometry preserved.')

def refine(p,S,F):
    W=F.module('_ripple_balance_refine','build_water_wavelets_finish.py');mat=U.load_asset(p['destination']+'/M_ShallowWater')
    n=next(n for n in E.get_material_expressions(mat) if isinstance(n,U.MaterialExpressionCustom) and n.get_editor_property('description')=='Crossing sheltered wavelets')
    before=n.get_editor_property('code');S.require(before==W.wave_code(p['refinement']['previous_settings']),'Exact rejected preview before refinement')
    n.set_editor_property('code',W.wave_code(p['settings']));errors=E.recompile_material(mat)
    S.require(errors is not None and not list(errors),'Compile shorter crossing wavelets');S.require(U.EditorAssetLibrary.save_loaded_asset(mat,False),'Save refined parent')
    return dict(previous_code=before,code=W.wave_code(p['settings']),compile_errors=list(errors))
