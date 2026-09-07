"""Blender MCP: coherent limestone surface study with scanned PBR detail."""
from pathlib import Path
import hashlib
import json
import math
import os
import bpy
import numpy as np
from mathutils import Vector, noise

ROOT = Path(__file__).resolve().parents[2]


def main():
    p = json.loads((ROOT / 'scripts/game/limestone_surface.json').read_text())
    assert p['stage'] == 'SOURCE_SAMPLE_DEFINED'
    assert Path(bpy.data.filepath) == ROOT / 'artifacts/environment/limestone-source-review/daylight/CoastalSourceReview.blend'
    assert not bpy.data.is_dirty
    out = ROOT / p['source_directory']
    assert not out.exists()
    out.mkdir(parents=True)
    textures = ROOT / p['texture_directory']
    provenance = json.loads((textures / 'provenance.json').read_text())
    for row in provenance['files'].values():
        assert hashlib.sha256((textures / row['file']).read_bytes()).hexdigest() == row['sha256']
    bpy.ops.wm.read_homefile(use_empty=True, use_factory_startup=True)
    images = {}
    for role, row in provenance['files'].items():
        im = bpy.data.images.load(str(textures / row['file']), check_existing=True)
        im.colorspace_settings.name = 'sRGB' if role == 'Diffuse' else 'Non-Color'
        images[role] = im
    width, height = p['width_m'], p['height_m']
    nx, nz = int(math.ceil(width / p['grid_step_m'])) + 1, int(math.ceil(height / p['grid_step_m'])) + 1
    xx, zz = np.meshgrid(np.linspace(-width / 2, width / 2, nx), np.linspace(0, height, nz))
    x, z = xx.ravel(), zz.ravel()
    def field(a, b, seed):
        return np.asarray([noise.noise_vector(Vector((float(i), float(j), seed)))[0] for i, j in zip(a, b)])
    broad = field(x * .065, z * .083, 4.7)
    medium = field(x * .24, z * .21, 12.3)
    warp = field(x * .13, z * .15, 6.2)
    u, v = x / p['texture_tile_m'] + warp * .13, z / p['texture_tile_m'] + broad * .12
    disp = images['Displacement']
    pixels = np.empty(len(disp.pixels), dtype=np.float32)
    disp.pixels.foreach_get(pixels)
    w, h = disp.size
    channel = pixels.reshape(h, w, 4)[:, :, 0]
    px, py = np.mod(u, 1) * w - .5, np.mod(v, 1) * h - .5
    ix, iy = np.floor(px).astype(int), np.floor(py).astype(int)
    fx, fy = px - ix, py - iy
    sample = ((1-fx)*(1-fy)*channel[iy % h, ix % w] + fx*(1-fy)*channel[iy % h, (ix+1) % w]
              + (1-fx)*fy*channel[(iy+1) % h, ix % w] + fx*fy*channel[(iy+1) % h, (ix+1) % w])
    # A continuous surface: beds meander through the larger masses instead of separate panels.
    bed = (z + .36*np.sin(x*.22) + .19*warp) / p['bed_height_m']
    joint = np.exp(-np.square(np.sin(np.pi*bed) / .17))
    fracture = np.zeros_like(x)
    for position, offset in [(-18, .2), (-13, 1.7), (-7.5, 3.8), (-1.7, 5.2), (5, 7.1), (11.4, 9.3), (18.2, 11.2)]:
        distance = x - position - .28*np.sin(z*.41 + offset) - .16*medium
        fracture = np.maximum(fracture, np.exp(-np.square(distance / .13)))
    relief = (p['macro_relief_m']*broad + p['medium_relief_m']*medium
              + p['texture_relief_m']*(sample-.5) - p['bed_joint_depth_m']*joint
              - p['fracture_depth_m']*fracture)
    xyz = np.column_stack((x, -relief, z)).astype(np.float32)
    ids = np.arange(nx*nz).reshape(nz, nx)
    a, b, c, d = ids[:-1, :-1].ravel(), ids[:-1, 1:].ravel(), ids[1:, 1:].ravel(), ids[1:, :-1].ravel()
    faces = np.concatenate((np.column_stack((a, b, c)), np.column_stack((a, c, d)))).astype(np.int32)
    mesh = bpy.data.meshes.new('Limestone_Continuous')
    mesh.from_pydata(xyz.tolist(), [], faces.tolist())
    mesh.update()
    obj = bpy.data.objects.new('Limestone_Surface_Study', mesh)
    bpy.context.scene.collection.objects.link(obj)
    for poly in mesh.polygons:
        poly.use_smooth = True
    uv = mesh.uv_layers.new(name='MetricRock')
    loop_ids = np.empty(len(mesh.loops), dtype=np.int32)
    mesh.loops.foreach_get('vertex_index', loop_ids)
    uv.data.foreach_set('uv', np.column_stack((u, v))[loop_ids].astype(np.float32).ravel())
    col = mesh.color_attributes.new(name='GeologyVariation', type='FLOAT_COLOR', domain='POINT')
    shade = np.clip(.90 + broad*.12 + medium*.06, .70, 1.1)
    col.data.foreach_set('color', np.column_stack((shade, shade, shade, np.ones_like(shade))).astype(np.float32).ravel())
    mat = bpy.data.materials.new('Limestone_Photographic')
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    bsdf = nodes.get('Principled BSDF')
    maps = {}
    for role in ['Diffuse', 'nor_gl', 'Rough']:
        tex = nodes.new('ShaderNodeTexImage'); tex.image = images[role]; maps[role] = tex
    hue = nodes.new('ShaderNodeHueSaturation')
    hue.inputs['Saturation'].default_value = p['base_color_saturation']
    links.new(maps['Diffuse'].outputs['Color'], hue.inputs['Color'])
    tint = nodes.new('ShaderNodeMixRGB'); tint.blend_type = 'MULTIPLY'; tint.inputs[0].default_value = 1
    tint.inputs[2].default_value = p['base_color_gain']
    links.new(hue.outputs['Color'], tint.inputs[1])
    color = nodes.new('ShaderNodeVertexColor'); color.layer_name = col.name
    mult = nodes.new('ShaderNodeMixRGB'); mult.blend_type = 'MULTIPLY'; mult.inputs[0].default_value = 1
    links.new(tint.outputs[0], mult.inputs[1]); links.new(color.outputs['Color'], mult.inputs[2])
    links.new(mult.outputs[0], bsdf.inputs['Base Color'])
    normal = nodes.new('ShaderNodeNormalMap'); normal.inputs['Strength'].default_value = .8
    links.new(maps['nor_gl'].outputs['Color'], normal.inputs['Color']); links.new(normal.outputs[0], bsdf.inputs['Normal'])
    links.new(maps['Rough'].outputs['Color'], bsdf.inputs['Roughness'])
    bsdf.inputs['Specular IOR Level'].default_value = .25
    mesh.materials.append(mat)
    scene = bpy.context.scene
    scene.unit_settings.system = 'METRIC'
    scene.unit_settings.scale_length = 1
    scene.render.engine = 'CYCLES'; scene.cycles.device = 'CPU'; scene.cycles.samples = p['render_samples']
    scene.cycles.use_denoising = True; scene.render.threads_mode = 'FIXED'; scene.render.threads = 12
    scene.view_settings.view_transform = 'AgX'; scene.view_settings.look = 'AgX - Medium High Contrast'
    scene.view_settings.exposure = 0
    world = bpy.data.worlds.new('Sample_Daylight'); world.use_nodes = True; scene.world = world
    world.node_tree.nodes['Background'].inputs['Color'].default_value = (.55, .7, 1, 1)
    world.node_tree.nodes['Background'].inputs['Strength'].default_value = .8
    light = bpy.data.lights.new('Sample_Sun', 'SUN'); light.energy = 3; light.angle = math.radians(3)
    sun = bpy.data.objects.new('Sample_Sun', light); scene.collection.objects.link(sun)
    sun.rotation_euler = Vector((35, 60, -45)).to_track_quat('-Z', 'Y').to_euler()
    cam = bpy.data.objects.new('Sample_Camera', bpy.data.cameras.new('Sample_Camera'))
    scene.collection.objects.link(cam); scene.camera = cam; cam.data.lens = 45
    scene.render.resolution_percentage = 100; scene.render.image_settings.file_format = 'PNG'
    views = [dict(name='surface-wide', eye=[16, -66, 18], target=[0, 0, 13], resolution=[1500, 1000]),
             dict(name='surface-close', eye=[-8, -13, 7], target=[-8, 0, 8], resolution=[1400, 1000])]
    for view in views:
        cam.location = view['eye']; cam.rotation_euler = (Vector(view['target']) - cam.location).to_track_quat('-Z', 'Y').to_euler()
        scene.render.resolution_x, scene.render.resolution_y = view['resolution']
        scene.render.filepath = str(out / (view['name'] + '.png')); bpy.ops.render.render(write_still=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(out / 'LimestoneSurface.blend'))
    assert not bpy.data.is_dirty
    result = dict(result='SOURCE_SURFACE_SAMPLE_SAVED', pid=os.getpid(), vertices=len(xyz), triangles=len(faces),
                  bounds_m=[xyz.min(0).tolist(), xyz.max(0).tolist()], parameters=p, views=views,
                  source_provenance=provenance, native_scene_changed=False,
                  files={f.name: hashlib.sha256(f.read_bytes()).hexdigest() for f in out.iterdir() if f.is_file()})
    (out / 'result.json').write_text(json.dumps(result, indent=2) + '\n')
    return result
