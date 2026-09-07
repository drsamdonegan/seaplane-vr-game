"""Bounded canopy scale variation through serial Unreal MCP; roots remain fixed."""
from pathlib import Path
import copy, gzip, hashlib, importlib.util, json, math, os, re, traceback
import unreal as U

ROOT = Path(__file__).resolve().parents[2]


def require(value, message):
    if not value:
        raise RuntimeError(message)


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8-sig'))


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, ROOT / path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def scales(profile, name, index):
    fraction = int.from_bytes(hashlib.sha256((name + ':' + str(index) + ':ef9').encode()).digest()[:4], 'big') / 4294967295
    variation = profile['variation'][0] + (profile['variation'][1] - profile['variation'][0]) * fraction
    xy, z = profile['small_tree_scale_xy_z'] if 'small_tree' in name else profile['tree_scale_xy_z']
    return [xy * variation, xy * variation, z * variation]


def groups(world):
    return [(ap, cp, c) for ap, a in world['actors'].items() for cp, c in a['components'].items()
            if '/CanopyNormals_V1/' in str(c.get('mesh', ''))]


def native_facts(world):
    sub = U.get_editor_subsystem(U.StaticMeshEditorSubsystem)
    result = {}
    for ap, cp, observed in groups(world):
        c = U.find_object(None, cp)
        require(isinstance(c, U.HierarchicalInstancedStaticMeshComponent), 'Expected inspected HISM')
        mesh = c.static_mesh
        result[cp] = {
            'mesh': mesh.get_path_name(),
            'triangles': [mesh.get_num_triangles(i) for i in range(mesh.get_num_lods())],
            'screen_sizes': list(sub.get_lod_screen_sizes(mesh)),
            'cull_distances': list(c.get_cull_distances()),
            'forced_lod_model': c.get_editor_property('forced_lod_model'),
            'collision_enabled': str(c.get_collision_enabled()),
        }
        require(result[cp]['cull_distances'] == [0, 220000] and result[cp]['forced_lod_model'] == 0,
                'Preserve automatic LODs and reviewed culling')
        require(c.get_collision_enabled() == U.CollisionEnabled.NO_COLLISION and not c.is_simulating_physics(),
                'Render-only canopy required')
    require(len(result) == 21, 'Exactly 21 current canopy groups required')
    return result


def verify(profile, baseline, current, N, candidate):
    normalized = copy.deepcopy(current)
    count = 0
    for ap, cp, before in groups(baseline):
        after = normalized['actors'][ap]['components'][cp]
        require(after['instance_transforms_sha256'] == N.C.digest(after['instance_local_transforms']),
                'Native instance digest is inconsistent')
        N.C.equal(after['world_transform'], [0, 0, 0, 0, 0, 0, 1, 1, 1, 1], 'Identity HISM basis')
        require(len(after['instance_local_transforms']) == len(before['instance_local_transforms']), 'Instance count changed')
        name = before['mesh'].rsplit('.', 1)[-1]
        for i, (actual, old) in enumerate(zip(after['instance_local_transforms'], before['instance_local_transforms'])):
            expected = scales(profile, name, i) if candidate else old[7:]
            N.C.equal(actual[7:], expected, 'Reviewed native canopy scale')
            actual[7:] = old[7:]
            count += 1
        after['instance_transforms_sha256'] = before['instance_transforms_sha256']
    require(count == 18367, 'Exactly 18,367 canopy instances required')
    N.C.equal(normalized, baseline, 'Only canopy instance scales may change; all roots and rotations remain fixed')


def clearance(profile, world):
    contract = read(ROOT / profile['bounds_contract'])
    require(hashlib.sha256((ROOT / profile['bounds_contract']).read_bytes()).hexdigest() == profile['bounds_contract_sha256'],
            'Pinned all-LOD bounds contract changed')
    prototypes = {r['prototype']: r for r in contract['prototypes']}
    overlap = {r['name']: [] for r in profile['route_prisms_cm']}
    heights = []
    for ap, cp, c in groups(world):
        name = c['mesh'].rsplit('.', 1)[-1]
        bounds = prototypes[name]['all_lod_union_bounds_unreal_cm']
        corners = [[bounds[x][0], bounds[y][1], bounds[z][2]] for x in (0, 1) for y in (0, 1) for z in (0, 1)]
        for i, pose in enumerate(c['instance_local_transforms']):
            transform = U.Transform()
            transform.translation = U.Vector(*pose[:3])
            transform.rotation = U.Quat(*pose[3:7])
            transform.scale3d = U.Vector(*pose[7:])
            points = [transform.transform_location(U.Vector(*v)) for v in corners]
            lower = [min(getattr(v, k) for v in points) for k in ('x', 'y', 'z')]
            upper = [max(getattr(v, k) for v in points) for k in ('x', 'y', 'z')]
            heights.append((upper[2] - lower[2]) / 100)
            for prism in profile['route_prisms_cm']:
                if all(upper[k] >= prism['min'][k] and lower[k] <= prism['max'][k] for k in range(3)):
                    overlap[prism['name']].append([name, i])
    require(not any(overlap.values()), 'A wider canopy bound overlaps the dock/departure prism')
    heights.sort()
    return {'scope': 'Conservative all-LOD transformed bounds against existing route prisms; no flight or collision-query acceptance',
            'overlaps': overlap, 'instances': len(heights),
            'height_m': {'min': heights[0], 'median': heights[len(heights)//2], 'max': heights[-1]}}


def main(mode, run_id):
    require(mode in ('INSPECT', 'APPLY', 'SAVE', 'AUDIT', 'RESTORE'), 'Fixed canopy mode required')
    require(re.fullmatch('[A-Za-z0-9_-]{1,70}', run_id), 'Fresh safe run ID required')
    out = ROOT / 'gates/mcp' / run_id
    require(not out.exists(), 'Preserve previous evidence')
    out.mkdir(parents=True)
    result = {'mode': mode, 'pid': os.getpid(), 'result': 'FAIL', 'AAA_accepted': False}
    try:
        p = read(ROOT / 'scripts/game/environment_canopy_coverage.json')
        baseline_path = ROOT / p['baseline_world']
        require(hashlib.sha256(baseline_path.read_bytes()).hexdigest() == p['baseline_sha256'], 'Pinned baseline changed')
        baseline = json.loads(gzip.decompress(baseline_path.read_bytes()))
        N = module('_coverage_nav', 'scripts/game/make_navigation_scene.py')
        O = module('_coverage_world', 'scripts/game/assign_production_cockpit.py')
        level = U.get_editor_subsystem(U.LevelEditorSubsystem)
        require(N.world(U).get_outermost().get_path_name() == p['map'] and not level.is_in_play_in_editor(), 'Production editor without PIE required')
        require(set(O.dirty_package_names(U)) <= {p['map']}, 'Unrelated dirty packages')
        before = O.observe(U, N)
        result['world_before'] = before
        result['native_before'] = native_facts(before)
        candidate_before = mode in ('SAVE', 'AUDIT', 'RESTORE')
        verify(p, baseline, before, N, candidate_before)
        if mode in ('APPLY', 'RESTORE'):
            for ap, cp, old in groups(baseline):
                c = U.find_object(None, cp)
                c.modify()
                transforms = [c.get_instance_transform(i, False) for i in range(c.get_instance_count())]
                name = old['mesh'].rsplit('.', 1)[-1]
                for i, transform in enumerate(transforms):
                    transform.scale3d = U.Vector(*(scales(p, name, i) if mode == 'APPLY' else old['instance_local_transforms'][i][7:]))
                require(c.batch_update_instances_transforms(0, transforms, False, True, True), 'Native HISM scale update failed')
        after = O.observe(U, N)
        verify(p, baseline, after, N, mode in ('APPLY', 'SAVE', 'AUDIT'))
        result['clearance'] = clearance(p, after)
        result['native_after'] = native_facts(after)
        N.C.equal(result['native_after'], result['native_before'], 'Mesh LODs, culls and collision remain fixed')
        if mode == 'SAVE':
            require(level.save_current_level(), 'Explicit canopy map save failed')
        result['world_after'] = O.observe(U, N)
        N.C.equal(after, result['world_after'], 'Save preserves reviewed world')
        result['dirty_after'] = O.dirty_package_names(U)
        require(set(result['dirty_after']) <= {p['map']} and (mode not in ('SAVE', 'AUDIT') or not result['dirty_after']), 'Unexpected dirty result')
        result['result'] = 'ENVIRONMENT_CANOPY_' + mode
    except Exception as error:
        result.update(error=str(error), traceback=traceback.format_exc())
    (out / 'result.json').write_text(json.dumps(result, indent=2, default=str) + '\n')
    require(result['result'] != 'FAIL', result.get('error', 'Canopy operation failed'))
    return json.dumps({k: result[k] for k in ('result', 'pid', 'clearance', 'dirty_after')})
