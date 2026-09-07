"""Bounded asset preparation for the repaired pine; never assigns a production actor.

All functions require an active serial Unreal MCP operation. Source/render readbacks use
public APIs and describe their coverage explicitly; render UV1 is not exposed here.
"""
from pathlib import Path
import gzip
import hashlib
import importlib.util
import json
import unreal as U

ROOT = Path(__file__).resolve().parents[2]
E = U.MaterialEditingLibrary
ROLES = {'pine_tree_01_bark':'Bark', 'pine_tree_01_trunk_b':'Trunk',
         'pine_tree_01_twig':'Leaves', 'pine_tree_01_dead_branches':'Dead'}


def require(value, message):
    if not value:
        raise RuntimeError(message)


def module(name, file):
    spec = importlib.util.spec_from_file_location(name, ROOT / 'scripts/game' / file)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def mask_path(profile):
    return profile['destination'] + '/T_Pine_Leaves_Mask'


def allowed_packages(profile):
    return {mask_path(profile), profile['destination']+'/'+profile['asset_name'],
            *(profile['destination']+'/M_PineParity_'+role for role in ROLES.values())}


def preflight():
    # Transient graph only: inspect actual public pin names before asset creation.
    material = U.new_object(U.Material)
    # MaterialGraphNode shortens raw "Input" to NAME_None. Empty selects the
    # first input in MaterialEditingLibrary; require exactly one for that form.
    required = {'TextureSample':['UVs'], 'ComponentMask':[''],
                'TextureCoordinate':[], 'PreSkinnedPosition':[], 'PreSkinnedNormal':[],
                'VertexInterpolator':[''], 'Normalize':[''],
                'LinearInterpolate':['A','B','Alpha'], 'Multiply':['A','B']}
    rows = {}
    for name, wanted in required.items():
        node = E.create_material_expression(material, getattr(U, 'MaterialExpression'+name))
        require(node, 'Transient expression unavailable: '+name)
        actual = list(E.get_material_expression_input_names(node))
        rows[name] = {'inputs':actual, 'outputs':list(E.get_material_expression_output_names(node))}
        require(all((actual.count(pin)==1) if pin else len(actual)==1 for pin in wanted), 'Public pins differ: '+name+' '+str(actual))
    node = E.create_material_expression(material, U.MaterialExpressionCustom)
    entry = U.CustomInput()
    entry.set_editor_property('input_name', U.Name('SourceValue'))
    node.set_editor_property('inputs', [entry])
    node.set_editor_property('code', 'return SourceValue;')
    node.set_editor_property('output_type', U.CustomMaterialOutputType.CMOT_FLOAT1)
    rows['Custom'] = {'inputs':list(E.get_material_expression_input_names(node))}
    require(rows['Custom']['inputs']==['SourceValue'], 'Custom input reflection differs')
    return {'transient_only':True, 'material_compiled':False, 'expressions':rows}


def import_mask(profile, manifest, world):
    target = mask_path(profile)
    require(not U.EditorAssetLibrary.does_asset_exist(target), 'Inspect existing mask before retry')
    task = U.AssetImportTask()
    task.filename = str(ROOT / manifest['mask_atlas']['path'])
    task.destination_path, task.destination_name = profile['destination'], 'T_Pine_Leaves_Mask'
    task.automated, task.save, task.replace_existing, task.factory = True, False, False, U.TextureFactory()
    U.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    require(len(task.imported_object_paths)==1, 'Expected one mask texture')
    texture = U.load_asset(task.imported_object_paths[0])
    require(isinstance(texture, U.Texture2D), 'Mask import is not Texture2D')
    if texture.get_path_name().split('.')[0] != target:
        require(U.EditorAssetLibrary.rename_asset(texture.get_path_name(), target), 'Canonical mask rename failed')
        texture = U.load_asset(target)
    texture.set_editor_property('srgb', True)
    texture.set_editor_property('compression_settings', U.TextureCompressionSettings.TC_DEFAULT)
    texture.set_editor_property('flip_green_channel', False)
    texture.set_virtual_texture_streaming(False)
    U.SystemLibrary.execute_console_command(world, 'Editor.AsyncTextureCompilationFinishAll')
    require(U.EditorAssetLibrary.save_loaded_asset(texture, False), 'Explicit mask save failed')
    return mask_facts(profile)


def mask_facts(profile):
    texture = U.load_asset(mask_path(profile))
    require(isinstance(texture, U.Texture2D), 'Prepared transmission mask missing')
    # Texture2D::GetSizeX may report the default texture during asynchronous
    # compilation after a fresh load. Drain compilation before reading size.
    world = U.get_editor_subsystem(U.UnrealEditorSubsystem).get_editor_world()
    U.SystemLibrary.execute_console_command(world, 'Editor.AsyncTextureCompilationFinishAll')
    facts = {'path':texture.get_path_name(), 'srgb':texture.get_editor_property('srgb'),
             'size':[texture.blueprint_get_size_x(), texture.blueprint_get_size_y()],
             'compression':str(texture.get_editor_property('compression_settings')),
             'virtual_texture_streaming':texture.get_editor_property('virtual_texture_streaming'),
             'source':list(texture.get_editor_property('asset_import_data').extract_filenames())}
    require(facts['srgb'] and facts['size']==[4096,4096], 'Source mask colour space/size differs: '+str(facts))
    require(texture.get_editor_property('compression_settings')==U.TextureCompressionSettings.TC_DEFAULT
            and not facts['virtual_texture_streaming'], 'Source mask compression/streaming differs')
    return facts


def material_facts(profile, role):
    require(role in ROLES.values(), 'Unknown material role')
    material = U.load_asset(profile['destination']+'/M_PineParity_'+role)
    require(isinstance(material,U.Material), 'Prepared material missing: '+role)
    leaf = role=='Leaves'
    for key,value in {'two_sided':leaf, 'tangent_space_normal':True,
                      'blend_mode':U.BlendMode.BLEND_MASKED if leaf else U.BlendMode.BLEND_OPAQUE,
                      'shading_model':U.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE if leaf else U.MaterialShadingModel.MSM_DEFAULT_LIT,
                      'used_with_instanced_static_meshes':True}.items():
        require(material.get_editor_property(key)==value, 'Material property differs: '+key)
    require(not leaf or abs(material.get_editor_property('opacity_mask_clip_value')-.33)<1e-6, 'Leaf opacity threshold differs')
    probe = module('_pine_material_graph_facts','probe_production_water.py')
    probe.OUTPUTS = (*probe.OUTPUTS,'MP_OPACITY_MASK','MP_SUBSURFACE_COLOR')
    probe.NODE_PROPERTIES['MaterialExpressionCustom'] = ('code','output_type')
    errors = []
    graph = probe.graph(U,material,errors)
    custom_inputs, textures = {}, {}
    for node in E.get_material_expressions(material):
        if isinstance(node,U.MaterialExpressionCustom):
            custom_inputs[node.get_name()] = [str(v.get_editor_property('input_name')) for v in node.get_editor_property('inputs')]
        if isinstance(node,U.MaterialExpressionTextureSample):
            texture = node.get_editor_property('texture')
            require(isinstance(texture,U.Texture2D), 'Missing material texture')
            textures[texture.get_path_name()] = {key:probe.encode(texture.get_editor_property(key)) for key in
                ['srgb','compression_settings','flip_green_channel','virtual_texture_streaming']}
    require(not errors, 'Incomplete material graph inspection: '+str(errors))
    return {'graph':graph, 'custom_input_names':custom_inputs, 'textures':textures,
            'whole_BSDF_equivalence_claimed':False}


def import_mesh(profile, manifest):
    source = ROOT / profile['source_directory']
    target = profile['destination']+'/'+profile['asset_name']
    require(not U.EditorAssetLibrary.does_asset_exist(target), 'Inspect existing mesh before retry')
    materials = {role:U.load_asset(profile['destination']+'/M_PineParity_'+role) for role in ROLES.values()}
    require(all(isinstance(value,U.Material) for value in materials.values()), 'Prepare four materials before mesh import')
    importer = module('_pine_material_import', 'import_navigation_runtime.py')
    importer.common.DEST = profile['destination']
    importer.common.enable_interchange_fbx()
    override, settings = importer.pipeline(source/(profile['asset_name']+'.fbx'))
    task = U.AssetImportTask()
    task.filename, task.destination_path = str(source/(profile['asset_name']+'.fbx')), profile['destination']
    task.destination_name, task.replace_existing = profile['asset_name'], False
    task.automated, task.save, task.options = True, False, override
    U.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    U.InterchangeManager.get_interchange_manager_scripted().wait_until_all_tasks_done(False)
    require(len(task.imported_object_paths)==1, 'Expected one pine mesh')
    mesh = U.load_asset(task.imported_object_paths[0])
    require(isinstance(mesh,U.StaticMesh) and mesh.get_path_name().split('.')[0]==target,
            'Unexpected import identity; preserve partial result for inspection')
    sub = U.get_editor_subsystem(U.StaticMeshEditorSubsystem)
    for row in manifest['lods'][1:]:
        require(sub.import_lod(mesh,row['lod'],str(source/(row['name']+'.fbx')))==row['lod'], 'Custom LOD import failed')
    slots = [str(s.get_editor_property('imported_material_slot_name')) for s in mesh.get_editor_property('static_materials')]
    require(set(slots)==set(ROLES) and len(slots)==4, 'Four source roles required: '+str(slots))
    for index, slot in enumerate(slots):
        mesh.set_material(index, materials[ROLES[slot]])
    for lod in range(4):
        for section in range(mesh.get_num_sections(lod)):
            sub.enable_section_collision(mesh,False,lod,section)
        build = sub.get_lod_build_settings(mesh,lod)
        for key,value in {'use_full_precision_u_vs':True, 'recompute_normals':False,
                          'recompute_tangents':False, 'generate_lightmap_u_vs':False}.items():
            build.set_editor_property(key,value)
        sub.set_lod_build_settings(mesh,lod,build)
    require(sub.set_lod_screen_sizes(mesh,profile['lod_screens']), 'LOD screen thresholds failed')
    mesh.set_editor_property('negative_bounds_extension',U.Vector())
    mesh.set_editor_property('positive_bounds_extension',U.Vector())
    raw = importer.common.mesh_bounds(mesh)
    low = [min(row['bounds_unreal_cm'][0][k] for row in manifest['lods']) for k in range(3)]
    high = [max(row['bounds_unreal_cm'][1][k] for row in manifest['lods']) for k in range(3)]
    mesh.set_editor_property('negative_bounds_extension',U.Vector(*[max(0,a-b) for a,b in zip(raw['min_cm'],low)]))
    mesh.set_editor_property('positive_bounds_extension',U.Vector(*[max(0,a-b) for a,b in zip(high,raw['max_cm'])]))
    require(U.EditorAssetLibrary.save_loaded_asset(mesh,False), 'Explicit pine mesh save failed')
    return {'mesh':mesh.get_path_name(), 'pipeline':settings, 'slots':slots}


def mesh_facts(profile, manifest):
    mesh = U.load_asset(profile['destination']+'/'+profile['asset_name'])
    require(isinstance(mesh,U.StaticMesh) and mesh.get_num_lods()==4, 'Four-LOD prepared pine required')
    sub = U.get_editor_subsystem(U.StaticMeshEditorSubsystem)
    importer = module('_pine_material_mesh_facts','import_navigation_runtime.py')
    slots = [str(s.get_editor_property('imported_material_slot_name')) for s in mesh.get_editor_property('static_materials')]
    require(set(slots)==set(ROLES) and len(slots)==4, 'Imported slot identities differ')
    materials = [mesh.get_material(i).get_path_name().split('.')[0] for i in range(4)]
    require(materials==[profile['destination']+'/M_PineParity_'+ROLES[slot] for slot in slots], 'Role material mapping differs')
    result = {'mesh':mesh.get_path_name(), 'slots':slots, 'materials':materials,
              'bounds':importer.common.mesh_bounds(mesh), 'collision':importer.common.collision_facts(mesh), 'lods':[]}
    require(result['collision']['simple_count']==0, 'Automatic collision is not permitted')
    require(not mesh.get_editor_property('nanite_settings').get_editor_property('enabled'), 'Non-Nanite pine required')
    screens = list(sub.get_lod_screen_sizes(mesh))
    for lod, row in enumerate(manifest['lods']):
        build = sub.get_lod_build_settings(mesh,lod)
        facts = {'lod':lod, 'triangles':mesh.get_num_triangles(lod), 'uv_channels':sub.get_num_uv_channels(mesh,lod),
                 'sections':[sub.get_lod_material_slot(mesh,lod,s) for s in range(mesh.get_num_sections(lod))],
                 'screen_size':screens[lod], 'build':{key:build.get_editor_property(key) for key in
                     ['use_full_precision_u_vs','recompute_normals','recompute_tangents','generate_lightmap_u_vs']}}
        require(facts['triangles']==row['triangles'] and facts['uv_channels']==2, 'Source LOD geometry/UV count differs')
        require(sorted(facts['sections'])==[0,1,2,3], 'Source role sections differ')
        require(abs(screens[lod]-profile['lod_screens'][lod])<1e-6, 'LOD screen size differs')
        require(facts['build']=={'use_full_precision_u_vs':True,'recompute_normals':False,
                                'recompute_tangents':False,'generate_lightmap_u_vs':False}, 'Build settings differ')
        require(all(not sub.is_section_collision_enabled(mesh,lod,s) for s in range(4)), 'Section collision must be off')
        result['lods'].append(facts)
    for side, key, fn in [(0,'min_cm',min),(1,'max_cm',max)]:
        wanted = [fn(row['bounds_unreal_cm'][side][k] for row in manifest['lods']) for k in range(3)]
        require(max(abs(a-b) for a,b in zip(wanted,result['bounds'][key]))<.06, 'All-LOD bounds differ')
    return result


def export_readback(profile, manifest, lod, out):
    require(lod in range(4), 'One explicit LOD per readback')
    facts = mesh_facts(profile, manifest)
    mesh = U.load_asset(facts['mesh'])
    description = mesh.get_static_mesh_description(lod)
    require(description, 'Native MeshDescription unavailable')
    source_triangles, groups = [], []
    for index in range(description.get_triangle_count()):
        triangle = U.TriangleID()
        triangle.set_editor_property('id_value', index)
        require(description.is_triangle_valid(triangle), 'Sparse triangle IDs require inspection')
        group = description.get_triangle_polygon_group(triangle).get_editor_property('id_value')
        require(group in range(4), 'Unexpected source polygon group')
        corners = description.get_triangle_vertex_instances(triangle)
        require(len(corners)==3, 'Three triangle corners required')
        values = []
        for corner in corners:
            position = description.get_vertex_position(description.get_vertex_instance_vertex(corner))
            uv0, uv1 = description.get_vertex_instance_uv(corner,0), description.get_vertex_instance_uv(corner,1)
            values.append([position.x,position.y,position.z,uv0.x,uv0.y,uv1.x,uv1.y])
        source_triangles.append(values)
        groups.append(group)
    require(len(source_triangles)==manifest['lods'][lod]['triangles'], 'Source readback count differs')
    sub = U.get_editor_subsystem(U.StaticMeshEditorSubsystem)
    sections = []
    for section in range(mesh.get_num_sections(lod)):
        vertices, indices, normals, uvs, tangents = U.ProceduralMeshLibrary.get_section_from_static_mesh(mesh,lod,section)
        require(len(vertices)==len(normals)==len(uvs) and len(indices)%3==0, 'Incomplete public render readback')
        sections.append({'slot':sub.get_lod_material_slot(mesh,lod,section), 'indices':list(indices),
                         'vertices':[[v.x,v.y,v.z,n.x,n.y,n.z,uv.x,uv.y] for v,n,uv in zip(vertices,normals,uvs)]})
    require(sum(len(s['indices'])//3 for s in sections)==len(source_triangles), 'Render/source triangle counts differ')
    package = ROOT/'unreal/SeaplaneVR/Content'/profile['destination'].removeprefix('/Game/')/(profile['asset_name']+'.uasset')
    require(package.is_file(), 'Saved native mesh package is missing')
    with package.open('rb') as stream:
        package_sha = hashlib.file_digest(stream,'sha256').hexdigest()
    payload = {'schema':'pine-material-public-readback-v1', 'lod':lod, 'mesh':facts['mesh'],
               'mesh_package_sha256':package_sha,
               'slots':facts['slots'], 'source_triangles':source_triangles, 'source_groups':groups,
               'render_sections':sections,
               'scope':'MeshDescription position/UV0/UV1 and public render position/normal/UV0; render UV1 and source normals are not exposed by these APIs'}
    path = out/('native-readback-lod'+str(lod)+'.json.gz')
    require(not path.exists(), 'Preserve earlier readback')
    with gzip.open(path,'wt',encoding='utf-8',compresslevel=4) as stream:
        json.dump(payload,stream,separators=(',',':'))
    return {'lod':lod, 'path':str(path), 'mesh_package_sha256':package_sha, 'source_triangles':len(source_triangles),
            'render_triangles':sum(len(s['indices'])//3 for s in sections), 'scope':payload['scope']}
