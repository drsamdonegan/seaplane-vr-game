"""Import and review one pine prototype through serial Unreal MCP."""
from pathlib import Path
import copy, gzip, hashlib, importlib.util, json, os, re, traceback
import unreal as U

ROOT = Path(__file__).resolve().parents[2]


def require(v, message):
    if not v:
        raise RuntimeError(message)


def read(p):
    return json.loads(Path(p).read_text(encoding='utf-8-sig'))


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def module(name, path):
    s = importlib.util.spec_from_file_location(name, ROOT / path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


def make_material(p, role, textures):
    E = U.MaterialEditingLibrary
    mat = U.AssetToolsHelpers.get_asset_tools().create_asset('M_Pine_' + role, p['destination'], U.Material, U.MaterialFactoryNew())
    require(mat, 'Material creation failed')
    leaves = role == 'Leaves'
    for k, v in {'two_sided': leaves, 'blend_mode': U.BlendMode.BLEND_MASKED if leaves else U.BlendMode.BLEND_OPAQUE,
                 'shading_model': U.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE if leaves else U.MaterialShadingModel.MSM_DEFAULT_LIT,
                 'opacity_mask_clip_value': p['leaf_alpha_clip'], 'used_with_instanced_static_meshes': True}.items():
        mat.set_editor_property(k, v)
    nodes = {}
    for kind, prop in [('Base', U.MaterialProperty.MP_BASE_COLOR), ('Normal', U.MaterialProperty.MP_NORMAL),
                       ('Rough', U.MaterialProperty.MP_ROUGHNESS)] + ([('Alpha', U.MaterialProperty.MP_OPACITY_MASK)] if leaves else []):
        node = E.create_material_expression(mat, U.MaterialExpressionTextureSample, -500, 160*len(nodes))
        nodes[kind] = node
        node.set_editor_property('texture', textures[role+'_'+kind])
        node.set_editor_property('sampler_type', U.MaterialSamplerType.SAMPLERTYPE_NORMAL if kind == 'Normal' else
                                U.MaterialSamplerType.SAMPLERTYPE_COLOR if kind == 'Base' else U.MaterialSamplerType.SAMPLERTYPE_LINEAR_GRAYSCALE)
        require(E.connect_material_property(node, 'RGB' if kind in ('Base', 'Normal') else 'R', prop), 'Texture connection failed')
    if leaves:
        tint = E.create_material_expression(mat, U.MaterialExpressionMultiply, -200, 600)
        tint.set_editor_property('const_b', p['leaf_subsurface'])
        require(E.connect_material_expressions(nodes['Base'], 'RGB', tint, 'A'), 'Subsurface colour input failed')
        require(E.connect_material_property(tint, '', U.MaterialProperty.MP_SUBSURFACE_COLOR), 'Subsurface colour output failed')
    errors = E.recompile_material(mat)
    require(errors is not None and not list(errors), 'Material compile failed: ' + str(errors))
    require(U.EditorAssetLibrary.save_loaded_asset(mat, False), 'Explicit material save failed')
    return mat


def import_assets(p, manifest, world, refine=False):
    dest = p['destination']
    existing = U.EditorAssetLibrary.list_assets(dest, True, False)
    require(len(existing) == 14 if refine else not existing, 'Inspected candidate asset inventory required')
    src = (ROOT / p['source_blend']).parent / 'textures'
    provenance = read(src.parent / 'provenance.json')['files']
    textures, materials = {}, {}
    for role, prefix in [('Bark', 'pine_tree_01_bark'), ('Trunk', 'pine_tree_01_trunk_b'), ('Leaves', 'pine_tree_01_twig')]:
        if refine and role != 'Leaves':
            materials[role] = U.load_asset(dest+'/M_Pine_'+role)
            continue
        for kind, suffix in [('Base', 'diff'), ('Normal', 'nor_gl'), ('Rough', 'rough')] + ([('Alpha', 'alpha')] if role == 'Leaves' else []):
            name = prefix + '_' + suffix + '_1k.png'
            file = src / name
            require(sha(file) == provenance['textures/'+name]['sha256'], 'Licensed source texture changed')
            target = 'T_Pine_' + role + '_' + kind
            if role == 'Leaves':
                file = ROOT/p['source_directory']/'textures'/(target+'.png')
                require(sha(file) == manifest['files']['textures/'+target+'.png'], 'Authored atlas changed')
            task = U.AssetImportTask()
            task.filename, task.destination_path, task.destination_name = str(file), dest, target
            task.automated, task.replace_existing, task.save = True, refine, False
            task.factory = U.TextureFactory()
            U.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
            require(len(task.imported_object_paths) == 1, 'One imported texture required')
            tex = U.load_asset(task.imported_object_paths[0])
            require(isinstance(tex, U.Texture2D), 'Texture2D required')
            if tex.get_name() != target:
                require(U.EditorAssetLibrary.rename_asset(tex.get_path_name(), dest+'/'+target), 'Texture rename failed')
                tex = U.load_asset(dest+'/'+target)
            tex.set_editor_property('srgb', kind == 'Base')
            tex.set_editor_property('compression_settings', U.TextureCompressionSettings.TC_NORMALMAP if kind == 'Normal' else
                                    U.TextureCompressionSettings.TC_DEFAULT if kind == 'Base' else U.TextureCompressionSettings.TC_GRAYSCALE)
            tex.set_editor_property('flip_green_channel', kind == 'Normal')
            tex.set_virtual_texture_streaming(False)
            U.SystemLibrary.execute_console_command(world, 'Editor.AsyncTextureCompilationFinishAll')
            require(U.EditorAssetLibrary.save_loaded_asset(tex, False), 'Explicit texture save failed')
            textures[role+'_'+kind] = tex
        if refine:
            materials[role] = U.load_asset(dest+'/M_Pine_'+role)
            for node in U.MaterialEditingLibrary.get_material_expressions(materials[role]):
                if isinstance(node, U.MaterialExpressionTextureSample):
                    previous = node.get_editor_property('texture')
                    kind = previous.get_name().split('_')[-1]
                    require(kind in ('Base', 'Normal', 'Rough', 'Alpha'), 'Unexpected inspected shader node')
                    node.set_editor_property('texture', textures[role+'_'+kind])
            require(not list(U.MaterialEditingLibrary.recompile_material(materials[role])), 'Atlas material compile failed')
            require(U.EditorAssetLibrary.save_loaded_asset(materials[role], False), 'Atlas material save failed')
        else:
            materials[role] = make_material(p, role, textures)
    I = module('_pine_import', 'scripts/game/import_navigation_runtime.py')
    I.common.DEST = dest
    I.common.enable_interchange_fbx()
    source = ROOT / p['source_directory']
    override, settings = I.pipeline(source / (p['asset_name']+'.fbx'))
    task = U.AssetImportTask()
    task.filename, task.destination_path = str(source / (p['asset_name']+'.fbx')), dest
    task.destination_name, task.replace_existing = p['asset_name'], refine
    task.automated, task.save, task.options = True, False, override
    U.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    U.InterchangeManager.get_interchange_manager_scripted().wait_until_all_tasks_done(False)
    require(len(task.imported_object_paths) == 1, 'One pine mesh required')
    mesh = U.load_asset(task.imported_object_paths[0])
    require(isinstance(mesh, U.StaticMesh), 'Imported pine mesh missing')
    if mesh.get_name() != p['asset_name']:
        require(mesh.get_name() == p['asset_name']+'_001', 'Unexpected imported identity')
        require(U.EditorAssetLibrary.rename_asset(mesh.get_path_name(), dest+'/'+p['asset_name']), 'Canonical mesh rename failed')
        mesh = U.load_asset(dest+'/'+p['asset_name'])
    sub = U.get_editor_subsystem(U.StaticMeshEditorSubsystem)
    for row in manifest['lods'][1:]:
        require(sub.import_lod(mesh, row['lod'], str(source/(row['name']+'.fbx'))) == row['lod'], 'Custom pine LOD import failed')
    mapping = {'pine_tree_01_bark': 'Bark', 'pine_tree_01_trunk_b': 'Trunk', 'pine_tree_01_twig': 'Leaves', 'pine_tree_01_dead_branches': 'Bark'}
    slots = [str(v.get_editor_property('imported_material_slot_name')) for v in mesh.get_editor_property('static_materials')]
    require(set(slots) == set(mapping) and len(slots) == 4, 'Four source material roles required: '+str(slots))
    for i, slot in enumerate(slots):
        mesh.set_material(i, materials[mapping[slot]])
    for lod in range(4):
        for section in range(mesh.get_num_sections(lod)):
            sub.enable_section_collision(mesh, False, lod, section)
    require(sub.set_lod_screen_sizes(mesh, p['lod_screens']), 'LOD screen-size save failed')
    mesh.set_editor_property('negative_bounds_extension', U.Vector())
    mesh.set_editor_property('positive_bounds_extension', U.Vector())
    raw = I.common.mesh_bounds(mesh)
    low = [min(row['bounds_unreal_cm'][0][k] for row in manifest['lods']) for k in range(3)]
    high = [max(row['bounds_unreal_cm'][1][k] for row in manifest['lods']) for k in range(3)]
    mesh.set_editor_property('negative_bounds_extension', U.Vector(*[max(0, a-b) for a, b in zip(raw['min_cm'], low)]))
    mesh.set_editor_property('positive_bounds_extension', U.Vector(*[max(0, a-b) for a, b in zip(high, raw['max_cm'])]))
    require(U.EditorAssetLibrary.save_loaded_asset(mesh, False), 'Explicit pine mesh save failed')
    return {'mesh': mesh.get_path_name(), 'slots': slots, 'textures': {k: v.get_path_name() for k, v in textures.items()}}


def asset_facts(p, manifest, out):
    mesh = U.load_asset(p['destination']+'/'+p['asset_name'])
    require(isinstance(mesh, U.StaticMesh), 'Prepared pine missing')
    sub = U.get_editor_subsystem(U.StaticMeshEditorSubsystem)
    I = module('_pine_facts', 'scripts/game/import_navigation_runtime.py')
    facts = {'mesh': mesh.get_path_name(), 'triangles': [mesh.get_num_triangles(i) for i in range(mesh.get_num_lods())],
             'screen_sizes': list(sub.get_lod_screen_sizes(mesh)), 'bounds': I.common.mesh_bounds(mesh),
             'bounds_extensions': {k: [getattr(mesh.get_editor_property(k), a) for a in ('x', 'y', 'z')]
                                   for k in ('negative_bounds_extension', 'positive_bounds_extension')},
             'materials': [mesh.get_material(i).get_path_name() for i in range(len(mesh.get_editor_property('static_materials')))],
             'section_materials': [[sub.get_lod_material_slot(mesh, lod, s) for s in range(mesh.get_num_sections(lod))] for lod in range(mesh.get_num_lods())]}
    (out / 'asset-facts.json').write_text(json.dumps(facts, indent=2) + '\n')
    require(facts['triangles'] == [r['triangles'] for r in manifest['lods']], 'Native/source LOD triangle counts differ')
    require(all(abs(a-b) < 1e-6 for a, b in zip(facts['screen_sizes'], p['lod_screens'])), 'Native LOD screen sizes differ')
    require(all(sorted(row) == [0, 1, 2, 3] for row in facts['section_materials']), 'Native LOD sections lost a source role')
    require(not mesh.get_editor_property('nanite_settings').get_editor_property('enabled'), 'Forward renderer requires non-Nanite pine')
    expected = [[min(r['bounds_unreal_cm'][0][k] for r in manifest['lods']) for k in range(3)],
                [max(r['bounds_unreal_cm'][1][k] for r in manifest['lods']) for k in range(3)]]
    for actual, wanted in zip([facts['bounds']['min_cm'], facts['bounds']['max_cm']], expected):
        require(max(abs(a-b) for a, b in zip(actual, wanted)) < .06, 'Native source bounds/axes differ')
    return facts


def material_facts(p):
    E = U.MaterialEditingLibrary
    facts = {}
    for role in ('Bark', 'Trunk', 'Leaves'):
        mat = U.load_asset(p['destination']+'/M_Pine_'+role)
        nodes = E.get_material_expressions(mat)
        row = {'properties': {k: str(mat.get_editor_property(k)) for k in ('two_sided', 'blend_mode', 'shading_model', 'opacity_mask_clip_value')},
               'outputs': {}, 'nodes': {}}
        for key in ('MP_BASE_COLOR', 'MP_NORMAL', 'MP_ROUGHNESS', 'MP_OPACITY_MASK', 'MP_SUBSURFACE_COLOR', 'MP_EMISSIVE_COLOR'):
            prop = getattr(U.MaterialProperty, key)
            node = E.get_material_property_input_node(mat, prop)
            row['outputs'][key] = {'node': node.get_name() if node else None, 'pin': str(E.get_material_property_input_node_output_name(mat, prop))}
        for node in nodes:
            data = {'class': node.get_class().get_path_name()}
            if isinstance(node, U.MaterialExpressionTextureSample):
                tex = node.get_editor_property('texture')
                data.update(texture=tex.get_path_name(), sampler=str(node.get_editor_property('sampler_type')),
                            texture_properties={k: str(tex.get_editor_property(k)) for k in ('srgb', 'compression_settings', 'flip_green_channel', 'virtual_texture_streaming')},
                            size=[tex.blueprint_get_size_x(), tex.blueprint_get_size_y()],
                            source=tex.get_editor_property('asset_import_data').extract_filenames())
            row['nodes'][node.get_name()] = data
        facts[role] = row
    return facts


def uv_facts(p):
    mesh = U.load_asset(p['destination']+'/'+p['asset_name'])
    result = []
    for lod in range(mesh.get_num_lods()):
        desc = mesh.get_static_mesh_description(lod)
        row = {'lod': lod, 'uv_channels': U.get_editor_subsystem(U.StaticMeshEditorSubsystem).get_num_uv_channels(mesh, lod), 'groups': {}}
        for role in range(desc.get_polygon_group_count()):
            group = U.PolygonGroupID()
            group.set_editor_property('id_value', role)
            polygons = desc.get_polygon_group_polygons(group)
            coords, tris = [], 0
            for polygon in polygons:
                tris += desc.get_num_polygon_triangles(polygon)
                for vi in desc.get_polygon_vertex_instances(polygon):
                    uv = desc.get_vertex_instance_uv(vi, 0)
                    coords.append([uv.x, uv.y])
            row['groups'][role] = {'triangles': tris, 'uv_min': [min(v[k] for v in coords) for k in range(2)],
                                  'uv_max': [max(v[k] for v in coords) for k in range(2)], 'first_uvs': coords[:24],
                                  'unique_uvs': len(set(tuple(v) for v in coords))}
        result.append(row)
    return result


def normalize_editor_icon(observed, baseline, ap, N):
    old_components = baseline['actors'][ap]['components']
    new_components = observed['actors'][ap]['components']
    old_icons = [k for k, v in old_components.items() if v['class'] == '/Script/Engine.BillboardComponent']
    new_icons = [k for k, v in new_components.items() if v['class'] == '/Script/Engine.BillboardComponent']
    require(len(old_icons) == len(new_icons) == 1, 'One editor icon on the pilot actor required')
    old_icon, new_icon = old_icons[0], new_icons[0]
    require(not new_components[new_icon]['observable_render_eligible'], 'Only an editor-only billboard identity may be normalized')
    N.C.equal(new_components[new_icon], old_components[old_icon], 'Complete regenerated editor icon fields')
    if old_icon != new_icon:
        new_components[old_icon] = new_components.pop(new_icon)
    return {'before': old_icon, 'after': new_icon, 'all_fields_equal': True}


def main(mode, run_id):
    require(mode in ('INSPECT', 'CURRENT', 'RENDER', 'REFINE', 'SHADING_CONTROL', 'UV', 'MATERIALS', 'CHECK', 'ASSETS', 'BOUNDS', 'IMPORT', 'APPLY', 'SAVE', 'AUDIT', 'RESTORE'), 'Fixed pine mode required')
    require(re.fullmatch('[A-Za-z0-9_-]{1,70}', run_id), 'Fresh safe run ID required')
    out = ROOT / 'gates/mcp' / run_id
    require(not out.exists(), 'Preserve earlier evidence')
    out.mkdir(parents=True)
    r = {'mode': mode, 'pid': os.getpid(), 'result': 'FAIL', 'AAA_accepted': False}
    try:
        p = read(ROOT / 'scripts/game/environment_pine_derivative.json')
        if mode in ('IMPORT', 'REFINE', 'APPLY', 'BOUNDS', 'SHADING_CONTROL'):
            require(p.get('visual_status') != 'PARKED', 'Pine visual campaign is PARKED at 3/3; no fourth mutation in this pass')
        manifest = read(ROOT / p['source_directory'] / 'manifest.json')
        for file, digest in manifest['files'].items():
            require(sha(ROOT / p['source_directory'] / file) == digest, 'Authored pine changed')
        require(sha(ROOT / p['baseline_world']) == p['baseline_sha256'], 'Pinned scene baseline changed')
        baseline = json.loads(gzip.decompress((ROOT / p['baseline_world']).read_bytes()))
        N = module('_pine_nav', 'scripts/game/make_navigation_scene.py')
        O = module('_pine_world', 'scripts/game/assign_production_cockpit.py')
        level = U.get_editor_subsystem(U.LevelEditorSubsystem)
        require(N.world(U).get_outermost().get_path_name() == p['map'] and not level.is_in_play_in_editor(), 'Production editor without PIE required')
        require(set(O.dirty_package_names(U)) <= ({p['map']} if mode in ('CURRENT', 'RENDER', 'SHADING_CONTROL', 'UV', 'MATERIALS', 'CHECK', 'SAVE', 'AUDIT', 'RESTORE') else set()), 'Unrelated dirty packages')
        r['world_before'] = O.observe(U, N)
        if mode == 'RENDER':
            mesh = U.load_asset(p['destination']+'/'+p['asset_name'])
            r['render_sections'] = []
            for lod in range(mesh.get_num_lods()):
                sections = []
                for section in range(mesh.get_num_sections(lod)):
                    vertices, indices, normals, uvs, tangents = U.ProceduralMeshLibrary.get_section_from_static_mesh(mesh, lod, section)
                    sections.append({'section': section, 'triangles': len(indices)//3, 'vertices': len(vertices),
                                     'uv_min': [min(getattr(v, k) for v in uvs) for k in ('x', 'y')],
                                     'uv_max': [max(getattr(v, k) for v in uvs) for k in ('x', 'y')]})
                r['render_sections'].append({'lod': lod, 'sections': sections})
            (out/'render-sections.json').write_text(json.dumps(r['render_sections'], indent=2)+'\n')
        if mode == 'SHADING_CONTROL':
            r['material_before'] = material_facts(p)
            mat = U.load_asset(p['destination']+'/M_Pine_Leaves')
            require(mat.get_editor_property('shading_model') == U.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE, 'Inspected foliage shader required')
            mat.modify()
            mat.set_editor_property('shading_model', U.MaterialShadingModel.MSM_DEFAULT_LIT)
            require(not list(U.MaterialEditingLibrary.recompile_material(mat)), 'Shading control compile failed')
            require(U.EditorAssetLibrary.save_loaded_asset(mat, False), 'Shading control asset save failed')
            r['material_after'] = material_facts(p)
        if mode == 'UV':
            r['uv_facts'] = uv_facts(p)
            (out / 'uv-facts.json').write_text(json.dumps(r['uv_facts'], indent=2) + '\n')
        if mode == 'MATERIALS':
            r['material_facts'] = material_facts(p)
            (out / 'material-facts.json').write_text(json.dumps(r['material_facts'], indent=2, default=str) + '\n')
        if mode == 'CURRENT':
            r['dirty_after'] = O.dirty_package_names(U)
            r['result'] = 'PINE_CURRENT_DIAGNOSTIC'
            (out / 'result.json').write_text(json.dumps(r, indent=2, default=str) + '\n')
            return json.dumps({'result': r['result'], 'receipt': str(out/'result.json'), 'dirty_after': r['dirty_after']})
        rows = [(ap, cp, c) for ap, a in baseline['actors'].items() for cp, c in a['components'].items()
                if '/CanopyNormals_V1/'+p['pilot_prototype']+'.' in str(c.get('mesh', ''))]
        require(len(rows) == 1, 'One inspected pilot HISM required')
        ap, cp, original = rows[0]
        c = U.find_object(None, cp)
        require(isinstance(c, U.HierarchicalInstancedStaticMeshComponent) and c.get_instance_count() == 1241, 'Pilot scope changed')
        require(c.get_collision_enabled() == U.CollisionEnabled.NO_COLLISION and list(c.get_cull_distances()) == [0, 220000], 'Preserve render-only canopy/culls')
        require(c.get_editor_property('forced_lod_model') == 0, 'Automatic LOD selection required')
        if mode in ('INSPECT', 'ASSETS', 'BOUNDS', 'IMPORT', 'REFINE', 'APPLY'):
            before_normalized = copy.deepcopy(r['world_before'])
            r['editor_icon_before'] = normalize_editor_icon(before_normalized, baseline, ap, N)
            N.C.equal(before_normalized, baseline, 'Full original scene before pine changes')
        if mode == 'IMPORT':
            r['imported'] = import_assets(p, manifest, N.world(U))
        if mode == 'REFINE':
            require(manifest['atlas']['new_opaque_pixels_outside_source'] == 0, 'Atlas must preserve source UV coverage')
            require(len(manifest['atlas']['tiles']) == 27, 'Inspected atlas footprint count changed')
            r['material_before'] = material_facts(p)
            (out/'before').mkdir()
            r['asset_before'] = asset_facts(p, read(ROOT/'artifacts/environment/pine-derivative-v3/manifest.json'), out/'before')
            r['imported'] = import_assets(p, manifest, N.world(U), refine=True)
            r['material_after'] = material_facts(p)
            r['uv_after'] = uv_facts(p)
        if mode == 'BOUNDS':
            previous = read(ROOT / 'gates/mcp/ef10-pine-assets-2/asset-facts.json')
            mesh = U.load_asset(previous['mesh'])
            require(all(v == [0, 0, 0] for v in previous['bounds_extensions'].values()), 'Only inspected unextended bounds may be repaired')
            for key in previous['bounds_extensions']:
                require(mesh.get_editor_property(key) == U.Vector(), 'Native bounds extension changed')
            low = [min(row['bounds_unreal_cm'][0][k] for row in manifest['lods']) for k in range(3)]
            high = [max(row['bounds_unreal_cm'][1][k] for row in manifest['lods']) for k in range(3)]
            negative = [max(0, a-b) for a, b in zip(previous['bounds']['min_cm'], low)]
            positive = [max(0, a-b) for a, b in zip(high, previous['bounds']['max_cm'])]
            mesh.modify()
            mesh.set_editor_property('negative_bounds_extension', U.Vector(*negative))
            mesh.set_editor_property('positive_bounds_extension', U.Vector(*positive))
            require(U.EditorAssetLibrary.save_loaded_asset(mesh, False), 'Explicit all-LOD bounds save failed')
        if mode not in ('INSPECT',):
            r['asset_facts'] = asset_facts(p, manifest, out)
        if mode in ('REFINE', 'APPLY', 'CHECK', 'SAVE', 'AUDIT'):
            r['material_facts'] = material_facts(p)
            leaves = r['material_facts']['Leaves']
            require('MSM_TWO_SIDED_FOLIAGE' in leaves['properties']['shading_model'], 'Lighting null must be restored')
            for node in leaves['nodes'].values():
                if 'texture' not in node:
                    continue
                kind = node['texture'].split('.')[-1].split('_')[-1]
                expected_file = ROOT/p['source_directory']/'textures'/('T_Pine_Leaves_'+kind+'.png')
                paths = list(node['source']) if not isinstance(node['source'], str) else json.loads(node['source'])
                require(len(paths) == 1 and Path(paths[0]).resolve() == expected_file.resolve(), 'Native leaf texture points at the wrong atlas source')
                require(node['size'] == [p['atlas_size'], p['atlas_size']], 'Native atlas size differs')
                props = node['texture_properties']
                require(props['srgb'] == str(kind == 'Base') and props['flip_green_channel'] == str(kind == 'Normal') and props['virtual_texture_streaming'] == 'False', 'Native atlas colour/normal/streaming settings differ')
        if mode in ('APPLY', 'RESTORE'):
            if mode == 'RESTORE':
                mat = U.load_asset(p['destination']+'/M_Pine_Leaves')
                if mat.get_editor_property('shading_model') == U.MaterialShadingModel.MSM_DEFAULT_LIT:
                    mat.modify()
                    mat.set_editor_property('shading_model', U.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE)
                    require(not list(U.MaterialEditingLibrary.recompile_material(mat)), 'Restore foliage shader compile failed')
                    require(U.EditorAssetLibrary.save_loaded_asset(mat, False), 'Restore foliage shader save failed')
            c.modify()
            require(c.set_static_mesh(U.load_asset(original['mesh'] if mode == 'RESTORE' else r['asset_facts']['mesh'])), 'Pilot mesh assignment failed')
            c.set_editor_property('override_materials', [U.load_asset(path) for path in original['override_materials']] if mode == 'RESTORE' else [])
        after = O.observe(U, N)
        normalized = copy.deepcopy(after)
        if mode in ('APPLY', 'RENDER', 'SHADING_CONTROL', 'UV', 'MATERIALS', 'CHECK', 'SAVE', 'AUDIT'):
            edited = normalized['actors'][ap]['components'][cp]
            require(edited['mesh'] == r['asset_facts']['mesh'] and edited['materials'] == r['asset_facts']['materials'] and edited['override_materials'] == [], 'Pilot material/mesh bindings differ')
            for key in ('mesh', 'materials', 'override_materials'):
                edited[key] = original[key]
        r['editor_icon_identity'] = normalize_editor_icon(normalized, baseline, ap, N)
        N.C.equal(normalized, baseline, 'Only one pilot mesh/material binding may change')
        if mode in ('SAVE', 'RESTORE'):
            require(level.save_current_level(), 'Explicit pilot map save failed')
        r['world_after'] = O.observe(U, N)
        N.C.equal(r['world_after'], after, 'Save preserves reviewed world')
        r['dirty_after'] = O.dirty_package_names(U)
        require(set(r['dirty_after']) <= {p['map']} and (mode not in ('SAVE', 'AUDIT', 'RESTORE', 'IMPORT') or not r['dirty_after']), 'Unexpected dirty result')
        r['result'] = 'PINE_DERIVATIVE_' + mode
    except Exception as error:
        r.update(error=str(error), traceback=traceback.format_exc())
    (out / 'result.json').write_text(json.dumps(r, indent=2, default=str) + '\n')
    require(r['result'] != 'FAIL', r.get('error', 'Pine operation failed'))
    return json.dumps({'result': r['result'], 'pid': r['pid'], 'receipt': str(out/'result.json'), 'dirty_after': r['dirty_after']})
