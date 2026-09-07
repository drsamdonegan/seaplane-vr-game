"""CPU-only Blender contact sheet; source diagnostic, never Unreal/VR acceptance."""
from pathlib import Path
import json, hashlib
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[2]


def main():
    source = ROOT/'artifacts/environment/groundcover-v1/ShoreGrass.blend'
    pinned = hashlib.sha256(source.read_bytes()).hexdigest()
    bpy.ops.wm.open_mainfile(filepath=str(source), use_scripts=False, load_ui=False)
    scene = bpy.context.scene
    for obj in list(bpy.data.objects):
        if obj.name in ['SM_ShoreGrass_'+v for v in 'ABCDE']:
            obj.location.x = 'ABCDE'.index(obj.name[-1])*.55
            obj.hide_render = False
        else:
            obj.hide_render = True
    bpy.ops.mesh.primitive_plane_add(size=200, location=(1,0,-.015))
    floor = bpy.context.object
    floor.name = 'Diagnostic neutral floor'
    mat = bpy.data.materials.new('Diagnostic floor')
    mat.use_nodes = True
    shader = mat.node_tree.nodes.get('Principled BSDF')
    shader.inputs['Base Color'].default_value = (.18,.18,.18,1)
    shader.inputs['Roughness'].default_value = .9
    floor.data.materials.append(mat)
    world = bpy.data.worlds.new('Diagnostic sky')
    world.use_nodes = True
    world.node_tree.nodes['Background'].inputs['Color'].default_value = (.65,.75,1,1)
    world.node_tree.nodes['Background'].inputs['Strength'].default_value = .35
    scene.world = world
    light = bpy.data.lights.new('Diagnostic soft sunlight', 'AREA')
    light.energy = 180
    light.shape = 'DISK'
    light.size = 3
    obj = bpy.data.objects.new('Diagnostic soft sunlight', light)
    scene.collection.objects.link(obj)
    obj.location = (1,-2,3)
    obj.rotation_euler = (Vector((1,0,0))-obj.location).to_track_quat('-Z','Y').to_euler()
    camera = bpy.data.cameras.new('Diagnostic camera')
    obj = bpy.data.objects.new('Diagnostic camera', camera)
    scene.collection.objects.link(obj)
    obj.location = (1.1,-3.4,1.4)
    obj.rotation_euler = (Vector((1.1,0,.12))-obj.location).to_track_quat('-Z','Y').to_euler()
    camera.type = 'ORTHO'
    camera.ortho_scale = 2.8
    scene.camera = obj
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.cycles.samples = 48
    scene.cycles.use_denoising = True
    scene.render.threads_mode = 'FIXED'
    scene.render.threads = 4
    scene.render.resolution_x = 1800
    scene.render.resolution_y = 650
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'PNG'
    scene.view_settings.view_transform = 'AgX'
    scene.view_settings.exposure = 0
    out = ROOT/'gates/groundcover-source/contact-sheet.png'
    assert not out.exists()
    scene.render.filepath = str(out)
    bpy.ops.render.render(write_still=True)
    assert out.is_file() and hashlib.sha256(source.read_bytes()).hexdigest() == pinned
    # Discard diagnostic actors and restore the saved source after rendering.
    bpy.ops.wm.open_mainfile(filepath=str(source), use_scripts=False, load_ui=False)
    return {'result': 'CPU_SOURCE_PREVIEW', 'file': str(out), 'source_unchanged': True, 'Unreal_or_VR_acceptance': False}
