"""Inspect the current shallow water's shaded optical response."""
import unreal as U
E=U.MaterialEditingLibrary


def inspect(p,S,F):
    S.require(len(p['targets'])==1 and p['targets'][0]['component']==p['component'],'Current single water surface')
    mi=U.load_asset(p['input_material']);mat=mi.get_editor_property('parent')
    S.require(mat.get_path_name()==p['parent'],'Current saved ripple parent')
    nodes=list(E.get_material_expressions(mat));emissive=E.get_material_property_input_node(mat,U.MaterialProperty.MP_EMISSIVE_COLOR)
    return dict(parent=mat.get_path_name(),emissive=emissive.get_name() if emissive else None,
                customs=[dict(name=n.get_name(),description=n.get_editor_property('description'),code=n.get_editor_property('code')) for n in nodes if isinstance(n,U.MaterialExpressionCustom)],
                outputs={k:(n.get_name() if n else None) for k in ['BASE_COLOR','NORMAL','OPACITY','EMISSIVE_COLOR','REFRACTION','WORLD_POSITION_OFFSET'] for n in [E.get_material_property_input_node(mat,getattr(U.MaterialProperty,'MP_'+k))]},
                scalars={str(k):float(E.get_material_instance_scalar_parameter_value(mi,k)) for k in E.get_scalar_parameter_names(mi)})


def scattering_code(cfg):
    colour='float3('+','.join(str(v) for v in cfg['colour'])+')'
    a,b,c,d=cfg['depth_window_cm']
    path=f'1-exp(-D.y/{cfg["path_cm"]})'
    if cfg.get('return_path_cm'):path=f'({path})*exp(-D.y/{cfg["return_path_cm"]})'
    return f'float depth=smoothstep({a},{b},D.x)*(1-smoothstep({c},{d},D.x));float path={path};return {colour}*{cfg["gain"]}*depth*path*(1-saturate(F));'


def refine(p,S,F):
    mat=U.load_asset(p['destination']+'/M_ShallowWater')
    nodes=[n for n in E.get_material_expressions(mat) if isinstance(n,U.MaterialExpressionCustom) and n.get_editor_property('description')=='Shallow ambient optical scattering']
    S.require(len(nodes)==1 and nodes[0].get_editor_property('code')==scattering_code(p['refinement']['previous_settings']),'Exact prior scattering preview')
    before=nodes[0].get_editor_property('code');nodes[0].set_editor_property('code',scattering_code(p['settings']))
    errors=E.recompile_material(mat);S.require(errors is not None and not list(errors),'Compile attenuated scattering')
    S.require(U.EditorAssetLibrary.save_loaded_asset(mat,False),'Save attenuated parent')
    return dict(before=before,after=scattering_code(p['settings']),compile_errors=list(errors))


def main(p,S,F):
    before=inspect(p,S,F);S.require(before['emissive'] is None,'No ambient optical contribution to replace')
    S.require(not U.EditorAssetLibrary.list_assets(p['destination'],True,False),'Fresh optical scattering comparison')
    mat=U.EditorAssetLibrary.duplicate_asset(p['parent'],p['destination']+'/M_ShallowWater');S.require(mat,'Copy current optical graph')
    outputs={k:E.get_material_property_input_node(mat,getattr(U.MaterialProperty,'MP_'+k)) for k in before['outputs'] if k!='EMISSIVE_COLOR'}
    nodes={n.get_name():n for n in E.get_material_expressions(mat)}
    depth=nodes['MaterialExpressionCustom_3'];foam=nodes['MaterialExpressionCustom_6']
    S.require(depth.get_editor_property('description')=='Vertical depth and underwater ray length' and foam.get_editor_property('description')=='Broken shallow shoreline froth','Inspected depth and froth nodes')
    g=F.module('_water_scatter_graph','build_forest_floor_materials.py').Graph(mat)
    node=g.custom('Shallow ambient optical scattering',scattering_code(p['settings']),dict(D=depth,F=foam),3);g.out(node,'EMISSIVE_COLOR')
    errors=E.recompile_material(mat);S.require(errors is not None and not list(errors),'Compile ambient water: '+str(errors))
    S.require(all(E.get_material_property_input_node(mat,getattr(U.MaterialProperty,'MP_'+k))==v for k,v in outputs.items()),'All existing water outputs preserved')
    S.require(U.EditorAssetLibrary.save_loaded_asset(mat,False),'Save isolated ambient parent')
    mi=U.EditorAssetLibrary.duplicate_asset(p['input_material'],p['destination']+'/MI_ShallowWater');S.require(mi,'Copy current water instance')
    E.set_material_instance_parent(mi,mat);E.update_material_instance(mi)
    scalars={str(k):float(E.get_material_instance_scalar_parameter_value(mi,k)) for k in E.get_scalar_parameter_names(mi)}
    S.require(scalars==before['scalars'],'Existing water parameters preserved');S.require(U.EditorAssetLibrary.save_loaded_asset(mi,False),'Save ambient instance')
    stats=E.get_statistics(mat)
    return dict(before=before,code=scattering_code(p['settings']),settings=p['settings'],compile_errors=list(errors),statistics={k:int(stats.get_editor_property(k)) for k in ['num_pixel_shader_instructions','num_samplers']},scope='Approximate shallow ambient in-scattering, depth and path attenuated. Cast shadows remain active. All original optical and physical outputs, geometry and light settings unchanged.')
