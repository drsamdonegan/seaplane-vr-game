"""Soften excessive close water highlights while preserving the selected wave graph."""
import unreal as U
E=U.MaterialEditingLibrary

def refine(p,S,F):
    mat=U.load_asset(p['destination']+'/M_ShallowWater');node=E.get_material_property_input_node(mat,U.MaterialProperty.MP_ROUGHNESS);before=node.get_editor_property('code')
    S.require(before==p['refinement']['before'],'Exact temporary roughness comparison');node.set_editor_property('code',p['refinement']['after'])
    errors=E.recompile_material(mat);S.require(errors is not None and not list(errors),'Compile temporary roughness comparison');S.require(U.EditorAssetLibrary.save_loaded_asset(mat,False),'Save isolated trial material')
    return dict(before=before,after=p['refinement']['after'],compile_errors=list(errors))

def inspect(p,S,F):
    S.require(len(p['targets'])==1 and p['targets'][0]['component']==p['component'],'Selected single water surface')
    mi=U.load_asset(p['source']);mat=mi.get_editor_property('parent');S.require(mat.get_path_name()==p['parent'],'Selected optical water parent')
    node=E.get_material_property_input_node(mat,U.MaterialProperty.MP_ROUGHNESS)
    S.require(isinstance(node,U.MaterialExpressionCustom) and node.get_editor_property('description')=='Water and foam roughness','Inspected roughness output')
    code=node.get_editor_property('code');S.require(code==p['original_code'],'Exact original water and foam roughness')
    stats=E.get_statistics(mat)
    return dict(material=mi.get_path_name(),parent=mat.get_path_name(),roughness_node=node.get_name(),code=code,statistics={k:int(stats.get_editor_property(k)) for k in ['num_pixel_shader_instructions','num_samplers']},scalars={str(n):float(E.get_material_instance_scalar_parameter_value(mi,n)) for n in E.get_scalar_parameter_names(mi)})

def main(p,S,F):
    before=inspect(p,S,F);S.require(not U.EditorAssetLibrary.list_assets(p['destination'],True,False),'Fresh highlight material destination')
    mat=U.EditorAssetLibrary.duplicate_asset(p['parent'],p['destination']+'/M_ShallowWater');S.require(mat,'Copy selected water graph')
    unchanged={k:E.get_material_property_input_node(mat,getattr(U.MaterialProperty,'MP_'+k)) for k in ['BASE_COLOR','NORMAL','OPACITY','REFRACTION','WORLD_POSITION_OFFSET']}
    rough=E.get_material_property_input_node(mat,U.MaterialProperty.MP_ROUGHNESS);rough.set_editor_property('code',p['candidate_code'])
    errors=E.recompile_material(mat);S.require(errors is not None and not list(errors),'Compile water highlight response')
    S.require(all(E.get_material_property_input_node(mat,getattr(U.MaterialProperty,'MP_'+k))==n for k,n in unchanged.items()),'Other water outputs preserved')
    S.require(U.EditorAssetLibrary.save_loaded_asset(mat,False),'Save water highlight parent')
    mi=U.EditorAssetLibrary.duplicate_asset(p['source'],p['destination']+'/MI_ShallowWater');S.require(mi,'Copy reduced-ripple instance');E.set_material_instance_parent(mi,mat);E.update_material_instance(mi)
    after={str(n):float(E.get_material_instance_scalar_parameter_value(mi,n)) for n in E.get_scalar_parameter_names(mi)};S.require(before['scalars']==after,'Preserve all water scalar values');S.require(U.EditorAssetLibrary.save_loaded_asset(mi,False),'Save highlight instance')
    stats=E.get_statistics(mat);statistics={k:int(stats.get_editor_property(k)) for k in ['num_pixel_shader_instructions','num_samplers']};S.require(statistics==before['statistics'],'Unchanged native shader instruction and sampler counts')
    result=dict(material=mi.get_path_name(),before=before,statistics=statistics,candidate_code=p['candidate_code'],compile_errors=list(errors),unchanged_outputs={k:n.get_name() if n else None for k,n in unchanged.items()},scope='Only water roughness constant changes; foam roughness, reduced-ripple parameters, optical colours, refraction and physical displacement preserved.')
    if p.get('refinement'):result['refinement']=refine(p,S,F)
    return result
