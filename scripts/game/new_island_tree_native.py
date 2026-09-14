"""Small island-only tree prototype import and restorative native comparison."""
from pathlib import Path
import gzip
import json
import os
import re
import traceback

ROOT = Path(__file__).resolve().parents[2]
CONFIG = ROOT / 'scripts/game/new_island_tree_native.json'
OUTPUT = Path('D:/SeaplaneVR-Authoring/new-island/art-native')
KEY = '_island02_tree_prototype_comparison'


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8-sig'))


def package_file(asset):
    return ROOT / 'unreal/SeaplaneVR/Content' / (asset.removeprefix('/Game/').split('.')[0] + '.uasset')


def groups(N, cfg):
    U = N.U
    recipe = read(ROOT / cfg['source_recipe'])
    targets = {v['replaces']: v for v in recipe['variants']}
    result = []
    for actor in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors():
        if 'island_02:canopy_v2' not in [str(t) for t in actor.tags]:
            continue
        for component in actor.get_components_by_class(U.HierarchicalInstancedStaticMeshComponent):
            mesh = component.static_mesh
            key=actor.get_actor_label().removeprefix('Island02_Canopy_') if cfg.get('selection_by_actor_label') else (mesh.get_name() if mesh else None)
            if mesh and key in targets:
                if cfg.get('expected_current_mesh') and mesh.get_path_name()!=cfg['expected_current_mesh']:
                    raise RuntimeError('Retained target mesh differs from inspected recipe')
                if cfg.get('expected_current_meshes') and mesh.get_path_name()!=cfg['expected_current_meshes'].get(key):
                    raise RuntimeError('Family target mesh differs from inspected recipe: '+key)
                result.append((actor, component, targets[key]))
    if len(result) != cfg.get('expected_groups', 3) or sum(c.get_instance_count() for _, c, _ in result) != cfg.get('expected_instances', 219):
        raise RuntimeError('Existing tree groups/counts differ from the inspected recipe')
    return result


def inspect(N, cfg, out):
    U = N.U
    material_rows = {}
    for role, path in cfg['material_sources'].items():
        asset = U.load_asset(path)
        if not isinstance(asset, U.Material):
            raise RuntimeError('Existing coastal source material required: ' + path)
        material_rows[role] = dict(path=asset.get_path_name(), sha256=N.sha(package_file(path)),
            two_sided=asset.get_editor_property('two_sided'), blend_mode=str(asset.get_editor_property('blend_mode')),
            shading_model=str(asset.get_editor_property('shading_model')),
            alpha_clip=float(asset.get_editor_property('opacity_mask_clip_value')),
            dithered_lod_transition=asset.get_editor_property('dithered_lod_transition'))
        if cfg.get('leaf_cluster_materials'):
            texture_facts={}
            for node in U.MaterialEditingLibrary.get_material_expressions(asset):
                if isinstance(node,U.MaterialExpressionTextureSample) and node.get_editor_property('texture'):
                    texture=node.get_editor_property('texture')
                    texture_facts[texture.get_path_name()]={key:str(texture.get_editor_property(key)) for key in (
                        'srgb','compression_settings','mip_gen_settings','lod_bias','filter','adjust_brightness',
                        'adjust_brightness_curve','adjust_saturation','adjust_rgb_curve','adjust_vibrance','adjust_hue')}
            material_rows[role]['texture_settings']=texture_facts
            material_rows[role]['texture_nodes'] = [dict(node=n.get_name(), texture=n.get_editor_property('texture').get_path_name(),
                sampler=str(n.get_editor_property('sampler_type'))) for n in U.MaterialEditingLibrary.get_material_expressions(asset)
                if isinstance(n, U.MaterialExpressionTextureSample) and n.get_editor_property('texture')]
    rows = []
    if cfg.get('reuse_mesh_directory'):
        reuse = {}
        recipe = read(ROOT / cfg['source_recipe'])
        for variant in recipe['variants']:
            path = cfg['reuse_mesh_directory'] + '/' + variant['name']
            mesh = U.load_asset(path)
            if not isinstance(mesh, U.StaticMesh):
                raise RuntimeError('Existing source mesh required for texture-only trial')
            reuse[path] = N.sha(package_file(path))
        N.write(out / 'reuse-meshes.json', reuse)
    for actor, component, variant in groups(N, cfg):
        if cfg.get('selection_by_actor_label'):
            N.write(out/'hism-api.json',dict(box=U.Box.__doc__,batch=component.batch_update_instances_transforms.__doc__,
                overlap_box=component.get_instances_overlapping_box.__doc__,mesh_bounds=component.static_mesh.get_bounding_box.__doc__))
        row = N.mesh_record(component)
        row.update(actor=actor.get_path_name(), label=actor.get_actor_label(), replacement=variant['name'],
                   instances=[N.pose(component.get_instance_transform(i, True)) for i in range(component.get_instance_count())],
                   overrides=[m.get_path_name() if m else None for m in component.get_editor_property('override_materials')])
        rows.append(row)
    N.write(out / 'materials.json', material_rows)
    N.write(out / 'groups.json', rows)
    return dict(materials=material_rows, destination_assets=list(U.EditorAssetLibrary.list_assets(cfg['native_directory'], True, False)),
                groups=len(rows), instances=sum(len(r['instances']) for r in rows))


def verify_native(N, cfg, export, out):
    U = N.U
    sub = U.get_editor_subsystem(U.StaticMeshEditorSubsystem)
    result = []
    for row in export['rows']:
        mesh = U.load_asset(cfg['native_directory'] + '/' + row['name'])
        if not isinstance(mesh, U.StaticMesh) or mesh.get_num_lods() != 4:
            raise RuntimeError('Four source-authored tree LODs required')
        lod = row['lod']
        if mesh.get_num_triangles(lod) != row['triangles']:
            raise RuntimeError('Native tree triangle count differs')
        screens = list(sub.get_lod_screen_sizes(mesh))
        if any(abs(a-b) > 1e-6 for a, b in zip(screens, cfg['lod_screen_sizes'])):
            raise RuntimeError('Native LOD distances differ')
        slots = [str(s.get_editor_property('imported_material_slot_name')) for s in mesh.get_editor_property('static_materials')]
        if slots != row['materials']:
            raise RuntimeError('Native material roles differ: ' + str(slots))
        for index, role in enumerate(slots):
            material = mesh.get_material(index)
            expected = cfg['native_directory'] + '/M_Island02_' + role
            if material.get_path_name().split('.')[0] != expected:
                raise RuntimeError('Native tree default material differs')
            if not material.get_editor_property('dithered_lod_transition') or not material.get_editor_property('used_with_instanced_static_meshes'):
                raise RuntimeError('Native tree instancing/LOD material usage differs')
        sections = []
        for index in range(mesh.get_num_sections(lod)):
            data = U.ProceduralMeshLibrary.get_section_from_static_mesh(mesh, lod, index)
            slot = sub.get_lod_material_slot(mesh, lod, index)
            sections.append(dict(material_slot=slots[slot], vertices=[N.xyz(v) for v in data[0]],
                                 triangles=list(data[1]), normals=[N.xyz(v) for v in data[2]],
                                 uvs=[[v.x, v.y] for v in data[3]]))
            if sub.is_section_collision_enabled(mesh, lod, index):
                raise RuntimeError('Prototype trees must not introduce collision')
        native = dict(mesh=mesh.get_path_name(), lod=lod, triangles=row['triangles'], sections=sections)
        (out / f'{row["name"]}-lod{lod}.json.gz').write_bytes(gzip.compress(json.dumps(native).encode()))
        result.append(dict(name=row['name'], lod=lod, triangles=row['triangles']))
    return result


def import_assets(N, cfg, export, out):
    U = N.U
    expected = read(OUTPUT / cfg['inspection_run'] / 'materials.json')
    if U.EditorAssetLibrary.list_assets(cfg['native_directory'], True, False):
        raise RuntimeError('Inspect the existing versioned destination before retrying')
    cluster = N.module('new_island_leaf_clusters_native') if cfg.get('leaf_cluster_materials') else None
    textures = cluster.prepare_textures(N, cfg, out) if cluster else None
    materials = {}
    for role, path in cfg['material_sources'].items():
        if N.sha(package_file(path)) != expected[role]['sha256']:
            raise RuntimeError('Source material changed after inspection')
        destination = cfg['native_directory'] + '/M_Island02_' + role
        mat = U.EditorAssetLibrary.duplicate_asset(path, destination)
        if not mat:
            raise RuntimeError('Island-only material copy failed')
        if cluster:
            cluster.configure_material(N, cfg, role, mat, textures, out)
        mat.set_editor_property('dithered_lod_transition', True)
        mat.set_editor_property('used_with_instanced_static_meshes', True)
        errors = U.MaterialEditingLibrary.recompile_material(mat)
        if errors is None or list(errors):
            raise RuntimeError('Tree material compilation failed: ' + str(errors))
        if not U.EditorAssetLibrary.save_loaded_asset(mat, False):
            raise RuntimeError('Tree material save failed')
        materials[role] = mat
    I = N.module('import_navigation_runtime')
    I.common.DEST = cfg['native_directory']
    I.common.enable_interchange_fbx()
    sub = U.get_editor_subsystem(U.StaticMeshEditorSubsystem)
    for first in (r for r in export['rows'] if r['lod'] == 0):
        if cfg.get('reuse_mesh_directory'):
            path = cfg['reuse_mesh_directory'] + '/' + first['name']
            expected_meshes = read(OUTPUT / cfg['inspection_run'] / 'reuse-meshes.json')
            if N.sha(package_file(path)) != expected_meshes[path]:
                raise RuntimeError('Inspected source mesh changed')
            mesh = U.EditorAssetLibrary.duplicate_asset(path, cfg['native_directory'] + '/' + first['name'])
            if not isinstance(mesh, U.StaticMesh):
                raise RuntimeError('Texture-only mesh copy failed')
            for index, role in enumerate(first['materials']):
                mesh.set_material(index, materials[role])
            if not U.EditorAssetLibrary.save_loaded_asset(mesh, False):
                raise RuntimeError('Texture-only mesh copy save failed')
            continue
        source = ROOT / first['fbx']
        options, settings = I.pipeline(source)
        N.write(out / (first['name'] + '-pipeline.json'), settings)
        task = U.AssetImportTask()
        task.filename = str(source)
        task.destination_path = cfg['native_directory']
        task.automated = True
        task.save = False
        task.replace_existing = False
        task.options = options
        U.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
        U.InterchangeManager.get_interchange_manager_scripted().wait_until_all_tasks_done(False)
        if len(task.imported_object_paths) != 1:
            raise RuntimeError('One tree asset expected')
        mesh = U.load_asset(task.imported_object_paths[0])
        if not isinstance(mesh, U.StaticMesh) or mesh.get_name() != first['name']:
            raise RuntimeError('Unexpected tree import identity')
        for row in (r for r in export['rows'] if r['name'] == first['name'] and r['lod'] > 0):
            if sub.import_lod(mesh, row['lod'], str(ROOT / row['fbx'])) != row['lod']:
                raise RuntimeError('Custom tree LOD import failed')
        slots = [str(s.get_editor_property('imported_material_slot_name')) for s in mesh.get_editor_property('static_materials')]
        if slots != first['materials']:
            raise RuntimeError('Imported tree material identities differ')
        for index, role in enumerate(slots):
            mesh.set_material(index, materials[role])
        for lod in range(4):
            settings = sub.get_lod_build_settings(mesh, lod)
            settings.set_editor_property('use_full_precision_u_vs', True)
            settings.set_editor_property('generate_lightmap_u_vs', False)
            settings.set_editor_property('recompute_normals', False)
            settings.set_editor_property('recompute_tangents', False)
            sub.set_lod_build_settings(mesh, lod, settings)
            for section in range(mesh.get_num_sections(lod)):
                sub.enable_section_collision(mesh, False, lod, section)
        sub.remove_collisions(mesh)
        if not sub.set_lod_screen_sizes(mesh, cfg['lod_screen_sizes']):
            raise RuntimeError('Tree LOD screen-size setting failed')
        if cfg.get('include_all_lod_bounds'):
            box=mesh.get_bounding_box();lo=N.xyz(box.min);hi=N.xyz(box.max)
            all_rows=[r for r in export['rows'] if r['name']==first['name']]
            wanted_lo=[min(r['bounds_unreal_cm'][0][i] for r in all_rows) for i in range(3)]
            wanted_hi=[max(r['bounds_unreal_cm'][1][i] for r in all_rows) for i in range(3)]
            negative=[max(0,lo[i]-wanted_lo[i])+.05 for i in range(3)]
            positive=[max(0,wanted_hi[i]-hi[i])+.05 for i in range(3)]
            mesh.set_editor_property('negative_bounds_extension',U.Vector(*negative))
            mesh.set_editor_property('positive_bounds_extension',U.Vector(*positive))
            N.write(out/(first['name']+'-bounds.json'),dict(source_all_lod_bounds_cm=[wanted_lo,wanted_hi],
                imported_lod0_bounds_cm=[lo,hi],negative_extension_cm=negative,positive_extension_cm=positive))
        if not U.EditorAssetLibrary.save_loaded_asset(mesh, False):
            raise RuntimeError('Tree save failed')
    return verify_native(N, cfg, export, out)


def main(N, mode, run_id, config_path=None):
    if not re.fullmatch('[a-z0-9-]{1,70}', run_id):
        raise ValueError('Safe tree operation ID required')
    if mode.startswith('RUNTIME_'):
        return N.module('new_island_tree_runtime_review').main(N, N.module('new_island_tree_native'),
            mode[8:], run_id, read(config_path or CONFIG))
    if mode in ('COMPARE_STATUS', 'COMPARE_CANCEL'):
        state = getattr(N.U, KEY, {})
        if not state or state['out'].name != run_id:
            raise RuntimeError('Exact current comparison required')
        if mode == 'COMPARE_CANCEL' and state['active']:
            state['finish']('Explicit cancellation')
        return json.dumps(dict(active=state['active'], result=state['result']['result'], receipt=str(state['out'] / 'result.json')))
    if mode not in ('INSPECT', 'IMPORT', 'VERIFY', 'COMPARE', 'RECOVERY_INSPECT', 'RECOVER', 'MATERIAL_SAVE'):
        raise ValueError('Declared island tree prototype operation required')
    out = OUTPUT / run_id
    out.mkdir(parents=True, exist_ok=False)
    result = dict(result='FAIL', mode='TREE_' + mode, pid=os.getpid(), helper_sha256=N.sha(Path(__file__)))
    try:
        N.clean_world(mode not in ('RECOVERY_INSPECT', 'RECOVER', 'MATERIAL_SAVE'))
        cfg = read(config_path or CONFIG)
        N.write(out / 'authoring-native-config.json', cfg)
        if mode == 'MATERIAL_SAVE':
            if not cfg.get('leaf_cluster_materials'):
                raise RuntimeError('Only this inspected leaf-cluster verification side effect may be saved')
            allowed = {cfg['native_directory'] + '/M_Island02_' + role for role in cfg['material_sources']}
            dirty = [p.get_path_name() for p in list(N.U.EditorLoadingAndSavingUtils.get_dirty_content_packages())+
                     list(N.U.EditorLoadingAndSavingUtils.get_dirty_map_packages())]
            N.write(out / 'dirty-before.json', dirty)
            if set(dirty) != allowed:
                raise RuntimeError('Exactly the four inspected prototype materials must be dirty')
            for path in sorted(allowed):
                if not N.U.EditorAssetLibrary.save_loaded_asset(N.U.load_asset(path), False):
                    raise RuntimeError('Prototype material save failed: ' + path)
            N.clean_world()
        if mode == 'RECOVER':
            U = N.U
            failed = read(OUTPUT / 'aaa05-tree-v3-compare-1' / 'result.json')
            if failed['result'] != 'FAIL' or failed['pid'] != os.getpid():
                raise RuntimeError('Only the inspected failed comparison can be recovered')
            allowed = {N.MAP} | {cfg['native_directory'] + '/M_Island02_' + role for role in cfg['material_sources']}
            dirty = [p.get_path_name() for p in list(U.EditorLoadingAndSavingUtils.get_dirty_content_packages())+list(U.EditorLoadingAndSavingUtils.get_dirty_map_packages())]
            if not set(dirty) <= allowed:
                raise RuntimeError('Unrelated dirty work must not be discarded')
            map_file = ROOT / 'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap'
            if N.sha(map_file) != cfg['expected_map_sha256']:
                raise RuntimeError('Saved rollback map changed')
            result['materials'] = []
            for role in cfg['material_sources']:
                mat = U.load_asset(cfg['native_directory'] + '/M_Island02_' + role)
                mat.set_editor_property('used_with_instanced_static_meshes', True)
                errors = U.MaterialEditingLibrary.recompile_material(mat)
                if errors is None or list(errors) or not U.EditorAssetLibrary.save_loaded_asset(mat, False):
                    raise RuntimeError('Prototype instancing shader save failed')
                result['materials'].append(dict(path=mat.get_path_name(), instanced=True, sha256=N.sha(package_file(mat.get_path_name()))))
            # Engine FileHelpers.h documents LoadMap as not prompting/saving the
            # current map. Discard only this task's inspected unsaved preview.
            if not U.EditorLoadingAndSavingUtils.load_map(str(map_file)):
                raise RuntimeError('Saved production map reload failed')
            N.clean_world()
            terrain = read(ROOT / 'scripts/game/new_island_massing_v11.json')
            result['preservation'], after = N.preserve_home(terrain, True)
            before = json.loads(gzip.decompress((OUTPUT / 'aaa05-tree-v3-compare-1' / 'world-before.json.gz').read_bytes()))
            N.module('make_navigation_scene').C.equal(after, before, 'Reloaded tree-preview scene')
            if N.sha(map_file) != cfg['expected_map_sha256']:
                raise RuntimeError('Saved map bytes changed')
            result.update(result='TREE_PREVIEW_RECOVERED', map_sha256=N.sha(map_file))
            N.write(out / 'result.json', result)
            return json.dumps(result)
        if mode == 'RECOVERY_INSPECT':
            rows = []
            for expected in read(OUTPUT / cfg['inspection_run'] / 'groups.json'):
                component = N.U.load_object(None, expected['path'])
                rows.append(dict(expected=expected, actual=N.mesh_record(component),
                                 overrides=[m.get_path_name() if m else None for m in component.get_editor_property('override_materials')],
                                 instances=component.get_instance_count()))
            result.update(result='TREE_RECOVERY_INSPECTED', groups=rows,
                          dirty=[p.get_path_name() for p in list(N.U.EditorLoadingAndSavingUtils.get_dirty_content_packages())+list(N.U.EditorLoadingAndSavingUtils.get_dirty_map_packages())])
            if not result['dirty']:
                terrain = read(ROOT / 'scripts/game/new_island_massing_v11.json')
                result['preservation'], after = N.preserve_home(terrain, True)
                before = json.loads(gzip.decompress((OUTPUT / 'aaa05-tree-v3-compare-1' / 'world-before.json.gz').read_bytes()))
                (out / 'world-after.json.gz').write_bytes(gzip.compress(json.dumps(after).encode()))
                N.module('make_navigation_scene').C.equal(after, before, 'Recovered tree-preview scene')
                map_file = ROOT / 'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap'
                if N.sha(map_file) != cfg['expected_map_sha256']:
                    raise RuntimeError('Saved map bytes changed')
                result.update(result='TREE_PREVIEW_RECOVERY_VERIFIED', map_sha256=N.sha(map_file))
            N.write(out / 'result.json', result)
            return json.dumps(dict(result=result['result'], dirty=result['dirty'],
                groups=[dict(expected_mesh=r['expected']['mesh'], actual_mesh=r['actual']['mesh'],
                             expected_overrides=r['expected']['overrides'], actual_overrides=r['overrides']) for r in rows]))
        if mode == 'COMPARE':
            verification = read(OUTPUT / cfg.get('verification_run', 'aaa05-tree-v3-import-1') / 'host-verification.json')
            if verification['result'] != 'TREE_SOURCE_NATIVE_PASS':
                raise RuntimeError('Native corner verification required before scene comparison')
            return json.dumps(N.module('new_island_tree_review').start(N, N.module('new_island_tree_native'), cfg, run_id, out))
        terrain = read(ROOT / cfg.get('terrain_config','scripts/game/new_island_massing_v11.json'))
        map_file = ROOT / 'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap'
        if N.sha(map_file) != cfg['expected_map_sha256']:
            raise RuntimeError('Saved map differs from the accepted water checkpoint')
        before, _ = N.preserve_home(terrain, True)
        if mode == 'INSPECT':
            result.update(inspect(N, cfg, out))
        else:
            source = read(ROOT / cfg['source_recipe'])
            directory = ROOT / source['source_directory'] / cfg.get('export_folder', 'export-1')
            export = read(directory / 'manifest.json')
            if read(directory / 'fbx-verification.json')['result'] != 'TREE_FBX_PASS':
                raise RuntimeError('Host FBX verification required before import')
            for row in export['rows']:
                if N.sha(ROOT / row['fbx']) != row['fbx_sha256']:
                    raise RuntimeError('Tree FBX changed')
            result['meshes'] = import_assets(N, cfg, export, out) if mode == 'IMPORT' else verify_native(N, cfg, export, out)
            if cfg.get('leaf_cluster_materials'):
                result['materials'] = N.module('new_island_leaf_clusters_native').verify(N, cfg, out)
        N.clean_world()
        result['preservation'], _ = N.preserve_home(terrain, True)
        if result['preservation'] != before or N.sha(map_file) != cfg['expected_map_sha256']:
            raise RuntimeError('Scene changed during prototype asset work')
        result.update(result='TREE_' + mode + '_PASS', scope='Isolated versioned prototype assets. No population replacement or AAA acceptance.')
        N.write(out / 'result.json', result)
        return json.dumps(result)
    except Exception:
        result['error'] = traceback.format_exc()
        N.write(out / 'result.json', result)
        raise
