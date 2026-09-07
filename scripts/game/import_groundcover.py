"""Fixed source-aware grass asset import through serialized Unreal MCP; no scene edits."""
from pathlib import Path
import gzip, importlib.util, json, os, re, traceback
import unreal as U

ROOT = Path(__file__).resolve().parents[2]


def module(name, file):
    spec = importlib.util.spec_from_file_location(name, ROOT/file)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


S = module('_groundcover_shared', 'scripts/game/environment_shore_rocks.py')


def material_facts(p, mat):
    E=U.MaterialEditingLibrary
    S.require(mat.get_editor_property('shading_model')==U.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE, 'Grass foliage shading differs')
    S.require(abs(mat.get_editor_property('opacity_mask_clip_value')-p['alpha_clip'])<1e-6, 'Grass alpha threshold differs')
    nodes=list(E.get_material_expressions(mat))
    S.require(len(nodes)==9, 'Unexpected grass material expression inventory')
    texture_nodes={}
    for node in nodes:
        if isinstance(node,U.MaterialExpressionTextureSample):
            tex=node.get_editor_property('texture')
            S.require(tex and tex.get_path_name().split('.')[0].startswith(p['destination']+'/T_ShoreGrass_'), 'Unexpected grass texture binding')
            texture_nodes[tex.get_name().removeprefix('T_ShoreGrass_')]=node
    S.require(set(texture_nodes)=={'Base','Normal','Rough','Alpha'}, 'Grass source texture roles differ')
    def output(prop): return E.get_material_property_input_node(mat,prop)
    def inputs(node): return [n for n in E.get_inputs_for_material_expression(mat,node) if n]
    colour=output(U.MaterialProperty.MP_BASE_COLOR)
    subsurface=output(U.MaterialProperty.MP_SUBSURFACE_COLOR)
    mask=output(U.MaterialProperty.MP_OPACITY_MASK)
    specular=output(U.MaterialProperty.MP_SPECULAR)
    S.require(all(isinstance(n,U.MaterialExpressionMultiply) for n in [colour,subsurface,mask]), 'Source grass colour/translucency/fade operators differ')
    S.require(inputs(colour)==[texture_nodes['Base']] and abs(colour.get_editor_property('const_b')-p['source_value'])<1e-6, 'Source Value is missing or differs')
    S.require(inputs(subsurface)==[colour] and abs(subsurface.get_editor_property('const_b')-p['source_translucency'])<1e-6, 'Grass translucency differs')
    fades=[n for n in nodes if isinstance(n,U.MaterialExpressionPerInstanceFadeAmount)]
    S.require(len(fades)==1 and set(inputs(mask))=={texture_nodes['Alpha'],fades[0]}, 'Grass alpha/distance fade connections differ')
    wanted_specular=2*p['source_specular_ior_level']*((p['source_ior']-1)/(p['source_ior']+1))**2/.08
    S.require(isinstance(specular,U.MaterialExpressionConstant) and abs(specular.get_editor_property('r')-wanted_specular)<1e-6, 'IOR-derived grass specular differs')
    for role,prop in [('Normal',U.MaterialProperty.MP_NORMAL),('Rough',U.MaterialProperty.MP_ROUGHNESS)]:
        S.require(output(prop)==texture_nodes[role], 'Grass source output differs: '+role)
    S.require(output(U.MaterialProperty.MP_EMISSIVE_COLOR) is None, 'Grass must not emit light')
    return {'path':mat.get_path_name(),'shading_model':str(mat.get_editor_property('shading_model')),
            'alpha_clip':mat.get_editor_property('opacity_mask_clip_value'),'source_value':colour.get_editor_property('const_b'),
            'translucency':subsurface.get_editor_property('const_b'),'specular':specular.get_editor_property('r'),
            'per_instance_fade_connected':True,'expression_count':len(nodes)}


def asset_facts(p, manifest, I):
    sub = U.get_editor_subsystem(U.StaticMeshEditorSubsystem)
    rows = {}
    for variant in manifest['variants']:
        name = variant['lods'][0]['name']
        mesh = U.load_asset(p['destination']+'/'+name)
        S.require(isinstance(mesh, U.StaticMesh) and mesh.get_num_lods() == 4, 'Four-LOD source grass required')
        triangles = [mesh.get_num_triangles(lod) for lod in range(4)]
        S.require(triangles == [r['triangles'] for r in variant['lods']], 'Grass LOD triangles differ')
        S.require(all(mesh.get_num_sections(lod) == 1 and sub.get_lod_material_slot(mesh,lod,0) == 0 for lod in range(4)), 'One source material section required')
        S.require(all(not sub.is_section_collision_enabled(mesh,lod,0) for lod in range(4)), 'Grass collision must remain disabled')
        S.require(I.common.collision_facts(mesh)['simple_count'] == 0, 'No automatic grass collision')
        S.require(not mesh.get_editor_property('nanite_settings').get_editor_property('enabled'), 'Unexpected Nanite')
        S.require(mesh.get_material(0).get_path_name().split('.')[0] == p['destination']+'/M_ShoreGrass', 'Grass material differs')
        bounds = I.common.mesh_bounds(mesh)
        for actual, wanted in zip([bounds['min_cm'],bounds['max_cm']],variant['lods'][0]['bounds_unreal_cm']):
            S.require(max(abs(a-b) for a,b in zip(actual,wanted)) < .01, 'Source dimensions/axes differ')
        screens = list(sub.get_lod_screen_sizes(mesh))
        S.require(all(abs(a-b) < 1e-6 for a,b in zip(screens,p['lod_screens'])), 'Grass LOD thresholds differ')
        build = [sub.get_lod_build_settings(mesh,lod) for lod in range(4)]
        S.require(all(v.get_editor_property('use_full_precision_u_vs') for v in build), 'Thin-blade UV precision differs')
        S.require(all(not v.get_editor_property('recompute_normals') for v in build), 'Preserve authored grass normals')
        S.require(all(not v.get_editor_property('recompute_tangents') for v in build), 'Preserve exported grass tangents')
        rows[name] = {'triangles':triangles,'bounds':bounds,'screens':screens,
                      'uv_channels':[sub.get_num_uv_channels(mesh,lod) for lod in range(4)],
                      'material':mesh.get_material(0).get_path_name(),'collision':I.common.collision_facts(mesh)}
    textures = {}
    for role in ['Base','Normal','Rough','Alpha']:
        tex = U.load_asset(p['destination']+'/T_ShoreGrass_'+role)
        S.require(isinstance(tex,U.Texture2D), 'Missing grass texture')
        textures[role] = {k:str(tex.get_editor_property(k)) for k in ['srgb','compression_settings','flip_green_channel']}
        S.require(tex.get_editor_property('srgb') == (role == 'Base'), 'Grass texture colour space differs')
        S.require(not tex.get_editor_property('flip_green_channel'), 'Publisher DirectX normal must not flip twice')
    mat = U.load_asset(p['destination']+'/M_ShoreGrass')
    S.require(mat and mat.get_editor_property('blend_mode') == U.BlendMode.BLEND_MASKED, 'Masked grass required')
    S.require(mat.get_editor_property('two_sided') and mat.get_editor_property('used_with_instanced_static_meshes'), 'Two-sided instanced grass required')
    return {'meshes':rows,'textures':textures,'material':material_facts(p,mat)}


def create_assets(p,manifest,I,world):
    dest = p['destination']
    S.require(not U.EditorAssetLibrary.list_assets(dest,True,False), 'Inspect an existing destination before reimport')
    source = ROOT/p['source_directory']
    upstream = (ROOT/p['source']).parent
    provenance = S.read(upstream/'provenance.json')['files']
    E = U.MaterialEditingLibrary
    textures = {}
    for role,suffix,ext in [('Base','diff','jpg'),('Normal','nor_dx','exr'),('Rough','rough','exr'),('Alpha','alpha','png')]:
        file = 'textures/grass_medium_02_'+suffix+'_2k.'+ext
        S.require(S.sha(upstream/file) == provenance[file]['sha256'], 'Pinned grass texture changed')
        name = 'T_ShoreGrass_'+role
        task = U.AssetImportTask()
        task.filename,task.destination_path,task.destination_name = str(upstream/file),dest,name
        task.automated,task.save,task.replace_existing,task.factory = True,False,False,U.TextureFactory()
        U.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
        S.require(len(task.imported_object_paths) == 1, 'One source texture required')
        tex = U.load_asset(task.imported_object_paths[0])
        if tex.get_name() != name:
            S.require(U.EditorAssetLibrary.rename_asset(tex.get_path_name(),dest+'/'+name), 'Texture rename failed')
            tex = U.load_asset(dest+'/'+name)
        tex.set_editor_property('srgb',role=='Base')
        tex.set_editor_property('compression_settings',U.TextureCompressionSettings.TC_NORMALMAP if role=='Normal' else U.TextureCompressionSettings.TC_DEFAULT if role=='Base' else U.TextureCompressionSettings.TC_GRAYSCALE)
        tex.set_editor_property('flip_green_channel',False)
        tex.set_virtual_texture_streaming(False)
        U.SystemLibrary.execute_console_command(world,'Editor.AsyncTextureCompilationFinishAll')
        S.require(U.EditorAssetLibrary.save_loaded_asset(tex,False), 'Grass texture save failed')
        textures[role] = tex
    mat = U.AssetToolsHelpers.get_asset_tools().create_asset('M_ShoreGrass',dest,U.Material,U.MaterialFactoryNew())
    S.require(mat, 'Grass material creation failed')
    for key,value in {'blend_mode':U.BlendMode.BLEND_MASKED,'two_sided':True,
                      'shading_model':U.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE,
                      'opacity_mask_clip_value':p['alpha_clip'],'used_with_instanced_static_meshes':True}.items():
        mat.set_editor_property(key,value)
    nodes = {}
    for index,role in enumerate(textures):
        node = E.create_material_expression(mat,U.MaterialExpressionTextureSample,-600,index*190)
        node.set_editor_property('texture',textures[role])
        node.set_editor_property('sampler_type',U.MaterialSamplerType.SAMPLERTYPE_NORMAL if role=='Normal' else U.MaterialSamplerType.SAMPLERTYPE_COLOR if role=='Base' else U.MaterialSamplerType.SAMPLERTYPE_LINEAR_GRAYSCALE)
        nodes[role] = node
    # Neutral source Hue/Saturation and Value reduce to a linear RGB multiply.
    S.require(p['source_dead_amount'] == p['source_wetness'] == 0, 'Recipe requires the inspected dry, living source defaults')
    colour = E.create_material_expression(mat,U.MaterialExpressionMultiply,-250,0)
    colour.set_editor_property('const_b',p['source_value'])
    S.require(E.connect_material_expressions(nodes['Base'],'RGB',colour,'A'), 'Source value input failed')
    S.require(E.connect_material_property(colour,'',U.MaterialProperty.MP_BASE_COLOR), 'Source-adjusted base colour failed')
    subsurface = E.create_material_expression(mat,U.MaterialExpressionMultiply,-250,750)
    subsurface.set_editor_property('const_b',p['source_translucency'])
    S.require(E.connect_material_expressions(colour,'',subsurface,'A'), 'Foliage translucency colour failed')
    S.require(E.connect_material_property(subsurface,'',U.MaterialProperty.MP_SUBSURFACE_COLOR), 'Foliage subsurface output failed')
    for role,prop in [('Normal',U.MaterialProperty.MP_NORMAL),('Rough',U.MaterialProperty.MP_ROUGHNESS)]:
        S.require(E.connect_material_property(nodes[role],'RGB' if role=='Normal' else 'R',prop), 'Source grass map connection failed')
    fade = E.create_material_expression(mat,U.MaterialExpressionPerInstanceFadeAmount,-400,1100)
    mask = E.create_material_expression(mat,U.MaterialExpressionMultiply,-150,1100)
    S.require(E.connect_material_expressions(nodes['Alpha'],'R',mask,'A'), 'Grass alpha input failed')
    S.require(E.connect_material_expressions(fade,'',mask,'B'), 'Grass distance fade input failed')
    S.require(E.connect_material_property(mask,'',U.MaterialProperty.MP_OPACITY_MASK), 'Grass faded mask output failed')
    specular = E.create_material_expression(mat,U.MaterialExpressionConstant,-200,900)
    specular.set_editor_property('r',2*p['source_specular_ior_level']*((p['source_ior']-1)/(p['source_ior']+1))**2/.08)
    S.require(E.connect_material_property(specular,'',U.MaterialProperty.MP_SPECULAR), 'IOR-derived specular connection failed')
    errors = E.recompile_material(mat)
    S.require(errors is not None and not list(errors), 'Grass shader compile failed: '+str(errors))
    S.require(U.EditorAssetLibrary.save_loaded_asset(mat,False), 'Grass material save failed')
    I.common.DEST = dest
    I.common.enable_interchange_fbx()
    sub = U.get_editor_subsystem(U.StaticMeshEditorSubsystem)
    for variant in manifest['variants']:
        name = variant['lods'][0]['name']
        override,settings = I.pipeline(source/(name+'.fbx'))
        task = U.AssetImportTask()
        task.filename,task.destination_path,task.automated,task.save,task.options = str(source/(name+'.fbx')),dest,True,False,override
        U.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
        U.InterchangeManager.get_interchange_manager_scripted().wait_until_all_tasks_done(False)
        S.require(len(task.imported_object_paths) == 1, 'One grass mesh per source required')
        mesh = U.load_asset(task.imported_object_paths[0])
        if mesh.get_name() != name:
            S.require(U.EditorAssetLibrary.rename_asset(mesh.get_path_name(),dest+'/'+name), 'Grass mesh rename failed')
            mesh = U.load_asset(dest+'/'+name)
        for lod in variant['lods'][1:]:
            S.require(sub.import_lod(mesh,lod['lod'],str(source/(lod['name']+'.fbx'))) == lod['lod'], 'Grass LOD import failed')
        mesh.set_material(0,mat)
        for lod in range(4):
            sub.enable_section_collision(mesh,False,lod,0)
            build = sub.get_lod_build_settings(mesh,lod)
            build.set_editor_property('use_full_precision_u_vs',True)
            build.set_editor_property('recompute_normals',False)
            build.set_editor_property('recompute_tangents',False)
            sub.set_lod_build_settings(mesh,lod,build)
        S.require(sub.set_lod_screen_sizes(mesh,p['lod_screens']), 'Grass LOD threshold save failed')
        S.require(U.EditorAssetLibrary.save_loaded_asset(mesh,False), 'Grass mesh save failed')


def main(mode,run_id):
    S.require(mode in ['INSPECT','IMPORT','AUDIT_ASSETS'], 'Unknown fixed grass asset operation')
    S.require(re.fullmatch('[A-Za-z0-9_-]{1,70}',run_id), 'Fresh safe run ID required')
    out = ROOT/'gates/mcp'/run_id
    S.require(not out.exists(), 'Preserve prior receipt')
    out.mkdir(parents=True)
    r = {'mode':mode,'pid':os.getpid(),'result':'FAIL','AAA_accepted':False}
    try:
        p = S.read(ROOT/'scripts/game/environment_groundcover.json')
        S.require(mode!='IMPORT' or (p['visual_status']!='PARKED' and p['visual_cycles_used']<3), 'Groundcover cycle cap closed')
        source = ROOT/p['source_directory']
        manifest = S.read(source/'manifest.json')
        for name,digest in manifest['files'].items():
            S.require(S.sha(source/name)==digest, 'Authored grass source changed')
        N = module('_grass_world','scripts/game/make_navigation_scene.py')
        O = module('_grass_observer','scripts/game/assign_production_cockpit.py')
        I = module('_grass_import','scripts/game/import_navigation_runtime.py')
        world = N.world(U)
        S.require(world.get_outermost().get_path_name()==S.MAP and not U.get_editor_subsystem(U.LevelEditorSubsystem).is_in_play_in_editor(), 'Production editor required')
        S.require(not O.dirty_package_names(U), 'Clean editor required before grass assets')
        before = O.observe(U,N)
        r['destination_before'] = U.EditorAssetLibrary.list_assets(p['destination'],True,False)
        r['selected'] = [a.get_path_name() for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_selected_level_actors()]
        if mode=='IMPORT':
            create_assets(p,manifest,I,world)
        if mode in ['IMPORT','AUDIT_ASSETS']:
            r['assets'] = asset_facts(p,manifest,I)
        after = O.observe(U,N)
        S.compare_world(after,before,N.C)
        r['dirty_after'] = O.dirty_package_names(U)
        S.require(not r['dirty_after'], 'All imported assets must be saved explicitly')
        (out/'world-after.json.gz').write_bytes(gzip.compress(json.dumps(after,sort_keys=True).encode(),mtime=0))
        r['profile_sha256'] = S.sha(ROOT/'scripts/game/environment_groundcover.json')
        r['result'] = 'PASS'
    except Exception as error:
        r.update(error=str(error),traceback=traceback.format_exc())
    (out/'result.json').write_text(json.dumps(r,indent=2,default=str)+'\n')
    S.require(r['result']=='PASS',r.get('error','Grass asset operation failed'))
    return json.dumps({'result':'PASS','mode':mode,'pid':os.getpid(),'receipt':str(out/'result.json')})
