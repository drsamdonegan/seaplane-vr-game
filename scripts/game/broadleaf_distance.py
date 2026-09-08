"""Inspect and reversibly compare the saved grove's native LOD policy."""
from pathlib import Path
import gzip,importlib.util,json,math,os,re,traceback
import unreal as U
ROOT=Path(__file__).resolve().parents[2]
spec=importlib.util.spec_from_file_location('_crown_distance_shared',ROOT/'scripts/game/broadleaf_trial.py');B=importlib.util.module_from_spec(spec);spec.loader.exec_module(B)
S,N,O,F,A,H=B.S,B.N,B.O,B.F,B.A,B.H
KEY='_seaplane_crown_distance'

def policies():
    return {c.get_path_name():dict(scale=c.get_lod_distance_scale(),forced=c.get_editor_property('forced_lod_model')) for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors() for c in a.get_components_by_class(U.HierarchicalInstancedStaticMeshComponent)}

def policy(mode,run_id):
    C=F.module('_crown_policy_cost','broadleaf_cost.py')
    M=F.module('_crown_policy_motion','pine_forest_motion.py');M.KEY='_seaplane_crown_policy_motion_state';M.TARGET=[8000.,-23000.,4800.];M.AXIS=[0.,-8000.,1200.];M.LENGTH=math.sqrt(sum(v*v for v in M.AXIS))
    if mode in ['MOTION_STATUS','MOTION_CANCEL']:return M.main('STATUS' if mode=='MOTION_STATUS' else 'RESTORE',run_id)
    if mode in ['STATUS','CANCEL_COST']:return C.main('STATUS' if mode=='STATUS' else 'RESTORE',run_id)
    S.require(mode in ['INSPECT_POLICY','APPLY','CHECK','COST','MOTION','SAVE','AUDIT','REVERT_POLICY','VIEW_POLICY','FINISH_POLICY'] and re.fullmatch('[a-z0-9-]{1,70}',run_id),'Fixed policy operation required')
    S.require(not getattr(U,C.KEY,{}).get('active'),'Cost callback still active')
    S.require(not getattr(U,M.KEY,{}).get('active'),'Motion callback still active')
    out=ROOT/'gates/mcp'/run_id;S.require(not out.exists(),'Fresh policy receipt required');out.mkdir(parents=True);r=dict(result='FAIL',mode=mode,pid=os.getpid(),AAA_accepted=False)
    try:
        p=S.read(B.PROFILE);d=p['distance_policy'];prior=S.read(ROOT/p['trial_saved_receipt']);world=N.world(U);level=U.get_editor_subsystem(U.LevelEditorSubsystem)
        S.require(world.get_outermost().get_path_name()==S.MAP and not level.is_in_play_in_editor() and not O.dirty_package_names(U),'Clean production required')
        c=U.find_object(None,prior['candidate']['actor']+'.HISM');S.require(isinstance(c,U.HierarchicalInstancedStaticMeshComponent),'Exact current HISM required')
        plan=S.read(ROOT/p['trial_plan']);r['candidate']=B.candidate(p,plan,c.get_owner());before=O.observe(U,N)
        baseline=json.loads(gzip.decompress((ROOT/p['trial_saved_receipt']).with_name('world-after.json.gz').read_bytes()));S.compare_world(before,baseline,N.C);F.world_file(out/'world-before.json.gz',before)
        pins=S.read(ROOT/d['saved_receipt'])['packages'] if d['stage']=='SAVED' else prior['packages'];S.require(A.packages()==pins,'Pinned native bytes differ')
        expected=d['candidate_scale'] if d['stage'] in ['PREVIEW','SAVED'] else d['original_scale'];S.require(abs(c.get_lod_distance_scale()-expected)<1e-7 and c.get_editor_property('forced_lod_model')==0,'Explicit automatic LOD policy differs')
        r['policies_before']=policies()
        if mode=='INSPECT_POLICY':
            S.require(d['stage']=='DEFINED','New inspected policy required');d.update(inspect_pid=os.getpid(),baseline_policies=r['policies_before'],inspection_game_view=bool(level.editor_get_game_view()),original_game_view=p['original_game_view'])
        else:
            S.require(d.get('baseline_policies'),'Inspected policy scope required')
            wanted={k:dict(v) for k,v in d['baseline_policies'].items()};wanted[c.get_path_name()]['scale']=c.get_lod_distance_scale();N.C.equal(r['policies_before'],wanted,'All current HISM policy fields')
            if mode=='APPLY':
                S.require(d['stage']=='DEFINED' and d['inspect_pid']==os.getpid() and p['native_visual_cycles_used']==1,'Second native visual cycle required')
                c.set_lod_distance_scale(d['candidate_scale']);d['stage']='PREVIEW';p['native_visual_cycles_used']=2;level.editor_set_game_view(True)
            elif mode=='COST':
                S.require(d['stage']=='PREVIEW','Inspected preview required')
                v=next(v for v in S.read(ROOT/'gates/forest-native/views.json')['views'] if v['name']=='crown-distance')['arguments']['captureTransform'];loc,rot=v['location'],v['rotation']
                setup=dict(runs={'START':dict(group='coastal_crowns_scale02')},orders={'START':['enabled','disabled','disabled','enabled','enabled','disabled']},camera=dict(location_cm=[loc[k] for k in ['x','y','z']],rotation_deg=[rot[k] for k in ['pitch','yaw','roll']]),capture_frames=240,watchdog_seconds=120)
                r['instance_lod_scale']=c.get_lod_distance_scale();r['cost_scope']='Same64 broadleaf crowns with distance scale0.2, visible minus hidden at held80m. Includes shadow contribution; monoscopic editor only.'
                return C.start('START',run_id,out,r,setup,world,level,[c],before,pins)
            elif mode=='MOTION':
                S.require(d['stage']=='PREVIEW','Inspected policy preview required')
                r['candidate']['component']=c.get_path_name();r['instance_lod_scale']=c.get_lod_distance_scale();r['motion_helper_sha256']=S.sha(ROOT/'scripts/game/pine_forest_motion.py')
                return M.start('START_MOTION',run_id,out,r,world,level)
            elif mode=='SAVE':
                S.require(d['stage']=='PREVIEW' and d.get('visual_verdict')=='IMPROVED' and d.get('cost_verdict')=='IMPROVED','Reviewed visual and cost improvement required')
                c.modify();S.require(level.save_current_level(),'Explicit policy save failed');d.update(stage='SAVED',saved_receipt=(out/'result.json').relative_to(ROOT).as_posix(),save_pid=os.getpid());level.editor_set_game_view(d['original_game_view'])
            elif mode=='REVERT_POLICY':
                S.require(d['stage']=='PREVIEW','Preview required for restoration');c.set_lod_distance_scale(d['original_scale']);d['stage']='RESTORED';level.editor_set_game_view(d['original_game_view'])
            elif mode=='AUDIT':
                S.require(d['stage']=='SAVED' and d['save_pid']!=os.getpid(),'Fresh saved policy required');N.C.equal(r['candidate'],S.read(ROOT/d['saved_receipt'])['candidate'],'Fresh unchanged candidate geometry/settings')
            elif mode=='VIEW_POLICY':level.editor_set_game_view(True)
            elif mode=='FINISH_POLICY':level.editor_set_game_view(d['original_game_view'])
        after=O.observe(U,N);S.compare_world(after,before,N.C);F.world_file(out/'world-after.json.gz',after)
        r['policies_after']=policies();wanted={k:dict(v) for k,v in d['baseline_policies'].items()};wanted[c.get_path_name()]['scale']=c.get_lod_distance_scale();N.C.equal(r['policies_after'],wanted,'Preserve every other HISM policy')
        expected=d['candidate_scale'] if d['stage'] in ['PREVIEW','SAVED'] else d['original_scale'];S.require(abs(c.get_lod_distance_scale()-expected)<1e-7,'Final candidate scale differs')
        r.update(result='BROADLEAF_POLICY_'+mode+'_PASS',packages=A.packages(),dirty_after=O.dirty_package_names(U),instance_lod_scale=c.get_lod_distance_scale(),actors=len(after['actors']))
        S.require(not r['dirty_after'],'Unexpected dirty package');S.require(all(r['packages'][k]==v for k,v in pins.items() if k!=A.MAPFILE),'Non-map package bytes differ');F.write(B.PROFILE,p)
    except Exception as e:r.update(error=str(e),traceback=traceback.format_exc())
    F.write(out/'result.json',r);S.require(r['result']!='FAIL',r.get('error','Policy operation failed'));return json.dumps(dict(result=r['result'],receipt=str(out/'result.json'),pid=r['pid']))

def main(mode,run_id):
    if mode not in ['INSPECT','LAST','AUTO','FINISH']:return policy(mode,run_id)
    S.require(mode in ['INSPECT','LAST','AUTO','FINISH'] and re.fullmatch('[a-z0-9-]{1,70}',run_id),'Fixed LOD inspection/control required')
    S.require(not getattr(U,'_seaplane_broadleaf_cost_state',{}).get('active'),'Native cost still active')
    out=ROOT/'gates/mcp'/run_id;S.require(not out.exists(),'Preserve prior receipts');out.mkdir(parents=True)
    r=dict(result='FAIL',mode=mode,pid=os.getpid(),diagnostic_only=True,visual_cycles_used=0)
    try:
        p=S.read(B.PROFILE);prior=S.read(ROOT/p['trial_saved_receipt']);world=N.world(U);level=U.get_editor_subsystem(U.LevelEditorSubsystem)
        S.require(p['stage']=='SAVED' and world.get_outermost().get_path_name()==S.MAP and not level.is_in_play_in_editor() and not O.dirty_package_names(U),'Clean saved production required')
        S.require(A.packages()==prior['packages'],'Saved1265 native package bytes required')
        actors=[a for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors() if a.get_actor_label()==p['scene_label']];S.require(len(actors)==1,'Exact saved grove required');c=H.live_hism(actors[0])
        before=O.observe(U,N);F.world_file(out/'world-before.json.gz',before)
        baseline=json.loads(gzip.decompress((ROOT/p['trial_saved_receipt']).with_name('world-after.json.gz').read_bytes()))
        state=getattr(U,KEY,{})
        forced=c.get_editor_property('forced_lod_model');r['forced_before']=forced
        if mode=='INSPECT':
            S.require(forced==0 and not state,'Original automatic LOD policy required');S.compare_world(before,baseline,N.C)
            plan=S.read(ROOT/p['trial_plan']);r['candidate']=B.candidate(p,plan,actors[0]);bounds=c.static_mesh.get_bounds();r['mesh_bounds']=dict(origin=[bounds.origin.x,bounds.origin.y,bounds.origin.z],extent=[bounds.box_extent.x,bounds.box_extent.y,bounds.box_extent.z],sphere_radius_cm=bounds.sphere_radius)
            r['api']={name:str(getattr(c,name).__doc__) if hasattr(c,name) else None for name in ['get_lod_distance_scale','set_lod_distance_scale','set_forced_lod_model']}
            S.require(all(r['api'].values()),'Observed public LOD APIs required')
            r['instance_lod_scale']=c.get_lod_distance_scale();r['cvars']={name:U.SystemLibrary.get_console_variable_string_value(name) for name in ['foliage.ForceLOD','foliage.LODDistanceScale','foliage.RandomLODRange','r.StaticMeshLODDistanceScale']}
            scales=[v['new_pose'][7] for v in plan['selected']];radius=bounds.sphere_radius*(min(scales)+max(scales))*.5
            r['prediction']=dict(scope='Engine-source prediction for built HISM average instance scale, FOV90 and2038x788 held desktop projection; not render-thread selected-LOD proof.',average_scaled_radius_cm=radius,transition_distances_m=[(2038/788)*radius/screen/100*r['instance_lod_scale']*float(r['cvars']['foliage.LODDistanceScale']) for screen in r['candidate']['screen_sizes'][1:]])
            state=dict(pid=os.getpid(),component=c.get_path_name(),original_game_view=bool(level.editor_get_game_view()),original_forced=forced,packages=prior['packages'],baseline=before,active_last=False)
            setattr(U,KEY,state)
        else:
            S.require(state and state['pid']==os.getpid() and c.get_path_name()==state['component'],'Current inspected group required')
            S.require(forced==(3 if state['active_last'] else 0),'Expected diagnostic LOD state required')
            if mode in ['LAST','AUTO']:
                target=3 if mode=='LAST' else 0;c.set_forced_lod_model(target);S.require(c.get_editor_property('forced_lod_model')==target,'LOD control readback');state['active_last']=target==3;level.editor_set_game_view(True)
            elif mode=='FINISH':
                c.set_forced_lod_model(state['original_forced']);level.editor_set_game_view(state['original_game_view']);state['active_last']=False
        after=O.observe(U,N)
        # The shared observer does not include ForcedLodModel. Its value is
        # explicitly checked above; all observed fields still must match.
        S.compare_world(after,baseline,N.C)
        r.update(forced_after=c.get_editor_property('forced_lod_model'),instance_lod_scale_after=c.get_lod_distance_scale(),dirty_after=O.dirty_package_names(U),result='BROADLEAF_DISTANCE_'+mode+'_PASS')
        S.require(not r['dirty_after'] and A.packages()==prior['packages'],'No native save or unrelated state change allowed');F.world_file(out/'world-after.json.gz',after)
    except Exception as e:r.update(error=str(e),traceback=traceback.format_exc())
    F.write(out/'result.json',r);S.require(r['result']!='FAIL',r.get('error','LOD inspection failed'));return json.dumps(dict(result=r['result'],pid=r['pid'],receipt=str(out/'result.json')))
