"""Run through Unreal MCP ProgrammaticToolset, never as editor startup Python.

Diagnostic copies retain the production instances' parameter overrides. This script does
not assign them to actors or save the map. Its PS wrapper binds the source asset hashes.
"""
import json

ASSET = 'editor_toolset.toolsets.asset.AssetTools.'
OBJECT = 'editor_toolset.toolsets.object.ObjectTools.'
MATERIAL = 'editor_toolset.toolsets.material.MaterialTools.'
INSTANCE = 'editor_toolset.toolsets.material_instance.MaterialInstanceTools.'
SOURCE = '/Game/SeaplaneVR/Environment/Materials/'
DEST = '/Game/SeaplaneVR/Diagnostics/Materials/'

def ref(path):
    return {'refPath': path + '.' + path.rsplit('/', 1)[-1]}

def exists(path):
    return execute_tool(ASSET + 'exists', json.dumps({'path': path}))['returnValue']

def duplicate(path, target):
    return execute_tool(ASSET + 'duplicate', json.dumps({'path': path, 'new_path': target}))['returnValue']

def get_properties(obj, names):
    return json.loads(execute_tool(OBJECT + 'get_properties', json.dumps({'instance': obj, 'properties': names}))['returnValue'])

def set_properties(obj, values):
    if not execute_tool(OBJECT + 'set_properties', json.dumps({'instance': obj, 'values': json.dumps(values)}))['returnValue']:
        raise RuntimeError('Property update failed: ' + obj['refPath'])

def get_input(mat, prop):
    value = execute_tool(MATERIAL + 'get_property_input', json.dumps({'material': mat, 'material_property': prop}))['returnValue']
    # UE 5.8 ToolsetRegistry serializes an absent expression as the string "None".
    if value['expression'] == 'None':
        value['expression'] = None
    return value

def connect(expr, output, prop):
    execute_tool(MATERIAL + 'connect_to_output', json.dumps({'expression': expr, 'output_name': output, 'material_property': prop}))

def disconnect(mat, prop):
    execute_tool(MATERIAL + 'disconnect_from_output', json.dumps({'material': mat, 'material_property': prop}))

def add_normal(mat):
    return execute_tool(MATERIAL + 'add_expression', json.dumps({'material_or_function': mat, 'expression_class': {'refPath': '/Script/Engine.MaterialExpressionConstant3Vector'}, 'x': -300, 'y': 700}))['returnValue']

def clean_and_compile(mat):
    execute_tool(MATERIAL + 'delete_unused_expressions', json.dumps({'material': mat}))
    execute_tool(MATERIAL + 'recompile', json.dumps({'material_or_function': mat}))

def set_parent(instance, parent):
    execute_tool(INSTANCE + 'set_parent', json.dumps({'instance': instance, 'parent': parent}))

def save(paths):
    if not execute_tool(ASSET + 'save_assets', json.dumps({'asset_paths': paths}))['returnValue']:
        raise RuntimeError('Diagnostic material save failed')

def run():
    pairs = [('M_Rock_Island', 'M_NullRockUnlit'), ('MI_Rock_Island', 'MI_NullRockUnlit'),
             ('M_Water_Island', 'M_NullWaterFlat'), ('MI_Water_Island', 'MI_NullWaterFlat')]
    paths = [DEST + new for _, new in pairs]
    for old, new in pairs:
        if not exists(SOURCE + old):
            raise RuntimeError('Missing source ' + old)
        if not exists(DEST + new) and not duplicate(SOURCE + old, DEST + new):
            raise RuntimeError('Duplicate failed ' + new)
    rock = ref(paths[0])
    water = ref(paths[2])
    source_props = get_properties(ref(SOURCE + 'M_Rock_Island'), ['bUsedWithInstancedStaticMeshes'])
    base = get_input(rock, 'MP_BaseColor')
    if not base['expression']:
        raise RuntimeError('Rock diagnostic must preserve a connected production albedo')
    connect(base['expression'], base['output_name'], 'MP_EmissiveColor')
    set_properties(rock, {'shadingModel': 'MSM_Unlit', **source_props})
    normal_input = get_input(water, 'MP_Normal')
    normal = normal_input['expression']
    if not normal or 'MaterialExpressionConstant3Vector' not in normal['refPath']:
        normal = add_normal(water)
    set_properties(normal, {'constant': {'r': 0, 'g': 0, 'b': 1, 'a': 1},
                            'desc': 'Seaplane diagnostic flat tangent-space normal'})
    set_properties(water, {'bTangentSpaceNormal': True})
    connect(normal, '', 'MP_Normal')
    if get_input(water, 'MP_WorldPositionOffset')['expression']:
        disconnect(water, 'MP_WorldPositionOffset')
    set_parent(ref(paths[1]), rock)
    set_parent(ref(paths[3]), water)
    clean_and_compile(rock)
    clean_and_compile(water)
    parameter_fields = ['scalarParameterValues', 'vectorParameterValues', 'textureParameterValues', 'basePropertyOverrides']
    for old, new in (pairs[1], pairs[3]):
        expected = get_properties(ref(SOURCE + old), parameter_fields)
        if old == 'MI_Rock_Island':
            if expected['basePropertyOverrides']['bOverride_ShadingModel']:
                raise RuntimeError('Production rock overrides shading model; review before diagnostic reparent')
            # Unreal refreshes this inherited cache when reparenting; the override remains off.
            expected['basePropertyOverrides']['shadingModel'] = 'MSM_Unlit'
        if expected != get_properties(ref(DEST + new), parameter_fields):
            raise RuntimeError('Instance overrides changed: ' + new)
    actual_rock = get_properties(rock, ['shadingModel', 'bUsedWithInstancedStaticMeshes'])
    if actual_rock['shadingModel'] != 'MSM_Unlit' or not actual_rock['bUsedWithInstancedStaticMeshes']:
        raise RuntimeError('Rock material readback failed')
    if get_input(water, 'MP_WorldPositionOffset')['expression']:
        raise RuntimeError('Flat water WPO still connected')
    save(paths)
    return {'status': 'PASS', 'acceptance_eligible': False, 'saved_assets': paths,
            'rock': actual_rock, 'water_normal': get_properties(normal, ['constant']),
            'water_wpo_disconnected': True, 'verified_override_categories': parameter_fields,
            'production_assets_and_map_not_modified': True}
