"""Serial Unreal MCP inspection and bounded main-cliff material work."""
from pathlib import Path
import copy,gzip,importlib.util,json,os,re,traceback
import unreal as U
ROOT=Path(__file__).resolve().parents[2]
spec=importlib.util.spec_from_file_location('_cliff_shared',ROOT/'scripts/game/beach_detail_native.py');B=importlib.util.module_from_spec(spec);spec.loader.exec_module(B)
A,S,N,O,F,D=B.A,B.S,B.N,B.O,B.F,B.D
E=U.MaterialEditingLibrary
PROFILE=ROOT/'scripts/game/cliff_projection.json'

def compare_saved_baseline(actual,baseline):
    # The reviewed controls merge adds this non-rendered native component.
    # Account for that exact constructor addition; preserve every other field.
    expected=copy.deepcopy(baseline)
    actor=S.MAP+'.L_IslandJourney_V1:PersistentLevel.BP_S21_JourneyFixture_C_0'
    component=actor+'.CockpitControls'
    payload=dict(actor=actor,**{'class':'/Script/SeaplaneVR.SeaplaneCockpitInteractionComponent'},tags=[])
    S.require(component not in expected['actors'][actor]['components'],'Expected pre-controls baseline')
    N.C.equal(actual['actors'][actor]['components'].get(component),payload,'Reviewed native cockpit component')
    expected['actors'][actor]['components'][component]=payload
    S.compare_world(actual,expected,N.C)

def main(mode,run_id):
    S.require(mode in ['INSPECT','SHOW','CLOSE'] and re.fullmatch('[a-z0-9-]{1,70}',run_id),'Known cliff operation required')
    out=ROOT/'gates/mcp'/run_id;S.require(not out.exists(),'Preserve previous receipt');out.mkdir(parents=True)
    (out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',mode=mode,pid=os.getpid(),AAA_accepted=False)
    try:
        p=S.read(PROFILE);level=U.get_editor_subsystem(U.LevelEditorSubsystem)
        S.require(N.world(U).get_outermost().get_path_name()==S.MAP and not level.is_in_play_in_editor() and not O.dirty_package_names(U),'Clean production editor required')
        before=O.observe(U,N);F.world_file(out/'world-before.json.gz',before)
        base=json.loads(gzip.decompress((ROOT/p['baseline_world']).read_bytes()));compare_saved_baseline(before,base)
        pins=S.read(ROOT/p['baseline_receipt'])['packages'];S.require(A.packages()==pins,'Native baseline differs')
        policies=D.policies();N.C.equal(policies,S.read(ROOT/'gates/mcp/beach-detail-inspect-1/result.json')['policies'],'Saved foliage policies')
        if mode=='INSPECT':
            sub=U.get_editor_subsystem(U.EditorActorSubsystem)
            r['selection']=[a.get_path_name() for a in sub.get_selected_level_actors()]
            rows=[]
            for a in sub.get_all_level_actors():
                if a.get_actor_label().startswith('NavRuntime_SM_NAV_InteriorCliff'):
                    for c in a.get_components_by_class(U.StaticMeshComponent):
                        S.require(c.static_mesh and c.get_num_materials()==1 and c.get_material(0).get_path_name()==p['material'],'Inspected cliff role differs')
                        rows.append(dict(actor=a.get_path_name(),label=a.get_actor_label(),component=c.get_path_name(),mesh=c.static_mesh.get_path_name(),material=c.get_material(0).get_path_name()))
            S.require(len(rows)==5,'Five main lagoon cliff components required')
            P=F.module('_cliff_graph_probe','probe_production_water.py');errors=[];graphs={};textures={}
            r['material']=P.material(U,U.load_asset(p['material']),errors,set(),graphs,textures)
            r.update(graphs=graphs,textures=textures,probe_errors=errors,targets=rows)
            p.update(stage='INSPECTED',inspect_pid=os.getpid(),targets=rows,original_game_view=bool(level.editor_get_game_view()))
        elif mode=='SHOW':level.editor_set_game_view(True)
        elif mode=='CLOSE':level.editor_set_game_view(p.get('original_game_view',bool(level.editor_get_game_view())))
        after=O.observe(U,N);S.compare_world(before,after,N.C);S.require(A.packages()==pins,'Read-only packages changed');N.C.equal(D.policies(),policies,'Foliage policies')
        S.require(not O.dirty_package_names(U),'Read-only inspection left dirty assets')
        r.update(result='CLIFF_PROJECTION_'+mode+'_PASS',packages=pins,actors=len(after['actors']),policies=policies,dirty_after=O.dirty_package_names(U))
        F.world_file(out/'world-after.json.gz',after);F.write(PROFILE,p)
    except Exception as e:r.update(error=str(e),traceback=traceback.format_exc())
    F.write(out/'result.json',r);S.require(r['result']!='FAIL',r.get('error','Cliff operation failed'))
    if mode=='CLOSE':U.SystemLibrary.execute_console_command(N.world(U),'QUIT_EDITOR')
    return json.dumps(dict(result=r['result'],pid=r['pid'],receipt=str(out/'result.json')))
