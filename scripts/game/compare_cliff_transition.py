"""Matched CPU geometry witnesses through Blender MCP; diagnostic scene never saved."""
from pathlib import Path
import hashlib
import json
import os
import time

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[2]
RIG = {
    'camera_m': [88, 54, 1.7], 'target_m': [116, 48, 10],
    'lens_mm': 32, 'sensor_width_mm': 36,
    'resolution': [896, 640], 'samples': 24, 'threads': 4, 'seed': 120913,
    'sun_ray_direction': [.45, -.5, -.74], 'sun_energy': 3., 'sun_angle_degrees': .526,
    'world_color': [.6, .7, 1, 1], 'world_strength': .35,
    'clay_base_color': [.52, .48, .40, 1], 'clay_roughness': .82,
    'view_transform': 'AgX', 'look': 'None', 'exposure': 0., 'gamma': 1.,
}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main(mode, view="overview", surface="clay"):
    assert surface in ["clay", "source_scan"]
    assert view in ["overview", "close"]
    global RIG
    RIG = dict(RIG)
    if view == "close":
        RIG.update(camera_m=[109, 45, 1.7], target_m=[119, 48, 4])
    assert mode in ['before', 'after']
    p = json.loads((ROOT / 'scripts/game/environment_cliff_transition.json').read_text(encoding='utf-8'))
    original = ROOT / p['source_blend']
    candidate = ROOT / p['source_directory'] / 'CliffTransition.blend'
    assert sha(original) == p['source_sha256']
    manifest = json.loads((candidate.parent / 'manifest.json').read_text(encoding='utf-8'))
    assert sha(candidate) == manifest['files'][candidate.name]
    hashes = {str(path): sha(path) for path in [original, candidate]}
    previous = Path(bpy.data.filepath)
    assert previous in [original, candidate] and not bpy.data.is_dirty
    out = ROOT / 'gates/cliff-transition'
    stem = mode if view == 'overview' else mode + '-' + view
    if surface != 'clay':
        stem += '-' + surface
    image_path = out / (stem + '.png')
    assert not image_path.exists()
    chosen = original if mode == 'before' else candidate
    try:
        bpy.ops.wm.open_mainfile(filepath=str(chosen), use_scripts=False, load_ui=False)
        if mode == 'after':
            with bpy.data.libraries.load(str(original), link=False) as (src, dst):
                dst.objects = sorted(n for n in src.objects if n.startswith('SM_NAV_InteriorCliff_') and '_LOD' not in n)
            assert len(dst.objects) == 5
            for obj in dst.objects:
                bpy.context.scene.collection.objects.link(obj)
        keep = sorted((o for o in bpy.data.objects if (o.name.startswith('SM_NAV_InteriorCliff_') and '_LOD' not in o.name) or o.name.startswith('SM_ScannedLagoon_')), key=lambda o: o.name)
        assert len(keep) == 8
        for obj in list(bpy.data.objects):
            if obj not in keep:
                bpy.data.objects.remove(obj, do_unlink=True)
        clay = bpy.data.materials.new('DIAGNOSTIC_CliffClay')
        clay.use_nodes = True
        bsdf = clay.node_tree.nodes.get('Principled BSDF')
        bsdf.inputs['Base Color'].default_value = RIG['clay_base_color']
        bsdf.inputs['Roughness'].default_value = RIG['clay_roughness']
        bsdf.inputs['Specular IOR Level'].default_value = .25
        for obj in keep:
            obj.hide_render = False
            obj.hide_set(False)
            if surface == 'clay' or not obj.name.startswith('SM_ScannedLagoon_'):
                obj.data.materials.clear()
                obj.data.materials.append(clay)
            else:
                material = obj.data.materials[0]
                assert material.use_nodes
                for node in material.node_tree.nodes:
                    if node.type == 'TEX_IMAGE' and node.image:
                        assert node.image.packed_file or Path(bpy.path.abspath(node.image.filepath, library=node.image.library)).exists(), node.image.filepath
        bpy.ops.mesh.primitive_plane_add(size=1000, location=(0, 80, 0))
        floor = bpy.context.object
        floor.name = 'DIAGNOSTIC_GroundPlane'
        floor.data.materials.append(clay)
        camera_data = bpy.data.cameras.new('DIAGNOSTIC_Camera')
        camera = bpy.data.objects.new(camera_data.name, camera_data)
        bpy.context.scene.collection.objects.link(camera)
        camera.location = RIG['camera_m']
        camera.rotation_euler = (Vector(RIG['target_m']) - camera.location).to_track_quat('-Z', 'Y').to_euler()
        camera_data.lens = RIG['lens_mm']
        camera_data.sensor_width = RIG['sensor_width_mm']
        camera_data.clip_end = 1000
        scene = bpy.context.scene
        scene.camera = camera
        sun_data = bpy.data.lights.new('DIAGNOSTIC_Sun', 'SUN')
        sun_data.energy = RIG['sun_energy']
        sun_data.angle = RIG['sun_angle_degrees'] * 3.141592653589793 / 180
        sun = bpy.data.objects.new(sun_data.name, sun_data)
        scene.collection.objects.link(sun)
        sun.rotation_euler = Vector(RIG['sun_ray_direction']).to_track_quat('-Z', 'Y').to_euler()
        world = bpy.data.worlds.new('DIAGNOSTIC_World')
        world.use_nodes = True
        world.node_tree.nodes['Background'].inputs['Color'].default_value = RIG['world_color']
        world.node_tree.nodes['Background'].inputs['Strength'].default_value = RIG['world_strength']
        scene.world = world
        scene.render.engine = 'CYCLES'
        scene.cycles.device = 'CPU'
        scene.cycles.samples = RIG['samples']
        scene.cycles.use_denoising = False
        scene.cycles.use_adaptive_sampling = False
        scene.cycles.seed = RIG['seed']
        scene.cycles.max_bounces = 6
        scene.render.threads_mode = 'FIXED'
        scene.render.threads = RIG['threads']
        scene.render.resolution_x, scene.render.resolution_y = RIG['resolution']
        scene.render.resolution_percentage = 100
        scene.render.image_settings.file_format = 'PNG'
        scene.render.image_settings.color_mode = 'RGB'
        scene.render.film_transparent = False
        scene.render.filepath = str(image_path)
        for key in ['view_transform', 'look', 'exposure', 'gamma']:
            setattr(scene.view_settings, key, RIG[key])
        start = time.perf_counter()
        assert 'FINISHED' in bpy.ops.render.render(write_still=True)
        report = {'result': 'CPU_CLIFF_GEOMETRY_COMPARISON', 'mode': mode, 'view': view, 'pid': os.getpid(), 'rig': RIG, 'geometry_source': str(chosen), 'render_seconds': time.perf_counter() - start, 'image': str(image_path), 'image_sha256': sha(image_path), 'production_materials_used': False, 'surface': surface, 'native_visual_acceptance': False}
    finally:
        bpy.ops.wm.open_mainfile(filepath=str(previous), use_scripts=False, load_ui=False)
    assert not bpy.data.is_dirty and all(sha(Path(path)) == value for path, value in hashes.items())
    report['sources_unchanged'] = hashes
    report['restored_source'] = str(previous)
    (out / (stem + '-render.json')).write_text(json.dumps(report, indent=2), encoding='utf-8')
    return report
