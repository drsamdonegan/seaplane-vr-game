"""Matched temporary geometry views of the finite cliff-foot patch in the retained scene."""
from pathlib import Path
import bpy,json,math
from mathutils import Vector
OUT=Path(__file__).parent
def run(state='after',view='local'):
    assert state in ('before','after') and view in ('local','wide')
    source=OUT/'DriftwoodCove_CliffPatchContext.blend';target=OUT/(state+'-'+view+'-clay.png')
    assert Path(bpy.data.filepath).resolve()==source.resolve() and not bpy.data.is_dirty and not target.exists()
    try:
        scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=24;scene.cycles.use_denoising=True
        scene.render.threads_mode='FIXED';scene.render.threads=8
        scene.render.resolution_x=1280;scene.render.resolution_y=900;scene.render.resolution_percentage=100;scene.view_settings.view_transform='AgX'
        for o in bpy.data.objects:
            if o.name.startswith('Island02_Tree_'):o.hide_render=True
        bpy.data.objects['SM_Island02_CliffFootPatch_A'].hide_render=state=='before'
        mat=bpy.data.materials.new('ReviewNeutral');mat.use_nodes=True;bs=mat.node_tree.nodes['Principled BSDF']
        bs.inputs['Base Color'].default_value=(.42,.40,.36,1);bs.inputs['Roughness'].default_value=.9;bpy.context.view_layer.material_override=mat
        world=bpy.data.worlds.new('ReviewWorld');world.use_nodes=True;world.node_tree.nodes['Background'].inputs['Color'].default_value=(.45,.5,.6,1);world.node_tree.nodes['Background'].inputs['Strength'].default_value=.5;scene.world=world
        light=bpy.data.lights.new('ReviewSun','SUN');light.energy=3;light.angle=math.radians(3);sun=bpy.data.objects.new(light.name,light);scene.collection.objects.link(sun);sun.rotation_euler=Vector((-35,-55,-85)).to_track_quat('-Z','Y').to_euler()
        data=bpy.data.cameras.new('ReviewCamera');camera=bpy.data.objects.new(data.name,data);scene.collection.objects.link(camera);scene.camera=camera;data.lens=40;data.clip_end=3000
        bpy.ops.mesh.primitive_plane_add(size=2400,location=(0,0,0))
        pos,aim=((-20,-229,3),(-19,-241,3.9)) if view=='local' else ((-25,-211,2),(-12,-244,7))
        camera.location=pos;camera.rotation_euler=(Vector(aim)-camera.location).to_track_quat('-Z','Y').to_euler()
        scene.render.filepath=str(target);bpy.ops.render.render(write_still=True)
    finally:bpy.ops.wm.open_mainfile(filepath=str(source),use_scripts=False,load_ui=False)
    assert not bpy.data.is_dirty
    return dict(result='FINITE_PATCH_CONTEXT_COMPARISON',state=state,view=view,image=str(target),plants_hidden=True,source_reopened_clean=True)
