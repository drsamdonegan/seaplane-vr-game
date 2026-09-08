"""Bounded coastal broadleaf placement through serial Unreal MCP."""
from pathlib import Path
import copy, gzip, importlib.util, json, math, os, re, traceback
import unreal as U
ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location('_crown_native', ROOT/'scripts/game/broadleaf_native.py')
B = importlib.util.module_from_spec(spec); spec.loader.exec_module(B)
S,N,O,F,I,A = B.S,B.N,B.O,B.F,B.I,B.A
H = F.H
PROFILE = B.PROFILE

def assets(p):
    mesh = U.load_asset(B.asset(p,'SM_CoastalCrown_02'))
    S.require(isinstance(mesh,U.StaticMesh),'Prepared mesh required')
    return dict(mesh=mesh,bounds=I.common.mesh_bounds(mesh),materials={str(v.get_editor_property('imported_material_slot_name')):mesh.get_material(i).get_path_name() for i,v in enumerate(mesh.get_editor_property('static_materials'))})

def inspect_plan(p,before,prepared,world,actors):
    # The older pine's 0.8..3.5 scale interval describes a different source height.
    # This crown instead verifies its intended invariant: unchanged native height.
    rows=[];bounds={}
    for ap,a in before['actors'].items():
        for cp,row in a['components'].items():
            if '/CanopyNormals_V1/' not in str(row.get('mesh','')) or 'small_tree' in row['mesh']:continue
            c=U.find_object(None,cp);S.require(isinstance(c,U.HierarchicalInstancedStaticMeshComponent),'Original HISM required')
            N.C.equal(row['world_transform'],N.C.IDENTITY,'Identity original forest')
            S.require(c.get_collision_enabled()==U.CollisionEnabled.NO_COLLISION and list(c.get_cull_distances())==[0,220000] and c.get_editor_property('forced_lod_model')==0,'Original forest settings differ')
            bounds[row['mesh']]=I.common.mesh_bounds(c.static_mesh)
            for i,pose in enumerate(row['instance_local_transforms']):rows.append((math.dist(pose[:2],p['selection_center_xy_cm']),cp,i,ap,pose,row['mesh']))
    rows.sort(key=lambda v:v[:3]);height=prepared['bounds']['max_cm'][2]-prepared['bounds']['min_cm'][2];selected=[]
    S.require(height>0,'Nonzero prepared height required')
    for distance,cp,i,ap,pose,mesh in rows[:p['maximum_trees']]:
        old=(bounds[mesh]['max_cm'][2]-bounds[mesh]['min_cm'][2])*pose[9];scale=old/height
        S.require(math.isfinite(scale) and scale>0 and abs(scale*height-old)<0.00001,'Preserve each original native height')
        selected.append(dict(actor=ap,component=cp,index=i,original_pose=pose,new_pose=pose[:7]+[scale]*3,original_mesh=mesh,height_cm=old,distance_to_selection_center_cm=distance))
    S.require(len(selected)==64,'Exactly64 original trees required')
    return dict(schema='coastal-broadleaf-forest-plan-v1',pid=os.getpid(),selected=selected,mesh=prepared['mesh'].get_path_name(),materials=prepared['materials'],mesh_bounds=prepared['bounds'],original_mesh_bounds=bounds,scale_range=[min(v['new_pose'][7] for v in selected),max(v['new_pose'][7] for v in selected)],camera_survey=[dict(name=n,xy_cm=xy,ground=F.ground_hit(world,actors,xy)) for n,xy in p['camera_survey_xy_cm'].items()],maximum_visual_cycles=3,broad_rollout=False)

def candidate(p,plan,actor):
    c = H.live_hism(actor)
    G = F.module('_crown_pose','place_groundcover.py')
    poses = [H.observed_pose(c.get_instance_transform(i,True)) for i in range(c.get_instance_count())]
    errors = G.verify_generated_poses(poses,[v['new_pose'] for v in plan['selected']])
    S.require(actor.get_actor_label()==p['scene_label'] and [str(v) for v in actor.tags]==[p['scene_tag']],'Candidate identity differs')
    N.C.equal(H.observed_pose(actor.get_actor_transform()),N.C.IDENTITY,'Identity candidate actor')
    N.C.equal(H.observed_pose(c.get_world_transform()),N.C.IDENTITY,'Identity candidate component')
    S.require(c.static_mesh.get_path_name()==plan['mesh'] and c.get_instance_count()==64,'Exact prepared mesh and 64 trees required')
    S.require(c.get_collision_enabled()==U.CollisionEnabled.NO_COLLISION and str(c.get_collision_profile_name())=='NoCollision' and not c.is_simulating_physics() and not c.get_editor_property('generate_overlap_events'),'Render-only forest required')
    S.require(list(c.get_cull_distances())==[p['start_cull_distance_cm'],p['end_cull_distance_cm']] and c.get_editor_property('forced_lod_model')==0,'Original automatic LOD/culls required')
    S.require(all(c.get_editor_property(k) for k in ['visible','render_in_main_pass','cast_shadow','cast_dynamic_shadow']) and not c.get_editor_property('hidden_in_game'),'Candidate visibility/shadows differ')
    S.require(c.get_editor_property('instancing_random_seed')==p['instancing_seed'],'Deterministic seed differs')
    mats={str(v.get_editor_property('imported_material_slot_name')):c.get_material(i).get_path_name() for i,v in enumerate(c.static_mesh.get_editor_property('static_materials'))}
    S.require(mats==plan['materials'] and len(mats)==3,'Three source roles required')
    return dict(actor=actor.get_path_name(),poses=poses,pose_errors=errors,materials=mats,bounds=G.instance_bounds(c,64,I),lod_triangles=[c.static_mesh.get_num_triangles(i) for i in range(4)],screen_sizes=list(U.get_editor_subsystem(U.StaticMeshEditorSubsystem).get_lod_screen_sizes(c.static_mesh)))

def main(mode,run_id):
    if mode.startswith('FAR_'):
        spec=importlib.util.spec_from_file_location('_crown_far_trial',ROOT/'scripts/game/broadleaf_impostor_trial.py');module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);return module.main(mode[4:],run_id)
    if mode.startswith('IMP_'):
        spec=importlib.util.spec_from_file_location('_crown_impostor',ROOT/'scripts/game/broadleaf_impostor.py');module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);return module.main(mode[4:],run_id)
    if mode.startswith('DIST_'):
        spec=importlib.util.spec_from_file_location('_crown_distance',ROOT/'scripts/game/broadleaf_distance.py');module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);return module.main(mode[5:],run_id)
    if mode.startswith('COST_'):
        spec=importlib.util.spec_from_file_location('_crown_cost',ROOT/'scripts/game/broadleaf_cost.py');module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);return module.main(mode[5:],run_id)
    S.require(not getattr(U,'_seaplane_broadleaf_cost_state',{}).get('active'),'Native cost run still active')
    S.require(mode in ['INSPECT','VIEW','PREVIEW','CHECK','SAVE','AUDIT','RESTORE','FINISH'] and re.fullmatch('[a-z0-9-]{1,70}',run_id),'Fixed bounded operation required')
    out=ROOT/'gates/mcp'/run_id;S.require(not out.exists(),'Preserve prior receipts');out.mkdir(parents=True)
    r=dict(result='FAIL',mode=mode,pid=os.getpid(),AAA_accepted=False,broad_rollout=False)
    try:
        p=S.read(PROFILE);level=U.get_editor_subsystem(U.LevelEditorSubsystem);sub=U.get_editor_subsystem(U.EditorActorSubsystem)
        S.require(N.world(U).get_outermost().get_path_name()==S.MAP and not level.is_in_play_in_editor(),'Production NoPIE editor required')
        S.require(p['maximum_trees']==64 and p['native_visual_cycle_cap']==3,'Bounded scope required')
        before=O.observe(U,N);F.world_file(out/'world-before.json.gz',before)
        r.update(helper_sha256=S.sha(Path(__file__)),profile_sha256=S.sha(PROFILE),dirty_before=O.dirty_package_names(U))
        S.require(set(r['dirty_before'])<=({S.MAP} if p['stage']=='NATIVE_PREVIEW' else set()),'Unexpected dirty packages')
        prepared=S.read(ROOT/'gates/mcp/broadleaf-readback-3/result.json')['packages']
        current=A.packages();S.require(set(current)==set(prepared),'Native package inventory differs')
        S.require(all(current[k]==v for k,v in prepared.items() if k!='SeaplaneVR/Maps/L_IslandJourney_V1.umap'),'Prepared or unrelated native bytes differ')
        baseline=json.loads(gzip.decompress((ROOT/p['trial_baseline_world']).read_bytes()))
        plan=S.read(ROOT/p['trial_plan']) if p.get('trial_plan') else None
        if plan:S.require(S.sha(ROOT/p['trial_plan'])==p['trial_plan_sha256'],'Pinned plan differs')
        owned=[a for a in sub.get_all_level_actors() if a.get_actor_label()==p['scene_label']]
        if plan:F.verify_world(p,plan,before,baseline,bool(owned))
        else:S.compare_world(before,baseline,N.C)
        if mode=='INSPECT':
            S.require(p['stage']=='PREPARED_UNASSIGNED' and not owned,'Unassigned preparation required')
            S.require(current==prepared and os.getpid()!=p['save_pid'],'Fresh preparation and all bytes required')
            r['fresh_mesh']=B.mesh_facts(p,S.read(ROOT/p['source_directory']/'manifest.json'))
            r['fresh_textures']=B.texture_facts(p)
            r['blueprint_scope']=H.blueprint_primitive_scope();r['hism_bindings']=H.hism_python_bindings()
            S.require(all(r['hism_bindings'].values()),'Native HISM API required')
            plan=inspect_plan(p,before,assets(p),N.world(U),list(sub.get_all_level_actors()))
            plan.update(schema='coastal-broadleaf-forest-plan-v1',height_policy='Preserve original root/quaternion and all-LOD height with uniform broadleaf scale.')
            r['clearance']=F.clearance(p,plan);F.write(out/'plan.json',plan)
            p.update(trial_plan=(out/'plan.json').relative_to(ROOT).as_posix(),trial_plan_sha256=S.sha(out/'plan.json'),original_selection=[a.get_path_name() for a in sub.get_selected_level_actors()],original_game_view=bool(level.editor_get_game_view()))
            r['plan']=plan
        elif mode=='VIEW':level.editor_set_game_view(True)
        elif mode=='PREVIEW':
            S.require(p['stage']=='PREPARED_UNASSIGNED' and plan['pid']==os.getpid() and not owned and p['native_visual_cycles_used']<3,'Current inspected preview required')
            r['clearance']=F.clearance(p,plan)
            blueprint=U.EditorAssetLibrary.load_blueprint_class(H.c.BP);S.require(blueprint,'Existing HISM Blueprint required')
            actor=sub.spawn_actor_from_class(blueprint,U.Vector(),U.Rotator(pitch=0,yaw=0,roll=0));S.require(actor and actor.get_class()==blueprint,'HISM spawn failed')
            actor.set_actor_label(p['scene_label']);actor.set_editor_property('tags',[U.Name(p['scene_tag'])]);actor.set_folder_path(U.Name('SeaplaneVR/Environment/CoastalCrownTrial'))
            r['construction_steps']=[]
            H.populate_hism(actor,dict(derivative_mesh_proposed=plan['mesh'],material_mapping=plan['materials']),{k:p[k] for k in ['cast_shadow','instancing_seed','start_cull_distance_cm','end_cull_distance_cm']},[F.transform(v['new_pose']) for v in plan['selected']],r['construction_steps'])
            r['candidate']=candidate(p,plan,actor)
            for (ap,cp),indices in F.selected_groups(plan).items():
                c=U.find_object(None,cp);c.modify();S.require(c.remove_instances(indices),'Original selected removal failed');c.set_bounds_scale(1)
            owned=[actor];p.update(stage='NATIVE_PREVIEW',native_visual_cycles_used=p['native_visual_cycles_used']+1)
            sub.set_selected_level_actors([U.find_object(None,v) for v in p['original_selection']])
        elif mode in ['CHECK','SAVE','AUDIT']:
            S.require(len(owned)==1,'One current candidate required');r['candidate']=candidate(p,plan,owned[0]);r['clearance']=F.clearance(p,plan)
        elif mode=='RESTORE':
            S.require(len(owned)==1 and p['stage']=='NATIVE_PREVIEW','One trial to restore')
            for ap,cp in F.selected_groups(plan):
                c=U.find_object(None,cp);c.modify();c.clear_instances();c.add_instances([F.transform(v) for v in baseline['actors'][ap]['components'][cp]['instance_local_transforms']],False,False,False);c.set_bounds_scale(1)
            S.require(sub.destroy_actor(owned[0]),'Owned trial removal failed');owned=[];p['stage']='RESTORED'
        after=O.observe(U,N);F.verify_world(p,plan,after,baseline,bool(owned))
        if mode in ['SAVE','RESTORE']:
            if mode=='SAVE':S.require(p.get('native_visual_verdict')=='PARTIAL_IMPROVEMENT','Reviewed native improvement required')
            S.require(level.save_current_level(),'Explicit level save failed');p['stage']='SAVED' if mode=='SAVE' else 'RESTORED'
            level.editor_set_game_view(p['original_game_view'])
            S.compare_world(O.observe(U,N),after,N.C)
            p.update(trial_saved_receipt=(out/'result.json').relative_to(ROOT).as_posix(),trial_save_pid=os.getpid())
        if mode=='FINISH':level.editor_set_game_view(p['original_game_view'])
        if mode=='AUDIT':
            prior=S.read(ROOT/p['trial_saved_receipt']);S.require(prior['pid']!=os.getpid() and prior['result']=='BROADLEAF_FOREST_SAVE_PASS','Fresh saved check required')
            N.C.equal(r['candidate'],prior['candidate'],'Fresh candidate facts');S.require(A.packages()==prior['packages'],'Fresh saved native bytes differ')
        F.world_file(out/'world-after.json.gz',after)
        r.update(actors=len(after['actors']),packages=A.packages(),dirty_after=O.dirty_package_names(U),result='BROADLEAF_FOREST_'+mode+'_PASS')
        S.require(set(r['dirty_after'])<=({S.MAP} if p['stage']=='NATIVE_PREVIEW' else set()),'Unexpected final dirtiness')
        F.write(PROFILE,p)
    except Exception as e:r.update(error=str(e),traceback=traceback.format_exc())
    F.write(out/'result.json',r);S.require(r['result']!='FAIL',r.get('error','Forest operation failed'))
    return json.dumps(dict(result=r['result'],pid=r['pid'],receipt=str(out/'result.json')))
