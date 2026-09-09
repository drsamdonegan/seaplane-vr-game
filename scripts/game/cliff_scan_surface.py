"""Blender MCP: project a licensed scan's front surface for connected wall replacement.

This produces source maps, not an overlay mesh. Only the frontmost scanned surface
is sampled, excluding the closed scan's stretched undersides and back faces.
"""
from pathlib import Path
import hashlib, json
import bpy
import numpy as np
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'artifacts/environment/cliff-scan-surface-v2'


def main():
    profile = json.loads((ROOT/'scripts/game/cliff_structure.json').read_text())['revision7_profile']
    source = ROOT/profile['source']
    assert not OUT.exists(), 'Preserve source evidence'
    pin = hashlib.sha256(source.read_bytes()).hexdigest()
    bpy.ops.wm.open_mainfile(filepath=str(source), use_scripts=False, load_ui=False)
    assert not bpy.data.is_dirty
    scans = [o for o in bpy.data.objects if o.name.startswith('coastal_cliff_02_LOD')]
    assert len(scans) == 4
    original = next(o for o in scans if o.name.endswith('LOD0'))
    mat = original.data.materials[0]
    graph = mat.node_tree
    output = next(n for n in graph.nodes if n.type == 'OUTPUT_MATERIAL')
    bsdf = output.inputs['Surface'].links[0].from_node
    colour = bsdf.inputs['Base Color'].links[0].from_socket
    assert colour.node.type == 'TEX_IMAGE'
    normal = bsdf.inputs['Normal'].links[0].from_socket
    for o in bpy.context.scene.objects: o.hide_render = o != original
    s = bpy.context.scene
    camera = bpy.data.objects.new('SurfaceOrthographic', bpy.data.cameras.new('SurfaceOrthographic'))
    s.collection.objects.link(camera); s.camera = camera
    xmin,xmax,zmin,zmax = profile['atlas_bounds_xz']
    camera.location = ((xmin+xmax)/2, -50, (zmin+zmax)/2)
    camera.rotation_euler = (Vector(((xmin+xmax)/2,0,(zmin+zmax)/2))-camera.location).to_track_quat('-Z','Y').to_euler()
    camera.data.type = 'ORTHO'; camera.data.ortho_scale = xmax-xmin
    s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = 4
    s.cycles.use_denoising = False
    s.render.threads_mode = 'FIXED'; s.render.threads = 8
    s.render.resolution_x,s.render.resolution_y = profile['atlas_resolution']
    s.render.resolution_percentage=100; s.render.film_transparent=True
    s.view_settings.view_transform='Standard'; s.view_settings.look='None'
    s.view_settings.exposure=0; s.view_settings.gamma=1
    emission=graph.nodes.new('ShaderNodeEmission'); emission.inputs['Strength'].default_value=1
    graph.links.new(emission.outputs[0],output.inputs['Surface'])
    OUT.mkdir(parents=True)
    def render(name,socket,exr=False):
        graph.links.new(socket,emission.inputs['Color'])
        s.render.image_settings.file_format='OPEN_EXR' if exr else 'PNG'
        s.render.image_settings.color_mode='RGBA';s.render.image_settings.color_depth='32' if exr else '8'
        s.render.filepath=str(OUT/name);bpy.ops.render.render(write_still=True)
    render('BaseColor.png',colour)
    geom=graph.nodes.new('ShaderNodeNewGeometry');sep=graph.nodes.new('ShaderNodeSeparateXYZ')
    graph.links.new(geom.outputs['Position'],sep.inputs[0])
    scale=graph.nodes.new('ShaderNodeMath');scale.operation='MULTIPLY_ADD'
    scale.inputs[1].default_value=.1;scale.inputs[2].default_value=.5
    graph.links.new(sep.outputs['Y'],scale.inputs[0]);render('SurfaceY.exr',scale.outputs[0],True)
    img=bpy.data.images.load(str(OUT/'SurfaceY.exr'),check_existing=False)
    pixels=np.asarray(img.pixels[:],dtype=np.float32).reshape(img.size[1],img.size[0],4)
    valid=pixels[:,:,3]>.999
    assert valid.mean()>.985, ('Insufficient front surface coverage',float(valid.mean()))
    # Retain linear measured metres, not a colour-transformed height PNG.
    np.savez_compressed(OUT/'surface.npz',y=(pixels[:,:,0]-.5)*10,valid=valid,
                        bounds=np.asarray(profile['atlas_bounds_xz']))
    # Archive the material's normal response in the orthographic tangent basis.
    nsep=graph.nodes.new('ShaderNodeSeparateXYZ');graph.links.new(normal,nsep.inputs[0])
    neg=graph.nodes.new('ShaderNodeMath');neg.operation='MULTIPLY';neg.inputs[1].default_value=-1
    graph.links.new(nsep.outputs['Y'],neg.inputs[0])
    combine=graph.nodes.new('ShaderNodeCombineXYZ')
    graph.links.new(nsep.outputs['X'],combine.inputs['X']);graph.links.new(nsep.outputs['Z'],combine.inputs['Y']);graph.links.new(neg.outputs[0],combine.inputs['Z'])
    mul=graph.nodes.new('ShaderNodeVectorMath');mul.operation='SCALE';mul.inputs['Scale'].default_value=.5
    graph.links.new(combine.outputs[0],mul.inputs[0])
    add=graph.nodes.new('ShaderNodeVectorMath');add.operation='ADD';add.inputs[1].default_value=(.5,.5,.5)
    graph.links.new(mul.outputs[0],add.inputs[0])
    # EXR is deliberately linear; later conversion must not apply sRGB to normals.
    render('NormalLinear.exr',add.outputs[0],True)
    graph.links.new(bsdf.outputs[0],output.inputs['Surface'])
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'CliffScanSurface.blend'))
    assert hashlib.sha256(source.read_bytes()).hexdigest()==pin
    result=dict(source=str(source.relative_to(ROOT)),source_sha256=pin,profile=profile,
                coverage=float(valid.mean()),source_changed=False,native_changed=False,
                license='CC0',author='Rob Tuytel',source_url='https://polyhaven.com/a/coastal_cliff_02',
                purpose='Measured front surface for structural cycle7; not a new full-scan overlay trial.',
                files={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in OUT.iterdir() if p.is_file()})
    (OUT/'manifest.json').write_text(json.dumps(result,indent=2)+'\n')
    return result
