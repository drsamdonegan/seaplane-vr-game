"""Read-only current shoreline graph and native geometry inspection through Unreal MCP."""
from pathlib import Path
import importlib.util,json,gzip,os,re
import unreal as U
ROOT=Path(__file__).resolve().parents[2]
spec=importlib.util.spec_from_file_location('_beach_contact_reader',ROOT/'scripts/game/water_discontinuity.py')
W=importlib.util.module_from_spec(spec);spec.loader.exec_module(W)
W.BASELINE=ROOT/'gates/mcp/cliff-slope-close-1'
A,S,N,O,F=W.A,W.S,W.N,W.O,W.F

def main(mode,run_id):
    S.require(mode in ['INSPECT','VIEW','CLOSE'] and re.fullmatch('[a-z0-9-]{1,70}',run_id),'Read-only contact modes required')
    if mode=='INSPECT':return W.main('INSPECT',run_id)
    out=ROOT/'gates/mcp'/run_id;S.require(not out.exists(),'Preserve receipt');out.mkdir(parents=True)
    level=U.get_editor_subsystem(U.LevelEditorSubsystem)
    S.require(N.world(U).get_outermost().get_path_name()==S.MAP and not level.is_in_play_in_editor(),'Production NoPIE required')
    original=S.read(W.BASELINE/'result.json');base=json.loads(gzip.decompress((W.BASELINE/'world-after.json.gz').read_bytes()))
    actual=O.observe(U,N);S.compare_world(actual,base,N.C)
    S.require(A.packages()==original['packages'] and not O.dirty_package_names(U),'Current production must remain unchanged')
    level.editor_set_game_view(mode=='VIEW')
    F.world_file(out/'world-after.json.gz',actual)
    result='BEACH_CONTACT_'+mode+'_PASS'
    F.write(out/'result.json',dict(result=result,pid=os.getpid(),actors=len(actual['actors']),packages=original['packages'],dirty_after=[],saved=False))
    if mode=='CLOSE':U.SystemLibrary.execute_console_command(N.world(U),'QUIT_EDITOR')
    return json.dumps(dict(result=result,pid=os.getpid(),receipt=str(out/'result.json')))
