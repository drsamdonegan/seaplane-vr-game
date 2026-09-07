"""Fixed serial Unreal MCP operations for the current EF3 transition candidate."""
from pathlib import Path
import gzip
import importlib.util
import json
import os
import re
import traceback

import unreal as U

ROOT = Path(__file__).resolve().parents[2]
MAP = '/Game/SeaplaneVR/Maps/L_IslandJourney_V1'


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, ROOT / path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


S = module('_transition_shared', 'scripts/game/environment_shore_rocks.py')


def main(mode, run_id):
    if mode not in ['INSPECT', 'INSPECT_FUNCTIONS']:
        operations = module('_transition_operations', 'scripts/game/cliff_transition_native_ops.py')
        return operations.main(mode, run_id)
    S.require(mode in ['INSPECT', 'INSPECT_FUNCTIONS'], 'Only inspection is implemented until the source material treatment is reviewed')
    S.require(re.fullmatch('[a-zA-Z0-9_-]{1,70}', run_id), 'Safe fresh run ID required')
    out = ROOT / 'gates/mcp' / run_id
    S.require(not out.exists(), 'Preserve previous native receipt')
    out.mkdir(parents=True)
    result = {'mode': mode, 'pid': os.getpid(), 'result': 'FAIL', 'AAA_accepted': False}
    try:
        N = module('_transition_nav', 'scripts/game/make_navigation_scene.py')
        O = module('_transition_observe', 'scripts/game/assign_production_cockpit.py')
        C = module('_transition_contract', 'scripts/game/navigation_scene_contract.py')
        level = U.get_editor_subsystem(U.LevelEditorSubsystem)
        world = N.world(U)
        S.require(world.get_outermost().get_path_name() == MAP and not level.is_in_play_in_editor(), 'Production editor without PIE required')
        S.require(not O.dirty_package_names(U), 'Inspect dirty assets before proceeding')
        before = O.observe(U, N)
        with gzip.open(out / 'world-before.json.gz', 'wt', encoding='utf-8') as stream:
            json.dump(before, stream)
        p = S.read(ROOT / 'scripts/game/environment_cliff_transition.json')
        result['candidate_assets'] = list(U.EditorAssetLibrary.list_assets(p['destination'], True, False))
        result['bindings'] = []
        for actor_path, actor in before['actors'].items():
            for component_path, component in actor['components'].items():
                mesh_path = component.get('mesh') or ''
                if 'SM_ScannedLagoon_' in mesh_path or ('SM_NAV_InteriorCliff_' in mesh_path and component.get('observable_render_eligible')):
                    result['bindings'].append({'actor': actor_path, 'component': component_path, 'mesh': mesh_path, 'materials': component.get('materials'), 'override_materials': component.get('override_materials')})
        result['selection'] = [a.get_path_name() for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_selected_level_actors()]
        P = module('_transition_material_probe', 'scripts/game/probe_production_water.py')
        errors, tracked, graphs, textures = [], set(), {}, {}
        material_path = '/Game/SeaplaneVR/Environment/Materials/MI_Rock_Island.MI_Rock_Island'
        rock = U.load_asset(material_path)
        S.require(rock, 'Current backing rock material is missing')
        result['rock_material'] = P.material(U, rock, errors, tracked, graphs, textures)
        result['rock_graphs'], result['rock_textures'], result['material_probe_errors'] = graphs, textures, errors
        if mode == 'INSPECT_FUNCTIONS':
            paths = U.EditorAssetLibrary.list_assets('/Engine/Functions', True, False)
            wanted = ['WorldAlignedTexture', 'WorldAlignedNormal']
            result['world_functions'] = {}
            for name in wanted:
                matches = [path for path in paths if path.rsplit('/', 1)[-1].split('.')[0] == name]
                S.require(len(matches) == 1, 'Expected unique built-in function: ' + name)
                function = U.load_asset(matches[0])
                expressions = U.MaterialEditingLibrary.get_material_function_expressions(function)
                inputs, outputs = [], []
                for expression in expressions:
                    if isinstance(expression, U.MaterialExpressionFunctionInput):
                        inputs.append({'name': str(expression.get_editor_property('input_name')), 'type': str(expression.get_editor_property('input_type')), 'preview_default': expression.get_editor_property('use_preview_value_as_default')})
                    elif isinstance(expression, U.MaterialExpressionFunctionOutput):
                        outputs.append(str(expression.get_editor_property('output_name')))
                result['world_functions'][name] = {'path': function.get_path_name(), 'inputs': inputs, 'outputs': outputs}
        S.compare_world(O.observe(U, N), before, C)
        result['dirty_after'] = O.dirty_package_names(U)
        S.require(not result['dirty_after'], 'Inspection dirtied production assets')
        result['actors'] = len(before['actors'])
        result['result'] = 'CURRENT_CLIFF_TRANSITION_INSPECTED'
    except Exception as error:
        result.update(error=str(error), traceback=traceback.format_exc())
    (out / 'result.json').write_text(json.dumps(result, indent=2, default=str), encoding='utf-8')
    S.require(result['result'] != 'FAIL', result.get('error', 'Inspection failed'))
    return json.dumps({'result': result['result'], 'pid': result['pid'], 'receipt': str(out / 'result.json'), 'actors': result['actors'], 'candidate_assets': result['candidate_assets'], 'bindings': len(result['bindings']), 'material_probe_errors': len(result['material_probe_errors'])})
