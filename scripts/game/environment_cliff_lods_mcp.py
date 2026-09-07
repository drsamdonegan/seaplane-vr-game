"""MCP orchestration for LODs on the five new, already-inspected cliff meshes."""
import json
P=PARAMETERS

def call(group, operation, **args):
    return execute_tool('editor_toolset.toolsets.'+group+'.'+operation,json.dumps(args))

def run():
    results={};paths=[]
    for source in P['source_objects']:
        name=source.replace('SM_NAV_','SM_Finish_');path=P['destination']+'/'+name;mesh={'refPath':path+'.'+name}
        count=call('static_mesh.StaticMeshTools','generate_lods',mesh=mesh,triangle_percents=P['lod_fractions'])['returnValue']
        assert count==3
        assert call('static_mesh.StaticMeshTools','set_lod_thresholds',mesh=mesh,thresholds=P['lod_screens'])['returnValue']
        results[name]=[call('static_mesh.StaticMeshTools','get_triangle_count',mesh=mesh,lod_index=i)['returnValue'] for i in range(count)]
        paths.append(path)
    assert call('asset.AssetTools','save_assets',asset_paths=paths)['returnValue']
    return {'result':'THREE_CLIFF_LODS_SAVED','triangles':results}
