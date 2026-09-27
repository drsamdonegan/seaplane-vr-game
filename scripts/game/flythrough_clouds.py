"""Deterministic fly-through cloud authoring, invoked serially through Unreal MCP."""
import json
from pathlib import Path
import re

import unreal as U

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'gates/flythrough-clouds'
MAP = '/Game/SeaplaneVR/Maps/L_IslandJourney_V1'
SOURCE = '/Engine/EngineSky/VolumetricClouds/m_SimpleVolumetricCloud_Inst'
CONFIG = ROOT / 'scripts/game/flythrough_clouds.json'


def cloud_state(actor, config):
    comp = actor.get_component_by_class(U.VolumetricCloudComponent)
    values = {p: comp.get_editor_property(p) for p in config['component']}
    values['material'] = comp.get_editor_property('material').get_path_name()
    values['collision'] = actor.get_actor_enable_collision()
    return values


def main(mode, run_id):
    if not re.fullmatch(r'[a-z0-9-]{1,70}', run_id):
        raise ValueError('Bounded run ID required')
    editor = U.get_editor_subsystem(U.UnrealEditorSubsystem)
    world = editor.get_editor_world()
    if editor.get_game_world() or world.get_outermost().get_path_name() != MAP:
        raise RuntimeError('Journey editor world required, outside PIE')
    actors = U.get_editor_subsystem(U.EditorActorSubsystem)
    result = {'mode': mode, 'map': MAP}
    if mode == 'INSPECT':
        result['actors'] = []
        for a in actors.get_all_level_actors():
            if any(s in (a.get_class().get_name() + a.get_actor_label()).lower()
                   for s in ('sky', 'sun', 'cloud', 'fog', 'light', 'aircraft')):
                result['actors'].append({'label': a.get_actor_label(), 'class': a.get_class().get_name(),
                                         'location': str(a.get_actor_location()), 'scale': str(a.get_actor_scale3d())})
        mi = U.load_asset(SOURCE)
        lib = U.MaterialEditingLibrary
        result['scalar_parameters'] = {str(p): lib.get_material_instance_scalar_parameter_value(mi, p)
                                       for p in lib.get_scalar_parameter_names(mi)}
        result['vector_parameters'] = {str(p): str(lib.get_material_instance_vector_parameter_value(mi, p))
                                       for p in lib.get_vector_parameter_names(mi)}
        result['cloud_component'] = {p: str(U.get_default_object(U.VolumetricCloudComponent).get_editor_property(p))
                                     for p in ('layer_bottom_altitude', 'layer_height', 'material',
                                               'view_sample_count_scale', 'tracing_max_distance')}
        result['actor_count'] = len(actors.get_all_level_actors())
        result['selected'] = [a.get_actor_label() for a in actors.get_selected_level_actors()]
        result['dirty'] = [p.get_path_name() for p in list(U.EditorLoadingAndSavingUtils.get_dirty_map_packages())
                            + list(U.EditorLoadingAndSavingUtils.get_dirty_content_packages())]
    elif mode == 'REFRESH':
        U.SystemLibrary.execute_console_command(world, 'ModelContextProtocol.RefreshTools')
        result['refreshed'] = True
    elif mode in ('APPLY', 'SAVE', 'AUDIT'):
        config = json.loads(CONFIG.read_text(encoding='utf-8'))
        clouds = [a for a in actors.get_all_level_actors() if a.get_component_by_class(U.VolumetricCloudComponent)]
        if any(a.get_actor_label() != config['actor_label'] for a in clouds) or len(clouds) > 1:
            raise RuntimeError('Unexpected cloud actor; inspect before replacing anything')
        if mode == 'APPLY':
            mi = U.load_asset(config['material']) if U.EditorAssetLibrary.does_asset_exist(config['material']) else None
            if mi is None:
                mi = U.EditorAssetLibrary.duplicate_asset(SOURCE, config['material'])
            if not mi:
                raise RuntimeError('Cloud material creation failed')
            scalar_names = set(map(str, U.MaterialEditingLibrary.get_scalar_parameter_names(mi)))
            vector_names = set(map(str, U.MaterialEditingLibrary.get_vector_parameter_names(mi)))
            for name, value in config['scalar_parameters'].items():
                if name not in scalar_names:
                    raise RuntimeError('Unknown cloud parameter: ' + name)
                # UE 5.8's setter returns false even on success; verify the readback.
                U.MaterialEditingLibrary.set_material_instance_scalar_parameter_value(mi, name, value)
                if abs(U.MaterialEditingLibrary.get_material_instance_scalar_parameter_value(mi, name) - value) > 0.00001:
                    raise RuntimeError('Cloud scalar write failed: ' + name)
            for name, value in config['vector_parameters'].items():
                if name not in vector_names:
                    raise RuntimeError('Unknown cloud parameter: ' + name)
                U.MaterialEditingLibrary.set_material_instance_vector_parameter_value(mi, name, U.LinearColor(*value))
            U.MaterialEditingLibrary.update_material_instance(mi)
            actor = clouds[0] if clouds else actors.spawn_actor_from_class(U.VolumetricCloud, U.Vector())
            actor.set_actor_label(config['actor_label'])
            actor.set_folder_path('Environment/Clouds')
            actor.set_actor_enable_collision(False)
            actor.tags = [U.Name('flythrough_clouds')]
            comp = actor.get_component_by_class(U.VolumetricCloudComponent)
            comp.set_material(mi)
            for name, value in config['component'].items():
                comp.set_editor_property(name, value)
            result['cloud'] = cloud_state(actor, config)
        else:
            if len(clouds) != 1:
                raise RuntimeError('Exactly one authored cloud layer required')
            observed = cloud_state(clouds[0], config)
            for name, expected in config['component'].items():
                if abs(observed[name] - expected) > 0.00001:
                    raise RuntimeError('Cloud property mismatch: ' + name)
            if observed['collision']:
                raise RuntimeError('Cloud must have no collision')
            mi = U.load_asset(config['material'])
            for name, expected in config['scalar_parameters'].items():
                if abs(U.MaterialEditingLibrary.get_material_instance_scalar_parameter_value(mi, name) - expected) > 0.00001:
                    raise RuntimeError('Cloud scalar mismatch: ' + name)
            for name, expected in config['vector_parameters'].items():
                actual = U.MaterialEditingLibrary.get_material_instance_vector_parameter_value(mi, name)
                if any(abs(a - b) > 0.00001 for a, b in zip((actual.r, actual.g, actual.b, actual.a), expected)):
                    raise RuntimeError('Cloud vector mismatch: ' + name)
            if observed['material'] != mi.get_path_name():
                raise RuntimeError('Unexpected cloud material binding')
            result['fogged_materials'] = {}
            for path in config['fogged_materials']:
                mat = U.load_asset(path)
                props = {p: mat.get_editor_property(p) for p in ('apply_cloud_fogging', 'use_translucency_vertex_fog', 'compute_fog_per_pixel')}
                if not all(props.values()):
                    raise RuntimeError('Translucent surface is missing cloud fog: ' + path)
                result['fogged_materials'][path] = props
            if mode == 'SAVE':
                if not U.EditorAssetLibrary.save_loaded_asset(mi, False):
                    raise RuntimeError('Cloud material save failed')
                for path in config['fogged_materials']:
                    mat = U.load_asset(path)
                    if not mat.get_editor_property('apply_cloud_fogging') or not mat.get_editor_property('compute_fog_per_pixel'):
                        raise RuntimeError('Translucent surface is missing cloud fog: ' + path)
                    if not U.EditorAssetLibrary.save_loaded_asset(mat, False):
                        raise RuntimeError('Translucent material save failed: ' + path)
                if not U.get_editor_subsystem(U.LevelEditorSubsystem).save_current_level():
                    raise RuntimeError('Cloud map save failed')
            result['cloud'] = observed
            result['actor_count'] = len(actors.get_all_level_actors())
    elif mode == 'LIGHT_INSPECT':
        result['lights'] = []
        for a in actors.get_all_level_actors():
            comp = a.get_component_by_class(U.DirectionalLightComponent)
            if comp:
                result['lights'].append({'label': a.get_actor_label(), 'atmosphere_sun_light': comp.get_editor_property('atmosphere_sun_light'),
                                        'intensity': comp.get_editor_property('intensity')})
        result['cvars'] = {n: U.SystemLibrary.get_console_variable_int_value(n) for n in (
            'r.VolumetricCloud', 'r.VolumetricCloud.Support', 'r.VolumetricRenderTarget', 'r.VolumetricRenderTarget.Mode',
            'ShowFlag.Cloud', 'ShowFlag.Atmosphere', 'r.VolumetricCloud.DisableCompute')}
        result['atmospheres'] = []
        for a in actors.get_all_level_actors():
            comp = a.get_component_by_class(U.SkyAtmosphereComponent)
            if comp:
                result['atmospheres'].append({p: str(comp.get_editor_property(p)) for p in ('transform_mode', 'bottom_radius', 'visible')})
        result['clouds'] = [str(a.get_component_by_class(U.VolumetricCloudComponent).get_editor_property('visible')) for a in actors.get_all_level_actors() if a.get_component_by_class(U.VolumetricCloudComponent)]
    elif mode == 'ENABLE_PREVIEW':
        U.SystemLibrary.execute_console_command(world, 'ShowFlag.Cloud 1')
        U.SystemLibrary.execute_console_command(world, 'ShowFlag.Atmosphere 1')
        U.SystemLibrary.execute_console_command(world, 'r.VolumetricCloud 1')
    elif mode == 'GRAPH_INSPECT':
        from editor_toolset.toolsets.material import MaterialTools
        mat = U.load_asset('/Engine/EngineSky/VolumetricClouds/m_SimpleVolumetricCloud')
        result['nodes'] = []
        for node in MaterialTools._get_expressions(mat):
            row = {'name': node.get_name(), 'class': node.get_class().get_name(), 'desc': node.get_editor_property('desc')}
            for p in ('parameter_name', 'default_value', 'material_function', 'text', 'const_a', 'const_b'):
                try:
                    row[p] = str(node.get_editor_property(p))
                except Exception:
                    pass
            result['nodes'].append(row)
    elif mode == 'TRANSLUCENCY_INSPECT':
        result['materials'] = {}
        for a in actors.get_all_level_actors():
            for comp in a.get_components_by_class(U.MeshComponent):
                for mi in comp.get_materials():
                    if not mi:
                        continue
                    mat = mi.get_base_material()
                    if str(mat.get_editor_property('blend_mode')) not in ('<BlendMode.BLEND_TRANSLUCENT: 2>', '<BlendMode.BLEND_ADDITIVE: 3>'):
                        continue
                    key = mat.get_path_name()
                    if key not in result['materials']:
                        result['materials'][key] = {'actors': [], 'properties': {p: mat.get_editor_property(p)
                            for p in ('apply_cloud_fogging', 'use_translucency_vertex_fog', 'compute_fog_per_pixel')}}
                    result['materials'][key]['actors'].append(a.get_actor_label())
    elif mode == 'PREVIEW_QUALITY':
        U.SystemLibrary.execute_console_command(world, 'r.VolumetricRenderTarget.Mode 1')
        U.SystemLibrary.execute_console_command(world, 'r.VolumetricCloud.DistanceToSampleMaxCount 1')
        U.SystemLibrary.execute_console_command(world, 'r.VolumetricCloud.SampleMinCount 8')
    elif mode == 'TEXTURE_INSPECT':
        from editor_toolset.toolsets.material import MaterialTools
        mat = U.load_asset('/Game/SeaplaneVR/Islands/Island02/ShoreNatural_V1/M_ShoreNatural01_Water')
        result['textures'] = []
        for node in MaterialTools._get_expressions(mat):
            if not isinstance(node, U.MaterialExpressionTextureSample):
                continue
            tex = node.get_editor_property('texture')
            result['textures'].append({'node': node.get_name(), 'sampler_source': str(node.get_editor_property('sampler_source')),
                'texture': tex.get_path_name() if tex else None, 'properties': {p: str(tex.get_editor_property(p))
                for p in ('address_x', 'address_y', 'filter')} if isinstance(tex, U.Texture2D) else {}})
    elif mode == 'TRANSLUCENCY_APPLY':
        from editor_toolset.toolsets.material import MaterialTools
        config = json.loads(CONFIG.read_text(encoding='utf-8'))
        result['materials'] = {}
        for path in config['fogged_materials']:
            mat = U.load_asset(path)
            if path == config['shared_wrap_material']:
                nodes = {node.get_name(): node for node in MaterialTools._get_expressions(mat)}
                for name in config['shared_wrap_nodes']:
                    node = nodes[name]
                    tex = node.get_editor_property('texture')
                    if tex.get_editor_property('address_x') != U.TextureAddress.TA_WRAP or tex.get_editor_property('address_y') != U.TextureAddress.TA_WRAP:
                        raise RuntimeError('Shared sampler requires a wrapping wave texture')
                    # Cloud fog adds samplers; share the existing three wrapping wave samplers
                    # to stay inside D3D11 SM5's sixteen-sampler limit.
                    node.set_editor_property('sampler_source', U.SamplerSourceMode.SSM_WRAP_WORLD_GROUP_SETTINGS)
            mat.set_editor_property('apply_cloud_fogging', True)
            mat.set_editor_property('compute_fog_per_pixel', True)
            errors = U.MaterialEditingLibrary.recompile_material(mat)
            if errors:
                raise RuntimeError('Cloud fog material failed to compile: ' + path + ': ' + str(errors))
            result['materials'][path] = {'compiled': True, 'cloud_fog': mat.get_editor_property('apply_cloud_fogging')}
    elif mode == 'CLOSE':
        if U.EditorLoadingAndSavingUtils.get_dirty_map_packages() or U.EditorLoadingAndSavingUtils.get_dirty_content_packages():
            raise RuntimeError('Save cloud work before closing')
        U.SystemLibrary.execute_console_command(world, 'QUIT_EDITOR')
    else:
        raise ValueError('Unknown cloud operation')
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / (run_id + '.json')
    path.write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    return json.dumps(result)
