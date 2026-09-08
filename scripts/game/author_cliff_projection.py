"""Blender MCP colour-projection comparison on unchanged production cliff meshes."""
from pathlib import Path
import hashlib,json
import bpy
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'artifacts/environment/cliff-projection-v1'
SOURCE=ROOT/'artifacts/environment/lagoon-reshape-v1/LagoonReshape.blend'
SOURCE_SHA='ce5d3d8bb1fade00d722bfd34b61cc5261be2aaea8084495796ee2fdf3f0423a'

def prepare():
    assert Path(bpy.data.filepath)==SOURCE and not bpy.data.is_dirty
    assert not OUT.exists();OUT.mkdir(parents=True)
    original_hash=hashlib.sha256(SOURCE.read_bytes()).hexdigest()
    assert original_hash==SOURCE_SHA
    targets=[o for o in bpy.data.objects if o.name.startswith('SM_NAV_InteriorCliff_') and '_LOD' not in o.name]
    assert len(targets)==5
    for o in list(bpy.data.objects):
        if o not in targets:bpy.data.objects.remove(o,do_unlink=True)
    texpath=ROOT/'textures/generated/T_Limestone_Reference_BaseColor_v2.png'
    img=bpy.data.images.load(str(texpath),check_existing=False);img.colorspace_settings.name='sRGB'
    for variant in ['TwoAxis','ThreeAxis']:
        m=bpy.data.materials.new('CliffProjection_'+variant);m.use_nodes=True
        n=m.node_tree.nodes;l=m.node_tree.links;bs=n.get('Principled BSDF');bs.inputs['Roughness'].default_value=.82
        geo=n.new('ShaderNodeNewGeometry');scale=n.new('ShaderNodeVectorMath');scale.operation='SCALE';scale.inputs['Scale'].default_value=.05259999888949096;l.new(geo.outputs['Position'],scale.inputs[0])
        if variant=='ThreeAxis':
            sample=n.new('ShaderNodeTexImage');sample.image=img;sample.projection='BOX';sample.projection_blend=.25;l.new(scale.outputs['Vector'],sample.inputs['Vector']);color=sample.outputs['Color']
        else:
            xyz=n.new('ShaderNodeSeparateXYZ');l.new(scale.outputs[0],xyz.inputs[0]);samples=[]
            for axis in ['X','Y']:
                uv=n.new('ShaderNodeCombineXYZ');l.new(xyz.outputs[axis],uv.inputs['X']);l.new(xyz.outputs['Z'],uv.inputs['Y'])
                s=n.new('ShaderNodeTexImage');s.image=img;l.new(uv.outputs[0],s.inputs['Vector']);samples.append(s)
            normal=n.new('ShaderNodeSeparateXYZ');l.new(geo.outputs['Normal'],normal.inputs[0]);ab=[]
            for axis in ['X','Y']:
                a=n.new('ShaderNodeMath');a.operation='ABSOLUTE';l.new(normal.outputs[axis],a.inputs[0]);ab.append(a)
            add=n.new('ShaderNodeMath');add.operation='ADD';l.new(ab[0].outputs[0],add.inputs[0]);l.new(ab[1].outputs[0],add.inputs[1])
            eps=n.new('ShaderNodeMath');eps.operation='ADD';eps.inputs[1].default_value=.001;l.new(add.outputs[0],eps.inputs[0])
            div=n.new('ShaderNodeMath');div.operation='DIVIDE';l.new(ab[0].outputs[0],div.inputs[0]);l.new(eps.outputs[0],div.inputs[1])
            mix=n.new('ShaderNodeMixRGB');l.new(div.outputs[0],mix.inputs[0]);l.new(samples[0].outputs['Color'],mix.inputs[1]);l.new(samples[1].outputs['Color'],mix.inputs[2]);color=mix.outputs[0]
        tint=n.new('ShaderNodeMixRGB');tint.blend_type='MULTIPLY';tint.inputs[0].default_value=1;tint.inputs[2].default_value=(1.16*.63,.63,.795*.63,1);l.new(color,tint.inputs[1]);l.new(tint.outputs[0],bs.inputs['Base Color'])
    scene=bpy.context.scene;scene.unit_settings.system='METRIC'
    world=bpy.data.worlds.new('ProjectionReviewSky');world.use_nodes=True;world.node_tree.nodes['Background'].inputs['Color'].default_value=(.65,.75,1,1);world.node_tree.nodes['Background'].inputs['Strength'].default_value=.4;scene.world=world
    light=bpy.data.lights.new('ReviewSun','SUN');light.energy=3;light.angle=.08;o=bpy.data.objects.new('ReviewSun',light);scene.collection.objects.link(o);o.rotation_euler=(.45,-.55,-.35)
    camera=bpy.data.cameras.new('ReviewCamera');o=bpy.data.objects.new('ReviewCamera',camera);scene.collection.objects.link(o);scene.camera=o;camera.lens=35;camera.clip_end=2000
    scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=16;scene.cycles.use_denoising=True;scene.render.threads_mode='FIXED';scene.render.threads=12
    scene.render.resolution_x=1280;scene.render.resolution_y=720;scene.render.resolution_percentage=100
    scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - Medium High Contrast'
    for o in targets:o.data.materials.clear();o.data.materials.append(bpy.data.materials['CliffProjection_ThreeAxis'])
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'CliffProjection.blend'))
    assert hashlib.sha256(SOURCE.read_bytes()).hexdigest()==original_hash
    report=dict(result='PREPARED',source_sha256=original_hash,texture_sha256=hashlib.sha256(texpath.read_bytes()).hexdigest(),targets=[o.name for o in targets],tile_m=1/.05259999888949096,geometry_unchanged=True,normal_maps_disabled_for_colour_isolation=True,unreal_parity=False,source_cycle=1,native_visual_cycles=0)
    (OUT/'manifest.json').write_text(json.dumps(report,indent=2)+'\n');return report

def render(variant,view):
    assert variant in ['TwoAxis','ThreeAxis'] and view in ['beach','ledge']
    scene=bpy.context.scene
    poses={'beach':((0,100,3),(110,235,20)),'ledge':((105,170,8),(160,215,24))}
    pos,target=poses[view];scene.camera.location=pos;scene.camera.rotation_euler=(Vector(target)-scene.camera.location).to_track_quat('-Z','Y').to_euler()
    for o in bpy.data.objects:
        if o.type=='MESH':o.data.materials[0]=bpy.data.materials['CliffProjection_'+variant]
    path=ROOT/'gates/cliff-projection/source'/f'{view}-{variant}.png';path.parent.mkdir(exist_ok=True,parents=True);assert not path.exists()
    scene.render.filepath=str(path);scene.render.image_settings.file_format='PNG';bpy.ops.render.render(write_still=True)
    return dict(result='RENDERED',variant=variant,view=view,path=str(path))
