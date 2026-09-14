"""Island-only baked leaf textures and material graphs for the verified tree pilot."""
import json


def prepare_textures(N, cfg, out):
    U = N.U
    settings = cfg['leaf_cluster_materials']
    folder = N.ROOT / settings['atlas_directory']
    manifest = json.loads((folder / 'atlas-manifest.json').read_text())
    textures, rows = {}, []
    for role, filename in [('Base', 'LeafCluster_ALBEDO.png'), ('Normal', 'LeafCluster_NORMAL.png')]:
        source = folder / filename
        digest = next(row['sha256'] for row in manifest['maps'] if row['file'] == filename)
        if N.sha(source) != digest:
            raise RuntimeError('Baked leaf map changed: ' + filename)
        name = 'T_Island02_LeafCluster_' + role
        if settings.get('reuse_texture_directory'):
            path = settings['reuse_texture_directory'] + '/' + name
            tex = U.load_asset(path)
            file = N.module('new_island_tree_native').package_file(path)
            if not isinstance(tex, U.Texture2D) or N.sha(file) != settings['reuse_texture_hashes'][role]:
                raise RuntimeError('Pinned source texture differs: ' + path)
            textures[role] = tex
            rows.append(dict(role=role, path=tex.get_path_name(), source_sha256=digest, reused=True))
            continue
        task = U.AssetImportTask()
        task.filename = str(source)
        task.destination_path = cfg['native_directory']
        task.destination_name = name
        task.automated = True
        task.save = False
        task.replace_existing = False
        task.factory = U.TextureFactory()
        U.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
        if len(task.imported_object_paths) != 1:
            raise RuntimeError('One cluster texture expected')
        tex = U.load_asset(task.imported_object_paths[0])
        if not isinstance(tex, U.Texture2D) or tex.get_name() != name:
            raise RuntimeError('Unexpected cluster texture identity')
        tex.set_editor_property('srgb', role == 'Base')
        tex.set_editor_property('compression_settings', U.TextureCompressionSettings.TC_NORMALMAP
                                if role == 'Normal' else U.TextureCompressionSettings.TC_DEFAULT)
        # The Blender atlas encodes +Y tangent normals; Unreal uses the DX convention.
        tex.set_editor_property('flip_green_channel', role == 'Normal')
        tex.set_editor_property('address_x', U.TextureAddress.TA_CLAMP)
        tex.set_editor_property('address_y', U.TextureAddress.TA_CLAMP)
        tex.set_virtual_texture_streaming(False)
        U.SystemLibrary.execute_console_command(N.clean_world(False), 'Editor.AsyncTextureCompilationFinishAll')
        if not U.EditorAssetLibrary.save_loaded_asset(tex, False):
            raise RuntimeError('Cluster texture save failed')
        textures[role] = tex
        rows.append(dict(role=role, path=tex.get_path_name(), source_sha256=digest,
                         size=[tex.blueprint_get_size_x(), tex.blueprint_get_size_y()],
                         srgb=tex.get_editor_property('srgb'),
                         flip_green_channel=tex.get_editor_property('flip_green_channel')))
    if settings.get('wood_textures'):
        N.module('new_island_small_materials').prepare(N,cfg,out,textures)
    N.write(out / 'cluster-textures.json', rows)
    return textures


def configure_material(N, cfg, role, mat, textures, out):
    U, E = N.U, N.U.MaterialEditingLibrary
    p = cfg['leaf_cluster_materials']
    if role in p.get('wood_textures',{}):
        return N.module('new_island_small_materials').configure(N,cfg,role,mat,textures,out)
    if p.get('preserve_material_graphs'):
        return
    if role == 'ClusterBark':
        return
    original = {}
    for node in E.get_material_expressions(mat):
        if isinstance(node, U.MaterialExpressionTextureSample) and node.get_editor_property('texture'):
            texture = node.get_editor_property('texture')
            original[texture.get_name().rsplit('_', 1)[-1]] = texture
    leaf = role in ('LeafClusters', 'IndividualLeaves')
    base = textures['Base'] if role == 'LeafClusters' else original['Base']
    normal = textures['Normal'] if role == 'LeafClusters' else original['Normal']
    for node in list(E.get_material_expressions(mat)):
        E.delete_material_expression(mat, node)
    mat.set_editor_property('two_sided', leaf)
    mat.set_editor_property('blend_mode', U.BlendMode.BLEND_MASKED if leaf else U.BlendMode.BLEND_OPAQUE)
    mat.set_editor_property('shading_model', U.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE
                            if leaf else U.MaterialShadingModel.MSM_DEFAULT_LIT)
    mat.set_editor_property('opacity_mask_clip_value', p['alpha_clip'])

    def node(name, **props):
        value = E.create_material_expression(mat, getattr(U, 'MaterialExpression' + name))
        for key, val in props.items():
            value.set_editor_property(key, val)
        return value

    def connect(a, pin, b, target):
        if not E.connect_material_expressions(a, pin, b, target):
            raise RuntimeError('Cluster shader connection failed')

    def output(a, pin, prop):
        if not E.connect_material_property(a, pin, getattr(U.MaterialProperty, 'MP_' + prop)):
            raise RuntimeError('Cluster shader output failed: ' + prop)

    b = node('TextureSample', texture=base, sampler_type=U.MaterialSamplerType.SAMPLERTYPE_COLOR)
    n = node('TextureSample', texture=normal, sampler_type=U.MaterialSamplerType.SAMPLERTYPE_NORMAL)
    tint = (p.get('cluster_tint', p['leaf_tint']) if role == 'LeafClusters'
            else p['leaf_tint'] if leaf else p['branch_tint'])
    t = node('Constant3Vector', constant=U.LinearColor(*tint))
    colour = node('Multiply')
    connect(b, 'RGB', colour, 'A')
    connect(t, '', colour, 'B')
    output(colour, '', 'BASE_COLOR')
    if role == 'LeafClusters' and p.get('preserve_baked_normal_hemisphere', False):
        # Bough atlas normals already describe leaf orientations. A projection
        # card backface must not invert the entire captured leaf normal field.
        corrected = node('Multiply')
        connect(n, 'RGB', corrected, 'A')
        connect(node('TwoSidedSign'), '', corrected, 'B')
        output(corrected, '', 'NORMAL')
    else:
        output(n, 'RGB', 'NORMAL')
    output(node('Constant', r=p['roughness']), '', 'ROUGHNESS')
    output(node('Constant', r=p['specular']), '', 'SPECULAR')
    if leaf:
        alpha = b if role == 'LeafClusters' else node('TextureSample', texture=original['Alpha'],
                                                     sampler_type=U.MaterialSamplerType.SAMPLERTYPE_LINEAR_GRAYSCALE)
        output(alpha, 'A' if role == 'LeafClusters' else 'R', 'OPACITY_MASK')
        subsurface = node('Multiply', const_b=p['leaf_subsurface'])
        connect(colour, '', subsurface, 'A')
        output(subsurface, '', 'SUBSURFACE_COLOR')
    N.write(out / (role + '-material-recipe.json'), dict(role=role, base=base.get_path_name(),
        normal=normal.get_path_name(), tint=tint, leaf=leaf, settings=p))


def verify(N, cfg, out):
    U, E = N.U, N.U.MaterialEditingLibrary
    p = cfg['leaf_cluster_materials']
    rows = []
    package = N.module('new_island_tree_native').package_file
    for role in cfg['material_sources']:
        mat = U.load_asset(cfg['native_directory'] + '/M_Island02_' + role)
        leaf = role in ('LeafClusters', 'IndividualLeaves')
        if mat.get_editor_property('two_sided') != leaf:
            raise RuntimeError('Cluster sidedness differs')
        if mat.get_editor_property('blend_mode') != (U.BlendMode.BLEND_MASKED if leaf else U.BlendMode.BLEND_OPAQUE):
            raise RuntimeError('Cluster alpha mode differs')
        if mat.get_editor_property('shading_model') != (U.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE if leaf else U.MaterialShadingModel.MSM_DEFAULT_LIT):
            raise RuntimeError('Cluster shading model differs')
        if leaf and abs(mat.get_editor_property('opacity_mask_clip_value')-p['alpha_clip']) > 1e-6:
            raise RuntimeError('Cluster alpha cutoff differs')
        stats = E.get_statistics(mat)
        rows.append(dict(role=role, path=mat.get_path_name(), sha256=N.sha(package(mat.get_path_name())),
                         samplers=int(stats.get_editor_property('num_samplers')),
                         pixel_instructions=int(stats.get_editor_property('num_pixel_shader_instructions'))))
    for role in ('Base', 'Normal'):
        tex = U.load_asset(p.get('reuse_texture_directory',cfg['native_directory']) + '/T_Island02_LeafCluster_' + role)
        expected = dict(srgb=role=='Base', flip_green_channel=role=='Normal', virtual_texture_streaming=False,
                        compression_settings=U.TextureCompressionSettings.TC_NORMALMAP if role=='Normal' else U.TextureCompressionSettings.TC_DEFAULT)
        if any(tex.get_editor_property(k) != v for k,v in expected.items()):
            raise RuntimeError('Cluster texture colour/normal convention differs')
        expected_size = p.get('atlas_size', [2048,2048])
        if len(expected_size) != 2 or any(not isinstance(v, int) or v <= 0 for v in expected_size):
            raise RuntimeError('Invalid declared atlas dimensions')
        if [tex.blueprint_get_size_x(), tex.blueprint_get_size_y()] != expected_size:
            raise RuntimeError('Baked atlas size differs')
        rows.append(dict(role=role, path=tex.get_path_name(), sha256=N.sha(package(tex.get_path_name()))))
    if p.get('wood_textures'):
        rows.extend(N.module('new_island_small_materials').verify(N,cfg,out))
    N.write(out / 'cluster-material-verification.json', rows)
    return rows
