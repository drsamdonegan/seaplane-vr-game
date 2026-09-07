"""Final third cycle of the existing 64-tree trial; serial Unreal MCP only."""
from pathlib import Path
import copy,gzip,importlib.util,json,os,re,traceback
import unreal as U

ROOT=Path(__file__).resolve().parents[2]
PROFILE=ROOT/'scripts/game/pine_forest_trial.json'
ACTOR='/Game/SeaplaneVR/Maps/L_IslandJourney_V1.L_IslandJourney_V1:PersistentLevel.BP_VegHISM_C_75'
COMPONENT=ACTOR+'.HISM'
KEY='_seaplane_final_pine_trial'

def module(name,file):
    s=importlib.util.spec_from_file_location(name,ROOT/'scripts/game'/file);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m

F=module('_final_forest','pine_forest_trial.py');S,N,O,H,I=F.S,F.N,F.O,F.H,F.I
G=module('_final_poses','place_groundcover.py');M=module('_final_motion','pine_forest_motion.py')

def baseline(p):
    S.require(S.sha(ROOT/p['saved_world'])==p['saved_world_sha256'],'Saved partial world pin differs')
    return json.loads(gzip.decompress((ROOT/p['saved_world']).read_bytes()))

def verify(p,plan,observed,candidate):
    old=baseline(p);row=observed['actors'][ACTOR]['components'][COMPONENT];original=old['actors'][ACTOR]['components'][COMPONENT]
    expected=plan['candidate_poses'] if candidate else original['instance_local_transforms']
    pose_errors=G.verify_generated_poses(row['instance_local_transforms'],expected)
    S.require(row['instance_count']==64 and row['instance_transforms_sha256']==N.C.digest(row['instance_local_transforms']),'Count/digest differs')
    S.require(row['mesh']==(plan['mesh'] if candidate else original['mesh']),'Trial mesh differs')
    wanted=plan['material_array'] if candidate else original['materials']
    S.require(row['materials']==wanted and row['override_materials']==wanted,'Exact four/five material bindings required')
    heights=[]
    for actual,prior in zip(row['instance_local_transforms'],original['instance_local_transforms']):
        # Roots/quaternions retain the established float HISM pose tolerance.
        G.verify_generated_poses([actual[:7]+prior[7:]],[prior])
        h=(plan['candidate_height_cm'] if candidate else plan['old_height_cm'])*actual[9]
        expected_height=plan['old_height_cm']*prior[9];heights.append(abs(h-expected_height))
    S.require(max(heights)<.02,'Original tree heights differ by more than0.2mm')
    normalized=copy.deepcopy(observed);r=normalized['actors'][ACTOR]['components'][COMPONENT]
    for k in ['mesh','materials','override_materials','instance_local_transforms','instance_transforms_sha256']:r[k]=original[k]
    S.compare_world(normalized,old,N.C)
    return dict(pose_errors=pose_errors,height_max_error_cm=max(heights),allowed_component_fields=['mesh','materials','override_materials','instance_local_transforms','instance_transforms_sha256'])

def asset_pins():
    p=S.read(ROOT/'scripts/game/pine_cluster_native.json');S.require(p['phase']=='PREPARED_UNASSIGNED','Prepared candidate required')
    S.require(all(S.sha(ROOT/'unreal/SeaplaneVR/Content'/n)==v for n,v in p['prepared_package_sha256'].items()),'Candidate asset pin differs')
    return p

def protected_packages(allow_map=False):
    expected=S.read(ROOT/'gates/pine-cluster-native/content-after-save.json');content=ROOT/'unreal/SeaplaneVR/Content'
    actual={f.relative_to(content).as_posix():S.sha(f) for f in content.rglob('*') if f.is_file() and f.suffix in ['.uasset','.umap']}
    S.require(set(actual)==set(expected) and len(actual)==1220,'Current1220package scope required')
    S.require(all(actual[n]==v for n,v in expected.items() if not (allow_map and n=='SeaplaneVR/Maps/L_IslandJourney_V1.umap')),'Protected native package bytes differ')
    return actual

def make_plan(p,before):
    prepared=asset_pins();old=before['actors'][ACTOR]['components'][COMPONENT]
    mesh=U.load_asset(prepared['destination']+'/'+prepared['asset_name']);bounds=I.common.mesh_bounds(mesh)
    old_bounds=I.common.mesh_bounds(U.load_asset(old['mesh']))
    h=bounds['max_cm'][2]-bounds['min_cm'][2];old_h=old_bounds['max_cm'][2]-old_bounds['min_cm'][2]
    ratio=old_h/h;S.require(.99<ratio<1.02,'Unexpected height correction')
    poses=[pose[:7]+[v*ratio for v in pose[7:]] for pose in old['instance_local_transforms']]
    slots=[str(s.get_editor_property('imported_material_slot_name')) for s in mesh.get_editor_property('static_materials')]
    S.require(len(slots)==5 and len(poses)==64,'Fixed five-role64-tree candidate required')
    materials=[mesh.get_material(i).get_path_name() for i in range(5)]
    r=dict(mesh=mesh.get_path_name(),mesh_bounds=bounds,old_height_cm=old_h,candidate_height_cm=h,height_scale_ratio=ratio,
        candidate_poses=poses,material_array=materials,materials=dict(zip(slots,materials)),selected=[dict(new_pose=pose) for pose in poses])
    r['clearance']=F.clearance(p,r)
    return r

def native_facts(p,plan,candidate):
    actor=U.find_object(None,ACTOR);c=H.live_hism(actor)
    expected=copy.deepcopy(plan)
    if not candidate:
        old=baseline(p)['actors'][ACTOR]['components'][COMPONENT]
        expected['mesh']=old['mesh'];expected['selected']=[dict(new_pose=v) for v in old['instance_local_transforms']]
        slots=[str(s.get_editor_property('imported_material_slot_name')) for s in c.static_mesh.get_editor_property('static_materials')]
        expected['materials']=dict(zip(slots,old['materials']))
    return F.inspect_candidate(p,expected,actor)

def apply(p,plan,candidate):
    actor=U.find_object(None,ACTOR);c=H.live_hism(actor);actor.modify();c.modify()
    old=baseline(p)['actors'][ACTOR]['components'][COMPONENT]
    mesh=U.load_asset(plan['mesh'] if candidate else old['mesh']);materials=plan['material_array'] if candidate else old['materials']
    poses=plan['candidate_poses'] if candidate else old['instance_local_transforms']
    # Skip Blueprint reconstruction for this plain array edit; public setters
    # below invalidate the material/render state and keep the existing HISM.
    c.set_editor_property('override_materials',[],notify_mode=U.PropertyAccessChangeNotifyMode.NEVER)
    S.require(c.set_static_mesh(mesh),'Native mesh assignment failed')
    for i,path in enumerate(materials):c.set_material(i,U.load_asset(path))
    S.require(c.batch_update_instances_transforms(0,[F.transform(v) for v in poses],False,True,True),'Native height-preserving pose update failed')
    c.set_bounds_scale(1.0)
    S.require(H.live_hism(actor)==c and c.get_instance_count()==64,'HISM identity/count changed')

def main(mode,run_id):
    if mode in ['STATUS','RESTORE_DIAGNOSTIC']:
        return M.main('STATUS' if mode=='STATUS' else 'RESTORE',run_id)
    S.require(mode in ['INSPECT','APPLY','CHECK','RESTORE','SAVE','AUDIT','VIEW','START_COST','START_MOTION'],'Fixed final-trial mode required')
    S.require(re.fullmatch('[a-z0-9-]{1,70}',run_id),'Safe fresh ID required')
    out=ROOT/'gates/mcp'/run_id;S.require(not out.exists(),'Preserve previous trial evidence');out.mkdir(parents=True)
    r=dict(result='FAIL',mode=mode,pid=os.getpid(),AAA_accepted=False,mutation_started=False)
    try:
        p=S.read(PROFILE);S.require(p['maximum_visual_cycles']==3 and p['maximum_trees']==64,'Same existing trial required')
        S.require(not getattr(U,M.KEY,{}).get('active'),'Wait for current native diagnostic')
        asset_pins();world=N.world(U);level=U.get_editor_subsystem(U.LevelEditorSubsystem)
        S.require(world.get_outermost().get_path_name()==S.MAP and not level.is_in_play_in_editor(),'Production NoPIE editor required')
        dirty=O.dirty_package_names(U);S.require(set(dirty)<={S.MAP},'Unrelated dirty package')
        before=O.observe(U,N);F.world_file(out/'world-before.json.gz',before)
        r.update(dirty_before=dirty,helper_sha256=S.sha(Path(__file__)),motion_helper_sha256=S.sha(ROOT/'scripts/game/pine_forest_motion.py'))
        if mode=='INSPECT':
            S.require(p['phase']=='SAVED_PARTIAL' and p['visual_cycles_used']==2 and not dirty,'Inspected saved second-cycle trial required')
            S.compare_world(before,baseline(p),N.C);r['packages']=protected_packages()
            S.require(hasattr(U.PropertyAccessChangeNotifyMode,'NEVER'),'Supported non-notifying array update required')
            c=U.find_object(None,COMPONENT);r['setter_api']=c.set_editor_property.__doc__
            r['batch_update_api']=c.batch_update_instances_transforms.__doc__
            plan=make_plan(p,before);F.write(out/'plan.json',plan)
            r['saved_candidate']=native_facts(p,plan,False)
            p['final_candidate']=dict(stage='READY',inspect_run=run_id,inspect_pid=os.getpid(),plan_file=(out/'plan.json').relative_to(ROOT).as_posix(),plan_sha256=S.sha(out/'plan.json'),original_game_view=bool(level.editor_get_game_view()))
            F.write(PROFILE,p)
        else:
            final=p['final_candidate'];S.require(S.sha(ROOT/final['plan_file'])==final['plan_sha256'],'Final candidate plan changed')
            plan=S.read(ROOT/final['plan_file']);active=final['stage'] in ['PREVIEW','SAVED']
            if mode!='RESTORE':r['preservation_before']=verify(p,plan,before,active)
            if mode=='APPLY':
                S.require(final['stage']=='READY' and p['visual_cycles_used']==2 and final['inspect_pid']==os.getpid() and not dirty,'Current inspected final cycle required')
                prior=S.read(ROOT/'gates/mcp'/final['inspect_run']/'result.json');S.require(prior['result']=='PINE_FINAL_INSPECT_PASS' and prior['helper_sha256']==r['helper_sha256'],'Current helper inspection required')
                protected_packages();r['clearance']=F.clearance(p,plan)
                p['visual_cycles_used']=3;p['phase']='PREVIEW_FINAL';final['stage']='PREVIEW';final['apply_run']=run_id
                F.write(PROFILE,p);r['mutation_started']=True;apply(p,plan,True);active=True
            elif mode=='RESTORE':
                S.require(final['stage']=='PREVIEW' and p['visual_cycles_used']==3,'Only the third preview may restore')
                r['mutation_started']=True;apply(p,plan,False);active=False
                r['preservation_restored']=verify(p,plan,O.observe(U,N),False)
                S.require(level.save_current_level(),'Explicit restored partial save failed')
                final['stage']='RESTORED';p['phase']='PARKED';final['restore_run']=run_id
                level.editor_set_game_view(final['original_game_view']);F.write(PROFILE,p)
            elif mode=='SAVE':
                S.require(active and final.get('visual_verdict')=='IMPROVED' and final.get('cost_verdict')=='IMPROVED','Native visual and cost reviews required before save')
                S.require(level.save_current_level(),'Explicit final trial save failed')
                final['stage']='SAVED';final['save_run']=run_id;p['phase']='SAVED_PARTIAL';F.write(PROFILE,p)
                level.editor_set_game_view(final['original_game_view'])
            elif mode=='VIEW':level.editor_set_game_view(True)
            elif mode in ['START_COST','START_MOTION']:
                S.require(active and p['visual_cycles_used']==3,'Final preview required')
                c=U.find_object(None,COMPONENT);r['candidate']=dict(actor=ACTOR,component=COMPONENT,mesh=c.static_mesh.get_path_name(),instances=64)
                return M.start(mode,run_id,out,r,world,level,allowed_dirty_packages=dirty)
            r['preservation_after']=verify(p,plan,O.observe(U,N),active)
            r['candidate']=native_facts(p,plan,active)
            if active:r['clearance']=F.clearance(p,plan)
            if mode in ['RESTORE','SAVE','AUDIT']:r['packages']=protected_packages(allow_map=True)
            if mode=='AUDIT':
                S.require(final['stage']=='RESTORED' and p['phase']=='PARKED','Recorded restored partial required')
                restore=S.read(ROOT/'gates/mcp'/final['restore_run']/'result.json')
                S.require(restore['result']=='PINE_FINAL_RESTORE_PASS' and restore['pid']!=os.getpid(),'Fresh process after successful restore required')
                S.require(S.sha(ROOT/final['restored_world'])==final['restored_world_sha256'],'Restored world pin differs')
                S.require(r['packages']['SeaplaneVR/Maps/L_IslandJourney_V1.umap']==final['restored_map_sha256'],'Restored map pin differs')
                S.compare_world(O.observe(U,N),json.loads(gzip.decompress((ROOT/final['restored_world']).read_bytes())),N.C)
                path=plan['mesh'].split('.')[0]
                r['candidate_referencers']=list(U.EditorAssetLibrary.find_package_referencers_for_asset(path,True))
                S.require(not r['candidate_referencers'],'Rejected tree mesh remains referenced')
        after=O.observe(U,N);F.world_file(out/'world-after.json.gz',after)
        r['dirty_after']=O.dirty_package_names(U);r['actors']=len(after['actors'])
        S.require(set(r['dirty_after'])<=({S.MAP} if p.get('final_candidate',{}).get('stage')=='PREVIEW' else set()),'Unexpected resulting dirtiness')
        r['result']='PINE_FINAL_'+mode+'_PASS'
    except Exception as e:r.update(error=str(e),traceback=traceback.format_exc())
    F.write(out/'result.json',r);S.require(r['result']!='FAIL',r.get('error','Final trial failed'))
    return json.dumps(dict(result=r['result'],receipt=str(out/'result.json'),pid=r['pid']))
