"""Bounded corrected-pine forest trial through serial Unreal MCP."""
from pathlib import Path
import copy
import gzip
import importlib.util
import json
import math
import os
import re
import traceback
import unreal as U

ROOT = Path(__file__).resolve().parents[2]
PROFILE = ROOT/'scripts/game/pine_forest_trial.json'


def module(name,file):
    spec = importlib.util.spec_from_file_location(name,ROOT/'scripts/game'/file)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


S = module('_forest_shared','environment_shore_rocks.py')
N = module('_forest_nav','make_navigation_scene.py')
O = module('_forest_observe','assign_production_cockpit.py')
H = module('_forest_hism','place_foliage_rollout.py')
Q = module('_forest_ground','probe_journey_spawn.py')
I = module('_forest_mesh','import_navigation_runtime.py')


def write(path,value):
    path.write_text(json.dumps(value,indent=2,default=str),encoding='utf-8')


def world_file(path,value):
    path.write_bytes(gzip.compress(json.dumps(value,sort_keys=True).encode(),mtime=0))


def transform(pose):
    result = U.Transform()
    result.translation,result.rotation,result.scale3d = U.Vector(*pose[:3]),U.Quat(*pose[3:7]),U.Vector(*pose[7:])
    return result


def source_assets(p):
    result = {}
    for role,path in p['assets'].items():
        file = ROOT/'unreal/SeaplaneVR/Content'/(path.removeprefix('/Game/')+'.uasset')
        S.require(S.sha(file)==p['asset_sha256'][role],'Pinned prepared asset differs: '+role)
        result[role] = U.load_asset(path)
    S.require(isinstance(result['mesh'],U.StaticMesh) and isinstance(result['leaves'],U.Material),'Prepared tree/material missing')
    mesh = result['mesh']
    result['bounds'] = I.common.mesh_bounds(mesh)
    result['materials'] = {str(slot.get_editor_property('imported_material_slot_name')):
        (result['leaves'] if str(slot.get_editor_property('imported_material_slot_name'))=='pine_tree_01_twig' else mesh.get_material(i)).get_path_name()
        for i,slot in enumerate(mesh.get_editor_property('static_materials'))}
    S.require(len(result['materials'])==4,'Four source material roles required')
    return result


def ground_hit(world,all_actors,xy):
    grounds = [a for a in all_actors if any('SM_NAV_' in str(c.static_mesh) for c in a.get_components_by_class(U.StaticMeshComponent))]
    ignored = [a for a in all_actors if a not in grounds]
    return Q.hit_record(U,U.SystemLibrary.line_trace_single_by_profile(world,U.Vector(*xy,20000),U.Vector(*xy,-200),
        U.Name('PhysicsActor'),True,ignored,U.DrawDebugTrace.NONE,False))


def inspect_plan(p,before,assets,world,actors):
    candidates = []
    original_bounds = {}
    for ap,a in before['actors'].items():
        for cp,row in a['components'].items():
            if '/CanopyNormals_V1/' not in str(row.get('mesh','')) or 'small_tree' in row['mesh']:
                continue
            c = U.find_object(None,cp)
            S.require(isinstance(c,U.HierarchicalInstancedStaticMeshComponent),'Original HISM required')
            N.C.equal(row['world_transform'],N.C.IDENTITY,'Identity forest component basis')
            S.require(c.get_collision_enabled()==U.CollisionEnabled.NO_COLLISION and list(c.get_cull_distances())==[0,220000]
                and c.get_editor_property('forced_lod_model')==0,'Original runtime forest settings differ')
            original_bounds[row['mesh']] = I.common.mesh_bounds(c.static_mesh)
            for index,pose in enumerate(row['instance_local_transforms']):
                candidates.append((math.dist(pose[:2],p['selection_center_xy_cm']),cp,index,ap,pose,row['mesh']))
    candidates.sort(key=lambda row:row[:3])
    chosen = []
    height = assets['bounds']['max_cm'][2]-assets['bounds']['min_cm'][2]
    for distance,cp,index,ap,pose,mesh in candidates[:p['maximum_trees']]:
        bounds = original_bounds[mesh]
        old_height = (bounds['max_cm'][2]-bounds['min_cm'][2])*pose[9]
        scale = old_height/height
        new_pose = pose[:7]+[scale]*3
        chosen.append({'actor':ap,'component':cp,'index':index,'original_pose':pose,'new_pose':new_pose,
            'original_mesh':mesh,'height_cm':old_height,'distance_to_selection_center_cm':distance})
    S.require(len(chosen)==64 and all(0.8<row['new_pose'][7]<3.5 for row in chosen),'Bounded64-tree selection/scale required')
    cameras = [{'name':name,'xy_cm':xy,'ground':ground_hit(world,actors,xy)} for name,xy in p['camera_survey_xy_cm'].items()]
    return {'schema':'corrected-pine-forest-plan-v1','pid':os.getpid(),'selected':chosen,
        'mesh':assets['mesh'].get_path_name(),'materials':assets['materials'],'mesh_bounds':assets['bounds'],
        'height_policy':'Preserve original root/quaternion and match each original all-LOD height with uniform pine scale.',
        'camera_survey':cameras,'maximum_visual_cycles':3,'broad_rollout':False}


def selected_groups(plan):
    groups = {}
    for row in plan['selected']:
        groups.setdefault((row['actor'],row['component']),[]).append(row['index'])
    return groups


def effective_plan(p,plan):
    result = copy.deepcopy(plan)
    if p.get('active_tint_material'):
        path = p['active_tint_material']
        S.require(path==p['tint_candidate']['material'],'Fixed trial tint material required')
        result['materials']['pine_tree_01_twig'] = path+'.'+path.rsplit('/',1)[-1]
    return result


def tint_inspect(material):
    E = U.MaterialEditingLibrary
    outputs = {}
    for name in ['MP_BASE_COLOR','MP_SUBSURFACE_COLOR','MP_OPACITY_MASK']:
        prop = getattr(U.MaterialProperty,name)
        node = E.get_material_property_input_node(material,prop)
        S.require(node,'Required foliage output missing: '+name)
        outputs[name] = {'node':node.get_name(),'class':node.get_class().get_path_name(),
            'pin':str(E.get_material_property_input_node_output_name(material,prop))}
    parameters = {}
    textures = {}
    for node in E.get_material_expressions(material):
        if isinstance(node,U.MaterialExpressionVectorParameter):
            value = node.get_editor_property('default_value')
            parameters[str(node.get_editor_property('parameter_name'))] = [value.r,value.g,value.b,value.a]
        if isinstance(node,U.MaterialExpressionTextureSample):
            textures[node.get_name()] = {'texture':node.get_editor_property('texture').get_path_name(),
                'mip_mode':str(node.get_editor_property('mip_value_mode')),'const_mip':node.get_editor_property('const_mip_value')}
    return {'path':material.get_path_name(),'outputs':outputs,'clip':material.get_editor_property('opacity_mask_clip_value'),
        'two_sided':material.get_editor_property('two_sided'),'shading_model':str(material.get_editor_property('shading_model')),
        'vector_parameters':parameters,'texture_samples':textures}


def apply_tint(p,plan,actor):
    E = U.MaterialEditingLibrary
    profile = p['tint_candidate']
    source = U.load_asset(profile['original_material'])
    S.require(isinstance(source,U.Material),'Saved source opacity material required')
    before = tint_inspect(source)
    S.require(not U.EditorAssetLibrary.does_asset_exist(profile['material']),'Inspect partial tint asset before retry')
    material = U.EditorAssetLibrary.duplicate_asset(profile['original_material'],profile['material'])
    S.require(isinstance(material,U.Material),'Trial foliage material duplication failed')
    tint = E.create_material_expression(material,U.MaterialExpressionVectorParameter,100,1000)
    tint.set_editor_property('parameter_name','ForestNeedleTint')
    tint.set_editor_property('default_value',U.LinearColor(*profile['linear_rgb'],1))
    for index,name in enumerate(['MP_BASE_COLOR','MP_SUBSURFACE_COLOR']):
        prop = getattr(U.MaterialProperty,name)
        node = E.get_material_property_input_node(material,prop)
        pin = str(E.get_material_property_input_node_output_name(material,prop))
        multiply = E.create_material_expression(material,U.MaterialExpressionMultiply,400,1000+index*250)
        S.require(E.connect_material_expressions(node,pin,multiply,'A'),'Source foliage colour connection failed')
        S.require(E.connect_material_expressions(tint,'RGB',multiply,'B'),'Foliage tint input failed')
        S.require(E.connect_material_property(multiply,'',prop),'Foliage tint output failed')
    errors = E.recompile_material(material)
    S.require(errors is not None and not list(errors),'Tint material compile failed: '+str(errors))
    S.require(U.EditorAssetLibrary.save_loaded_asset(material,False),'Explicit tint material save failed')
    after = tint_inspect(material)
    S.require(after['outputs']['MP_OPACITY_MASK']==before['outputs']['MP_OPACITY_MASK'] and after['clip']==before['clip'],
        'Tint changed opacity wiring')
    c = H.live_hism(actor)
    slots = [str(slot.get_editor_property('imported_material_slot_name')) for slot in c.static_mesh.get_editor_property('static_materials')]
    S.require(slots.count('pine_tree_01_twig')==1,'Exactly one source needle slot required')
    c.modify()
    c.set_material(slots.index('pine_tree_01_twig'),material)
    return {'source':before,'candidate':after,'compile_errors':list(errors),'linear_rgb':profile['linear_rgb']}


def remaining_poses(original,indices):
    # Native HISM removal sorts descending and forces RemoveAtSwap.
    poses = copy.deepcopy(original)
    for index in sorted(indices,reverse=True):
        poses[index] = poses[-1]
        poses.pop()
    return poses


def verify_world(p,plan,observed,baseline,candidate):
    normalized = copy.deepcopy(observed)
    owned = [ap for ap,a in normalized['actors'].items() if a['label']==p['scene_label']]
    S.require(len(owned)==(1 if candidate else 0),'Exact bounded forest actor inventory required')
    if candidate:
        ap = owned[0]
        normalized['actors'].pop(ap)
    for (ap,cp),indices in selected_groups(plan).items():
        original = baseline['actors'][ap]['components'][cp]
        row = normalized['actors'][ap]['components'][cp]
        wanted = remaining_poses(original['instance_local_transforms'],indices) if candidate else original['instance_local_transforms']
        N.C.equal(row['instance_local_transforms'],wanted,'All remaining forest poses and native swap order')
        S.require(row['instance_count']==len(wanted) and row['instance_transforms_sha256']==N.C.digest(row['instance_local_transforms']),
            'Consistent remaining forest count/digest required')
        for key in ['instance_count','instance_local_transforms','instance_transforms_sha256']:
            row[key] = original[key]
    S.compare_world(normalized,baseline,N.C)


def clearance(p,plan):
    bounds = plan['mesh_bounds']
    corners = [U.Vector(x,y,z) for x in [bounds['min_cm'][0],bounds['max_cm'][0]]
        for y in [bounds['min_cm'][1],bounds['max_cm'][1]] for z in [bounds['min_cm'][2],bounds['max_cm'][2]]]
    overlaps = {v['name']:[] for v in p['route_prisms_cm']}
    for i,row in enumerate(plan['selected']):
        points = [transform(row['new_pose']).transform_location(v) for v in corners]
        low = [min(getattr(v,k) for v in points) for k in ['x','y','z']]
        high = [max(getattr(v,k) for v in points) for k in ['x','y','z']]
        for prism in p['route_prisms_cm']:
            if all(high[k]>=prism['min'][k] and low[k]<=prism['max'][k] for k in range(3)):
                overlaps[prism['name']].append(i)
    S.require(not any(overlaps.values()),'New tree bound enters dock/departure prism')
    return {'overlaps':overlaps,'scope':'All64 transformed all-LOD bounds; no flight or headset acceptance'}


def inspect_candidate(p,plan,actor):
    c = H.live_hism(actor)
    # inspect_actor's historical source-pose wrapper is not needed here; use the
    # public candidate settings and established float-instance pose tolerance.
    grass = module('_forest_pose_bounds','place_groundcover.py')
    actual = [H.observed_pose(c.get_instance_transform(i,True)) for i in range(c.get_instance_count())]
    errors = grass.verify_generated_poses(actual,[r['new_pose'] for r in plan['selected']])
    S.require(actor.get_actor_label()==p['scene_label'] and [str(t) for t in actor.tags]==[p['scene_tag']], 'Candidate identity differs')
    N.C.equal(H.observed_pose(actor.get_actor_transform()),N.C.IDENTITY,'Identity candidate actor')
    N.C.equal(H.observed_pose(c.get_world_transform()),N.C.IDENTITY,'Identity candidate HISM')
    S.require(c.static_mesh.get_path_name()==plan['mesh'] and c.get_instance_count()==64,'Candidate mesh/count differs')
    S.require(c.get_collision_enabled()==U.CollisionEnabled.NO_COLLISION and str(c.get_collision_profile_name())=='NoCollision'
        and not c.is_simulating_physics() and not c.get_editor_property('generate_overlap_events'),'Render-only candidate required')
    S.require(list(c.get_cull_distances())==[p['start_cull_distance_cm'],p['end_cull_distance_cm']]
        and c.get_editor_property('forced_lod_model')==0,'Candidate automatic LOD/culls differ')
    S.require(c.get_editor_property('visible') and not c.get_editor_property('hidden_in_game')
        and c.get_editor_property('render_in_main_pass') and c.get_editor_property('cast_shadow')
        and c.get_editor_property('cast_dynamic_shadow'),'Candidate visibility/shadows differ')
    S.require(c.get_editor_property('instancing_random_seed')==p['instancing_seed'],'Candidate seed differs')
    materials = {str(slot.get_editor_property('imported_material_slot_name')):c.get_material(i).get_path_name()
        for i,slot in enumerate(c.static_mesh.get_editor_property('static_materials'))}
    S.require(materials==plan['materials'],'Candidate material roles differ')
    foliage = U.load_asset(plan['materials']['pine_tree_01_twig'])
    foliage_facts = tint_inspect(foliage)
    if p.get('active_tint_material'):
        values = foliage_facts['vector_parameters']['ForestNeedleTint']
        N.C.equal(values,p['tint_candidate']['linear_rgb']+[1],'Saved green needle tint')
        source = tint_inspect(U.load_asset(p['tint_candidate']['original_material']))
        S.require(foliage_facts['texture_samples']==source['texture_samples'] and foliage_facts['clip']==source['clip'],
            'Tint changed source textures/mips/opacity threshold')
    return {'actor':actor.get_path_name(),'primitive_scope':H.actor_primitive_scope(actor),'poses':actual,
        'pose_errors':errors,'bounds':grass.instance_bounds(c,64,I),'materials':materials,
        'foliage_material':foliage_facts,
        'lod_triangles':[c.static_mesh.get_num_triangles(i) for i in range(4)],
        'screen_sizes':list(U.get_editor_subsystem(U.StaticMeshEditorSubsystem).get_lod_screen_sizes(c.static_mesh))}


def main(mode,run_id):
    S.require(mode in ['INSPECT','VIEW','CAMERAS','PREVIEW','CHECK','SAVE','AUDIT','RESTORE','CURRENT','TINT_INSPECT','TINT'],'Fixed forest operation required')
    S.require(re.fullmatch('[A-Za-z0-9_-]{1,70}',run_id),'Safe fresh run ID required')
    out = ROOT/'gates/mcp'/run_id
    S.require(not out.exists(),'Preserve earlier forest evidence')
    out.mkdir(parents=True)
    r = {'result':'FAIL','mode':mode,'pid':os.getpid(),'AAA_accepted':False,'broad_rollout':False}
    try:
        p = S.read(PROFILE)
        S.require(p.get('phase')!='PARKED' or mode not in ['PREVIEW','TINT','SAVE','RESTORE'],
            'This forest trial is parked after its final third cycle; scene/asset mutations are closed')
        S.require(p['maximum_trees']==64 and p['maximum_visual_cycles']==3,'Recorded bounded forest scope required')
        r['profile_sha256'],r['helper_sha256'] = S.sha(PROFILE),S.sha(Path(__file__))
        world = N.world(U)
        level,sub = U.get_editor_subsystem(U.LevelEditorSubsystem),U.get_editor_subsystem(U.EditorActorSubsystem)
        S.require(world.get_outermost().get_path_name()==S.MAP and not level.is_in_play_in_editor(),'Production NoPIE editor required')
        r['dirty_before'] = O.dirty_package_names(U)
        S.require(set(r['dirty_before'])<=({S.MAP} if mode in ['CHECK','SAVE','RESTORE','CURRENT','VIEW','TINT_INSPECT','TINT'] else set()),'Unexpected dirty packages')
        before = O.observe(U,N)
        baseline_file = ROOT/p['baseline_world']
        S.require(S.sha(baseline_file)==p['baseline_sha256'],'Pinned current world differs')
        baseline = json.loads(gzip.decompress(baseline_file.read_bytes()))
        plan = S.read(ROOT/p['plan_file']) if p.get('plan_file') else None
        if plan:
            S.require(S.sha(ROOT/p['plan_file'])==p['plan_sha256'],'Pinned native forest selection differs')
            plan = effective_plan(p,plan)
        owned = [a for a in sub.get_all_level_actors() if a.get_actor_label()==p['scene_label']]
        if mode!='CURRENT':
            if mode in ['INSPECT','PREVIEW'] or not owned:
                S.compare_world(before,baseline,N.C)
            else:
                verify_world(p,plan,before,baseline,True)
        world_file(out/'world-before.json.gz',before)
        r['game_view_before'] = level.editor_get_game_view()
        r['selection'] = [a.get_path_name() for a in sub.get_selected_level_actors()]
        assets = source_assets(p)
        if mode=='INSPECT':
            r['blueprint_scope'] = H.blueprint_primitive_scope()
            r['bindings'] = H.hism_python_bindings()
            S.require(all(r['bindings'].values()),'Native HISM API unavailable')
            r['remove_instances_api'] = U.HierarchicalInstancedStaticMeshComponent.remove_instances.__doc__
            r['clear_instances_api'] = U.HierarchicalInstancedStaticMeshComponent.clear_instances.__doc__
            r['plan'] = inspect_plan(p,before,assets,world,list(sub.get_all_level_actors()))
            write(out/'plan.json',r['plan'])
        elif mode=='TINT_INSPECT':
            S.require(len(owned)==1 and p['visual_cycles_used']==1,'One inspected first-cycle group required')
            r['candidate'] = inspect_candidate(p,plan,owned[0])
            r['tint_source'] = tint_inspect(U.load_asset(p['tint_candidate']['original_material']))
            r['tint_exists'] = U.EditorAssetLibrary.does_asset_exist(p['tint_candidate']['material'])
        elif mode=='TINT':
            S.require(len(owned)==1 and p['visual_cycles_used']==1 and not p.get('active_tint_material'), 'Single second tint cycle required')
            prerequisite = S.read(ROOT/'gates/mcp/pine-forest-tint-inspect-1/result.json')
            S.require(prerequisite['result']=='PINE_FOREST_TINT_INSPECT_PASS' and prerequisite['pid']==os.getpid()
                and not prerequisite['tint_exists'],'Current native tint inspection required')
            r['candidate_before'] = inspect_candidate(p,plan,owned[0])
            r['tint'] = apply_tint(p,plan,owned[0])
            p['active_tint_material'] = p['tint_candidate']['material']
            p['visual_cycles_used'] += 1
            write(PROFILE,p)
            plan = effective_plan(p,plan)
            r['candidate'] = inspect_candidate(p,plan,owned[0])
        elif mode=='CAMERAS':
            all_actors = list(sub.get_all_level_actors())
            grounds = [a for a in all_actors if any('SM_NAV_' in str(c.static_mesh) for c in a.get_components_by_class(U.StaticMeshComponent))]
            ignored = [a for a in all_actors if a not in grounds]
            views = S.read(ROOT/'gates/pine-forest-trial/rim-views.json')['views']
            S.require(len(views)==3,'Three fixed unobstructed rim camera controls')
            r['cameras'] = []
            for view in views:
                point = view['arguments']['captureTransform']['location']
                xyz = [point[k] for k in ['x','y','z']]
                ground = ground_hit(world,all_actors,xyz[:2])
                sight = Q.hit_record(U,U.SystemLibrary.line_trace_single_by_profile(world,U.Vector(*xyz),U.Vector(12300,-19400,4600),
                    U.Name('PhysicsActor'),True,ignored,U.DrawDebugTrace.NONE,False))
                clear = not sight['blocking_hit'] and (not ground['blocking_hit'] or xyz[2]>ground['impact_point_cm'][2]+100)
                r['cameras'].append({'name':view['name'],'ground':ground,'terrain_sightline':sight,'clear':clear})
                S.require(clear,'Rim camera is terrain-obstructed: '+view['name'])
        elif mode=='VIEW':
            level.editor_set_game_view(True)
        elif mode=='PREVIEW':
            S.require(p['phase']=='PREVIEW' and p['visual_cycles_used']<3 and plan['pid']==os.getpid() and not owned,
                'Current inspected bounded preview required')
            r['clearance'] = clearance(p,plan)
            blueprint = U.EditorAssetLibrary.load_blueprint_class(H.c.BP)
            S.require(blueprint and all(H.hism_python_bindings().values()),'Inspected HISM Blueprint/API required')
            # Configure/populate the replacement before removing originals. A
            # failure leaves a named inspectable candidate and never saves it.
            actor = sub.spawn_actor_from_class(blueprint,U.Vector(),U.Rotator(pitch=0,yaw=0,roll=0))
            S.require(actor and actor.get_class()==blueprint,'Replacement HISM spawn failed')
            actor.set_actor_label(p['scene_label'])
            actor.set_editor_property('tags',[U.Name(p['scene_tag'])])
            actor.set_folder_path(U.Name('SeaplaneVR/Environment/CorrectedPineTrial'))
            steps = r['construction_steps'] = []
            settings = {key:p[key] for key in ['cast_shadow','instancing_seed','start_cull_distance_cm','end_cull_distance_cm']}
            H.populate_hism(actor,{'derivative_mesh_proposed':plan['mesh'],'material_mapping':plan['materials']},
                settings,[transform(row['new_pose']) for row in plan['selected']],steps)
            r['candidate'] = inspect_candidate(p,plan,actor)
            for (ap,cp),indices in selected_groups(plan).items():
                component = U.find_object(None,cp)
                component.modify()
                S.require(component.remove_instances(indices),'Original bounded instance removal failed')
                component.set_bounds_scale(1.0)
            owned = [actor]
            p['visual_cycles_used'] += 1
            write(PROFILE,p)
            sub.set_selected_level_actors([U.find_object(None,path) for path in r['selection']])
        elif mode=='RESTORE':
            S.require(len(owned)==1,'One owned trial to restore')
            for (ap,cp),indices in selected_groups(plan).items():
                component = U.find_object(None,cp)
                component.modify()
                component.clear_instances()
                component.add_instances([transform(pose) for pose in baseline['actors'][ap]['components'][cp]['instance_local_transforms']],False,False,False)
                component.set_bounds_scale(1.0)
            S.require(sub.destroy_actor(owned[0]),'Candidate removal failed')
            owned = []
        elif mode in ['CHECK','SAVE','AUDIT']:
            S.require(len(owned)==1,'One current saved candidate required')
            r['candidate'] = inspect_candidate(p,plan,owned[0])
            r['clearance'] = clearance(p,plan)
        after = O.observe(U,N)
        if mode!='CURRENT':
            if plan:
                verify_world(p,plan,after,baseline,bool(owned))
            else:
                S.compare_world(after,before,N.C)
        if mode=='SAVE':
            S.require(p.get('visual_verdict')=='PARTIAL_IMPROVEMENT','Reviewed native images required before save')
            S.require(level.save_current_level(),'Explicit corrected forest map save failed')
        if mode=='RESTORE':
            S.require(level.save_current_level(),'Explicit restored forest map save failed')
        if mode in ['SAVE','RESTORE']:
            level.editor_set_game_view(p['original_game_view'])
            sub.set_selected_level_actors([U.find_object(None,path) for path in p['original_selection']])
            saved = O.observe(U,N)
            S.compare_world(saved,after,N.C)
            after = saved
        if mode=='AUDIT':
            saved_receipt = S.read(ROOT/p['saved_receipt'])
            S.require(saved_receipt['result']=='PINE_FOREST_SAVE_PASS' and saved_receipt['pid']!=os.getpid(),
                'Different successful save process required')
            S.require(S.sha(ROOT/p['saved_world'])==p['saved_world_sha256'],'Pinned saved forest observation differs')
            S.compare_world(after,json.loads(gzip.decompress((ROOT/p['saved_world']).read_bytes())),N.C)
            comparable = copy.deepcopy(r['candidate'])
            decorations = comparable['primitive_scope']['editor_decorations']
            prior = saved_receipt['candidate']['primitive_scope']['editor_decorations']
            S.require(len(decorations)==len(prior)<=1,'Editor decoration inventory differs')
            r['editor_decoration_identity'] = []
            for current,old in zip(decorations,prior):
                S.require(current['class']=='/Script/Engine.BillboardComponent' and current['is_editor_only'],
                    'Only the verified inert editor billboard may have a regenerated name')
                N.C.equal({k:v for k,v in current.items() if k!='path'},{k:v for k,v in old.items() if k!='path'},
                    'Complete non-rendered editor billboard fields')
                r['editor_decoration_identity'].append({'fresh':current['path'],'saved':old['path'],
                    'all_nonidentity_fields_equal':True})
                current['path'] = old['path']
            N.C.equal(comparable,saved_receipt['candidate'],'Fresh saved candidate facts')
        world_file(out/'world-after.json.gz',after)
        r['dirty_after'] = O.dirty_package_names(U)
        S.require(set(r['dirty_after'])<=({S.MAP} if mode in ['PREVIEW','CHECK','CURRENT','VIEW','TINT_INSPECT','TINT'] else set()),'Unexpected final dirtiness')
        r['actors'] = len(after['actors'])
        r['result'] = 'PINE_FOREST_'+mode+'_PASS'
    except Exception as error:
        r.update(error=str(error),traceback=traceback.format_exc())
    write(out/'result.json',r)
    S.require(r['result']!='FAIL',r.get('error','Forest operation failed'))
    return json.dumps({'result':r['result'],'pid':r['pid'],'receipt':str(out/'result.json')})
