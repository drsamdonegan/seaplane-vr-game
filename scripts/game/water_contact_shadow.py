"""Inspect and compare sun shadow bias against the current saved coastal scene."""
from pathlib import Path
import copy, gzip, importlib.util, json, os, re, traceback
import unreal as U
ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location('_contact_shared', ROOT/'scripts/game/cliff_material_finish.py')
B = importlib.util.module_from_spec(spec); spec.loader.exec_module(B)
A, S, N, O, F = B.A, B.S, B.N, B.O, B.F
PROFILE = ROOT/'scripts/game/water_contact_shadow.json'
FIELDS = ['shadow_bias', 'shadow_slope_bias', 'dynamic_shadow_distance_movable_light', 'dynamic_shadow_cascades', 'cascade_distribution_exponent', 'cascade_transition_fraction', 'shadow_distance_fadeout_fraction', 'shadow_sharpen', 'shadow_resolution_scale', 'light_source_angle']


def main(mode, run_id):
    S.require(mode in ['INSPECT', 'PREVIEW', 'RESTORE', 'SAVE', 'AUDIT', 'CLOSE', 'COST_BEACH', 'COST_CLOSE'] and re.fullmatch('[a-z0-9-]{1,80}',run_id), 'Scoped shadow operation')
    p = S.read(PROFILE); base = ROOT/p['baseline']
    baseline = json.loads(gzip.decompress((base/'world-after.json.gz').read_bytes()))
    pins = S.read(base/'result.json')['packages']; expected = p.get('saved_packages', pins)
    out = Path(p['native_evidence_storage_root'])/run_id
    S.require(not out.exists(), 'Fresh shadow evidence'); out.mkdir(parents=True)
    r = dict(result='FAIL', mode=mode, pid=os.getpid(), AAA_accepted=False)
    try:
        c = U.load_object(None, p['component'])
        level = U.get_editor_subsystem(U.LevelEditorSubsystem)
        S.require(c and N.world(U).get_outermost().get_path_name()==S.MAP and not level.is_in_play_in_editor(), 'Current production sun without PIE')
        S.require(A.packages()==expected, 'Exact protected saved packages')
        S.require(set(O.dirty_package_names(U)) <= ({S.MAP} if p['stage']=='PREVIEW' else set()), 'Only declared sun preview may be dirty')
        def properties(): return {k:c.get_editor_property(k) for k in FIELDS}
        def verify(profile, original):
            world = O.observe(U,N); S.compare_world(world, original, N.C)
            if 'original' in profile:
                wanted = dict(profile['original'])
                if profile['stage'] in ['PREVIEW','SAVED']: wanted.update(profile['candidate'])
                N.C.equal(properties(),wanted,'Exact scoped sun properties')
            return world
        before = verify(p, baseline); F.world_file(out/'world-before.json.gz',before)
        if mode=='INSPECT':
            S.require(p['stage']=='DEFINED' and not O.dirty_package_names(U), 'Clean initial inspection')
            p.update(original=properties(),stage='INSPECTED')
            r['sun']=properties(); r['hidden_environment_casters']=[]
            for ap,a in before['actors'].items():
                if 'S21_JourneyFixture' in ap: continue
                for cp,row in a.get('components',{}).items():
                    if row.get('mesh'):
                        obj=U.load_object(None,cp)
                        if obj.get_editor_property('cast_shadow') and obj.get_editor_property('cast_hidden_shadow'):
                            r['hidden_environment_casters'].append(cp)
            level.editor_set_game_view(True)
        elif mode=='PREVIEW':
            S.require(p['stage']=='INSPECTED' and set(p['candidate'])<= {'shadow_bias','shadow_slope_bias'}, 'Inspected bias comparison only')
            c.modify()
            for k,v in p['candidate'].items(): c.set_editor_property(k,v)
            p['stage']='PREVIEW'; level.editor_set_game_view(True)
        elif mode.startswith('COST_'):
            def binding(name):
                c.modify()
                for k in p['candidate']: c.set_editor_property(k,p['candidate'][k] if name=='candidate' else p['original'][k])
            return B.B.module('_contact_shadow_cost','cliff_material_cost.py').main(mode[5:].lower(),run_id,p,baseline,out,verifier=verify,binding_callback=binding)
        elif mode=='RESTORE':
            S.require(p['stage']=='PREVIEW','Restore existing comparison')
            c.modify()
            for k in p['candidate']: c.set_editor_property(k,p['original'][k])
            p['stage']='RESTORED'; S.require(level.save_current_level(),'Save restored light'); p['saved_packages']=A.packages()
        elif mode=='SAVE':
            S.require(p['stage']=='PREVIEW' and p.get('visual_improved') and p.get('cost_verified'),'Reviewed improvement and cost')
            S.require(level.save_current_level(),'Save selected shadow bias'); p.update(stage='SAVED',saved_packages=A.packages(),save_pid=os.getpid())
        elif mode=='AUDIT':
            S.require(p['stage']=='SAVED' and p['save_pid']!=os.getpid(),'Fresh saved load')
            level.editor_set_game_view(True); U.SystemLibrary.execute_console_command(N.world(U),'DumpUnbuiltLightInteractions')
        elif mode=='CLOSE': S.require(not O.dirty_package_names(U),'Clean close')
        after=verify(p,baseline); F.world_file(out/'world-after.json.gz',after)
        r.update(result='CONTACT_SHADOW_'+mode+'_PASS',sun=properties(),packages=A.packages(),actors=len(after['actors']),dirty=O.dirty_package_names(U),stage=p['stage'])
        F.write(PROFILE,p)
        if mode=='CLOSE': U.SystemLibrary.execute_console_command(N.world(U),'QUIT_EDITOR')
    except Exception as e: r.update(error=str(e),traceback=traceback.format_exc())
    F.write(out/'result.json',r); S.require(r['result']!='FAIL',r.get('error','Shadow operation failed'))
    return json.dumps(dict(result=r['result'],receipt=str(out/'result.json'),pid=os.getpid()))
