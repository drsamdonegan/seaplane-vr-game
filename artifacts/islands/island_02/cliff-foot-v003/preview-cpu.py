"""CPU geometry comparison with transient lighting and exact source reload."""
from pathlib import Path
import bpy,json,math
from mathutils import Vector
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game');OUT=Path(__file__).parent
def run(state='before',view='inner_wall'):
    assert state in ('before','after') and view in ('inner_wall','rock_detail','cliff_foot','local_foot')
    source=ROOT/'artifacts/islands/island_02/canopy-v021/DriftwoodCove_Canopy.blend' if state=='before' else OUT/'DriftwoodCove_CliffFoot.blend'
    assert Path(bpy.data.filepath).resolve()==source.resolve() and not bpy.data.is_dirty
    try:
        scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=16;scene.cycles.use_denoising=True;scene.render.threads_mode='FIXED';scene.render.threads=8
        scene.render.resolution_x=1280;scene.render.resolution_y=900;scene.render.resolution_percentage=100;scene.view_settings.view_transform='AgX'
        for o in bpy.data.objects:
            if o.name.startswith('Island02_Tree_'):o.hide_render=True
        mat=bpy.data.materials.new('REVIEW_Neutral');mat.use_nodes=True;bs=mat.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(.42,.40,.36,1);bs.inputs['Roughness'].default_value=.9;bpy.context.view_layer.material_override=mat
        world=bpy.data.worlds.new('REVIEW_World');world.use_nodes=True;world.node_tree.nodes.get('Background').inputs['Color'].default_value=(.45,.5,.6,1);world.node_tree.nodes.get('Background').inputs['Strength'].default_value=.5;scene.world=world
        light=bpy.data.lights.new('REVIEW_Sun','SUN');light.energy=3;light.angle=math.radians(3);sun=bpy.data.objects.new(light.name,light);scene.collection.objects.link(sun);sun.rotation_euler=Vector((-35,-55,-85)).to_track_quat('-Z','Y').to_euler()
        data=bpy.data.cameras.new('REVIEW_Camera');camera=bpy.data.objects.new(data.name,data);scene.collection.objects.link(camera);scene.camera=camera;data.lens=40;data.clip_end=3000
        bpy.ops.mesh.primitive_plane_add(size=2400,location=(0,0,0))
        defined=json.loads((ROOT/'scripts/game/new_island_art_views.json').read_text())['views'];defined['rock_detail']={'position':[-12,206,4],'target':[-15,244,24]}
        defined['cliff_foot']={'position':[-25,211,2],'target':[-12,244,7]};defined['local_foot']=json.loads((OUT/'config.json').read_text())['local_camera'];d=defined[view];camera.location=(d['position'][0],-d['position'][1],d['position'][2]);target=Vector((d['target'][0],-d['target'][1],d['target'][2]));camera.rotation_euler=(target-camera.location).to_track_quat('-Z','Y').to_euler();scene.render.filepath=str(OUT/(state+'-'+view+'-cpu.png'));bpy.ops.render.render(write_still=True);image=scene.render.filepath
    finally:bpy.ops.wm.open_mainfile(filepath=str(source),use_scripts=False,load_ui=False)
    return dict(result='CPU_GEOMETRY_COMPARISON',image=image,source=str(source),plants_hidden_for_geometry_review=True,source_reopened_clean=not bpy.data.is_dirty)
