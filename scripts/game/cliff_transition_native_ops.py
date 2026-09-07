"""Native assets, bounded preview and persistence for the final EF3 review cycle."""
from pathlib import Path
import copy
import gzip
import importlib.util
import json
import os
import re
import traceback

import unreal as U

ROOT = Path(__file__).resolve().parents[2]
MAP = '/Game/SeaplaneVR/Maps/L_IslandJourney_V1'
WORK = ROOT / 'gates/cliff-transition'


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, ROOT / path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


S = module('_transition_native_shared', 'scripts/game/environment_shore_rocks.py')


def write(path, value):
    path.write_text(json.dumps(value, indent=2, default=str), encoding='utf-8')


def material_facts(p):
    mat = U.load_asset(p['destination'] + '/' + p['transition_material']['name'])
    S.require(isinstance(mat, U.Material), 'Transition material is missing')
    S.require(not mat.get_editor_property('two_sided') and not mat.get_editor_property('tangent_space_normal'), 'Single-sided world-space material required')
    E = U.MaterialEditingLibrary
    nodes = list(E.get_material_expressions(mat))
    calls = [n for n in nodes if isinstance(n, U.MaterialExpressionMaterialFunctionCall)]
    paths = {n.get_editor_property('material_function').get_path_name() for n in calls}
    S.require(paths == {p['transition_material']['world_aligned_texture'], p['transition_material']['world_aligned_normal']}, 'Three-axis material function bindings differ')
    textures = {n.get_editor_property('texture').get_path_name() for n in nodes if isinstance(n, U.MaterialExpressionTextureObject)}
    S.require(textures == {p['transition_material']['base_texture'], p['transition_material']['normal_texture']}, 'Transition texture sources differ')
    normal = E.get_material_property_input_node(mat, U.MaterialProperty.MP_NORMAL)
    S.require(normal in calls and normal.get_editor_property('material_function').get_path_name() == p['transition_material']['world_aligned_normal'], 'World normal output missing')
    return {'path': mat.get_path_name(), 'nodes': len(nodes), 'functions': sorted(paths), 'textures': sorted(textures), 'world_space_normal': True, 'single_sided': True}


def create_material(p):
    q, dest = p['transition_material'], p['destination']
    path = dest + '/' + q['name']
    S.require(not U.EditorAssetLibrary.does_asset_exist(path), 'Inspect existing transition material before retrying')
    E = U.MaterialEditingLibrary
    mat = U.AssetToolsHelpers.get_asset_tools().create_asset(q['name'], dest, U.Material, U.MaterialFactoryNew())
    S.require(mat, 'Transition material creation failed')
    mat.set_editor_property('tangent_space_normal', False)
    mat.set_editor_property('two_sided', False)
    def node(cls, **properties):
        value = E.create_material_expression(mat, cls, -500, len(E.get_material_expressions(mat)) * 100)
        S.require(value, 'Material expression creation failed')
        for key, item in properties.items():
            value.set_editor_property(key, item)
        return value
    def link(a, output, b, pin):
        S.require(E.connect_material_expressions(a, output, b, pin), 'Material link failed: ' + pin)
    size = node(U.MaterialExpressionConstant3Vector, constant=U.LinearColor(q['tile_size_cm'], q['tile_size_cm'], q['tile_size_cm'], 1))
    calls = {}
    for role, texture_key, function_key in [('base', 'base_texture', 'world_aligned_texture'), ('normal', 'normal_texture', 'world_aligned_normal')]:
        texture = U.load_asset(q[texture_key])
        function = U.load_asset(q[function_key])
        S.require(texture and function, 'Inspected native projection source missing')
        tex = node(U.MaterialExpressionTextureObject, texture=texture, sampler_type=U.MaterialSamplerType.SAMPLERTYPE_NORMAL if role == 'normal' else U.MaterialSamplerType.SAMPLERTYPE_COLOR)
        call = node(U.MaterialExpressionMaterialFunctionCall)
        S.require(call.set_material_function(function), 'Native material function assignment failed')
        link(tex, '', call, 'TextureObject')
        link(size, '', call, 'TextureSize')
        calls[role] = call
    truth = node(U.MaterialExpressionStaticBool, value=True)
    link(truth, '', calls['normal'], 'WorldSpace')
    link(truth, '', calls['normal'], 'Use High Quality Normals')
    tint = node(U.MaterialExpressionConstant3Vector, constant=U.LinearColor(*(v * q['brightness'] for v in q['tint'][:3]), 1))
    colour = node(U.MaterialExpressionMultiply)
    link(calls['base'], 'XYZ Texture', colour, 'A')
    link(tint, '', colour, 'B')
    S.require(E.connect_material_property(colour, '', U.MaterialProperty.MP_BASE_COLOR), 'Transition colour output failed')
    S.require(E.connect_material_property(calls['normal'], 'XYZ Texture', U.MaterialProperty.MP_NORMAL), 'Transition normal output failed')
    for name, prop in [('roughness', U.MaterialProperty.MP_ROUGHNESS), ('specular', U.MaterialProperty.MP_SPECULAR)]:
        value = node(U.MaterialExpressionConstant, r=q[name])
        S.require(E.connect_material_property(value, '', prop), 'Transition scalar output failed')
    errors = E.recompile_material(mat)
    S.require(errors is not None and not list(errors), 'Transition shader compile failed: ' + str(errors))
    S.require(U.EditorAssetLibrary.save_loaded_asset(mat, False), 'Explicit transition material save failed')
    return material_facts(p)


def asset_facts(p, manifest, I):
    sub, result = U.get_editor_subsystem(U.StaticMeshEditorSubsystem), {}
    for row in manifest['rows']:
        mesh = U.load_asset(p['destination'] + '/' + row['name'])
        S.require(isinstance(mesh, U.StaticMesh) and mesh.get_num_lods() == 4, 'Four native cliff LODs required')
        S.require(mesh.get_num_triangles(0) == row['triangles'], 'Source triangle count differs')
        S.require(all(mesh.get_num_sections(lod) == 2 for lod in range(4)), 'Two material sections required')
        materials = [mesh.get_material(i).get_path_name() for i in range(2)]
        wanted = ['/Game/SeaplaneVR/Environment/ScannedCliffs_V1/M_ScannedLimestone.M_ScannedLimestone', p['destination'] + '/' + p['transition_material']['name'] + '.' + p['transition_material']['name']]
        S.require(materials == wanted, 'Original scan and transition material roles differ')
        counts = []
        for section in range(2):
            data = U.ProceduralMeshLibrary.get_section_from_static_mesh(mesh, 0, section)
            counts.append(len(data[1]) // 3)
        S.require(counts == [row['original_triangles'], row['added_triangles']], 'Native section membership/counts differ')
        S.require(all(sub.get_lod_material_slot(mesh, lod, section) == section for lod in range(4) for section in range(2)), 'LOD material slots differ')
        S.require(all(sub.is_section_collision_enabled(mesh, lod, section) for lod in range(4) for section in range(2)), 'Cliff section collision missing')
        collision = I.common.collision_facts(mesh)
        S.require(collision['simple_count'] == 0 and 'USE_COMPLEX_AS_SIMPLE' in collision['complexity'].upper(), 'Static scan collision differs')
        S.require(not mesh.get_editor_property('nanite_settings').get_editor_property('enabled'), 'Unexpected Nanite')
        bounds = I.common.mesh_bounds(mesh)
        for actual, expected in zip([bounds['min_cm'], bounds['max_cm']], row['bounds_unreal_cm']):
            S.require(max(abs(a-b) for a, b in zip(actual, expected)) < .08, 'Native cliff bounds/axes differ')
        screens = list(sub.get_lod_screen_sizes(mesh))
        S.require(all(abs(a-b) < 1e-6 for a, b in zip(screens, p['lod_screens'])), 'Automatic LOD thresholds differ')
        result[row['name']] = {'path': mesh.get_path_name(), 'triangles': [mesh.get_num_triangles(lod) for lod in range(4)], 'section_triangles_lod0': counts, 'materials': materials, 'bounds': bounds, 'screens': screens, 'collision': collision}
    return result


def import_assets(p, manifest, I):
    material_facts(p)
    I.common.DEST = p['destination']
    I.common.enable_interchange_fbx()
    sub = U.get_editor_subsystem(U.StaticMeshEditorSubsystem)
    for row in manifest['rows']:
        path = p['destination'] + '/' + row['name']
        S.require(not U.EditorAssetLibrary.does_asset_exist(path), 'Inspect any partial import before retrying')
        original = U.load_asset('/Game/SeaplaneVR/Environment/LagoonReshape_V1/' + row['name'])
        override, _ = I.pipeline(ROOT / p['source_directory'] / (row['name'] + '.fbx'))
        task = U.AssetImportTask()
        task.filename, task.destination_path = str(ROOT / p['source_directory'] / (row['name'] + '.fbx')), p['destination']
        task.automated, task.save, task.replace_existing, task.options = True, False, False, override
        U.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
        U.InterchangeManager.get_interchange_manager_scripted().wait_until_all_tasks_done(False)
        S.require(len(task.imported_object_paths) == 1, 'One imported static mesh per source required')
        mesh = U.load_asset(task.imported_object_paths[0])
        if mesh.get_name() != row['name']:
            S.require(U.EditorAssetLibrary.rename_asset(mesh.get_path_name(), path), 'Canonical source mesh naming failed')
            mesh = U.load_asset(path)
        S.require(len(mesh.get_editor_property('static_materials')) == 2, 'Two source material roles required')
        mesh.set_material(0, original.get_material(0))
        mesh.set_material(1, U.load_asset(p['destination'] + '/' + p['transition_material']['name']))
        options = U.StaticMeshReductionOptions()
        settings = U.Array(U.StaticMeshReductionSettings)
        for fraction in p['lod_fractions']:
            setting = U.StaticMeshReductionSettings()
            setting.percent_triangles = fraction
            settings.append(setting)
        options.reduction_settings = settings
        options.auto_compute_lod_screen_size = True
        S.require(sub.set_lods(mesh, options) == 4, 'Four generated cliff LODs failed')
        S.require(sub.set_lod_screen_sizes(mesh, p['lod_screens']), 'Cliff LOD screen thresholds failed')
        for lod in range(4):
            for section in range(mesh.get_num_sections(lod)):
                sub.enable_section_collision(mesh, True, lod, section)
        mesh.get_editor_property('body_setup').set_editor_property('collision_trace_flag', original.get_editor_property('body_setup').get_editor_property('collision_trace_flag'))
        S.require(U.EditorAssetLibrary.save_loaded_asset(mesh, False), 'Explicit native cliff mesh save failed')
    return asset_facts(p, manifest, I)


def compare_scene(actual, baseline, bindings, p, C, candidate):
    normalized = copy.deepcopy(actual)
    for row in bindings:
        current = normalized['actors'][row['actor']]['components'][row['component']]
        old = baseline['actors'][row['actor']]['components'][row['component']]
        name = row['mesh'].rsplit('.', 1)[-1]
        expected = p['destination'] + '/' + name + '.' + name if candidate else row['mesh']
        S.require(current['mesh'] == expected, 'Cliff scene binding differs')
        expected_materials = [row['materials'][0], p['destination'] + '/' + p['transition_material']['name'] + '.' + p['transition_material']['name']] if candidate else row['materials']
        S.require(current['materials'] == expected_materials, 'Cliff effective material bindings differ')
        current['mesh'], current['materials'] = old['mesh'], old['materials']
    S.compare_world(normalized, baseline, C)


def main(mode, run_id):
    modes = ['MATERIAL', 'IMPORT', 'PREVIEW', 'CLEARANCE', 'SAVE', 'AUDIT', 'RESTORED_AUDIT', 'RESTORE', 'VIEW_ON', 'VIEW_RESTORE']
    S.require(mode in modes and re.fullmatch('[a-zA-Z0-9_-]{1,70}', run_id), 'Fixed operation and fresh safe ID required')
    out = ROOT / 'gates/mcp' / run_id
    S.require(not out.exists(), 'Preserve earlier receipt')
    out.mkdir(parents=True)
    result = {'result': 'FAIL', 'mode': mode, 'pid': os.getpid(), 'AAA_accepted': False}
    try:
        p = S.read(ROOT / 'scripts/game/environment_cliff_transition.json')
        S.require(not p['status'].startswith('PARKED') or mode in ['RESTORED_AUDIT', 'VIEW_RESTORE'], 'EF3 is parked after three native visual cycles; no fourth mutation or preview')
        manifest = S.read(ROOT / p['source_directory'] / 'manifest.json')
        S.require(manifest['result'] == 'CLIFF_TRANSITION_ROLES_SAVED', 'Source material-role correction required')
        for file, value in manifest['files'].items():
            S.require(S.sha(ROOT / p['source_directory'] / file) == value, 'Source changed: ' + file)
        N = module('_transition_native_nav', 'scripts/game/make_navigation_scene.py')
        O = module('_transition_native_observe', 'scripts/game/assign_production_cockpit.py')
        C = module('_transition_native_contract', 'scripts/game/navigation_scene_contract.py')
        I = module('_transition_native_import', 'scripts/game/import_navigation_runtime.py')
        level = U.get_editor_subsystem(U.LevelEditorSubsystem)
        world = N.world(U)
        S.require(world.get_outermost().get_path_name() == MAP and not level.is_in_play_in_editor(), 'Production editor without PIE required')
        dirty = O.dirty_package_names(U)
        S.require(set(dirty) <= ({MAP} if mode in ['CLEARANCE', 'SAVE', 'RESTORE', 'VIEW_ON', 'VIEW_RESTORE'] else set()), 'Unexpected dirty package before transition operation')
        baseline_path = ROOT / 'gates/mcp/ef3-transition-inspect-1/world-before.json.gz'
        baseline = json.loads(gzip.decompress(baseline_path.read_bytes()))
        bindings = [r for r in S.read(ROOT / 'gates/mcp/ef3-transition-inspect-1/result.json')['bindings'] if 'SM_ScannedLagoon_' in r['mesh']]
        S.require(len(bindings) == 3, 'Three inspected scan bindings required')
        before = O.observe(U, N)
        if mode == 'RESTORED_AUDIT':
            compare_scene(before, baseline, bindings, p, C, False)
            result['unused_candidate_assets'] = asset_facts(p, manifest, I)
            result['unused_candidate_material'] = material_facts(p)
            result['candidate_referencers'] = {}
            for path in U.EditorAssetLibrary.list_assets(p['destination'], True, False):
                package = path.split('.')[0]
                refs = list(U.EditorAssetLibrary.find_package_referencers_for_asset(package, True))
                S.require(all(r.startswith(p['destination'] + '/') for r in refs), 'Rejected asset has an external saved referencer')
                result['candidate_referencers'][package] = refs
        elif mode == 'MATERIAL':
            compare_scene(before, baseline, bindings, p, C, False)
            result['material'] = create_material(p)
        elif mode == 'IMPORT':
            compare_scene(before, baseline, bindings, p, C, False)
            result['assets'] = import_assets(p, manifest, I)
        elif mode in ['VIEW_ON', 'VIEW_RESTORE']:
            view_file = WORK / 'native-1/game-view-before.json'
            if mode == 'VIEW_ON':
                S.require(not view_file.exists(), 'Game View baseline already recorded')
                write(view_file, {'game_view': level.editor_get_game_view()})
                level.editor_set_game_view(True)
            else:
                level.editor_set_game_view(S.read(view_file)['game_view'])
            result['game_view'] = level.editor_get_game_view()
        elif mode in ['PREVIEW', 'RESTORE']:
            current_candidate = mode == 'RESTORE'
            compare_scene(before, baseline, bindings, p, C, current_candidate)
            if mode == 'PREVIEW':
                S.require(not (WORK / 'native-cycle.json').exists() and p['native_cycles_already_used'] == 2 and p['native_cycle_cap'] == 3, 'No fourth EF3 cycle')
                result['assets'] = asset_facts(p, manifest, I)
                write(WORK / 'native-cycle.json', {'campaign': 'EF3', 'prior_cycles': 2, 'current_cycle': 3, 'run_id': run_id, 'preview_started': True})
            for row in bindings:
                component = U.find_object(None, row['component'])
                S.require(isinstance(component, U.StaticMeshComponent) and not component.is_simulating_physics(), 'Inspected static cliff component required')
                name = row['mesh'].rsplit('.', 1)[-1]
                mesh = U.load_asset(row['mesh'] if mode == 'RESTORE' else p['destination'] + '/' + name)
                component.modify()
                S.require(component.set_static_mesh(mesh), 'Cliff mesh binding failed')
            compare_scene(O.observe(U, N), baseline, bindings, p, C, mode == 'PREVIEW')
            if mode == 'RESTORE':
                S.require(level.save_current_level(), 'Restored map save failed')
        elif mode == 'CLEARANCE':
            compare_scene(before, baseline, bindings, p, C, True)
            H = module('_transition_hit', 'scripts/game/probe_journey_spawn.py')
            actors = U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors()
            owned = {r['actor'] for r in bindings}
            ignored = [a for a in actors if a.get_path_name() not in owned]
            checks = []
            for control in S.read(WORK / 'bridge-positive-controls.json')['controls']:
                hit = U.SystemLibrary.line_trace_single_by_profile(world, U.Vector(*control['start_cm']), U.Vector(*control['end_cm']), U.Name('PhysicsActor'), True, ignored, U.DrawDebugTrace.NONE, False)
                row = H.hit_record(U, hit)
                S.require(row['blocking_hit'] and row['component'] == control['component'], 'Added transition surface positive collision failed')
                S.require(max(abs(a-b) for a, b in zip(row['impact_point_cm'], control['point_cm'])) < .1, 'Positive collision hit a different surface')
                checks.append({'kind': 'new_transition_positive', 'name': control['name'], 'hit': row})
            for name, start, end, half in [('departure', (0,-13274.336,1000),(0,76725.665,1000),(1750,250,1000)), ('dock_approach',(7965,-19000,210),(8500,-16200,210),(35,35,90))]:
                hit = U.SystemLibrary.box_trace_single_by_profile(world,U.Vector(*start),U.Vector(*end),U.Vector(*half),U.Rotator(),U.Name('PhysicsActor'),False,ignored,U.DrawDebugTrace.NONE,False)
                row = H.hit_record(U, hit)
                S.require(not row['blocking_hit'], 'Modified cliff blocks ' + name)
                checks.append({'kind': name + '_modified_cliffs_only', 'hit': row})
            result['queries'] = checks
        elif mode in ['SAVE', 'AUDIT']:
            compare_scene(before, baseline, bindings, p, C, True)
            result['assets'] = asset_facts(p, manifest, I)
            result['material'] = material_facts(p)
            if mode == 'SAVE':
                review = S.read(WORK / 'native-review.json')
                S.require(review['verdict'] == 'SAVE_PARTIAL_IMPROVEMENT' and review['cycle'] == 3, 'Reviewed native improvement required before saving')
                for file, value in review['image_hashes'].items():
                    S.require(S.sha(ROOT / file) == value, 'Reviewed image bytes changed')
                S.require(level.save_current_level(), 'Explicit production map save failed')
        after = O.observe(U, N)
        if mode not in ['PREVIEW', 'RESTORE']:
            S.compare_world(after, before, C)
        with gzip.open(out / 'world-after.json.gz', 'wt', encoding='utf-8') as stream:
            json.dump(after, stream)
        result['actors'] = len(after['actors'])
        result['dirty_after'] = O.dirty_package_names(U)
        if mode not in ['PREVIEW', 'CLEARANCE', 'VIEW_ON', 'VIEW_RESTORE']:
            S.require(not result['dirty_after'], 'Unexpected unsaved package after operation')
        result['result'] = 'CLIFF_TRANSITION_' + mode + '_PASS'
    except Exception as error:
        result.update(error=str(error), traceback=traceback.format_exc())
    write(out / 'result.json', result)
    S.require(result['result'] != 'FAIL', result.get('error', 'Native transition operation failed'))
    return json.dumps({'result': result['result'], 'pid': result['pid'], 'receipt': str(out / 'result.json'), 'actors': result['actors'], 'dirty_after': result['dirty_after']})
