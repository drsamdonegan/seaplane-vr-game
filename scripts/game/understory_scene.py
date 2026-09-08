"""Resolve real ground and preserve all existing actors during a small plant trial."""
from pathlib import Path
import copy, gzip, hashlib, importlib.util, json, math, os, re, traceback
import unreal as U

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location('_understory_assets', ROOT / 'scripts/game/understory_native.py')
B = importlib.util.module_from_spec(spec); spec.loader.exec_module(B)
A, S, N, O, F, I, D = B.A, B.S, B.N, B.O, B.F, B.I, B.D
H = F.module('_understory_hism', 'place_foliage_rollout.py')
P = F.module('_understory_pose', 'place_groundcover.py')
Q = F.module('_understory_query', 'probe_journey_spawn.py')
PROFILE = ROOT / 'scripts/game/understory.json'


def owned(actors, p):
    return [a for a in actors if a.get_actor_label().startswith(p['scene_prefix'])]


def strip(world, p):
    value = copy.deepcopy(world)
    value['actors'] = {k:v for k,v in value['actors'].items() if not v['label'].startswith(p['scene_prefix'])}
    return value


def plan(p, actors, world):
    # PhysicsActor traces ignore the traversal-only COLQ surfaces. Use the observed
    # navigation cohort, whose COLV safety surfaces answer this profile.
    grounds = [a for a in actors if any(c.static_mesh and 'SM_NAV_' in c.static_mesh.get_name() for c in a.get_components_by_class(U.StaticMeshComponent))]
    S.require(grounds, 'Actual query ground required')
    ignored = [a for a in actors if a not in grounds]
    rocks = [a for a in actors if a.get_actor_label().startswith('EF11_Shore_')]
    S.require(len(rocks) == 15, 'Saved shoreline rocks required')
    bounds = [(a.get_actor_transform(), a.static_mesh_component.static_mesh.get_bounding_box()) for a in rocks]
    roots = []
    for a in actors:
        for c in a.get_components_by_class(U.HierarchicalInstancedStaticMeshComponent):
            if c.static_mesh and any(word in c.static_mesh.get_name() for word in ['Tree', 'Pine', 'Crown']):
                roots.extend(c.get_instance_transform(i, True).translation for i in range(c.get_instance_count()))
    groups = {'SM_Understory_' + role + '_' + v:[] for role in ['Shrub', 'Fern'] for v in 'ABCD'}
    accepted, patches, hits = [], [], []
    def rand(patch, attempt, channel):
        value = f"{p['instancing_seed']}:{patch}:{attempt}:{channel}".encode()
        return int.from_bytes(hashlib.sha256(value).digest()[:4], 'big') / 4294967296
    for patch_index, patch in enumerate(p['patches']):
        count = 0; rejected = dict(ellipse=0, spacing=0, rock=0, tree=0, ground=0)
        for attempt in range(1200):
            if count == patch['count']:
                break
            x, y = (2 * rand(patch_index, attempt, i) - 1 for i in [0, 1])
            if x*x + y*y > 1 or rand(patch_index, attempt, 2) < .25 * (x*x + y*y):
                rejected['ellipse'] += 1; continue
            x, y = patch['xy_cm'][0] + x * patch['radii_cm'][0], patch['xy_cm'][1] + y * patch['radii_cm'][1]
            # Shore patches remain outside the existing spawn/boarding corridor at x~8000.
            S.require(patch['role'] != 'Shrub' or 9250 < x < 12000 and -19500 < y < -11000, 'Shore route buffer violated')
            spacing = p['spacing_cm'][patch['role']]
            if any((x-a)**2 + (y-b)**2 < max(spacing, s)**2 for a,b,s in accepted):
                rejected['spacing'] += 1; continue
            if any((x-v.x)**2 + (y-v.y)**2 < p['tree_root_clearance_cm']**2 for v in roots):
                rejected['tree'] += 1; continue
            blocked = False
            for transform, box in bounds:
                q = transform.inverse_transform_location(U.Vector(x, y, 0))
                if box.min.x - 30 < q.x < box.max.x + 30 and box.min.y - 30 < q.y < box.max.y + 30:
                    blocked = True; break
            if blocked:
                rejected['rock'] += 1; continue
            hit = Q.hit_record(U, U.SystemLibrary.line_trace_single_by_profile(world, U.Vector(x, y, 20000), U.Vector(x, y, -200), U.Name('PhysicsActor'), True, ignored, U.DrawDebugTrace.NONE, False))
            if not hit['blocking_hit'] or hit['impact_normal'][2] < .96 or not patch['z_range_cm'][0] < hit['impact_point_cm'][2] < patch['z_range_cm'][1]:
                rejected['ground'] += 1; continue
            asset = 'shrub_04' if patch['role'] == 'Shrub' else 'fern_02'
            scale_range = p['plants'][asset]['scale_range']
            scale = scale_range[0] + rand(patch_index, attempt, 3) * (scale_range[1] - scale_range[0])
            variant = 'ABCD'[count % 4]
            name = 'SM_Understory_' + patch['role'] + '_' + variant
            transform = U.Transform(U.Vector(x, y, hit['impact_point_cm'][2] - p['root_burial_cm']), U.Rotator(pitch=0, yaw=rand(patch_index, attempt, 4)*360, roll=0), U.Vector(scale, scale, scale))
            groups[name].append(H.observed_pose(transform))
            accepted.append((x,y,spacing)); hits.append(dict(patch=patch_index, mesh=name, hit=hit)); count += 1
        patches.append(dict(patch=patch, accepted=count, rejected=rejected))
    return dict(groups=groups, patches=patches, ground_hits=hits, count=len(accepted),
                feasible=all(groups.values()) and len(accepted) <= p['max_instances'] and all(row['accepted'] >= row['patch']['count'] * .75 for row in patches))


def current(p, actors, planned):
    rows = {}
    for a in owned(actors, p):
        H.actor_primitive_scope(a)
        c = H.live_hism(a)
        name = c.static_mesh.get_name()
        S.require(name in planned['groups'], 'Unexpected plant group')
        poses = [H.observed_pose(c.get_instance_transform(i, True)) for i in range(c.get_instance_count())]
        error = P.verify_generated_poses(poses, planned['groups'][name])
        S.require(c.get_collision_enabled() == U.CollisionEnabled.NO_COLLISION and not c.is_simulating_physics() and not c.get_editor_property('generate_overlap_events'), 'Plant collision/physics changed')
        S.require(c.get_editor_property('visible') and not c.get_editor_property('hidden_in_game') and c.get_editor_property('cast_shadow'), 'Plant visibility/shadows differ')
        S.require(c.get_editor_property('instance_start_cull_distance') == p['start_cull_distance_cm'] and c.get_editor_property('instance_end_cull_distance') == p['end_cull_distance_cm'], 'Plant culling differs')
        S.require(abs(c.get_lod_distance_scale() - 1) < 1e-6 and c.get_editor_property('forced_lod_model') == 0, 'Plant automatic LOD policy differs')
        rows[name] = dict(actor=a.get_path_name(), component=c.get_path_name(), count=len(poses), poses=poses, errors=error, bounds=P.instance_bounds(c, len(poses), I))
    S.require(len(rows) == 8, 'Exactly eight plant groups required')
    return rows


def main(mode, run_id):
    S.require(mode in ['SHOW', 'RESUME_PREVIEW', 'PARTIAL', 'GROUND_PROBE', 'PLAN', 'PREVIEW', 'CURRENT', 'SAVE', 'FRESH', 'RESTORE', 'FINISH', 'CLOSE_SCENE', 'COST'], 'Defined placement operation required')
    S.require(re.fullmatch('[a-z0-9-]{1,70}', run_id), 'Safe receipt required')
    out = ROOT / 'gates/mcp' / run_id; S.require(not out.exists(), 'Preserve receipts'); out.mkdir(parents=True)
    (out / 'executed-helper.py').write_bytes(Path(__file__).read_bytes())
    r = dict(result='FAIL', mode=mode, pid=os.getpid(), AAA_accepted=False)
    try:
        p = S.read(PROFILE); level = U.get_editor_subsystem(U.LevelEditorSubsystem); sub = U.get_editor_subsystem(U.EditorActorSubsystem)
        S.require(N.world(U).get_outermost().get_path_name() == S.MAP and not level.is_in_play_in_editor(), 'Production editor required')
        before = O.observe(U, N); actors = list(sub.get_all_level_actors())
        baseline = json.loads(gzip.decompress((ROOT / p['baseline_world']).read_bytes()))
        S.compare_world(strip(before, p), baseline, N.C)
        pins = S.read(ROOT / p.get('saved_receipt', p['prepared_receipt']))['packages']; S.require(A.packages() == pins, 'Native bytes changed')
        old_policies = S.read(ROOT / 'gates/mcp/crown-policy-save-1/result.json')['policies_after']
        S.require(all(D.policies().get(k) == v for k,v in old_policies.items()), 'Saved forest LOD policy changed')
        dirty = O.dirty_package_names(U); S.require(set(dirty) <= ({S.MAP} if p['stage'] == 'PREVIEW' or mode in ['PARTIAL','RESUME_PREVIEW'] else set()), 'Unexpected dirty assets')
        if mode == 'PARTIAL':
            r['partial'] = [dict(path=a.get_path_name(), label=a.get_actor_label(), count=H.live_hism(a).get_instance_count()) for a in owned(actors,p)]
            S.require(p['stage'] == 'PLANNED' and len(r['partial']) == 1 and r['partial'][0]['count'] == 0, 'One empty failed-spawn actor required')
        elif mode == 'GROUND_PROBE':
            r['ground_probe'] = []
            for selector in ['COLQ_SM_NAV_', 'SM_NAV_']:
                grounds = [a for a in actors if any(c.static_mesh and selector in c.static_mesh.get_name() for c in a.get_components_by_class(U.StaticMeshComponent))]
                ignored = [a for a in actors if a not in grounds]
                for patch in p['patches']:
                    x,y = patch['xy_cm']
                    hit = Q.hit_record(U, U.SystemLibrary.line_trace_single_by_profile(N.world(U), U.Vector(x,y,20000), U.Vector(x,y,-200), U.Name('PhysicsActor'), True, ignored, U.DrawDebugTrace.NONE, False))
                    r['ground_probe'].append(dict(selector=selector, xy=[x,y], ground_actor_count=len(grounds), hit=hit))
        elif mode == 'PLAN':
            S.require(p['stage'] == 'PREPARED_UNASSIGNED' and not owned(actors,p), 'Prepared unassigned plants required')
            S.require(S.read(ROOT / 'gates/understory-native/render-verification.json')['result'] == 'PASS', 'Native rendered source verification required')
            r['plan'] = plan(p, actors, N.world(U))
            S.require(r['plan']['feasible'], 'Patch too obstructed; inspect recorded ground/exclusion evidence')
            p.update(stage='PLANNED', plan_receipt=(out / 'result.json').relative_to(ROOT).as_posix())
        else:
            planned = S.read(ROOT / p['plan_receipt'])['plan']
            if mode == 'COST':
                S.require(p['stage'] in ['PREVIEW', 'SAVED'] and p['visual_verdict'] == 'IMPROVED', 'Reviewed plant trial required')
                current(p, actors, planned)
                components = [H.live_hism(a) for a in owned(actors, p)]
                return F.module('_understory_cost', 'understory_cost.py').start(run_id, out, r, p, N.world(U), level, components, before, pins)
            if mode in ['PREVIEW','RESUME_PREVIEW']:
                existing = {}
                if mode == 'RESUME_PREVIEW':
                    proof = S.read(ROOT / 'gates/mcp/understory-partial-1/result.json')
                    S.require(proof['result'] == 'UNDERSTORY_PARTIAL_PASS' and proof['pid'] == os.getpid(), 'Inspected empty spawn required')
                    S.compare_world(before,json.loads(gzip.decompress((ROOT / 'gates/mcp/understory-partial-1/world-after.json.gz').read_bytes())),N.C)
                    existing = {'SM_Understory_' + a.get_actor_label().removeprefix(p['scene_prefix']):a for a in owned(actors,p)}
                    S.require(len(existing) == 1 and all(H.live_hism(a).get_instance_count() == 0 for a in existing.values()), 'One empty inspected actor required')
                S.require(p['stage'] == 'PLANNED' and p['native_visual_cycles_used'] < 3 and len(owned(actors,p)) == len(existing), 'Fresh bounded placement required')
                blueprint = U.EditorAssetLibrary.load_blueprint_class(H.c.BP)
                settings = dict(cast_shadow=True, instancing_seed=p['instancing_seed'], start_cull_distance_cm=p['start_cull_distance_cm'], end_cull_distance_cm=p['end_cull_distance_cm'])
                converted = {name:[U.Transform(U.Vector(*v[:3]), U.Quat(*v[3:7]).rotator(), U.Vector(*v[7:])) for v in poses] for name,poses in planned['groups'].items()}
                for name, poses in planned['groups'].items():
                    actor = existing.get(name) or sub.spawn_actor_from_class(blueprint, U.Vector(), U.Rotator())
                    actor.set_actor_label(p['scene_prefix'] + name.removeprefix('SM_Understory_'))
                    actor.set_editor_property('tags', [U.Name(p['scene_tag'])]); actor.set_folder_path(U.Name('SeaplaneVR/Environment/Understory'))
                    obj = U.load_asset(p['destination'] + '/' + name)
                    role = 'Shrub' if '_Shrub_' in name else 'Fern'
                    slots = [str(s.get_editor_property('imported_material_slot_name')) for s in obj.get_editor_property('static_materials')]
                    spec = dict(derivative_mesh_proposed=obj.get_path_name(), material_mapping={s:p['destination'] + '/M_Understory_' + role + '.M_Understory_' + role for s in slots})
                    transforms = converted[name]
                    steps = []; H.populate_hism(actor, spec, settings, transforms, steps)
                    r.setdefault('construction', {})[name] = steps
                p.update(stage='PREVIEW', native_visual_cycles_used=p['native_visual_cycles_used'] + 1)
                level.editor_set_game_view(True)
            elif mode == 'RESTORE':
                S.require(p['stage'] == 'PREVIEW', 'Unsaved trial required')
                for a in owned(actors, p):
                    S.require(sub.destroy_actor(a), 'Trial actor removal failed')
                S.require(level.save_current_level(), 'Restored map save failed'); p['stage'] = 'PLANNED'
            if mode in ['CURRENT', 'PREVIEW', 'RESUME_PREVIEW', 'SAVE', 'FRESH']:
                r['rows'] = current(p, list(sub.get_all_level_actors()), planned)
            if mode == 'SAVE':
                S.require(p['stage'] == 'PREVIEW' and p['visual_verdict'] == 'IMPROVED', 'Reviewed native improvement required')
                S.require(all(S.read(ROOT / f)['result'] == 'UNDERSTORY_COST_PASS' for f in p['cost_receipts']) and len(p['cost_receipts']) == 2, 'Two restored cost views required')
                S.require(level.save_current_level(), 'Explicit map save failed')
                p.update(stage='SAVED', save_pid=os.getpid(), saved_receipt=(out / 'result.json').relative_to(ROOT).as_posix(), saved_world=(out / 'world-after.json.gz').relative_to(ROOT).as_posix())
            elif mode == 'FRESH':
                S.require(p['stage'] == 'SAVED' and p['save_pid'] != os.getpid(), 'Fresh saved editor required')
                S.compare_world(O.observe(U,N), json.loads(gzip.decompress((ROOT / p['saved_world']).read_bytes())), N.C)
                manifest = S.read(ROOT / p['export_directory'] / 'manifest.json')
                r.update(textures=B.textures(p), meshes=[B.mesh(p, row) for row in manifest['variants']])
                p['fresh_receipt'] = (out / 'result.json').relative_to(ROOT).as_posix()
            if mode in ['FINISH', 'CLOSE_SCENE']:
                level.editor_set_game_view(p['original_game_view'])
            elif mode == 'SHOW':
                level.editor_set_game_view(True)
        after = O.observe(U,N); S.compare_world(strip(after,p), baseline, N.C)
        current_packages = A.packages()
        S.require(set(current_packages) == set(pins) and all(current_packages[k] == v for k,v in pins.items() if mode not in ['SAVE','RESTORE'] or k != A.MAPFILE), 'Unrelated native bytes changed')
        S.require(all(D.policies().get(k) == v for k,v in old_policies.items()), 'Prior foliage LOD policy changed')
        r.update(result='UNDERSTORY_' + mode + '_PASS', packages=current_packages, actors=len(after['actors']), dirty_after=O.dirty_package_names(U))
        F.world_file(out / 'world-after.json.gz', after); F.write(PROFILE, p)
    except Exception as error:
        r.update(error=str(error), traceback=traceback.format_exc())
    F.write(out / 'result.json', r)
    S.require(r['result'] != 'FAIL', r.get('error','Plant scene operation failed'))
    if mode == 'CLOSE_SCENE':
        S.require(not r['dirty_after'], 'Close requires saved state')
        U.SystemLibrary.execute_console_command(N.world(U), 'QUIT_EDITOR')
    return json.dumps(dict(result=r['result'], pid=r['pid'], actors=r['actors'], receipt=str(out / 'result.json')))
