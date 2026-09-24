"""Sheltered patches in the existing animated ripple field; preserve wave physics."""
import unreal as U
E = U.MaterialEditingLibrary


def inspect(p, S, F):
    S.require(len(p['targets']) == 1 and p['targets'][0]['component'] == p['component'], 'Single inspected water component')
    mi = U.load_asset(p['input_material'])
    mat = mi.get_editor_property('parent')
    S.require(mat.get_path_name() == p['parent'], 'Saved optical water parent')
    n = E.get_material_property_input_node(mat, U.MaterialProperty.MP_NORMAL)
    S.require(isinstance(n, U.MaterialExpressionCustom) and n.get_editor_property('description') == 'Sheltered small surface ripples', 'Current ripple output')
    S.require(n.get_editor_property('code') == 'return normalize(float3(N.xy*0.62*(1-.7*F),N.z));', 'Known ripple strength')
    return dict(normal=n.get_name(), code=n.get_editor_property('code'), scalars={str(k): float(E.get_material_instance_scalar_parameter_value(mi, k)) for k in E.get_scalar_parameter_names(mi)})


def main(p, S, F):
    before = inspect(p, S, F)
    dest = p['destination']
    S.require(not U.EditorAssetLibrary.list_assets(dest, True, False), 'Fresh surface comparison')
    mat = U.EditorAssetLibrary.duplicate_asset(p['parent'], dest + '/M_ShallowWater')
    S.require(mat, 'Copy saved optical parent')
    props = ['BASE_COLOR', 'NORMAL', 'OPACITY', 'ROUGHNESS', 'REFRACTION', 'WORLD_POSITION_OFFSET']
    outputs = {k: E.get_material_property_input_node(mat, getattr(U.MaterialProperty, 'MP_' + k)) for k in props}
    g = F.module('_surface_graph', 'build_forest_floor_materials.py').Graph(mat)
    cfg = p['settings']
    code = '''struct Field {
float h(float2 q){return frac(sin(dot(q,float2(127.1,311.7)))*43758.5453);}
float n(float2 q){float2 i=floor(q),f=frac(q);f=f*f*(3-2*f);return lerp(lerp(h(i),h(i+float2(1,0)),f.x),lerp(h(i+float2(0,1)),h(i+1),f.x),f.y);}
};Field field;
float2 q=P.xy/PATCH+float2(T*DRIFT,T*DRIFT*.37);
float shelter=smoothstep(.20,.76,field.n(q)*.72+field.n(q*2.31+float2(17.3,9.1))*.28);
float strength=lerp(MINIMUM,1.0,shelter);
return normalize(float3(N.xy*strength,N.z));'''
    code = code.replace('PATCH', str(cfg['patch_cm'])).replace('DRIFT', str(cfg['drift_per_second'])).replace('MINIMUM', str(cfg['minimum_strength']))
    normal = g.custom('Sheltered ripple patches', code, dict(N=outputs['NORMAL'], P=g.node('WorldPosition'), T=g.node('Time')), 3)
    g.out(normal, 'NORMAL')
    errors = E.recompile_material(mat)
    S.require(errors is not None and not list(errors), 'Compile patch variation: ' + str(errors))
    S.require(all(E.get_material_property_input_node(mat, getattr(U.MaterialProperty, 'MP_' + k)) == v for k, v in outputs.items() if k != 'NORMAL'), 'Optics, foam, roughness, refraction and physical displacement unchanged')
    S.require(U.EditorAssetLibrary.save_loaded_asset(mat, False), 'Save isolated surface parent')
    mi = U.EditorAssetLibrary.duplicate_asset(p['input_material'], dest + '/MI_ShallowWater')
    S.require(mi, 'Copy current water instance')
    E.set_material_instance_parent(mi, mat)
    E.update_material_instance(mi)
    scalars = {str(k): float(E.get_material_instance_scalar_parameter_value(mi, k)) for k in E.get_scalar_parameter_names(mi)}
    S.require(scalars == before['scalars'], 'Water instance values preserved')
    S.require(U.EditorAssetLibrary.save_loaded_asset(mi, False), 'Save isolated surface instance')
    stats = E.get_statistics(mat)
    return dict(before=before, code=code, settings=cfg, compile_errors=list(errors), statistics={k: int(stats.get_editor_property(k)) for k in ['num_pixel_shader_instructions', 'num_samplers']})
