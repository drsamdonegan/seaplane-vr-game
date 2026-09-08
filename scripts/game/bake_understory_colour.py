"""Bake the inspected shrub colour and transmission inputs using its Blender nodes."""
from pathlib import Path
import hashlib, json
import bpy

ROOT = Path(__file__).resolve().parents[2]


def main():
    folder = ROOT / 'artifacts/environment/understory-v1'
    source = folder / 'Understory.blend'
    digest = hashlib.sha256(source.read_bytes()).hexdigest()
    out = folder / 'colour'
    assert not out.exists()
    out.mkdir()
    bpy.ops.wm.open_mainfile(filepath=str(source), use_scripts=False, load_ui=False)
    mat = bpy.data.materials['shrub_04'].copy()
    mat.name = 'Shrub colour export only'
    tree = mat.node_tree
    group = tree.nodes.get('shrub_04')
    assert group and group.node_tree
    group.node_tree = group.node_tree.copy()
    internal = group.node_tree
    output = next(n for n in internal.nodes if n.type == 'GROUP_OUTPUT')
    for name, node in [('BaseExport', 'Hue Saturation Value'), ('TransmissionExport', 'Hue Saturation Value.001')]:
        internal.interface.new_socket(name=name, in_out='OUTPUT', socket_type='NodeSocketColor')
        internal.links.new(internal.nodes[node].outputs['Color'], output.inputs[name])
    emission = tree.nodes.new('ShaderNodeEmission')
    tree.links.new(emission.outputs[0], tree.nodes.get('Material Output').inputs['Surface'])
    multiplication = tree.nodes.new('ShaderNodeVectorMath')
    multiplication.operation = 'SCALE'
    tree.links.new(group.outputs['TransmissionExport'], multiplication.inputs[0])
    # Original external Math is leaf-mask * 0.5, already connected to group transmission.
    tree.links.new(tree.nodes['Math'].outputs[0], multiplication.inputs['Scale'])
    bpy.ops.object.select_all(action='DESELECT')
    bpy.ops.mesh.primitive_plane_add(size=2)
    plane = bpy.context.object
    plane.data.materials.append(mat)
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.cycles.samples = 1
    scene.render.threads_mode = 'FIXED'
    scene.render.threads = 12
    scene.view_settings.view_transform = 'Standard'
    scene.view_settings.look = 'None'
    scene.view_settings.exposure = 0
    scene.view_settings.gamma = 1
    scene.render.dither_intensity = 0
    scene.render.image_settings.file_format = 'PNG'
    scene.render.image_settings.color_mode = 'RGB'
    scene.render.image_settings.color_depth = '8'
    rows = {}
    for role, socket in [('Base', group.outputs['BaseExport']), ('Subsurface', multiplication.outputs[0])]:
        tree.links.new(socket, emission.inputs['Color'])
        img = bpy.data.images.new('Shrub ' + role + ' linear bake', 2048, 2048, alpha=False, float_buffer=True)
        img.colorspace_settings.name = 'Linear Rec.709'
        node = tree.nodes.new('ShaderNodeTexImage')
        node.image = img
        tree.nodes.active = node
        bpy.ops.object.bake(type='EMIT', use_clear=True, margin=0)
        path = out / ('Shrub_' + role + '_sRGB8.png')
        # save_render applies the declared linear-to-sRGB Standard output transfer.
        img.save_render(str(path), scene=scene)
        reread = bpy.data.images.load(str(path), check_existing=False)
        assert list(reread.size) == [2048, 2048] and not reread.is_float and reread.depth == 24
        rows[role] = dict(file=path.relative_to(ROOT).as_posix(), sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                          size=list(reread.size), depth=reread.depth, encoding='8bit sRGB', baked_socket=socket.name)
        tree.nodes.remove(node)
    bpy.ops.wm.open_mainfile(filepath=str(source), use_scripts=False, load_ui=False)
    assert not bpy.data.is_dirty and hashlib.sha256(source.read_bytes()).hexdigest() == digest
    result = dict(result='SOURCE_COLOUR_BAKED', textures=rows, source_unchanged=True,
                  scope='Shrub source HSV and leaf-mask transmission inputs; Unreal foliage lighting remains a native visual review.')
    (out / 'manifest.json').write_text(json.dumps(result, indent=2) + '\n')
    return result
