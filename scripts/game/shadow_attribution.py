"""Serial Unreal MCP inspection and bounded shadow contribution controls."""
from pathlib import Path
import gzip
import importlib.util
import json
import os
import re
import traceback
import unreal as U

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location('_shadow_shared', ROOT/'scripts/game/aircraft_fittings_native.py')
A = importlib.util.module_from_spec(spec)
spec.loader.exec_module(A)
S, N, O, F = A.S, A.N, A.O, A.F
BASE = ROOT/'gates/mcp/shore-motion-2/world-after.json.gz'
PACKAGES = ROOT/'gates/mcp/shore-cost-inspect-1/result.json'


def group(label):
    if label == 'Corrected_Pine_Forest_Trial_01': return 'corrected_pines'
    if label.startswith('NAV_Veg_'): return 'original_forest'
    if label.startswith('EF3_Scan_'): return 'scanned_cliffs'
    if label.startswith('EF4_Coastal_'): return 'coastal_trees'
    if label.startswith('EF12_Grass_'): return 'grass'
    if label == 'NavRuntime_JourneyAircraft': return 'aircraft'
    if label.startswith('NavRuntime_SM_NAV_'): return 'terrain_and_dock'
    return 'other'


def main(mode, run_id):
    if mode.startswith('POLICY_'):
        spec = importlib.util.spec_from_file_location('_shadow_policy_review', ROOT/'scripts/game/shadow_policy_review.py')
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module.main(mode[7:],run_id)
    if mode != 'INSPECT':
        spec = importlib.util.spec_from_file_location('_shadow_cost_runner', ROOT/'scripts/game/shadow_cost_runner.py')
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module.main(mode, run_id)
    S.require(mode == 'INSPECT' and re.fullmatch('[a-z0-9-]{1,70}', run_id), 'Fixed read-only shadow inspection required')
    out = ROOT/'gates/mcp'/run_id
    S.require(not out.exists(), 'Preserve earlier evidence')
    out.mkdir(parents=True)
    r = dict(result='FAIL', pid=os.getpid(), helper_sha256=S.sha(Path(__file__)), acceptance_eligible=False)
    try:
        level = U.get_editor_subsystem(U.LevelEditorSubsystem)
        S.require(N.world(U).get_outermost().get_path_name() == S.MAP and not level.is_in_play_in_editor() and not O.dirty_package_names(U), 'Clean production editor required')
        before = O.observe(U, N)
        S.compare_world(before, json.loads(gzip.decompress(BASE.read_bytes())), N.C)
        packages = A.packages()
        S.require(packages == S.read(PACKAGES)['packages'], 'Current saved content required')
        F.world_file(out/'world-before.json.gz', before)
        errors, lights, groups = [], [], {}
        def properties(obj, names):
            result = {}
            for name in names:
                try:
                    value = obj.get_editor_property(name)
                    result[name] = value if isinstance(value, (bool, int, float, str)) else str(value)
                except Exception as exc:
                    errors.append(dict(object=obj.get_path_name(), property=name, error=str(exc)))
            return result
        for actor in N.actors(U)[0].values():
            label = actor.get_actor_label()
            for light in actor.get_components_by_class(U.DirectionalLightComponent):
                lights.append(dict(actor=actor.get_path_name(), label=label, component=light.get_path_name(), properties=properties(light,
                    ['mobility','visible','cast_shadows','dynamic_shadow_distance_movable_light','dynamic_shadow_distance_stationary_light','dynamic_shadow_cascades','cascade_distribution_exponent','cascade_transition_fraction','shadow_distance_fadeout_fraction','far_shadow_cascade_count','far_shadow_distance','shadow_bias','shadow_slope_bias','shadow_resolution_scale'])))
            for c in actor.get_components_by_class(U.StaticMeshComponent):
                if not c.static_mesh or not c.get_editor_property('visible') or c.get_editor_property('hidden_in_game') or not c.get_editor_property('cast_shadow'):
                    continue
                is_instanced = isinstance(c, U.InstancedStaticMeshComponent)
                row = dict(label=label, actor=actor.get_path_name(), component=c.get_path_name(), mesh=c.static_mesh.get_path_name(),
                    instances=c.get_instance_count() if is_instanced else 1,
                    properties=properties(c,['cast_shadow','cast_dynamic_shadow','cast_static_shadow','cast_far_shadow','cast_hidden_shadow','render_in_main_pass','render_in_depth_pass','mobility','forced_lod_model']))
                if is_instanced:
                    row['instance_policy'] = properties(c,['instance_start_cull_distance','instance_end_cull_distance'])
                groups.setdefault(group(label),[]).append(row)
        names = ['r.ShadowQuality','r.Shadow.CSM.MaxCascades','r.Shadow.MaxResolution','r.Shadow.MaxCSMResolution','r.Shadow.DistanceScale','r.Shadow.RadiusThreshold','r.Shadow.ForceSingleSampleShadowingFromStationary','r.Shadow.Virtual.Enable','foliage.ForceLOD','foliage.MinLOD','r.ViewDistanceScale']
        r.update(lights=lights, groups=groups, observation_errors=errors, cvars={name:U.SystemLibrary.get_console_variable_string_value(name) for name in names},
            set_cast_shadow_api=str(U.PrimitiveComponent.set_cast_shadow.__doc__), packages=packages, actors=len(before['actors']))
        after = O.observe(U,N)
        S.compare_world(after,before,N.C)
        S.require(not O.dirty_package_names(U) and A.packages()==packages,'Inspection changed state')
        F.world_file(out/'world-after.json.gz',after)
        r['result']='SHADOW_INSPECTED'
    except Exception:
        r['error']=traceback.format_exc()
    F.write(out/'result.json',r)
    S.require(r['result']!='FAIL',r.get('error','Shadow inspection failed'))
    return json.dumps(dict(result=r['result'],receipt=str(out/'result.json'),pid=r['pid'],observation_errors=len(r['observation_errors'])))
