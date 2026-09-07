"""Blender MCP: revise the source study's repetition, staining and ledge relief."""
from pathlib import Path
import hashlib
import json
import os
import bpy
import numpy as np
from mathutils import Vector, noise

ROOT = Path(__file__).resolve().parents[2]


def main():
    p = json.loads((ROOT / 'scripts/game/limestone_surface_refine.json').read_text())
    assert Path(bpy.data.filepath) == ROOT / p['source'] and not bpy.data.is_dirty
    out = ROOT / p['output']; assert not out.exists(); out.mkdir(parents=True)
    baseline = json.loads((ROOT / 'artifacts/environment/limestone-surface-v1/result.json').read_text())
    obj = bpy.data.objects['Limestone_Surface_Study']; mesh = obj.data
    xyz = np.empty((len(mesh.vertices), 3), dtype=np.float32); mesh.vertices.foreach_get('co', xyz.ravel())
    x, z = xyz[:, 0].astype(float), xyz[:, 2].astype(float)
    field = np.asarray([noise.noise_vector(Vector((float(a*.095), float(b*.13), 23.7)))[0] for a, b in zip(x, z)])
    second = np.asarray([noise.noise_vector(Vector((float(a*.21), float(b*.085), 31.2)))[1] for a, b in zip(x, z)])
    weight = np.clip(.5 + field*.85, .05, .95)
    phase = np.mod((z + p['bed_meander_m']*np.sin(x*.22) + .30*second) / p['bed_height_m'], 1)
    def smooth(t):
        t = np.clip(t, 0, 1); return t*t*(3-2*t)
    ledge = smooth(phase/.15) * (1-smooth((phase-.70)/.30))
    xyz[:, 1] = xyz[:, 1]*p['base_relief_scale'] - p['bed_relief_m']*(ledge-.5)*(0.8+.5*field)
    mesh.vertices.foreach_set('co', xyz.ravel()); mesh.update()
    ids = np.empty(len(mesh.loops), dtype=np.int32); mesh.loops.foreach_get('vertex_index', ids)
    uv_a = np.column_stack((x/p['texture_tile_m'] + field*.65, z/p['texture_tile_m'] + second*.45))
    uv_b = np.column_stack((-uv_a[:, 1]*p['second_texture_scale']+3.71, uv_a[:, 0]*p['second_texture_scale']+5.17))
    mesh.uv_layers['MetricRock'].data.foreach_set('uv', uv_a[ids].astype(np.float32).ravel())
    uv2 = mesh.uv_layers.new(name='SecondaryRock'); uv2.data.foreach_set('uv', uv_b[ids].astype(np.float32).ravel())
    colors = mesh.color_attributes['GeologyVariation']
    rgba = np.column_stack((weight, .9+field*.10, .9+second*.10, np.ones_like(weight)))
    colors.data.foreach_set('color', rgba.astype(np.float32).ravel())
    mat = mesh.materials[0]; nodes, links = mat.node_tree.nodes, mat.node_tree.links
    images = {n.image.name: n.image for n in nodes if n.bl_idname == 'ShaderNodeTexImage'}
    diffuse = next(im for name, im in images.items() if '_diff_' in name)
    normal_image = next(im for name, im in images.items() if '_nor_gl_' in name)
    rough_image = next(im for name, im in images.items() if '_rough_' in name)
    nodes.clear()
    output = nodes.new('ShaderNodeOutputMaterial'); bsdf = nodes.new('ShaderNodeBsdfPrincipled')
    links.new(bsdf.outputs[0], output.inputs['Surface'])
    color = nodes.new('ShaderNodeVertexColor'); color.layer_name = colors.name
    separate = nodes.new('ShaderNodeSeparateColor'); links.new(color.outputs['Color'], separate.inputs['Color'])
    weight_socket = separate.outputs['Red']
    def image_node(im, uv_name):
        uv = nodes.new('ShaderNodeUVMap'); uv.uv_map = uv_name
        tex = nodes.new('ShaderNodeTexImage'); tex.image = im; links.new(uv.outputs[0], tex.inputs['Vector'])
        return tex
    def mix(a, b):
        node = nodes.new('ShaderNodeMixRGB'); links.new(weight_socket, node.inputs[0]); links.new(a, node.inputs[1]); links.new(b, node.inputs[2]); return node.outputs[0]
    tex_a, tex_b = image_node(diffuse, 'MetricRock'), image_node(diffuse, 'SecondaryRock')
    blend = mix(tex_a.outputs['Color'], tex_b.outputs['Color'])
    gray = nodes.new('ShaderNodeRGBToBW'); links.new(blend, gray.inputs[0])
    ramp = nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = .02; ramp.color_ramp.elements[0].color = p['dark_limestone_linear']
    ramp.color_ramp.elements[1].position = .35; ramp.color_ramp.elements[1].color = p['light_limestone_linear']
    links.new(gray.outputs[0], ramp.inputs[0]); links.new(ramp.outputs['Color'], bsdf.inputs['Base Color'])
    normals = []
    for uv in ['MetricRock', 'SecondaryRock']:
        tex = image_node(normal_image, uv); normal = nodes.new('ShaderNodeNormalMap')
        normal.uv_map = uv; normal.inputs['Strength'].default_value = p['normal_strength']
        links.new(tex.outputs['Color'], normal.inputs['Color']); normals.append(normal.outputs[0])
    normal_blend = mix(*normals); normalize = nodes.new('ShaderNodeVectorMath'); normalize.operation = 'NORMALIZE'
    links.new(normal_blend, normalize.inputs[0]); links.new(normalize.outputs[0], bsdf.inputs['Normal'])
    rough = image_node(rough_image, 'MetricRock'); links.new(rough.outputs['Color'], bsdf.inputs['Roughness'])
    bsdf.inputs['Specular IOR Level'].default_value = .25
    scene = bpy.context.scene
    for view in baseline['views']:
        scene.camera.location = view['eye']; scene.camera.rotation_euler = (Vector(view['target'])-scene.camera.location).to_track_quat('-Z','Y').to_euler()
        scene.render.resolution_x, scene.render.resolution_y = view['resolution']; scene.render.filepath = str(out/(view['name']+'.png'))
        bpy.ops.render.render(write_still=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(out/'LimestoneSurface.blend')); assert not bpy.data.is_dirty
    result = dict(result='SOURCE_SURFACE_REVISED', pid=os.getpid(), parameters=p,
                  vertices=len(mesh.vertices), triangles=len(mesh.polygons), views=baseline['views'],
                  native_scene_changed=False, files={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in out.iterdir() if f.is_file()})
    (out/'result.json').write_text(json.dumps(result,indent=2)+'\n'); return result
