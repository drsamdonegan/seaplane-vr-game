"""Matched CPU-only source diagnostic via Blender MCP; never saves authoring assets."""
from pathlib import Path
import hashlib
import json
import math
import os
import time

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT/'gates/canopy-source-comparison'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def shader_details():
    """Supplement the socket/link audit with previously omitted RNA parameters."""
    result = {}
    seen = set()

    def tree_details(tree, key):
        identity = tree.as_pointer()
        if identity in seen:
            return
        seen.add(identity)
        nodes = []
        for node in tree.nodes:
            row = {'name': node.name, 'type': node.bl_idname}
            for key_name in ('layer_name', 'projection_blend', 'data_type', 'factor_mode',
                             'clamp_factor', 'clamp_result', 'use_clamp', 'blend_type'):
                if hasattr(node, key_name):
                    row[key_name] = getattr(node, key_name)
            if hasattr(node, 'color_ramp'):
                ramp = node.color_ramp
                row['ramp'] = {'color_mode': ramp.color_mode,
                               'interpolation': ramp.interpolation,
                               'hue_interpolation': ramp.hue_interpolation,
                               'elements': [{'position': e.position, 'color': list(e.color)}
                                            for e in ramp.elements]}
            if getattr(node, 'node_tree', None):
                tree_details(node.node_tree, key+'/'+node.name)
            nodes.append(row)
        result[key] = nodes

    for mat in bpy.data.materials:
        if mat.node_tree:
            tree_details(mat.node_tree, mat.name)
    return result


def main(which):
    assert which in ('original', 'derivative', 'coastal-details', 'repaired')
    OUT.mkdir(parents=True, exist_ok=True)
    receipt = OUT/(which+'.json')
    assert not receipt.exists() and not (OUT/(which+'.png')).exists(), 'Preserve prior diagnostics'
    assert not bpy.data.is_dirty, 'Inspect clean owned session first'
    profile = json.loads((ROOT/'scripts/game/environment_pine_derivative.json').read_text(encoding='utf-8'))
    observation = json.loads((ROOT/'docs/audits/2026-09-07-canopy-parity/source-observation.json').read_text(encoding='utf-8'))
    if which == 'repaired':
        repaired = json.loads((ROOT/'artifacts/environment/pine-branch-repair-v1/manifest.json').read_text(encoding='utf-8'))
        row = {'file': 'artifacts/environment/pine-branch-repair-v1/PineBranchRepair.blend',
               'sha256': repaired['files']['PineBranchRepair.blend'],
               'mesh': {'object': repaired['lods'][0]['name']}}
    else:
        row = observation['sources'][{'original': 0, 'derivative': 1, 'coastal-details': 2}[which]]
    source = ROOT/row['file']
    assert sha(source) == row['sha256'], 'Inspected source hash required'
    bpy.ops.wm.open_mainfile(filepath=str(source), use_scripts=False, load_ui=False)
    report = {'which': which, 'pid': os.getpid(), 'source': row['file'],
              'source_sha256': row['sha256'], 'supplemental_shader_properties': shader_details(),
              'scope': 'Source comparison only; not Unreal, VR or AAA acceptance',
              'helper_sha256': sha(Path(__file__)), 'rendered': False}
    if which == 'coastal-details':
        assert not bpy.data.is_dirty and sha(source) == row['sha256']
        receipt.write_text(json.dumps(report, indent=2)+'\n', encoding='utf-8')
        return {'result': 'SOURCE_DETAILS_READ', 'receipt': str(receipt), 'dirty': False}
    try:
        src = bpy.data.objects[row['mesh']['object']]
        assert src.type == 'MESH' and len(src.modifiers) == 0, 'Inspected static mesh required'
        scene = bpy.context.scene
        # Isolate a temporary copy. Source geometry, UVs and shader graphs stay intact.
        for obj in bpy.data.objects:
            obj.hide_render = True
        tree = src.copy()
        tree.data = src.data.copy()
        tree.parent = None
        scene.collection.objects.link(tree)
        tree.name = 'Diagnostic tree'
        tree.hide_render = False
        tree.hide_viewport = False
        tree.hide_set(False)
        tree.rotation_euler = (0, 0, 0)
        ground = min(v.co.z for v in tree.data.vertices)
        tree.scale = tuple(profile['prototype_scale_xyz']) if which == 'original' else (1, 1, 1)
        tree.location = (0, 0, -ground*tree.scale.z)
        # Use the conversion's physical envelope on both sides to isolate conversion
        # differences rather than comparing a 15m source against a 5m prototype.
        bpy.context.view_layer.update()
        report['tree'] = {'dimensions_m': list(tree.dimensions), 'scale': list(tree.scale),
                          'location': list(tree.location), 'source_ground_m': ground,
                          'triangles': sum(len(p.vertices)-2 for p in tree.data.polygons)}
        bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 0, -.015))
        floor = bpy.context.object
        floor.name = 'Diagnostic floor'
        material = bpy.data.materials.new('Diagnostic neutral floor')
        material.use_nodes = True
        shader = material.node_tree.nodes.get('Principled BSDF')
        shader.inputs['Base Color'].default_value = (.18, .18, .18, 1)
        shader.inputs['Roughness'].default_value = .9
        floor.data.materials.append(material)
        world = bpy.data.worlds.new('Diagnostic sky')
        world.use_nodes = True
        world.node_tree.nodes['Background'].inputs['Color'].default_value = (.65, .75, 1, 1)
        world.node_tree.nodes['Background'].inputs['Strength'].default_value = .35
        scene.world = world
        light_data = bpy.data.lights.new('Diagnostic sun', 'SUN')
        light_data.energy = 3
        light_data.angle = math.radians(.526)
        sun = bpy.data.objects.new('Diagnostic sun', light_data)
        scene.collection.objects.link(sun)
        sun.rotation_euler = Vector((2, 3, -5)).to_track_quat('-Z', 'Y').to_euler()
        camera_data = bpy.data.cameras.new('Diagnostic camera')
        camera = bpy.data.objects.new('Diagnostic camera', camera_data)
        scene.collection.objects.link(camera)
        camera.location = (8, -11, 5)
        camera.rotation_euler = (Vector((0, 0, 2.5))-camera.location).to_track_quat('-Z', 'Y').to_euler()
        camera_data.type = 'ORTHO'
        camera_data.ortho_scale = 7
        scene.camera = camera
        scene.render.engine = 'CYCLES'
        scene.cycles.device = 'CPU'
        scene.cycles.samples = 32
        scene.cycles.seed = 120913
        scene.cycles.use_denoising = False
        scene.cycles.transparent_max_bounces = 24
        scene.cycles.max_bounces = 8
        scene.cycles.diffuse_bounces = 4
        scene.cycles.glossy_bounces = 4
        scene.cycles.transmission_bounces = 8
        if hasattr(scene, 'use_nodes'):
            scene.use_nodes = False
        scene.render.threads_mode = 'FIXED'
        scene.render.threads = 4
        scene.render.resolution_x = 896
        scene.render.resolution_y = 896
        scene.render.resolution_percentage = 100
        scene.render.image_settings.file_format = 'PNG'
        scene.view_settings.view_transform = 'AgX'
        scene.view_settings.look = 'None'
        scene.view_settings.exposure = 0
        scene.view_settings.gamma = 1
        scene.render.film_transparent = False
        scene.render.filepath = str(OUT/(which+'.png'))
        report['render'] = {'engine': 'CYCLES', 'device': 'CPU', 'threads': 4, 'samples': 32,
                            'denoising': False, 'resolution': [896, 896], 'view_transform': 'AgX',
                            'exposure': 0, 'transparent_max_bounces': 24,
                            'look': 'None', 'gamma': 1, 'compositor': False,
                            'max_bounces': 8, 'diffuse_bounces': 4, 'glossy_bounces': 4, 'transmission_bounces': 8,
                            'camera_location': list(camera.location),
                            'camera_rotation': list(camera.rotation_euler), 'ortho_scale': 7,
                            'sun_energy': 3, 'sun_rotation': list(sun.rotation_euler),
                            'sun_angle_degrees': .526, 'world_color': [.65, .75, 1, 1],
                            'world_strength': .35}
        receipt.write_text(json.dumps(report, indent=2)+'\n', encoding='utf-8')
        start = time.monotonic()
        bpy.ops.render.render(write_still=True)
        report['render_seconds'] = time.monotonic()-start
        report['rendered'] = True
        report['image_sha256'] = sha(OUT/(which+'.png'))
    finally:
        # Reopen from disk even if rendering fails; never save temporary scene changes.
        bpy.ops.wm.open_mainfile(filepath=str(source), use_scripts=False, load_ui=False)
        report['source_unchanged'] = sha(source) == row['sha256']
        report['dirty_after_restore'] = bpy.data.is_dirty
        receipt.write_text(json.dumps(report, indent=2)+'\n', encoding='utf-8')
    assert report['source_unchanged'] and not report['dirty_after_restore']
    return {'result': 'CPU_SOURCE_COMPARISON', 'receipt': str(receipt),
            'image': str(OUT/(which+'.png')), 'seconds': report['render_seconds'], 'dirty': False}
