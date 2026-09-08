"""Blender MCP review of a measured, unmodified coastal gravel source material."""
from pathlib import Path
import hashlib,json,math
import bpy,numpy as np
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[2]

def main():
    assert not bpy.data.filepath and not bpy.data.is_dirty and set(bpy.data.objects.keys())=={'Camera','Cube','Light'}
    source=ROOT/'artifacts/environment/beach-detail-source'
    provenance=json.loads((source/'provenance.json').read_text())
    out=ROOT/'artifacts/environment/beach-detail-v1';assert not out.exists();out.mkdir(parents=True)
    images={};facts={}
    for name,row in provenance['files'].items():
        path=source/name;assert hashlib.sha256(path.read_bytes()).hexdigest()==row['sha256']
        img=bpy.data.images.load(str(path),check_existing=False);img.colorspace_settings.name='sRGB' if row['role']=='Diffuse' else 'Non-Color'
        assert tuple(img.size)==(4096,4096)
        images[row['role']]=img;facts[row['role']]=dict(size=list(img.size),colour_space=img.colorspace_settings.name,sha256=row['sha256'])
        if row['role']=='Diffuse':
            raw=np.empty(len(img.pixels),dtype=np.float32);img.pixels.foreach_get(raw)
            rgb=raw.reshape(-1,4)[::16,:3];linear=np.where(rgb<=.04045,rgb/12.92,((rgb+.055)/1.055)**2.4)
            facts['diffuse_linear_median']=np.median(linear,axis=0).tolist()
    for ob in list(bpy.data.objects):bpy.data.objects.remove(ob,do_unlink=True)
    scene=bpy.context.scene;scene.unit_settings.system='METRIC';scene.unit_settings.scale_length=1
    bpy.ops.mesh.primitive_plane_add(size=9)
    plane=bpy.context.object;plane.name='Coastal_gravel_9m_three_3m_tiles'
    for uv in plane.data.uv_layers.active.data:uv.uv*=3
    mat=bpy.data.materials.new('Coast_Sand_03_Source');mat.use_nodes=True;plane.data.materials.append(mat)
    nodes=mat.node_tree.nodes;links=mat.node_tree.links;bs=nodes.get('Principled BSDF');samples={}
    for role,img in images.items():
        node=nodes.new('ShaderNodeTexImage');node.image=img;samples[role]=node
    links.new(samples['Diffuse'].outputs['Color'],bs.inputs['Base Color'])
    sep=nodes.new('ShaderNodeSeparateColor');links.new(samples['arm'].outputs['Color'],sep.inputs['Color']);links.new(sep.outputs['Green'],bs.inputs['Roughness'])
    # Publisher DirectX green is flipped exactly once for Blender's OpenGL normal.
    split=nodes.new('ShaderNodeSeparateXYZ');links.new(samples['nor_dx'].outputs['Color'],split.inputs[0])
    flip=nodes.new('ShaderNodeMath');flip.operation='SUBTRACT';flip.inputs[0].default_value=1;links.new(split.outputs['Y'],flip.inputs[1])
    combine=nodes.new('ShaderNodeCombineXYZ');links.new(split.outputs['X'],combine.inputs['X']);links.new(flip.outputs[0],combine.inputs['Y']);links.new(split.outputs['Z'],combine.inputs['Z'])
    normal=nodes.new('ShaderNodeNormalMap');normal.inputs['Strength'].default_value=.65;links.new(combine.outputs[0],normal.inputs['Color']);links.new(normal.outputs['Normal'],bs.inputs['Normal'])
    world=bpy.data.worlds.new('Source review sky');world.use_nodes=True;world.node_tree.nodes['Background'].inputs['Color'].default_value=(.65,.75,1,1);world.node_tree.nodes['Background'].inputs['Strength'].default_value=.3;scene.world=world
    light=bpy.data.lights.new('Sun','SUN');light.energy=3;light.angle=.08;ob=bpy.data.objects.new('Sun',light);scene.collection.objects.link(ob);ob.rotation_euler=(.45,-.55,-.35)
    camera=bpy.data.cameras.new('Camera');ob=bpy.data.objects.new('Camera',camera);scene.collection.objects.link(ob);scene.camera=ob;camera.lens=35
    ob.location=(0,-3.8,1.6);ob.rotation_euler=(Vector((0,0,0))-ob.location).to_track_quat('-Z','Y').to_euler()
    scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=24;scene.cycles.use_denoising=True;scene.render.threads_mode='FIXED';scene.render.threads=12
    scene.render.resolution_x=1600;scene.render.resolution_y=900;scene.render.resolution_percentage=100
    scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - Medium High Contrast';scene.view_settings.exposure=0
    scene.render.image_settings.file_format='PNG';scene.render.filepath=str(ROOT/'gates/beach-detail/source/gravel-review.png')
    blend=out/'CoastalGravel.blend';bpy.ops.wm.save_as_mainfile(filepath=str(blend))
    bpy.ops.render.render(write_still=True)
    digest=hashlib.sha256(blend.read_bytes()).hexdigest();bpy.ops.wm.open_mainfile(filepath=str(blend),use_scripts=False,load_ui=False)
    assert not bpy.data.is_dirty and hashlib.sha256(blend.read_bytes()).hexdigest()==digest
    report=dict(result='COASTAL_GRAVEL_SOURCE_REVIEW',facts=facts,source_unmodified=True,saved_clean=True,files={blend.name:digest},native_acceptance=False)
    (out/'manifest.json').write_text(json.dumps(report,indent=2)+'\n');return report
