"""Serial Unreal MCP inspection for source-aware pine materials; no production rollout."""
from pathlib import Path
import gzip
import importlib.util
import json
import os
import re
import traceback
import unreal as U

ROOT=Path(__file__).resolve().parents[2]

def module(name,path):
    spec=importlib.util.spec_from_file_location(name,ROOT/path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m

S=module('_pine_parity_shared','scripts/game/environment_shore_rocks.py')

def main(mode,run_id):
    S.require(mode=='INSPECT' and re.fullmatch('[A-Za-z0-9_-]{1,70}',run_id),'Only fixed read-only pine inspection is implemented')
    out=ROOT/'gates/mcp'/run_id;S.require(not out.exists(),'Preserve earlier receipt');out.mkdir(parents=True)
    result={'result':'FAIL','mode':mode,'pid':os.getpid(),'mutation':False,'AAA_accepted':False}
    try:
        O=module('_pine_parity_observer','scripts/game/assign_production_cockpit.py')
        N=module('_pine_parity_world','scripts/game/make_navigation_scene.py')
        C=module('_pine_parity_contract','scripts/game/navigation_scene_contract.py')
        level=U.get_editor_subsystem(U.LevelEditorSubsystem);world=N.world(U)
        S.require(world.get_outermost().get_path_name()=='/Game/SeaplaneVR/Maps/L_IslandJourney_V1' and not level.is_in_play_in_editor(),'Production editor without PIE required')
        S.require(not O.dirty_package_names(U),'Inspect dirty packages before proceeding')
        before=O.observe(U,N)
        baseline=json.loads(gzip.decompress((ROOT/'gates/mcp/ef3-transition-fresh-restored-1/world-after.json.gz').read_bytes()))
        S.compare_world(before,baseline,C)
        with gzip.open(out/'world-before.json.gz','wt',encoding='utf-8') as stream:json.dump(before,stream)
        profile=S.read(ROOT/'scripts/game/pine_material_parity.json')
        result['candidate_assets']=list(U.EditorAssetLibrary.list_assets(profile['destination'],True,False))
        result['selection']=[a.get_path_name() for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_selected_level_actors()]
        probe=module('_pine_parity_material_probe','scripts/game/probe_production_water.py')
        graphs,textures,errors,tracked={}, {}, [], set()
        result['materials']={}
        for role in ['Bark','Trunk','Leaves']:
            mat=U.load_asset('/Game/SeaplaneVR/Environment/PineCanopy_V1/M_Pine_'+role)
            S.require(mat,'Existing rejected pine material missing')
            result['materials'][role]=probe.material(U,mat,errors,tracked,graphs,textures)
        result.update(graphs=graphs,textures=textures,probe_errors=errors)
        result['available_expression_classes']={name:bool(getattr(U,name,None)) for name in ['MaterialExpressionPreSkinnedPosition','MaterialExpressionPreSkinnedNormal','MaterialExpressionVertexInterpolator','MaterialExpressionTextureCoordinate','MaterialExpressionCustom']}
        mesh=U.load_asset('/Game/SeaplaneVR/Environment/PineCanopy_V1/SM_PineCanopy_B')
        S.require(isinstance(mesh,U.StaticMesh),'Retained rejected mesh missing')
        result['old_mesh']={'path':mesh.get_path_name(),'materials':[mesh.get_material(i).get_path_name() for i in range(len(mesh.get_editor_property('static_materials')))],'uv_channels':[U.get_editor_subsystem(U.StaticMeshEditorSubsystem).get_num_uv_channels(mesh,i) for i in range(mesh.get_num_lods())]}
        S.compare_world(O.observe(U,N),before,C)
        result['dirty_after']=O.dirty_package_names(U);S.require(not result['dirty_after'],'Inspection dirtied packages')
        result['actors']=len(before['actors']);result['result']='PINE_NATIVE_MATERIALS_INSPECTED'
    except Exception as error:result.update(error=str(error),traceback=traceback.format_exc())
    (out/'result.json').write_text(json.dumps(result,indent=2,default=str),encoding='utf-8')
    S.require(result['result']!='FAIL',result.get('error','Pine inspection failed'))
    return json.dumps({'result':result['result'],'pid':result['pid'],'receipt':str(out/'result.json'),'actors':result['actors'],'candidate_assets':result['candidate_assets'],'probe_errors':len(result['probe_errors'])})
