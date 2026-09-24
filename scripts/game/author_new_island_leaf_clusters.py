"""Blender MCP: bake licensed three-dimensional leaf bouquets for a dense crown."""
from pathlib import Path
import hashlib
import json
import math

import bpy
import numpy as np
from mathutils import Vector, Quaternion

ROOT = Path(__file__).resolve().parents[2]
CONFIG = ROOT / 'scripts/game/new_island_leaf_clusters_v1.json'


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def settings(config_path=None):
    return json.loads(Path(config_path or CONFIG).read_text())


def leaf_templates(mesh):
    """Keep concave outlines, UVs and their nonplanar normals in a local leaf frame."""
    candidates = [f for f in mesh.polygons if f.material_index == 1 and len(f.vertices) > 3 and f.area > 0.001]
    templates = []
    for face in candidates[::max(1, len(candidates)//48)][:48]:
        xyz = np.asarray([tuple(mesh.vertices[i].co) for i in face.vertices])
        normals = np.asarray([tuple(mesh.corner_normals[i].vector) for i in face.loop_indices])
        average = normals.mean(0)
        average /= np.linalg.norm(average)
        matrix = np.asarray(Vector(average).rotation_difference(Vector((0, 0, 1))).to_matrix())
        xyz = (xyz-xyz.mean(0)) @ matrix.T
        normals = normals @ matrix.T
        length = np.linalg.norm(xyz[:, None, :]-xyz[None, :, :], axis=2).max()
        templates.append(dict(xyz=xyz/length, normals=normals,
            uv=np.asarray([tuple(mesh.uv_layers.active.data[i].uv) for i in face.loop_indices])))
    assert len(templates) == 48
    return templates


def empty():
    return dict(vertices=[], faces=[], normals=[], uv=[], roles=[])


def append_face(data, xyz, normals, uv, role):
    start = len(data['vertices'])
    data['vertices'].extend(np.asarray(xyz).tolist())
    data['faces'].append(tuple(range(start, start+len(xyz))))
    data['normals'].extend(np.asarray(normals).tolist())
    data['uv'].extend(np.asarray(uv).tolist())
    data['roles'].append(role)


def make_mesh(name, data, materials):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(data['vertices'], [], data['faces'])
    for mat in materials:
        mesh.materials.append(mat)
    mesh.polygons.foreach_set('material_index', np.asarray(data['roles'], dtype=np.int32))
    mesh.polygons.foreach_set('use_smooth', np.ones(len(mesh.polygons), dtype=bool))
    mesh.uv_layers.new(name='UVMap').data.foreach_set('uv', np.asarray(data['uv'], dtype=np.float32).ravel())
    normals = np.asarray(data['normals'], dtype=np.float32)
    assert np.isfinite(normals).all() and np.linalg.norm(normals, axis=1).min() > 0.99
    mesh.attributes.new('custom_normal', 'FLOAT_VECTOR', 'CORNER').data.foreach_set('vector', normals.ravel())
    mesh.update()
    mesh.calc_loop_triangles()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    return obj


def bake_material(mode, colour, alpha):
    mat = bpy.data.materials.new('BAKE_ONLY_' + mode)
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    nodes.clear()
    out = nodes.new('ShaderNodeOutputMaterial')
    emission = nodes.new('ShaderNodeEmission')
    mask = nodes.new('ShaderNodeTexImage')
    mask.image = alpha
    transparent = nodes.new('ShaderNodeBsdfTransparent')
    mix = nodes.new('ShaderNodeMixShader')
    links.new(mask.outputs['Color'], mix.inputs[0])
    links.new(transparent.outputs[0], mix.inputs[1])
    links.new(emission.outputs[0], mix.inputs[2])
    links.new(mix.outputs[0], out.inputs['Surface'])
    if mode == 'ALBEDO':
        tex = nodes.new('ShaderNodeTexImage')
        tex.image = colour
        links.new(tex.outputs['Color'], emission.inputs['Color'])
    else:
        geom = nodes.new('ShaderNodeNewGeometry')
        separate = nodes.new('ShaderNodeSeparateXYZ')
        links.new(geom.outputs['Normal'], separate.inputs[0])
        sign = nodes.new('ShaderNodeMath')
        sign.operation = 'SIGN'
        links.new(separate.outputs['Z'], sign.inputs[0])
        forward = nodes.new('ShaderNodeVectorMath')
        forward.operation = 'SCALE'
        links.new(geom.outputs['Normal'], forward.inputs[0])
        links.new(sign.outputs[0], forward.inputs['Scale'])
        scale = nodes.new('ShaderNodeVectorMath')
        scale.operation = 'SCALE'
        scale.inputs['Scale'].default_value = 0.5
        links.new(forward.outputs[0], scale.inputs[0])
        add = nodes.new('ShaderNodeVectorMath')
        add.operation = 'ADD'
        add.inputs[1].default_value = (0.5, 0.5, 0.5)
        links.new(scale.outputs[0], add.inputs[0])
        links.new(add.outputs[0], emission.inputs['Color'])
    return mat


def bake_atlas(config_path=None):
    config_path = Path(config_path or CONFIG)
    cfg = settings(config_path)
    source = ROOT / cfg['source_blend']
    out = ROOT / cfg['source_directory']
    assert Path(bpy.data.filepath).resolve() == source.resolve() and not bpy.data.is_dirty
    assert sha(source) == cfg['source_sha256'] and not out.exists()
    atlas = cfg['atlas']
    templates = leaf_templates(bpy.data.objects[cfg['source_object']].data)
    colour = bpy.data.images['island_tree_02_leaves_diff.png']
    alpha = bpy.data.images['island_tree_02_leaves_alpha.png']
    out.mkdir(parents=True)
    (out/'authoring-config.json').write_bytes(config_path.read_bytes())
    (out/'authoring-script.py').write_bytes(Path(__file__).read_bytes())
    for image in bpy.data.images:
        if image.source == 'FILE':
            image.filepath = str(Path(bpy.path.abspath(image.filepath)).resolve())
            assert Path(image.filepath).is_file()
    data = empty()
    # A fixed low-discrepancy sequence provides repeatable variation without grids.
    golden = math.pi*(3-math.sqrt(5))
    for tile in range(4):
        cx, cy = (tile%2-0.5)*atlas['tile_size_m'], (tile//2-0.5)*atlas['tile_size_m']
        for i in range(atlas['leaves_per_tile']):
            phase = i*golden + tile*1.73
            radius = atlas['radius_m']*math.sqrt((i+0.5)/atlas['leaves_per_tile'])
            center = np.array([cx+radius*math.cos(phase), cy+radius*math.sin(phase)*(.87+.1*math.sin(tile)),
                               atlas['depth_m']*(.5+.5*math.sin(i*2.719+tile))])
            template = templates[(i*17+tile*11)%len(templates)]
            rotation = np.asarray((Quaternion((0, 0, 1), phase*1.7) @
                                   Quaternion((1, 0, 0), 0.7*math.sin(i*3.31+tile))).to_matrix())
            size = atlas['leaf_length_m']*(.8+.35*(.5+.5*math.sin(i*1.173)))
            append_face(data, template['xyz'] @ rotation.T * size + center,
                        template['normals'] @ rotation.T, template['uv'], 0)
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    materials = [bake_material(mode, colour, alpha) for mode in ('ALBEDO', 'NORMAL')]
    bouquet = make_mesh('SOURCE_LeafBouquet_Atlas', data, [materials[0]])
    scene = bpy.context.scene
    scene.render.engine = 'BLENDER_EEVEE'
    scene.eevee.taa_render_samples = atlas['samples']
    scene.render.resolution_x = scene.render.resolution_y = atlas['size']
    scene.render.resolution_percentage = 100
    scene.render.film_transparent = True
    scene.render.image_settings.file_format = 'PNG'
    scene.render.image_settings.color_mode = 'RGBA'
    scene.render.image_settings.color_depth = '8'
    camera = bpy.data.objects.new('SOURCE_AtlasCamera', bpy.data.cameras.new('SOURCE_AtlasCamera'))
    scene.collection.objects.link(camera)
    camera.location = (0, 0, 3)
    camera.rotation_euler = (0, 0, 0)
    camera.data.type = 'ORTHO'
    camera.data.ortho_scale = 2*atlas['tile_size_m']
    scene.camera = camera
    scene.view_settings.exposure = 0
    scene.view_settings.gamma = 1
    scene.world = bpy.data.worlds.new('SOURCE_AtlasWorld')
    scene.world.use_nodes = True
    scene.world.node_tree.nodes['Background'].inputs['Strength'].default_value = 0
    rows = []
    for mode, mat in zip(('ALBEDO', 'NORMAL'), materials):
        bouquet.data.materials[0] = mat
        scene.view_settings.view_transform = 'Standard' if mode == 'ALBEDO' else 'Raw'
        dest = out / ('LeafCluster_' + mode + '.png')
        scene.render.filepath = str(dest)
        bpy.ops.render.render(write_still=True)
        rows.append(dict(mode=mode, file=dest.name, sha256=sha(dest)))
    bouquet.data.materials[0] = materials[0]
    scene.view_settings.view_transform = 'Standard'
    for image in bpy.data.images:
        if image.source == 'FILE':
            image.filepath = bpy.path.relpath(image.filepath, start=str(out))
    blend = out/'LeafClusterAtlasSource.blend'
    bpy.ops.wm.save_as_mainfile(filepath=str(blend), relative_remap=False)
    result = dict(result='LEAF_CLUSTER_ATLAS_SAVED', source_sha256=sha(source),
                  atlas_source_sha256=sha(blend), recipe_sha256=sha(config_path), author_sha256=sha(__file__),
                  templates=len(templates), leaves=4*atlas['leaves_per_tile'],
                  source_triangles=len(bouquet.data.loop_triangles), maps=rows,
                  runtime_rollout=False, AAA_accepted=False)
    (out/'atlas-manifest.json').write_text(json.dumps(result, indent=2)+'\n')
    bpy.ops.wm.open_mainfile(filepath=str(blend), use_scripts=False)
    return result
