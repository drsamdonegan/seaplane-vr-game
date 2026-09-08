"""Scoped native inspection for the source-reviewed coastal stone pilot."""
from pathlib import Path
import gzip, importlib.util, json, os, re, traceback
import unreal as U
ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location('_stone_shared', ROOT/'scripts/game/water_discontinuity.py')
W = importlib.util.module_from_spec(spec); spec.loader.exec_module(W)
A,S,N,O,F,P = W.A,W.S,W.N,W.O,W.F,W.P

def main(mode, run_id):
    S.require(mode in ['INSPECT', 'COLOR_API', 'CLOSE'] and re.fullmatch('[a-z0-9-]{1,70}', run_id), 'Scoped inspection required')
    out=ROOT/'gates/mcp'/run_id; S.require(not out.exists(), 'Preserve receipts'); out.mkdir(parents=True)
    r=dict(result='FAIL', mode=mode, pid=os.getpid(), saved=False)
    try:
        p=S.read(ROOT/'scripts/game/beach_stone_patch.json')
        level=U.get_editor_subsystem(U.LevelEditorSubsystem)
        S.require(N.world(U).get_outermost().get_path_name()==S.MAP and not level.is_in_play_in_editor(), 'Production NoPIE required')
        before=O.observe(U,N); base=json.loads(gzip.decompress((ROOT/p['baseline_world']).read_bytes()))
        S.compare_world(before,base,N.C)
        pins=S.read(ROOT/p['baseline_receipt'])['packages']
        S.require(A.packages()==pins and not O.dirty_package_names(U), 'Clean current baseline required')
        if mode=='INSPECT':
            r['destination_assets']=list(U.EditorAssetLibrary.list_assets(p['destination'],True,False))
            S.require(not r['destination_assets'], 'Inspect existing candidate before preparation')
            r['selection']=[a.get_path_name() for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_selected_level_actors()]
            paths=[v for v in U.EditorAssetLibrary.list_assets('/Game/SeaplaneVR/Environment',True,False) if 'CoastSand' in v and '/M' in v]
            errors=[]; graphs={}; textures={}; tracked=set()
            r['materials']={v:P.material(U,U.load_asset(v),errors,tracked,graphs,textures) for v in paths}
            r.update(graphs=graphs,textures=textures,observation_errors=errors)
            # Discover public colour access on the native mesh-description API.
            r['mesh_description_types']={name:[x for x in dir(getattr(U,name)) if any(k in x.lower() for k in ['color','colour','vertex_instance','attribute'])] for name in ['MeshDescription','StaticMeshDescription'] if hasattr(U,name)}
            r['static_mesh_description_methods']={x:str(getattr(U.StaticMesh,x).__doc__) for x in dir(U.StaticMesh) if 'mesh_description' in x}
            r['vertex_color_expression']=str(U.MaterialExpressionVertexColor.__doc__)
        if mode=='COLOR_API':
            names=['GeometryScript_VertexColors','GeometryScript_AssetUtils','GeometryScript_ListUtilityFunctions','GeometryScript_MeshQueryFunctions']
            r['api']={name:{k:str(getattr(getattr(U,name),k).__doc__) for k in dir(getattr(U,name)) if any(w in k for w in ['color','copy_mesh_from_static_mesh','triangle','position'])} for name in names if hasattr(U,name)}
            r['available_types']=[name for name in dir(U) if name.startswith('GeometryScript') and any(w in name.lower() for w in ['list','query','color','copy','lod'])]
        after=O.observe(U,N); S.compare_world(after,before,N.C)
        S.require(A.packages()==pins and not O.dirty_package_names(U), 'Inspection changed native state')
        F.world_file(out/'world-after.json.gz',after)
        r.update(result='BEACH_STONE_'+mode+'_PASS',actors=len(after['actors']),packages=pins,dirty_after=[])
    except Exception as e:r.update(error=str(e),traceback=traceback.format_exc())
    F.write(out/'result.json',r)
    S.require(r['result']!='FAIL',r.get('error','Inspection failed'))
    if mode=='CLOSE':U.SystemLibrary.execute_console_command(N.world(U),'QUIT_EDITOR')
    return json.dumps(dict(result=r['result'],receipt=str(out/'result.json'),pid=os.getpid()))
