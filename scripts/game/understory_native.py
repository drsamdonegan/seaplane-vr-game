"""Serial native preparation and observation of a bounded low-plant trial."""
from pathlib import Path
import gzip, importlib.util, json, os, re, traceback
import unreal as U

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location('_understory_floor', ROOT / 'scripts/game/forest_floor_native.py')
D = importlib.util.module_from_spec(spec)
spec.loader.exec_module(D)
A, S, N, O, F = D.A, D.S, D.N, D.O, D.F
I = A.I
E = U.MaterialEditingLibrary
PROFILE = ROOT / 'scripts/game/understory.json'


def texture_sources(p):
    rows = {}
    baked = S.read(ROOT / p['source_directory'] / 'colour/manifest.json')
    for asset, settings in p['plants'].items():
        folder = ROOT / 'artifacts/environment/understory-source' / asset
        upstream = S.read(folder / 'provenance.json')['files']
        for role, suffix, ext in [('Base', 'diff', 'jpg'), ('Normal', 'nor_dx', 'png'), ('Rough', 'rough', 'exr'), ('Alpha', 'alpha', 'png')]:
            path = folder / 'textures' / (asset + '_' + suffix + '_2k.' + ext)
            pin = upstream['textures/' + path.name]['sha256']
            if role == 'Base' and asset == 'shrub_04':
                path = ROOT / baked['textures']['Base']['file']
                pin = baked['textures']['Base']['sha256']
            rows[settings['role'] + '_' + role] = (path, pin, role)
        if asset == 'shrub_04':
            row = baked['textures']['Subsurface']
            rows['Shrub_Subsurface'] = (ROOT / row['file'], row['sha256'], 'Subsurface')
    return rows


def textures(p, create=False):
    rows = {}
    for key, (path, pin, role) in texture_sources(p).items():
        S.require(S.sha(path) == pin, 'Pinned source texture differs')
        name = 'T_Understory_' + key
        dest = p['destination'] + '/' + name
        if create:
            S.require(not U.EditorAssetLibrary.does_asset_exist(dest), 'Inspect partial texture preparation')
            task = U.AssetImportTask()
            task.filename, task.destination_path, task.destination_name = str(path), p['destination'], name
            task.automated, task.save, task.replace_existing, task.factory = True, False, False, U.TextureFactory()
            U.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
            S.require(len(task.imported_object_paths) == 1, 'One texture per source required')
            t = U.load_asset(task.imported_object_paths[0])
            S.require(t.get_path_name().split('.')[0] == dest, 'Texture identity differs')
            t.set_editor_property('srgb', role in ['Base', 'Subsurface'])
            t.set_editor_property('compression_settings', U.TextureCompressionSettings.TC_NORMALMAP if role == 'Normal' else U.TextureCompressionSettings.TC_BC7 if role in ['Base', 'Subsurface'] else U.TextureCompressionSettings.TC_GRAYSCALE)
            t.set_editor_property('flip_green_channel', False)
            t.set_virtual_texture_streaming(False)
            U.SystemLibrary.execute_console_command(N.world(U), 'Editor.AsyncTextureCompilationFinishAll')
            S.require(U.EditorAssetLibrary.save_loaded_asset(t, False), 'Texture save failed')
        t = U.load_asset(dest)
        S.require(isinstance(t, U.Texture2D), 'Prepared texture missing')
        S.require(t.get_editor_property('srgb') == (role in ['Base', 'Subsurface']) and not t.get_editor_property('flip_green_channel'), 'Texture encoding differs')
        rows[key] = dict(path=t.get_path_name(), size=[t.blueprint_get_size_x(), t.blueprint_get_size_y()], srgb=t.get_editor_property('srgb'), compression=str(t.get_editor_property('compression_settings')))
    return rows


def materials(p):
    rows = {}
    for role in ('Shrub', 'Fern'):
        name = 'M_Understory_' + role
        S.require(not U.EditorAssetLibrary.does_asset_exist(p['destination'] + '/' + name), 'Inspect partial material')
        mat = U.AssetToolsHelpers.get_asset_tools().create_asset(name, p['destination'], U.Material, U.MaterialFactoryNew())
        for key, value in dict(two_sided=True, blend_mode=U.BlendMode.BLEND_MASKED, shading_model=U.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE,
                               opacity_mask_clip_value=p['alpha_clip'], used_with_instanced_static_meshes=True).items():
            mat.set_editor_property(key, value)
        nodes = {}
        for kind in ['Base', 'Normal', 'Rough', 'Alpha'] + (['Subsurface'] if role == 'Shrub' else []):
            node = E.create_material_expression(mat, U.MaterialExpressionTextureSample, -700, len(nodes) * 180)
            node.set_editor_property('texture', U.load_asset(p['destination'] + '/T_Understory_' + role + '_' + kind))
            node.set_editor_property('sampler_type', U.MaterialSamplerType.SAMPLERTYPE_NORMAL if kind == 'Normal' else U.MaterialSamplerType.SAMPLERTYPE_COLOR if kind in ['Base', 'Subsurface'] else U.MaterialSamplerType.SAMPLERTYPE_LINEAR_GRAYSCALE)
            nodes[kind] = node
        def link(a, output, b, input):
            S.require(E.connect_material_expressions(a, output, b, input), 'Material input failed')
        def prop(node, pin, name):
            S.require(E.connect_material_property(node, pin, getattr(U.MaterialProperty, 'MP_' + name)), 'Material output failed')
        prop(nodes['Base'], 'RGB', 'BASE_COLOR')
        prop(nodes['Rough'], 'R', 'ROUGHNESS')
        normal = nodes['Normal']
        if role == 'Shrub':
            # Source normal strength is 1.5; preserve the tangent direction and normalize.
            normal = E.create_material_expression(mat, U.MaterialExpressionCustom, -350, 200)
            normal.set_editor_property('code', 'return normalize(float3(N.xy * 1.5, N.z));')
            normal.set_editor_property('output_type', U.CustomMaterialOutputType.CMOT_FLOAT3)
            socket = U.CustomInput(); socket.set_editor_property('input_name', 'N')
            normal.set_editor_property('inputs', [socket]); link(nodes['Normal'], 'RGB', normal, 'N')
        prop(normal, '' if role == 'Shrub' else 'RGB', 'NORMAL')
        if role == 'Shrub':
            prop(nodes['Subsurface'], 'RGB', 'SUBSURFACE_COLOR')
        else:
            ss = E.create_material_expression(mat, U.MaterialExpressionMultiply, -350, 550)
            ss.set_editor_property('const_b', .5)
            link(nodes['Base'], 'RGB', ss, 'A'); prop(ss, '', 'SUBSURFACE_COLOR')
        fade = E.create_material_expression(mat, U.MaterialExpressionPerInstanceFadeAmount, -700, 1000)
        mask = E.create_material_expression(mat, U.MaterialExpressionMultiply, -350, 850)
        link(nodes['Alpha'], 'R', mask, 'A'); link(fade, '', mask, 'B'); prop(mask, '', 'OPACITY_MASK')
        specular = E.create_material_expression(mat, U.MaterialExpressionConstant, -300, 1100)
        specular.set_editor_property('r', ((1.45 - 1) / (1.45 + 1)) ** 2 / .08)
        prop(specular, '', 'SPECULAR')
        errors = E.recompile_material(mat)
        S.require(errors is not None and not list(errors), 'Plant shader compile failed: ' + str(errors))
        S.require(U.EditorAssetLibrary.save_loaded_asset(mat, False), 'Plant material save failed')
        rows[role] = dict(path=mat.get_path_name(), compile_errors=list(errors), expressions=len(E.get_material_expressions(mat)))
    return rows


def mesh(p, row, create=False):
    name = row['lods'][0]['name']
    sub = U.get_editor_subsystem(U.StaticMeshEditorSubsystem)
    settings = p['plants'][row['asset']]
    mat_path = p['destination'] + '/M_Understory_' + settings['role']
    dest = p['destination'] + '/' + name
    if create:
        S.require(not U.EditorAssetLibrary.does_asset_exist(dest), 'Inspect partial mesh import')
        source = ROOT / p['export_directory']
        I.common.enable_interchange_fbx()
        override, _ = I.pipeline(source / (name + '.fbx'))
        task = U.AssetImportTask()
        task.filename, task.destination_path, task.destination_name = str(source / (name + '.fbx')), p['destination'], name
        task.automated, task.save, task.replace_existing, task.options = True, False, False, override
        U.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
        U.InterchangeManager.get_interchange_manager_scripted().wait_until_all_tasks_done(False)
        S.require(len(task.imported_object_paths) == 1, 'One source plant required')
        obj = U.load_asset(task.imported_object_paths[0])
        S.require(obj.get_path_name().split('.')[0] == dest, 'Plant mesh identity differs')
        for lod in row['lods'][1:]:
            S.require(sub.import_lod(obj, lod['lod'], str(source / (lod['name'] + '.fbx'))) == lod['lod'], 'Plant LOD import failed')
        obj.set_material(0, U.load_asset(mat_path))
        for lod in row['lods']:
            index = lod['lod']
            sub.enable_section_collision(obj, False, index, 0)
            build = sub.get_lod_build_settings(obj, index)
            for key, value in dict(use_full_precision_u_vs=True, recompute_normals=False, recompute_tangents=False, generate_lightmap_u_vs=False).items():
                build.set_editor_property(key, value)
            sub.set_lod_build_settings(obj, index, build)
        S.require(sub.set_lod_screen_sizes(obj, settings['lod_screens']), 'Plant LOD screen save failed')
        S.require(U.EditorAssetLibrary.save_loaded_asset(obj, False), 'Plant mesh save failed')
    obj = U.load_asset(dest)
    S.require(isinstance(obj, U.StaticMesh) and obj.get_num_lods() == len(row['lods']), 'Native LOD inventory differs')
    S.require(obj.get_material(0).get_path_name().split('.')[0] == mat_path, 'Plant material differs')
    S.require(I.common.collision_facts(obj)['simple_count'] == 0 and not obj.get_editor_property('nanite_settings').get_editor_property('enabled'), 'Render-only plant required')
    facts = []
    for lod in row['lods']:
        index = lod['lod']
        S.require(obj.get_num_triangles(index) == lod['triangles'] and obj.get_num_sections(index) == 1 and sub.get_num_uv_channels(obj, index) == 1, 'Native plant topology/UV count differs')
        S.require(not sub.is_section_collision_enabled(obj, index, 0), 'Plant section collision enabled')
        build = sub.get_lod_build_settings(obj, index)
        S.require(build.get_editor_property('use_full_precision_u_vs') and not build.get_editor_property('recompute_normals') and not build.get_editor_property('recompute_tangents'), 'Plant build settings differ')
        facts.append(dict(lod=index, triangles=obj.get_num_triangles(index)))
    screens = list(sub.get_lod_screen_sizes(obj))
    S.require(len(screens) == len(settings['lod_screens']) and all(abs(a - b) < 1e-6 for a, b in zip(screens, settings['lod_screens'])), 'Plant LOD policy differs')
    return dict(path=dest, lods=facts, bounds=I.common.mesh_bounds(obj), screens=screens)


def main(mode, run_id):
    if mode == 'COST_STATUS':
        return F.module('_understory_cost', 'understory_cost.py').main('STATUS', run_id)
    S.require(not getattr(U, '_seaplane_understory_visibility_cost', {}).get('active'), 'Understory timing is active')
    if mode in ['SHOW', 'RESUME_PREVIEW', 'PARTIAL', 'GROUND_PROBE', 'PLAN', 'PREVIEW', 'CURRENT', 'SAVE', 'FRESH', 'RESTORE', 'FINISH', 'CLOSE_SCENE', 'COST']:
        return F.module('_understory_placement', 'understory_scene.py').main(mode, run_id)
    S.require(mode in ['INSPECT', 'TEXTURES', 'MATERIALS', 'MESHES', 'READBACK', 'AUDIT', 'VIEW', 'CLOSE'], 'Known understory operation required')
    S.require(re.fullmatch('[a-z0-9-]{1,70}', run_id), 'Safe run ID required')
    out = ROOT / 'gates/mcp' / run_id
    S.require(not out.exists(), 'Preserve prior receipt')
    out.mkdir(parents=True)
    (out / 'executed-helper.py').write_bytes(Path(__file__).read_bytes())
    r = dict(result='FAIL', mode=mode, pid=os.getpid(), AAA_accepted=False)
    try:
        p = S.read(PROFILE)
        level = U.get_editor_subsystem(U.LevelEditorSubsystem)
        S.require(N.world(U).get_outermost().get_path_name() == S.MAP and not level.is_in_play_in_editor() and not O.dirty_package_names(U), 'Clean production editor required')
        before = O.observe(U, N)
        baseline = json.loads(gzip.decompress((ROOT / p['baseline_world']).read_bytes()))
        S.compare_world(before, baseline, N.C)
        pins = S.read(ROOT / p.get('prepared_receipt', p['baseline_receipt']))['packages']
        S.require(A.packages() == pins, 'Native package bytes differ')
        pol = D.policies()
        N.C.equal(pol, S.read(ROOT / 'gates/mcp/crown-policy-save-1/result.json')['policies_after'], 'Saved HISM policies')
        manifest = S.read(ROOT / p['export_directory'] / 'manifest.json')
        S.require(all(S.sha(ROOT / p['export_directory'] / k) == v for k, v in manifest['files'].items()), 'Source export differs')
        r['selected'] = [a.get_path_name() for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_selected_level_actors()]
        if mode == 'INSPECT':
            S.require(p['stage'] == 'SOURCE_REVIEWED' and not U.EditorAssetLibrary.list_assets(p['destination'], True, False), 'Reviewed source and empty destination required')
            r['context'] = {a['label']:dict(path=k, components=a['components']) for k, a in before['actors'].items() if any(x in a['label'] for x in ['Shore', 'EF11', 'EF12', 'Coastal_Crown', 'SM_NAV_'])}
            p.update(stage='NATIVE_INSPECTED', inspect_pid=os.getpid(), original_game_view=bool(level.editor_get_game_view()))
        elif mode == 'TEXTURES':
            S.require(p['stage'] == 'NATIVE_INSPECTED', 'Inspection required')
            r['textures'] = textures(p, True); p['stage'] = 'TEXTURES_READY'
        elif mode == 'MATERIALS':
            S.require(p['stage'] == 'TEXTURES_READY', 'Prepared textures required')
            r['materials'] = materials(p); p['stage'] = 'MATERIALS_READY'
        elif mode == 'MESHES':
            S.require(p['stage'] == 'MATERIALS_READY', 'Prepared materials required')
            r['meshes'] = [mesh(p, row, True) for row in manifest['variants']]
            p.update(stage='PREPARED_UNASSIGNED', save_pid=os.getpid())
        elif mode == 'READBACK':
            S.require(p['stage'] == 'PREPARED_UNASSIGNED', 'Prepared assets required')
            payload = []
            for row in manifest['variants']:
                obj = U.load_asset(p['destination'] + '/' + row['lods'][0]['name'])
                for lod in row['lods']:
                    vertices, indices, normals, uvs, _ = U.ProceduralMeshLibrary.get_section_from_static_mesh(obj, lod['lod'], 0)
                    payload.append(dict(name=lod['name'], indices=list(indices), vertices=[[v.x, v.y, v.z, n.x, n.y, n.z, uv.x, uv.y] for v, n, uv in zip(vertices, normals, uvs)]))
            F.world_file(out / 'render.json.gz', payload)
            r['readback'] = dict(file=(out / 'render.json.gz').relative_to(ROOT).as_posix(), sha256=S.sha(out / 'render.json.gz'))
        elif mode == 'AUDIT':
            r.update(textures=textures(p), meshes=[mesh(p, row) for row in manifest['variants']])
        elif mode == 'VIEW':
            level.editor_set_game_view(True)
        elif mode == 'CLOSE':
            level.editor_set_game_view(p['original_game_view'])
        after = O.observe(U, N)
        S.compare_world(after, before, N.C)
        N.C.equal(D.policies(), pol, 'Existing HISM policies unchanged')
        current = A.packages()
        S.require(all(current[k] == v for k, v in pins.items()), 'Pre-existing native package changed')
        S.require(all(k.startswith(p['destination'].removeprefix('/Game/') + '/') for k in set(current) - set(pins)), 'Unexpected new asset')
        S.require(not O.dirty_package_names(U), 'Explicit asset save required')
        r.update(result='UNDERSTORY_' + mode + '_PASS', packages=current, actors=len(after['actors']), dirty_after=[])
        if mode in ['TEXTURES', 'MATERIALS', 'MESHES']:
            p['prepared_receipt'] = (out / 'result.json').relative_to(ROOT).as_posix()
        F.world_file(out / 'world-after.json.gz', after)
        F.write(PROFILE, p)
    except Exception as error:
        r.update(error=str(error), traceback=traceback.format_exc())
    F.write(out / 'result.json', r)
    S.require(r['result'] != 'FAIL', r.get('error', 'Understory operation failed'))
    if mode == 'CLOSE':
        U.SystemLibrary.execute_console_command(N.world(U), 'QUIT_EDITOR')
    return json.dumps(dict(result=r['result'], pid=r['pid'], receipt=str(out / 'result.json')))
