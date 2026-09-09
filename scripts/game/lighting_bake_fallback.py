"""Serial MCP implementation of the existing C-L1 sun/sky/cavity fallback."""
from pathlib import Path
import copy, gzip, importlib.util, json, os, re, traceback
import unreal as U

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / 'gates/mcp/post-bake-native-inspect-1'
STATE = ROOT / 'gates/lighting-bake/cl1-current-map-1/fallback-state.json'


def module(name, filename):
    spec = importlib.util.spec_from_file_location(name, ROOT/'scripts/game'/filename)
    value = importlib.util.module_from_spec(spec); spec.loader.exec_module(value)
    return value


W = module('_fallback_shared', 'water_discontinuity.py')
A, S, N, O, F = W.A, W.S, W.N, W.O, W.F
L = module('_fallback_rig', 'environment_lighting_finish.py')


def lights():
    actors = {a.get_actor_label(): a for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors()}
    return actors['Sun'].get_component_by_class(U.DirectionalLightComponent), actors['Sky'].get_component_by_class(U.SkyLightComponent)


def inspect():
    sun, sky = lights()
    return dict(rig=L.inspect(), sun=sun.get_path_name(), sky=sky.get_path_name(),
        movable_shadow_distance=sun.get_editor_property('dynamic_shadow_distance_movable_light'),
        stationary_shadow_distance=sun.get_editor_property('dynamic_shadow_distance_stationary_light'))


def verify(before, after, old, current, preview):
    normalized = copy.deepcopy(after)
    rig = copy.deepcopy(current)
    for path in [old['sun'], old['sky']]:
        ap = path.rsplit('.', 1)[0]
        component = normalized['actors'][ap]['components'][path]
        S.require(component['mobility'] == ('<ComponentMobility.MOVABLE: 2>' if preview else before['actors'][ap]['components'][path]['mobility']), 'Exact fallback light mobility')
        component['mobility'] = before['actors'][ap]['components'][path]['mobility']
    if preview:
        S.require(current['movable_shadow_distance'] == old['stationary_shadow_distance'], 'Preserve effective cascade distance')
        rig['movable_shadow_distance'] = old['movable_shadow_distance']
        for key in ['sun', 'sky']:
            rig['rig'][key]['mobility'] = old['rig'][key]['mobility']
    S.compare_world(normalized, before, N.C)
    N.C.equal(rig, old, 'Only light mobility and corresponding cascade-distance field may change')


def main(mode, run_id):
    S.require(mode in ['INSPECT','PREVIEW','CHECK','RESTORE','SAVE','AUDIT','CLOSE'] and re.fullmatch('[a-z0-9-]{1,70}',run_id), 'Bounded fallback operation')
    outcome = S.read(ROOT/'gates/lighting-bake/cl1-current-map-1/outcome.json')
    S.require(outcome['status'] == 'MANUALLY_ABORTED_RESOURCE_PRESSURE' and outcome['bake_cycles_remaining'] == 0, 'Documented exhausted-bake fallback only')
    out = ROOT/'gates/mcp'/run_id; S.require(not out.exists(), 'Fresh fallback receipt'); out.mkdir(parents=True)
    r = dict(result='FAIL', mode=mode, pid=os.getpid(), AAA_accepted=False)
    try:
        level = U.get_editor_subsystem(U.LevelEditorSubsystem)
        S.require(N.world(U).get_outermost().get_path_name() == S.MAP and not level.is_in_play_in_editor(), 'Production editor without PIE')
        baseline = json.loads(gzip.decompress((BASE/'world-after.json.gz').read_bytes()))
        original_packages = S.read(BASE/'result.json')['packages']
        before = O.observe(U,N); current = inspect(); F.world_file(out/'world-before.json.gz',before)
        if mode == 'INSPECT':
            S.require(not STATE.exists() and A.packages() == original_packages and not O.dirty_package_names(U), 'Fresh unchanged fallback baseline')
            S.compare_world(before,baseline,N.C)
            p = dict(stage='INSPECTED', original=current, packages=original_packages)
        else:
            p = S.read(STATE)
            S.require(A.packages() == p['packages'], 'Saved package set changed outside fallback')
            S.require(set(O.dirty_package_names(U)) <= ({S.MAP} if p['stage']=='PREVIEW' else set()), 'No unrelated dirty assets')
            verify(baseline,before,p['original'],current,p['stage'] in ['PREVIEW','SAVED'])
        if mode == 'PREVIEW':
            S.require(p['stage'] == 'INSPECTED', 'One fallback implementation, no intensity cycle')
            sun, sky = lights(); sun.modify(); sky.modify()
            sun.set_editor_property('dynamic_shadow_distance_movable_light',p['original']['stationary_shadow_distance'])
            sun.set_mobility(U.ComponentMobility.MOVABLE); sky.set_mobility(U.ComponentMobility.MOVABLE); sky.recapture_sky()
            p['stage']='PREVIEW'
        elif mode == 'RESTORE':
            S.require(p['stage'] == 'PREVIEW', 'Only discard this unsaved fallback preview')
            S.require(level.load_level(S.MAP), 'Reload preserved baseline')
            p['stage']='RESTORED'
        elif mode == 'SAVE':
            S.require(p['stage']=='PREVIEW','Review actual fallback before save')
            S.require(level.save_current_level(),'Explicit fallback map save failed')
            packages=A.packages()
            S.require(set(packages)==set(original_packages) and {k for k in packages if packages[k]!=original_packages[k]}=={'SeaplaneVR/Maps/L_IslandJourney_V1.umap'},'Map-only fallback save')
            p.update(stage='SAVED',packages=packages,save_pid=os.getpid())
        elif mode == 'AUDIT':
            S.require(p['stage']=='SAVED' and p['save_pid']!=os.getpid(),'Fresh editor after fallback save')
        after=O.observe(U,N); final=inspect()
        verify(baseline,after,p['original'],final,p['stage'] in ['PREVIEW','SAVED'])
        S.require(A.packages()==p['packages'],'Fallback may not alter content assets')
        if p['stage']!='PREVIEW': S.require(not O.dirty_package_names(U),'Clean saved/read-only fallback state')
        U.log('FALLBACK_BUILD_VALIDITY_BEGIN '+run_id)
        U.SystemLibrary.execute_console_command(N.world(U),'DumpUnbuiltLightInteractions')
        U.log('FALLBACK_BUILD_VALIDITY_END '+run_id)
        F.write(STATE,p); F.world_file(out/'world-after.json.gz',after)
        r.update(result='LIGHTING_FALLBACK_'+mode+'_PASS',before=current,after=final,stage=p['stage'],packages=p['packages'],actors=len(after['actors']),dirty=O.dirty_package_names(U))
        if mode=='CLOSE':
            S.require(not r['dirty'],'Never close an unsaved fallback')
            U.SystemLibrary.execute_console_command(N.world(U),'QUIT_EDITOR')
    except Exception as error:r.update(error=str(error),traceback=traceback.format_exc())
    F.write(out/'result.json',r); S.require(r['result']!='FAIL',r.get('error','Fallback failed'))
    return json.dumps({k:r[k] for k in ['result','pid','stage','actors','dirty','AAA_accepted']})
