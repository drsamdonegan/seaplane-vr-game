"""Unreal MCP review and explicit config persistence for shadow cascade LOD policy."""
from pathlib import Path
import gzip
import importlib.util
import json
import os
import re
import traceback
import unreal as U

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location('_shadow_policy_shared', ROOT/'scripts/game/aircraft_fittings_native.py')
A = importlib.util.module_from_spec(spec)
spec.loader.exec_module(A)
S, N, O, F = A.S, A.N, A.O, A.F
PROFILE = ROOT/'scripts/game/shadow_policy.json'


def main(mode, run_id):
    S.require(mode in ['BASELINE','PREVIEW','SAVE','RESTORE','FINISH','AUDIT','VIEW'] and re.fullmatch('[a-z0-9-]{1,70}',run_id),'Defined shadow policy review required')
    out = ROOT/'gates/mcp'/run_id
    S.require(not out.exists(),'Preserve earlier review')
    out.mkdir(parents=True)
    r = dict(result='FAIL',mode=mode,pid=os.getpid(),helper_sha256=S.sha(Path(__file__)),AAA_accepted=False)
    try:
        p = S.read(PROFILE)
        base = ROOT/p['baseline']
        expected = json.loads(gzip.decompress((base/'world-after.json.gz').read_bytes()))
        packages = S.read(ROOT/'gates/mcp/shadow-attribution-inspect-1/result.json')['packages']
        config = ROOT/p['config']
        level = U.get_editor_subsystem(U.LevelEditorSubsystem)
        world = N.world(U)
        S.require(world.get_outermost().get_path_name()==S.MAP and not level.is_in_play_in_editor(),'Production NoPIE required')
        def verify():
            observed = O.observe(U,N)
            S.compare_world(observed,expected,N.C)
            S.require(not O.dirty_package_names(U) and A.packages()==packages,'Preserve native scene/package state')
            values = {name:U.SystemLibrary.get_console_variable_string_value(name) for name in [p['cvar'],'r.Shadow.LODDistanceFactor','r.ForceLODShadow']}
            wanted = p['candidate'] if p['stage'] in ['PREVIEW','SAVED_PARTIAL'] else p['original']
            S.require(values=={p['cvar']:wanted,'r.Shadow.LODDistanceFactor':'1','r.ForceLODShadow':'-1'},'Exact shadow policy state required')
            S.require(S.sha(config)==p.get('saved_config_sha256',p['config_before_sha256']),'Unexpected config change')
            return observed,values
        before,values = verify()
        F.world_file(out/'world-before.json.gz',before)
        r['cvars_before']=values
        if mode=='BASELINE':
            S.require(p['stage']=='DEFINED','Initial review required')
            p.update(stage='BASELINE',original_game_view=bool(level.editor_get_game_view()),review_pid=os.getpid())
            level.editor_set_game_view(True)
        elif mode=='VIEW':
            S.require(p['stage']=='SAVED_PARTIAL','Saved policy view required')
            level.editor_set_game_view(True)
        elif mode=='PREVIEW':
            S.require(p['stage']=='BASELINE' and p['review_pid']==os.getpid() and p['visual_cycles_used']==0,'First current reviewed candidate required')
            p.update(stage='PREVIEW',visual_cycles_used=1)
            U.SystemLibrary.execute_console_command(world,p['cvar']+' '+p['candidate'])
            level.editor_set_game_view(True)
        elif mode=='SAVE':
            S.require(p['stage']=='PREVIEW' and p.get('visual_verdict')=='PRESERVED_CLOSE_AND_WIDE','Native visual review required before persistence')
            S.require(S.read(ROOT/'gates/mcp/shadow-cascade-cost-1/result.json')['result']=='SHADOW_DIAGNOSTIC_PASS','Completed restored cost comparison required')
            data=config.read_bytes()
            S.require(p['cvar'].encode() not in data,'Do not overwrite an existing config policy')
            header=b'[SystemSettings]\r\n' if b'[SystemSettings]\r\n' in data else b'[SystemSettings]\n'
            S.require(data.count(header)==1,'One existing SystemSettings section required')
            newline=b'\r\n' if header.endswith(b'\r\n') else b'\n'
            revised=data.replace(header,header+(p['cvar']+'='+p['candidate']).encode()+newline,1)
            (out/'DefaultEngine-before.ini').write_bytes(data)
            config.write_bytes(revised)
            S.require(config.read_bytes()==revised,'Explicit project config save failed')
            p.update(stage='SAVED_PARTIAL',save_pid=os.getpid(),saved_config_sha256=S.sha(config),saved_receipt=(out/'result.json').relative_to(ROOT).as_posix())
        elif mode=='RESTORE':
            S.require(p['stage']=='PREVIEW','Existing unsaved preview required')
            U.SystemLibrary.execute_console_command(world,p['cvar']+' '+p['original'])
            p['stage']='REJECTED'
            level.editor_set_game_view(p['original_game_view'])
        elif mode=='FINISH':
            S.require(p['stage'] in ['SAVED_PARTIAL','REJECTED'],'Resolve preview before finish')
            level.editor_set_game_view(p['original_game_view'])
        elif mode=='AUDIT':
            S.require(p['stage']=='SAVED_PARTIAL' and p['save_pid']!=os.getpid(),'Fresh startup policy audit required')
            r['startup_cvar_verified']=True
        after,values=verify()
        F.world_file(out/'world-after.json.gz',after)
        r.update(result='SHADOW_POLICY_'+mode+'_PASS',stage=p['stage'],cvars_after=values,config_sha256=S.sha(config),actors=len(after['actors']),packages=packages,dirty_after=O.dirty_package_names(U))
        F.write(PROFILE,p)
    except Exception:
        r['error']=traceback.format_exc()
    F.write(out/'result.json',r)
    S.require(r['result']!='FAIL',r.get('error','Shadow policy review failed'))
    return json.dumps(dict(result=r['result'],receipt=str(out/'result.json'),pid=r['pid']))
