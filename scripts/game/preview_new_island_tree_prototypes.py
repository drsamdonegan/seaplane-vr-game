"""Matched EEVEE source comparisons; restores the exact saved source after rendering."""
from pathlib import Path
import hashlib
import json
import math

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[2]


def main(view='broadleaf', config_path=None):
    config_path = Path(config_path) if config_path else ROOT / 'scripts/game/new_island_tree_prototypes.json'
    cfg = json.loads(config_path.read_text(encoding='utf-8-sig'))
    setting = cfg['preview']
    source = ROOT / cfg['source_directory'] / cfg['blend_name']
    manifest = json.loads(source.with_name('manifest.json').read_text())
    assert Path(bpy.data.filepath).resolve() == source.resolve() and not bpy.data.is_dirty
    digest = hashlib.sha256(source.read_bytes()).hexdigest()
    assert digest == manifest['blend_sha256']
    output = Path(setting['directory']) / (view + '.png')
    assert not output.exists(), 'Preserve earlier source comparison'
    output.parent.mkdir(parents=True, exist_ok=True)
    scene = bpy.context.scene
    try:
        scene.render.engine = 'BLENDER_EEVEE'
        scene.eevee.taa_render_samples = setting['samples']
        scene.render.resolution_x, scene.render.resolution_y = setting['resolution']
        scene.render.resolution_percentage = 100
        scene.render.image_settings.file_format = 'PNG'
        scene.render.film_transparent = False
        scene.view_settings.view_transform = 'AgX'
        scene.view_settings.exposure = 0
        scene.world = bpy.data.worlds.new('REVIEW_ONLY_WORLD')
        scene.world.use_nodes = True
        world = scene.world.node_tree.nodes.get('Background')
        world.inputs['Color'].default_value = setting['world_colour']
        world.inputs['Strength'].default_value = setting['world_strength']
        for obj in bpy.data.objects:
            obj.hide_render = True
        sun = bpy.data.objects.new('REVIEW_ONLY_SUN', bpy.data.lights.new('REVIEW_ONLY_SUN', 'SUN'))
        scene.collection.objects.link(sun)
        sun.rotation_euler = [math.radians(v) for v in setting['sun_rotation_deg']]
        sun.data.energy = setting['sun_energy']
        sun.data.angle = math.radians(setting['sun_angle_deg'])
        bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 0, -0.07))
        ground = bpy.context.object
        material = bpy.data.materials.new('REVIEW_ONLY_GROUND')
        material.diffuse_color = setting['ground_colour']
        material.use_nodes = True
        material.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value = setting['ground_colour']
        material.node_tree.nodes.get('Principled BSDF').inputs['Roughness'].default_value = 0.85
        ground.data.materials.append(material)
        placement = json.loads((ROOT / cfg['placement_recipe']).read_text())
        if view == 'family':
            names=[v['name'] for v in cfg['variants']]
            objects=[bpy.data.objects[name] for name in names]
            labels=[v['replaces'].removeprefix('SM_Veg_') for v in cfg['variants']]
            spacing=setting.get('family_spacing_m',7.5)
            offsets=[(i-(len(names)-1)/2)*spacing for i in range(len(names))]
            ortho=setting.get('family_ortho_m',len(names)*7.5+3)
        elif view == 'lods':
            variant = cfg['variants'][0]
            names = [variant['name'] + (f'_LOD{i}' if i else '') for i in range(4)]
            labels = [f'LOD {i} | {next(r["triangles"] for r in manifest["lods"] if r["name"] == name):,} triangles'
                      for i, name in enumerate(names)]
            objects = [bpy.data.objects[name] for name in names]
            spacing=setting.get('lod_spacing_m',7.5)
            offsets = [(i-1.5)*spacing for i in range(4)]
            ortho = setting.get('lod_ortho_m',33)
        else:
            index = {'broadleaf': 0, 'rim': 1, 'small': 2}[view]
            variant = cfg['variants'][index]
            candidate = bpy.data.objects[variant['name']]
            old_path = ROOT / cfg.get('comparison_source_blend', placement['tree_source'])
            old_hash = cfg.get('comparison_source_sha256', placement['tree_source_sha256'])
            old_name = variant['name'] if cfg.get('comparison_source_blend') else variant['replaces']
            assert hashlib.sha256(old_path.read_bytes()).hexdigest() == old_hash
            with bpy.data.libraries.load(str(old_path), link=False) as (available, selected):
                assert old_name in available.objects
                selected.objects = [old_name]
            old = selected.objects[0]
            scene.collection.objects.link(old)
            if cfg.get('comparison_atlas_directory'):
                mat = old.data.materials[1].copy()
                old.data.materials[1] = mat
                for node in mat.node_tree.nodes:
                    if node.type == 'TEX_IMAGE' and node.image:
                        basename = Path(bpy.path.abspath(node.image.filepath)).name
                        if basename in ('LeafCluster_ALBEDO.png', 'LeafCluster_NORMAL.png'):
                            node.image = bpy.data.images.load(str(ROOT/cfg['comparison_atlas_directory']/basename), check_existing=True)
            objects = [old, candidate]
            labels = cfg.get('comparison_labels', ['CURRENT | canopy geometry', 'PROTOTYPE | textured fine leaves'])
            offsets = [-setting.get('comparison_spacing_m',9)/2, setting.get('comparison_spacing_m',9)/2]
            ortho = setting.get('comparison_ortho_m',18)
        for obj, x in zip(objects, offsets):
            obj.location = (x, 0, 0)
            obj.hide_render = False
        camera = bpy.data.objects.new('REVIEW_ONLY_CAMERA', bpy.data.cameras.new('REVIEW_ONLY_CAMERA'))
        scene.collection.objects.link(camera)
        target = Vector((0, 0, setting.get('target_z_m',2.9)))
        camera.location = target + Vector(setting['camera_direction']).normalized() * 30
        camera.rotation_euler = (target - camera.location).to_track_quat('-Z', 'Y').to_euler()
        camera.data.type = 'ORTHO'
        camera.data.ortho_scale = ortho
        scene.camera = camera
        for x, label in zip(offsets, labels):
            text = bpy.data.curves.new('REVIEW_ONLY_LABEL', 'FONT')
            text.body = label
            text.size = setting.get('label_size_m',0.28 if view == 'lods' else 0.30)
            text.align_x = 'CENTER'
            obj = bpy.data.objects.new('REVIEW_ONLY_LABEL', text)
            scene.collection.objects.link(obj)
            obj.location = (x, -0.5, setting.get('label_z_m',7.4))
            obj.rotation_euler = camera.rotation_euler
        scene.render.filepath = str(output)
        bpy.ops.render.render(write_still=True)
        result = {'result': 'SOURCE_COMPARISON_RENDERED', 'view': view, 'path': str(output),
                  'sha256': hashlib.sha256(output.read_bytes()).hexdigest(), 'blend_sha256': digest,
                  'scope': 'Blender EEVEE supporting comparison only. Unreal appearance and cost are untested.'}
        output.with_suffix('.json').write_text(json.dumps(result, indent=2) + '\n')
        return result
    finally:
        bpy.ops.wm.open_mainfile(filepath=str(source), use_scripts=False)
        assert not bpy.data.is_dirty and hashlib.sha256(source.read_bytes()).hexdigest() == digest
