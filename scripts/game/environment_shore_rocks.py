"""Small source-bound shoreline import and placement through serial Unreal MCP."""
from pathlib import Path
import copy, gzip, hashlib, importlib.util, json, math, os, re, traceback
import unreal as U

ROOT = Path(__file__).resolve().parents[2]
MAP = '/Game/SeaplaneVR/Maps/L_IslandJourney_V1'


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8-sig'))


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def require(value, message):
    if not value:
        raise RuntimeError(message)


def module(name, path):
    s = importlib.util.spec_from_file_location(name, ROOT / path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


def compare_world(actual, expected, C):
    normalized = copy.deepcopy(actual)
    # Editor-generated billboard names can vary on reopen. Verify their entire
    # field payload before normalizing only that non-rendered component identity.
    for ap, old in expected['actors'].items():
        if ap not in normalized['actors']:
            continue
        current = normalized['actors'][ap]['components']
        prior = old['components']
        missing, extra = set(prior)-set(current), set(current)-set(prior)
        if len(missing) == len(extra) == 1:
            a, b = next(iter(missing)), next(iter(extra))
            if 'BillboardComponent' in str(current[b].get('class', '')) and not current[b]['observable_render_eligible']:
                C.equal(current[b], prior[a], 'Regenerated editor-only billboard fields')
                current[a] = current.pop(b)
    C.equal(normalized, expected, 'Preserve complete observed production world')


def facts(p, manifest, I):
    sub = U.get_editor_subsystem(U.StaticMeshEditorSubsystem)
    rows = {}
    for row in manifest['assets']:
        mesh = U.load_asset(p['destination'] + '/' + row['name'])
        require(isinstance(mesh, U.StaticMesh), 'Expected source-bound rock mesh')
        require(mesh.get_num_lods() == 4, 'Four LODs required')
        tris = [mesh.get_num_triangles(i) for i in range(4)]
        require(tris == [lod['triangles'] for lod in row['lods']], 'Native LOD triangle count differs')
        require(all(mesh.get_num_sections(i) == 1 for i in range(4)), 'One material role required')
        require(all(sub.get_lod_material_slot(mesh, i, 0) == 0 for i in range(4)), 'LOD material role differs')
        require(all(sub.is_section_collision_enabled(mesh, i, 0) for i in range(4)), 'Static surface collision required')
        collision = I.common.collision_facts(mesh)
        require(collision['simple_count'] == 0 and 'USE_COMPLEX_AS_SIMPLE' in collision['complexity'].upper(), 'Rock collision contract differs')
        require(not mesh.get_editor_property('nanite_settings').get_editor_property('enabled'), 'Unexpected Nanite')
        bounds = I.common.mesh_bounds(mesh)
        target = [[min(lod['bounds_unreal_cm'][0][k] for lod in row['lods']) for k in range(3)],
                  [max(lod['bounds_unreal_cm'][1][k] for lod in row['lods']) for k in range(3)]]
        for a, b in zip([bounds['min_cm'], bounds['max_cm']], target):
            require(max(abs(x-y) for x, y in zip(a, b)) < .08, 'All-LOD source bounds differ')
        material = mesh.get_material(0)
        require(material and material.get_path_name().split('.')[0] == p['destination'] + '/M_' + row['source'], 'Rock material differs')
        screens = list(sub.get_lod_screen_sizes(mesh))
        require(all(abs(a-b) < 1e-6 for a, b in zip(screens, p['lod_screens'])), 'Automatic LOD thresholds differ')
        rows[row['name']] = {'triangles': tris, 'bounds': bounds, 'collision': collision, 'screens': screens,
                              'material': material.get_path_name(), 'uv_channels': [sub.get_num_uv_channels(mesh, i) for i in range(4)]}
    return rows


def import_assets(p, manifest, I, world):
    dest = p['destination']
    require(not U.EditorAssetLibrary.list_assets(dest, True, False), 'Inspect existing destination before reimport')
    E = U.MaterialEditingLibrary
    for row in manifest['assets']:
        src = ROOT / 'artifacts/environment/polyhaven-source' / row['source']
        provenance = read(src / 'provenance.json')['files']
        textures = {}
        for kind, suffix, ext in [('Base', 'diff', 'jpg'), ('Normal', 'nor_dx', 'exr'), ('Rough', 'rough', 'exr')]:
            name = row['source'] + '_' + suffix + '_4k.' + ext
            file = src / 'textures' / name
            require(sha(file) == provenance['textures/' + name]['sha256'], 'Pinned texture changed')
            target = 'T_' + row['source'] + '_' + kind
            task = U.AssetImportTask()
            task.filename, task.destination_path, task.destination_name = str(file), dest, target
            task.automated, task.save, task.replace_existing, task.factory = True, False, False, U.TextureFactory()
            U.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
            require(len(task.imported_object_paths) == 1, 'One imported texture required')
            tex = U.load_asset(task.imported_object_paths[0])
            require(isinstance(tex, U.Texture2D), 'Texture2D required')
            if tex.get_name() != target:
                require(U.EditorAssetLibrary.rename_asset(tex.get_path_name(), dest + '/' + target), 'Texture rename failed')
                tex = U.load_asset(dest + '/' + target)
            tex.set_editor_property('srgb', kind == 'Base')
            tex.set_editor_property('compression_settings', U.TextureCompressionSettings.TC_NORMALMAP if kind == 'Normal' else U.TextureCompressionSettings.TC_GRAYSCALE if kind == 'Rough' else U.TextureCompressionSettings.TC_DEFAULT)
            tex.set_editor_property('flip_green_channel', False)
            tex.set_virtual_texture_streaming(False)
            U.SystemLibrary.execute_console_command(world, 'Editor.AsyncTextureCompilationFinishAll')
            require(U.EditorAssetLibrary.save_loaded_asset(tex, False), 'Texture save failed')
            textures[kind] = tex
        mat = U.AssetToolsHelpers.get_asset_tools().create_asset('M_' + row['source'], dest, U.Material, U.MaterialFactoryNew())
        require(mat, 'Material creation failed')
        for kind, prop in [('Base', U.MaterialProperty.MP_BASE_COLOR), ('Normal', U.MaterialProperty.MP_NORMAL), ('Rough', U.MaterialProperty.MP_ROUGHNESS)]:
            node = E.create_material_expression(mat, U.MaterialExpressionTextureSample, -500, len(kind)*100)
            node.set_editor_property('texture', textures[kind])
            node.set_editor_property('sampler_type', U.MaterialSamplerType.SAMPLERTYPE_NORMAL if kind == 'Normal' else U.MaterialSamplerType.SAMPLERTYPE_LINEAR_GRAYSCALE if kind == 'Rough' else U.MaterialSamplerType.SAMPLERTYPE_COLOR)
            require(E.connect_material_property(node, 'R' if kind == 'Rough' else 'RGB', prop), 'Source texture connection failed')
        specular = E.create_material_expression(mat, U.MaterialExpressionConstant, -300, 700)
        specular.set_editor_property('r', ((1.45-1)/(1.45+1))**2 / .08)
        require(E.connect_material_property(specular, '', U.MaterialProperty.MP_SPECULAR), 'Source IOR connection failed')
        errors = E.recompile_material(mat)
        require(errors is not None and not list(errors), 'Material shader compile failed: ' + str(errors))
        require(U.EditorAssetLibrary.save_loaded_asset(mat, False), 'Material save failed')
        I.common.DEST = dest
        I.common.enable_interchange_fbx()
        source = ROOT / p['source_directory']
        override, settings = I.pipeline(source / (row['name'] + '.fbx'))
        task = U.AssetImportTask()
        task.filename, task.destination_path, task.automated, task.save, task.options = str(source / (row['name'] + '.fbx')), dest, True, False, override
        U.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
        U.InterchangeManager.get_interchange_manager_scripted().wait_until_all_tasks_done(False)
        require(len(task.imported_object_paths) == 1, 'One mesh per source required')
        mesh = U.load_asset(task.imported_object_paths[0])
        if mesh.get_name() != row['name']:
            require(U.EditorAssetLibrary.rename_asset(mesh.get_path_name(), dest + '/' + row['name']), 'Mesh rename failed')
            mesh = U.load_asset(dest + '/' + row['name'])
        sub = U.get_editor_subsystem(U.StaticMeshEditorSubsystem)
        for lod in row['lods'][1:]:
            require(sub.import_lod(mesh, lod['lod'], str(source / (lod['name'] + '.fbx'))) == lod['lod'], 'Custom LOD import failed')
        mesh.set_material(0, mat)
        for lod in range(4):
            settings = sub.get_lod_build_settings(mesh, lod)
            settings.recompute_normals = False
            settings.recompute_tangents = False
            settings.use_full_precision_u_vs = True
            sub.set_lod_build_settings(mesh, lod, settings)
            sub.enable_section_collision(mesh, True, lod, 0)
        mesh.get_editor_property('body_setup').set_editor_property('collision_trace_flag', U.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
        require(sub.set_lod_screen_sizes(mesh, p['lod_screens']), 'LOD thresholds failed')
        target = [[min(lod['bounds_unreal_cm'][0][k] for lod in row['lods']) for k in range(3)],
                  [max(lod['bounds_unreal_cm'][1][k] for lod in row['lods']) for k in range(3)]]
        bounds = I.common.mesh_bounds(mesh)
        mesh.set_editor_property('negative_bounds_extension', U.Vector(*[max(0, bounds['min_cm'][k]-target[0][k]) for k in range(3)]))
        mesh.set_editor_property('positive_bounds_extension', U.Vector(*[max(0, target[1][k]-bounds['max_cm'][k]) for k in range(3)]))
        require(U.EditorAssetLibrary.save_loaded_asset(mesh, False), 'Mesh save failed')


def main(mode, run_id):
    require(mode in ['INSPECT', 'SURVEY', 'IMPORT', 'PREVIEW', 'SAVE', 'AUDIT', 'CLEARANCE', 'RESTORE'], 'Unknown shoreline operation')
    require(re.fullmatch('[A-Za-z0-9_-]{1,70}', run_id), 'Fresh safe run ID required')
    out = ROOT / 'gates/mcp' / run_id
    require(not out.exists(), 'Retain previous receipt')
    out.mkdir(parents=True)
    r = {'mode': mode, 'pid': os.getpid(), 'result': 'FAIL', 'AAA_accepted': False}
    try:
        p = read(ROOT / 'scripts/game/environment_shore_rocks.json')
        require(mode not in ['IMPORT', 'PREVIEW'] or (p['visual_status'] != 'PARKED' and p['visual_cycles_used'] < 3), 'Shore visual cycle cap closed')
        source = ROOT / p['source_directory']
        manifest = read(source / 'manifest.json')
        for name, digest in manifest['files'].items():
            require(sha(source / name) == digest, 'Authored source changed: ' + name)
        geometry = read(source / 'placement-geometry.json')
        N = module('_shore_world', 'scripts/game/make_navigation_scene.py')
        O = module('_shore_observer', 'scripts/game/assign_production_cockpit.py')
        Q = module('_shore_query', 'scripts/game/probe_journey_spawn.py')
        I = module('_shore_import', 'scripts/game/import_navigation_runtime.py')
        world = N.world(U)
        level, subsystem = U.get_editor_subsystem(U.LevelEditorSubsystem), U.get_editor_subsystem(U.EditorActorSubsystem)
        require(world.get_outermost().get_path_name() == MAP and not level.is_in_play_in_editor(), 'Production editor required')
        require(set(O.dirty_package_names(U)) <= ({MAP} if mode in ['SAVE', 'CLEARANCE', 'RESTORE', 'AUDIT'] else set()), 'Unrelated dirty packages')
        before = O.observe(U, N)
        all_actors = subsystem.get_all_level_actors()
        owned = [a for a in all_actors if a.get_actor_label().startswith(p['scene_prefix'])]
        r['selected'] = [a.get_path_name() for a in subsystem.get_selected_level_actors()]
        r['destination_before'] = U.EditorAssetLibrary.list_assets(p['destination'], True, False)
        grounds = [a for a in all_actors if any('SM_NAV_' in str(c.static_mesh) for c in a.get_components_by_class(U.StaticMeshComponent))]
        ignored = [a for a in all_actors if a not in grounds]
        def ground(x, y):
            hit = U.SystemLibrary.line_trace_single_by_profile(world, U.Vector(x, y, 20000), U.Vector(x, y, -200), U.Name('PhysicsActor'), True, ignored, U.DrawDebugTrace.NONE, False)
            return Q.hit_record(U, hit)
        if mode in ['INSPECT', 'SURVEY']:
            r['survey'] = [{'xy_cm': xy, 'hit': ground(*xy)} for xy in p['survey_points_cm']]
        if mode == 'IMPORT':
            require(not owned, 'No existing shore placement before import')
            import_assets(p, manifest, I, world)
        if mode in ['IMPORT', 'PREVIEW', 'SAVE', 'AUDIT', 'CLEARANCE']:
            r['assets'] = facts(p, manifest, I)
        if mode == 'PREVIEW':
            require(not owned and p['placements'], 'Explicit first placement set required')
            r['placements'] = []
            for index, placement in enumerate(p['placements']):
                x, y = placement['xy_cm']
                yaw, scale, name = placement['yaw'], placement['scale'], placement['mesh']
                hit = ground(x, y)
                require(hit['blocking_hit'] and hit['impact_normal'][2] > .85 and hit['impact_point_cm'][2] > 10, 'Unsupported shore location')
                angle = math.radians(yaw)
                def rotated(point):
                    return [scale*(point[0]*math.cos(angle)-point[1]*math.sin(angle)), scale*(point[0]*math.sin(angle)+point[1]*math.cos(angle)), scale*point[2]]
                z = hit['impact_point_cm'][2] - placement['sink_cm']
                edge_heights = []
                for point in geometry[name]['boundary_points_unreal_cm']:
                    v = rotated(point)
                    edge_hit = ground(x+v[0], y+v[1])
                    require(edge_hit['blocking_hit'] and edge_hit['impact_normal'][2] > .8, 'Open scan edge lacks ground')
                    edge_heights.append(edge_hit['impact_point_cm'][2]-v[2]-5)
                if edge_heights:
                    z = min(z, min(edge_heights))
                require(hit['impact_point_cm'][2]-z < 65*scale, 'Excessive scan burial; choose another location')
                mesh = U.load_asset(p['destination']+'/'+name)
                actor = subsystem.spawn_actor_from_class(U.StaticMeshActor, U.Vector(x, y, z), U.Rotator(pitch=0, yaw=yaw, roll=0))
                require(actor, 'Rock actor spawn failed')
                actor.set_actor_label(p['scene_prefix']+str(index).zfill(2))
                actor.set_actor_scale3d(U.Vector(scale, scale, scale))
                actor.set_editor_property('tags', [U.Name(p['scene_tag'])])
                c = actor.static_mesh_component
                c.set_mobility(U.ComponentMobility.STATIC)
                c.set_static_mesh(mesh)
                c.set_collision_profile_name('BlockAll')
                c.set_collision_enabled(U.CollisionEnabled.QUERY_AND_PHYSICS)
                c.set_editor_property('can_ever_affect_navigation', False)
                owned.append(actor)
                r['placements'].append({'label': actor.get_actor_label(), 'location_cm': [x, y, z], 'ground': hit, 'buried_edge_vertices': len(edge_heights), 'edge_min_burial_cm': min(v-z+5 for v in edge_heights) if edge_heights else None})
        if mode == 'CLEARANCE':
            require(len(owned) == len(p['placements']), 'Owned placement inventory differs')
            ignore_others = [a for a in all_actors if a not in owned]
            r['positive_controls'] = []
            for name in geometry:
                actor = next(a for a in owned if a.static_mesh_component.static_mesh.get_name() == name)
                t = actor.get_actor_transform()
                centre = t.transform_location(U.Vector(*geometry[name]['positive_surface_cm']))
                local_normal = geometry[name]['positive_normal']
                angle = math.radians(actor.get_actor_rotation().yaw)
                normal = U.Vector(local_normal[0]*math.cos(angle)-local_normal[1]*math.sin(angle),
                                  local_normal[0]*math.sin(angle)+local_normal[1]*math.cos(angle), local_normal[2])
                hit = U.SystemLibrary.line_trace_single_by_profile(world, centre+normal*80, centre-normal*40, U.Name('PhysicsActor'), False, ignore_others, U.DrawDebugTrace.NONE, False)
                value = Q.hit_record(U, hit)
                require(value['blocking_hit'], 'Positive rock collision control missed')
                r['positive_controls'].append(value)
            r['routes'] = []
            for name, start, end, size in [('departure', [0,-13274.336,1000], [0,76725.665,1000], [1750,250,1000]), ('dock', [7965,-19000,210], [8500,-16200,210], [35,35,90])]:
                hit = U.SystemLibrary.box_trace_single_by_profile(world, U.Vector(*start), U.Vector(*end), U.Vector(*size), U.Rotator(), U.Name('PhysicsActor'), False, ignore_others, U.DrawDebugTrace.NONE, False)
                value = Q.hit_record(U, hit)
                require(not value['blocking_hit'], 'New rocks obstruct route: '+name)
                r['routes'].append({'name': name, 'hit': value})
        if mode == 'RESTORE':
            for actor in owned:
                require(subsystem.destroy_actor(actor), 'Owned rock removal failed')
        after = O.observe(U, N)
        old_only = copy.deepcopy(after)
        if mode == 'PREVIEW':
            for actor in owned:
                old_only['actors'].pop(actor.get_path_name())
            compare_world(old_only, before, N.C)
        elif mode == 'RESTORE':
            for path in list(before['actors']):
                if before['actors'][path]['label'].startswith(p['scene_prefix']):
                    before['actors'].pop(path)
            compare_world(after, before, N.C)
        else:
            compare_world(after, before, N.C)
        if p.get('baseline_world'):
            baseline = json.loads(gzip.decompress((ROOT / p['baseline_world']).read_bytes()))
            protected = copy.deepcopy(after)
            for path in list(protected['actors']):
                if protected['actors'][path]['label'].startswith(p['scene_prefix']):
                    protected['actors'].pop(path)
            compare_world(protected, baseline, N.C)
        if mode == 'AUDIT' and p.get('saved_world'):
            compare_world(after, json.loads(gzip.decompress((ROOT/p['saved_world']).read_bytes())), N.C)
        if mode in ['SAVE', 'RESTORE']:
            require(level.save_current_level(), 'Explicit map save failed')
        r['dirty_after'] = O.dirty_package_names(U)
        r['actor_count'] = len(after['actors'])
        r['owned_count'] = sum(a['label'].startswith(p['scene_prefix']) for a in after['actors'].values())
        (out/'world-after.json.gz').write_bytes(gzip.compress(json.dumps(after, sort_keys=True).encode(), mtime=0))
        r['world_receipt'] = str(out/'world-after.json.gz')
        r['profile_sha256'] = sha(ROOT/'scripts/game/environment_shore_rocks.json')
        r['result'] = 'PASS'
    except Exception as error:
        r.update(error=str(error), traceback=traceback.format_exc())
    (out/'result.json').write_text(json.dumps(r, indent=2, default=str)+'\n')
    require(r['result'] == 'PASS', r.get('error', 'Shore operation failed'))
    return json.dumps({'result': r['result'], 'mode': mode, 'pid': os.getpid(), 'receipt': str(out/'result.json'), 'actors': r['actor_count'], 'owned': r['owned_count'], 'dirty': r['dirty_after']})
