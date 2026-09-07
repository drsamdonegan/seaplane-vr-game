"""Matched Blender CPU view of old and clustered distant pine geometry."""
from pathlib import Path
import hashlib,json,math,os,time
import bpy
from mathutils import Vector

ROOT=Path(__file__).resolve().parents[2]
WORK=ROOT/json.loads((ROOT/'scripts/game/pine_cluster_source.json').read_text())['work_directory']


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def tint_material(material,cluster):
    mat=material.copy();n,l=mat.node_tree.nodes,mat.node_tree.links
    node=n['Cluster_base' if cluster else 'Image Texture.001']
    old=list(node.outputs['Color'].links)
    tint=n.new('ShaderNodeVectorMath');tint.operation='MULTIPLY'
    tint.inputs[1].default_value=(.55,.78,.48);l.new(node.outputs['Color'],tint.inputs[0])
    for link in old:l.new(tint.outputs[0],link.to_socket)
    if not cluster:
        clip=n.new('ShaderNodeMath');clip.operation='GREATER_THAN';clip.inputs[1].default_value=.33
        l.new(n['Image Texture.004'].outputs['Color'],clip.inputs[0]);l.new(clip.outputs[0],n['Mix Shader.001'].inputs[0])
    return mat


def main(which,view,review_directory='review'):
    assert which in ['reference','old2','old3','cluster2','cluster3'] and view in ['front','distant','aerial']
    assert review_directory in ['review','review-exported']
    out=WORK/review_directory;out.mkdir(exist_ok=True)
    image=out/(which+'-'+view+'.png');receipt=image.with_suffix('.json')
    assert not image.exists() and not receipt.exists()
    p=json.loads((ROOT/'scripts/game/pine_cluster_source.json').read_text())
    cluster=which.startswith('cluster')
    source=ROOT/(p['candidate_directory']+'/PineClusterSource.blend' if cluster else p['source_blend'])
    digest=sha(source)
    # Dedicated source workspace only; earlier review settings are discarded.
    bpy.ops.wm.open_mainfile(filepath=str(source),use_scripts=False,load_ui=False)
    name=('SM_PineCluster_B_LOD'+which[-1]) if cluster else ('SM_PineMaterial_B'+('_LOD'+which[-1] if which!='reference' else ''))
    result=dict(which=which,view=view,pid=os.getpid(),source_sha256=digest,
        scope='Blender source comparison, matched tint/alpha threshold. Not Unreal mip filtering, BSDF parity or GPU acceptance.',rendered=False)
    try:
        scene=bpy.context.scene
        for obj in bpy.data.objects:obj.hide_render=True
        src=bpy.data.objects[name];tree=src.copy();tree.data=src.data.copy();scene.collection.objects.link(tree)
        tree.hide_render=False;tree.hide_viewport=False;tree.hide_set(False);tree.parent=None
        tree.location=(0,0,0);tree.rotation_euler=(0,0,0);tree.scale=(1,1,1)
        tree.data.materials[4 if cluster else 2]=tint_material(tree.data.materials[4 if cluster else 2],cluster)
        bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.015))
        floor=bpy.context.object;mat=bpy.data.materials.new('Comparison neutral floor');mat.use_nodes=True
        mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.18,.18,.18,1)
        mat.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.9;floor.data.materials.append(mat)
        world=bpy.data.worlds.new('Comparison sky');world.use_nodes=True
        world.node_tree.nodes['Background'].inputs['Color'].default_value=(.65,.75,1,1)
        world.node_tree.nodes['Background'].inputs['Strength'].default_value=.35;scene.world=world
        light=bpy.data.lights.new('Comparison sun','SUN');light.energy=3;light.angle=math.radians(.526)
        sun=bpy.data.objects.new('Comparison sun',light);scene.collection.objects.link(sun)
        sun.rotation_euler=Vector((2,3,-5)).to_track_quat('-Z','Y').to_euler()
        camera_data=bpy.data.cameras.new('Comparison camera');camera=bpy.data.objects.new('Comparison camera',camera_data);scene.collection.objects.link(camera)
        camera.location=(8,-11,5) if view!='aerial' else (7,-8,12)
        target=Vector((0,0,2.5));camera.rotation_euler=(target-camera.location).to_track_quat('-Z','Y').to_euler()
        camera_data.type='ORTHO';camera_data.ortho_scale=28 if view=='distant' else 7;scene.camera=camera
        scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=32;scene.cycles.seed=120913;scene.cycles.use_denoising=False
        scene.cycles.transparent_max_bounces=64;scene.cycles.max_bounces=8
        scene.cycles.diffuse_bounces=4;scene.cycles.glossy_bounces=4;scene.cycles.transmission_bounces=8
        scene.render.threads_mode='FIXED';scene.render.threads=6;scene.render.resolution_x=scene.render.resolution_y=896;scene.render.resolution_percentage=100
        scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGBA';scene.render.film_transparent=False
        scene.view_settings.view_transform='AgX';scene.view_settings.look='None';scene.view_settings.exposure=0;scene.view_settings.gamma=1
        if hasattr(scene,'use_nodes'):scene.use_nodes=False
        scene.render.filepath=str(image)
        result['render']=dict(resolution=[896,896],engine='CYCLES',device='CPU',samples=32,seed=120913,denoising=False,
            camera_location=list(camera.location),target=list(target),ortho_scale=camera_data.ortho_scale,
            sun_direction=[2,3,-5],sun_energy=3,world_strength=.35,tint=[.55,.78,.48],alpha_clip=.33,
            view_transform='AgX',look='None',exposure=0,gamma=1,transparent_bounces=64)
        receipt.write_text(json.dumps(result,indent=2))
        started=time.monotonic();bpy.ops.render.render(write_still=True)
        result.update(rendered=True,image_sha256=sha(image),seconds=time.monotonic()-started)
    finally:
        bpy.ops.wm.open_mainfile(filepath=str(source),use_scripts=False,load_ui=False)
        result.update(source_unchanged=sha(source)==digest,dirty_after=bpy.data.is_dirty)
        receipt.write_text(json.dumps(result,indent=2))
    assert result['rendered'] and result['source_unchanged'] and not result['dirty_after']
    return dict(result='PINE_CLUSTER_CPU_REVIEW',image=str(image),seconds=result['seconds'])
