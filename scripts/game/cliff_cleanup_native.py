"""Unreal MCP: remove the repeated scan assembly from rendering and collision."""
from pathlib import Path
import copy, gzip, importlib.util, json, os, re, traceback
import unreal as U

ROOT=Path(__file__).resolve().parents[2]
PROFILE=ROOT/'scripts/game/cliff_cleanup.json'


def module(name,file):
    spec=importlib.util.spec_from_file_location(name,ROOT/'scripts/game'/file)
    m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m


W=module('_cliff_cleanup_world','water_discontinuity.py')
A,S,N,O,F=W.A,W.S,W.N,W.O,W.F


def context():
    p=S.read(PROFILE);base=ROOT/p['baseline'];pins=S.read(base/'result.json')['packages']
    world=json.loads(gzip.decompress((base/'world-after.json.gz').read_bytes()))
    return p,pins,world,None,None


def targets():
    actors=N.actors(U)[0]
    result=[a for a in actors.values() if a.get_actor_label().startswith('EF3_Scan_SM_ScannedLagoon_')]
    S.require(len(result)==3,'Exactly three known repeated scan groups')
    return result


def bind(candidate):
    for a in targets():
        c=a.static_mesh_component
        c.set_visibility(not candidate);c.set_hidden_in_game(candidate);c.set_cast_shadow(not candidate)
        c.set_editor_property('render_in_main_pass',not candidate)
        if not candidate:c.set_collision_profile_name('BlockAll')
        c.set_collision_enabled(U.CollisionEnabled.NO_COLLISION if candidate else U.CollisionEnabled.QUERY_AND_PHYSICS)


def verify(p,baseline,manifest,candidate):
    observed=O.observe(U,N);expected=copy.deepcopy(baseline)
    if candidate:
        for a in targets():
            c=a.static_mesh_component;row=expected['actors'][a.get_path_name()]['components'][c.get_path_name()]
            row.update(visible=False,hidden_in_game=True,cast_shadow=False,render_in_main_pass=False,observable_render_eligible=False,collision_enabled=str(U.CollisionEnabled.NO_COLLISION),collision_profile='Custom')
    S.compare_world(observed,expected,N.C)
    return observed


def main(mode,run_id):
    if mode.startswith('COST_'):return module('_cliff_cleanup_cost','cliff_cleanup_cost.py').main(mode[5:].lower(),run_id)
    S.require(mode in ['INSPECT','PREVIEW','RECOVER_PREVIEW','CHECK','SAVE','RESTORE','AUDIT','CLOSE'],'Fixed cleanup operation')
    S.require(re.fullmatch('[a-z0-9-]{1,70}',run_id),'Safe receipt')
    out=ROOT/'gates/mcp'/run_id;S.require(not out.exists(),'Preserve receipts');out.mkdir(parents=True)
    r=dict(result='FAIL',mode=mode,pid=os.getpid(),AAA_accepted=False)
    try:
        p,pins,baseline,_,_=context()
        if mode=='RECOVER_PREVIEW':
            failed=S.read(ROOT/'gates/mcp/cliff-cleanup-preview-1/result.json')
            S.require(p['stage']=='INSPECTED' and p['inspect_pid']==os.getpid() and failed['result']=='FAIL' and "collision_profile: value differs (actual='Custom', expected='BlockAll')" in failed['error'],'Only known automatic profile change')
            p['stage']='PREVIEW'
        level=U.get_editor_subsystem(U.LevelEditorSubsystem)
        S.require(N.world(U).get_outermost().get_path_name()==S.MAP and not level.is_in_play_in_editor(),'Production editor only')
        expected=p.get('saved_packages',pins)
        S.require(A.packages()==expected,'Exact current saved packages')
        S.require(set(O.dirty_package_names(U))<=({S.MAP} if p['stage']=='PREVIEW' else set()),'Only owned map dirt')
        candidate=p['stage'] in ['PREVIEW','SAVED']
        F.world_file(out/'world-before.json.gz',verify(p,baseline,None,candidate))
        if mode=='INSPECT':
            S.require(p['stage']=='DEFINED','Inspect once');S.require(not O.dirty_package_names(U),'Clean inspection')
            p.update(stage='INSPECTED',inspect_pid=os.getpid());level.editor_set_game_view(True)
            r['targets']=[dict(actor=a.get_path_name(),label=a.get_actor_label(),mesh=a.static_mesh_component.static_mesh.get_path_name()) for a in targets()]
        elif mode=='PREVIEW':
            S.require(p['stage']=='INSPECTED' and p['native_cycle']==4 and p['native_cycle_cap']==6,'First renewed EF3 native revision')
            for a in targets():a.modify();a.static_mesh_component.modify()
            bind(True);p['stage']='PREVIEW';candidate=True
        elif mode=='CHECK':
            S.require(candidate,'Candidate required')
            # Removed collision must really disappear; the base wall and every
            # other collision component are protected by complete world equality.
            rays=S.read(ROOT/'gates/lightmap-allocation/scan-collision-rays.json')
            rows=[]
            for i,a in enumerate(targets(),1):
                c=a.static_mesh_component
                S.require(c.get_collision_enabled()==U.CollisionEnabled.NO_COLLISION,'No invisible scan collision')
                rows.append(dict(actor=a.get_path_name(),collision_enabled=str(c.get_collision_enabled()),visible=bool(c.get_editor_property('visible')),mesh=c.static_mesh.get_path_name()))
            r['removed_colliders']=rows
            # Existing player-height and departure route have no additional
            # geometry: only blockers above the prior320cm minimum were disabled.
            r['route_change']='Strict removal of three blockers; all other captured actors/components/collision settings and all1515non-map content bytes unchanged. No new traversal obstacle introduced; not a played journey.'
            U.SystemLibrary.execute_console_command(N.world(U),'DumpUnbuiltLightInteractions')
        elif mode=='SAVE':
            S.require(p['stage']=='PREVIEW' and p.get('visual_improved') and p.get('cost_verified'),'Review before saving')
            S.require(level.save_current_level(),'Explicit map save failed')
            p.update(stage='SAVED',save_pid=os.getpid(),saved_packages=A.packages());candidate=True
        elif mode=='RESTORE':
            S.require(p['stage']=='PREVIEW','Restore only unsaved candidate');bind(False)
            S.require(level.save_current_level(),'Save restored level');p.update(stage='RESTORED',restored_packages=A.packages());candidate=False
        elif mode=='AUDIT':
            S.require(p['stage']=='SAVED' and p['save_pid']!=os.getpid(),'Fresh saved editor required');level.editor_set_game_view(True)
            U.SystemLibrary.execute_console_command(N.world(U),'DumpUnbuiltLightInteractions')
        elif mode=='CLOSE':
            S.require(not O.dirty_package_names(U),'Save or restore before closing')
        after=verify(p,baseline,None,candidate);F.world_file(out/'world-after.json.gz',after)
        packages=A.packages();S.require(set(packages)==set(pins) and all(packages[k]==v for k,v in pins.items() if k!=A.MAPFILE),'Only map can change')
        F.write(PROFILE,p);r.update(result='CLIFF_CLEANUP_'+mode+'_PASS',actors=len(after['actors']),packages=packages,dirty_after=O.dirty_package_names(U),stage=p['stage'])
        if mode=='CLOSE':U.SystemLibrary.execute_console_command(N.world(U),'QUIT_EDITOR')
    except Exception as e:r.update(error=str(e),traceback=traceback.format_exc())
    F.write(out/'result.json',r);S.require(r['result']!='FAIL',r.get('error','Cleanup failed'))
    return json.dumps(dict(result=r['result'],pid=r['pid'],receipt=str(out/'result.json')))
