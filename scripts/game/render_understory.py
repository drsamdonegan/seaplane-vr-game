"""Held source contact sheets under one daylight setup; no native visual claim."""
from pathlib import Path
import hashlib, json
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[2]


def main():
    p = json.loads((ROOT / 'scripts/game/understory.json').read_text())
    source = ROOT / p['source_directory'] / 'Understory.blend'
    digest = hashlib.sha256(source.read_bytes()).hexdigest()
    bpy.ops.wm.open_mainfile(filepath=str(source), use_scripts=False, load_ui=False)
    scene = bpy.context.scene
    for o in bpy.data.objects:
        o.hide_render = '_LOD' in o.name
        if not o.hide_render:
            role = 'Shrub' if '_Shrub_' in o.name else 'Fern'
            o.location = ('ABCD'.index(o.name[-1]) * 1.25 - 1.875, .7 if role == 'Fern' else -.65, 0)
            # 40–56 cm shrubs in the scene; fern source scale retained.
            o.scale = (2, 2, 2) if role == 'Shrub' else (1, 1, 1)
    bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 0, -.008))
    floor = bpy.context.object
    mat = bpy.data.materials.new('Preview neutral ground')
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get('Principled BSDF')
    bsdf.inputs['Base Color'].default_value = (.16, .14, .105, 1)
    bsdf.inputs['Roughness'].default_value = .95
    floor.data.materials.append(mat)
    world = bpy.data.worlds.new('Preview sky')
    world.use_nodes = True
    world.node_tree.nodes['Background'].inputs['Color'].default_value = (.65, .75, 1, 1)
    world.node_tree.nodes['Background'].inputs['Strength'].default_value = .35
    scene.world = world
    light = bpy.data.lights.new('Preview sunlight', 'SUN')
    light.energy = 3
    light.angle = .08
    ob = bpy.data.objects.new('Preview sunlight', light)
    scene.collection.objects.link(ob)
    ob.rotation_euler = (.45, -.55, -.35)
    camera = bpy.data.cameras.new('Preview camera')
    ob = bpy.data.objects.new('Preview camera', camera)
    scene.collection.objects.link(ob)
    scene.camera = ob
    camera.type = 'ORTHO'
    camera.ortho_scale = 5.6
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.cycles.samples = p['preview']['samples']
    scene.cycles.use_denoising = True
    scene.render.threads_mode = 'FIXED'
    scene.render.threads = p['preview']['threads']
    scene.render.resolution_x, scene.render.resolution_y = p['preview']['resolution']
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'PNG'
    scene.view_settings.view_transform = 'AgX'
    scene.view_settings.look = 'AgX - Medium High Contrast'
    scene.view_settings.exposure = 0
    output = []
    for name, location in [('front', (0, -7, 3.5)), ('overhead', (0, -2, 7))]:
        target = ROOT / 'gates/understory-source' / (name + '.png')
        assert not target.exists()
        ob.location = location
        ob.rotation_euler = (Vector((0, 0, .15)) - ob.location).to_track_quat('-Z', 'Y').to_euler()
        scene.render.filepath = str(target)
        bpy.ops.render.render(write_still=True)
        output.append(str(target))
    bpy.ops.wm.open_mainfile(filepath=str(source), use_scripts=False, load_ui=False)
    assert not bpy.data.is_dirty and hashlib.sha256(source.read_bytes()).hexdigest() == digest
    return dict(result='UNDERSTORY_SOURCE_PREVIEW', files=output, source_restored_clean=True, native_acceptance=False)
