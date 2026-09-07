"""Run through Unreal MCP ProgrammaticToolset; PARAMETERS injected from adjacent JSON."""
import json

P = PARAMETERS
BASE = '/Game/SeaplaneVR/Environment/Materials/'
DEST = P['destination']
MAT = DEST + '/M_Water_Depth'
MIC = DEST + '/MI_Water_Depth'
TARGET = '/Game/SeaplaneVR/Maps/L_IslandJourney_V1.L_IslandJourney_V1:PersistentLevel.StaticMeshActor_146.StaticMeshComponent0'

def ref(path):
    if '.' not in path:
        path += '.' + path.rsplit('/', 1)[-1]
    return {'refPath': path}

def call(group, name, **args):
    return execute_tool('editor_toolset.toolsets.' + group + '.' + name, json.dumps(args))

def duplicate(src, dst):
    assert call('asset.AssetTools', 'duplicate', path=src, new_path=dst)['returnValue']

def props(obj, values):
    assert call('object.ObjectTools', 'set_properties', instance=obj, values=json.dumps(values))['returnValue']

def node(cls, values):
    n = call('material.MaterialTools', 'add_expression', material_or_function=ref(MAT),
             expression_class=ref('/Script/Engine.MaterialExpression' + cls))['returnValue']
    if values: props(n, values)
    return n

def connect(src, dst, pin, output=''):
    call('material.MaterialTools', 'connect_expressions', from_expression=src,
         from_output_name=output, to_expression=dst, to_input_name=pin)

def out(n, pin):
    call('material.MaterialTools', 'connect_to_output', expression=n, output_name='', material_property=pin)

def run():
    # The live graph, parameters, consumer and original slot were inspected before this call.
    original = json.loads(call('object.ObjectTools', 'get_properties', instance=ref(TARGET),
                              properties=['OverrideMaterials'])['returnValue'])
    assert original['OverrideMaterials'] == [ref(BASE + 'MI_Water_Island.MI_Water_Island')]
    duplicate(BASE + 'M_Water_Island', MAT)
    duplicate(BASE + 'MI_Water_Island', MIC)
    call('material_instance.MaterialInstanceTools', 'set_parent', instance=ref(MIC), parent=ref(MAT))
    depth = node('DepthFade', {'FadeDistanceDefault': P['depth_cm'], 'OpacityDefault': 1.0})
    shore = node('DepthFade', {'FadeDistanceDefault': P['shore_fade_cm'], 'OpacityDefault': 1.0})
    colour = node('LinearInterpolate', {})
    colours = []
    for name, key in [('ShallowColour', 'shallow_colour'), ('DeepColour', 'deep_colour')]:
        colours.append(node('VectorParameter', {'ParameterName': name, 'DefaultValue': dict(zip(['r','g','b','a'], P[key]))}))
    connect(colours[0], colour, 'A', 'RGB')
    connect(colours[1], colour, 'B', 'RGB')
    connect(depth, colour, 'Alpha')
    out(colour, 'MP_BaseColor')
    opacity = node('LinearInterpolate', {'ConstA': P['shallow_opacity'], 'ConstB': P['deep_opacity']})
    connect(depth, opacity, 'Alpha')
    fresnel = ref(MAT + '.M_Water_Depth:MaterialExpressionFresnel_0')
    grazing = node('LinearInterpolate', {'ConstB': P['deep_opacity']})
    connect(opacity, grazing, 'A')
    connect(fresnel, grazing, 'Alpha')
    final = node('Multiply', {})
    connect(grazing, final, 'A')
    connect(shore, final, 'B')
    out(final, 'MP_Opacity')
    call('material.MaterialTools', 'recompile', material_or_function=ref(MAT))
    props(ref(TARGET), {'OverrideMaterials': [ref(MIC)]})
    return {'result': 'UNSAVED_WATER_DEPTH_CANDIDATE', 'original': original, 'material': MAT,
            'instance': MIC, 'parameters': P, 'scope': 'One sea material slot; physical geometry and provider unchanged'}
