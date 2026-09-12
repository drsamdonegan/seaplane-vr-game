"""Revise the inspected water colour and absorption without rebuilding its effects."""
import unreal as U
E=U.MaterialEditingLibrary
COLOUR='Depth colour with underwater path absorption'
ALPHA='Clear shallow transmission with restrained grazing opacity'


def customs(mat):
    return [n for n in E.get_material_expressions(mat) if isinstance(n,U.MaterialExpressionCustom)]


def inspect(p,S,F):
    mi=U.load_asset(p['source']);mat=mi.get_editor_property('parent')
    S.require(mat.get_path_name()==p['parent'],'Inspected current froth parent')
    seen=[dict(name=n.get_name(),description=n.get_editor_property('description'),code=n.get_editor_property('code')) for n in customs(mat)]
    S.require(seen==p['inspected_custom_expressions'],'Exact inspected source water expressions')
    return dict(custom=seen,scalars={str(n):float(E.get_material_instance_scalar_parameter_value(mi,n)) for n in E.get_scalar_parameter_names(mi)})


def colour_code(cfg):
    vector=lambda key:'float3('+','.join(str(v) for v in cfg[key])+')'
    return f"float shore=smoothstep({cfg['shore_depth_cm'][0]},{cfg['shore_depth_cm'][1]},D.x);float deep=smoothstep({cfg['deep_depth_cm'][0]},{cfg['deep_depth_cm'][1]},D.x);float path=1-exp(-D.y/{cfg['optical_colour_distance_cm']});float3 local=lerp(lerp({vector('clear_colour')},{vector('teal_colour')},shore),{vector('deep_colour')},deep);return lerp(local,{vector('deep_colour')},path);"


def alpha_code(cfg):
    return f"float absorption=1-exp(-D.y/{cfg['absorption_distance_cm']});float opacity=0.075+0.875*absorption;opacity=lerp(opacity,min(opacity+0.12,0.98),F);return saturate(opacity)*smoothstep(0,12,D.x);"


def refine(p,S,F):
    mat=U.load_asset(p['destination']+'/M_ShallowWater');changed=[]
    old=p['refinement']['previous_settings'];new=p['settings']
    for description,code_fn in [(COLOUR,colour_code),(ALPHA,alpha_code)]:
        matches=[n for n in customs(mat) if n.get_editor_property('description')==description]
        S.require(len(matches)==2 and all(n.get_editor_property('code')==code_fn(old) for n in matches),'Exact reviewed optical preview')
        for n in matches:n.set_editor_property('code',code_fn(new))
        changed.append(dict(description=description,before=code_fn(old),after=code_fn(new)))
    errors=E.recompile_material(mat);S.require(errors is not None and not list(errors),'Compile refined deep transition')
    S.require(U.EditorAssetLibrary.save_loaded_asset(mat,False),'Save refined optical parent')
    return dict(changes=changed,compile_errors=list(errors))


def main(p,S,F):
    before=inspect(p,S,F);dest=p['destination']
    S.require(not U.EditorAssetLibrary.list_assets(dest,True,False),'Fresh optical material destination')
    mat=U.EditorAssetLibrary.duplicate_asset(p['parent'],dest+'/M_ShallowWater');S.require(mat,'Copy selected water graph')
    outputs={k:E.get_material_property_input_node(mat,getattr(U.MaterialProperty,'MP_'+k)) for k in ['BASE_COLOR','NORMAL','OPACITY','ROUGHNESS','REFRACTION','WORLD_POSITION_OFFSET']}
    nodes=customs(mat);old={n.get_name():n.get_editor_property('code') for n in nodes};changed=[]
    for description,code in [(COLOUR,colour_code(p['settings'])),(ALPHA,alpha_code(p['settings']))]:
        matches=[n for n in nodes if n.get_editor_property('description')==description]
        S.require(len(matches)==2,'Two inspected optical expressions, including retained prior graph')
        for n in matches:n.set_editor_property('code',code);changed.append(dict(name=n.get_name(),description=description,before=old[n.get_name()],after=code))
    errors=E.recompile_material(mat);S.require(errors is not None and not list(errors),'Compile optical water revision: '+str(errors))
    S.require(all(E.get_material_property_input_node(mat,getattr(U.MaterialProperty,'MP_'+k))==v for k,v in outputs.items()),'All output connections preserved')
    S.require(all(n.get_editor_property('code')==old[n.get_name()] for n in nodes if n.get_editor_property('description') not in [COLOUR,ALPHA]),'Froth, normal, refraction and depth expressions unchanged')
    S.require(U.EditorAssetLibrary.save_loaded_asset(mat,False),'Save optical parent')
    mi=U.EditorAssetLibrary.duplicate_asset(p['source'],dest+'/MI_ShallowWater');S.require(mi,'Copy current water instance');E.set_material_instance_parent(mi,mat);E.update_material_instance(mi)
    scalars={str(n):float(E.get_material_instance_scalar_parameter_value(mi,n)) for n in E.get_scalar_parameter_names(mi)}
    S.require(scalars==before['scalars'],'Current water scalar parameters preserved');S.require(U.EditorAssetLibrary.save_loaded_asset(mi,False),'Save optical instance')
    stats=E.get_statistics(mat)
    return dict(material=mi.get_path_name(),changes=changed,compile_errors=list(errors),settings=p['settings'],statistics={k:int(stats.get_editor_property(k)) for k in ['num_pixel_shader_instructions','num_samplers']},scope='Only optical colour and absorption expressions change. Output links, waves, froth, surface normal, refraction, roughness and current instance scalars preserved; all scene geometry and underwater dressing unchanged.')
