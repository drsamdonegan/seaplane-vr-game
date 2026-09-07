"""Fixed underwater substrate colour pass, through Unreal MCP ProgrammaticToolset."""
import json

P = PARAMETERS
BASE = '/Game/SeaplaneVR/Environment/Materials/MI_Sand_Island'
DEST = '/Game/SeaplaneVR/Environment/Finish_V1/MI_ShoreSand'
WORLD = '/Game/SeaplaneVR/Maps/L_IslandJourney_V1.L_IslandJourney_V1:PersistentLevel.'

def call(group, operation, **args):
    return execute_tool('editor_toolset.toolsets.' + group + '.' + operation, json.dumps(args))

def ref(path):
    return {'refPath': path if '.' in path else path + '.' + path.rsplit('/', 1)[-1]}

def run():
    targets = [ref(WORLD + 'StaticMeshActor_' + str(n) + '.StaticMeshComponent0') for n in [216,219,224,230,237]]
    for c in targets:
        current = json.loads(call('object.ObjectTools', 'get_properties', instance=c, properties=['OverrideMaterials'])['returnValue'])
        assert current['OverrideMaterials'] == [ref(BASE)]
    assert call('asset.AssetTools', 'duplicate', path=BASE, new_path=DEST)['returnValue']
    for name, value in P['scalar'].items():
        call('material_instance.MaterialInstanceTools', 'set_scalar_parameter', instance=ref(DEST), name=name, value=value)
    for name, value in P['vector'].items():
        call('material_instance.MaterialInstanceTools', 'set_vector_parameter', instance=ref(DEST), name=name,
             value=dict(zip(['r','g','b','a'],value)))
    for c in targets:
        assert call('object.ObjectTools', 'set_properties', instance=c,
                    values=json.dumps({'OverrideMaterials': [ref(DEST)]}))['returnValue']
    return {'result':'UNSAVED_SHORE_COLOUR_CANDIDATE','instance':DEST,'targets':targets,'parameters':P}
