"""Matched temporary clay renders; supporting geometry evidence, not Unreal acceptance."""
from pathlib import Path
import bpy,json,math,hashlib
from mathutils import Vector
H=Path(__file__).parent;R=Path('C:/Users/User/Desktop/seaplane-vr-game')

def run(state='after',view='detail'):
    assert state in ('before','after') and view in ('detail','wide','focus','lagoon')
    q=json.loads((H/'config.json').read_text());candidate=H/q['candidate'];target=H/(state+'-'+view+'-clay.png')
    assert Path(bpy.data.filepath).resolve()==candidate.resolve() and not bpy.data.is_dirty and not target.exists()
    sha=hashlib.sha256(candidate.read_bytes()).hexdigest()
    try:
        if state=='before':bpy.ops.wm.open_mainfile(filepath=str(R/q['art_comparison_source']),use_scripts=False,load_ui=False)
        scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=24;scene.cycles.use_denoising=True
        scene.render.threads_mode='FIXED';scene.render.threads=8;scene.render.resolution_x=1120;scene.render.resolution_y=788;scene.render.resolution_percentage=100;scene.view_settings.view_transform='AgX'
        for o in bpy.data.objects:
            if o.name.startswith('Island02_Tree_'):o.hide_render=True
        mat=bpy.data.materials.new('CageReviewNeutral');mat.use_nodes=True;bs=mat.node_tree.nodes['Principled BSDF'];bs.inputs['Base Color'].default_value=(.42,.40,.36,1);bs.inputs['Roughness'].default_value=.9;bpy.context.view_layer.material_override=mat
        world=bpy.data.worlds.new('CageReviewWorld');world.use_nodes=True;world.node_tree.nodes['Background'].inputs['Color'].default_value=(.45,.5,.6,1);world.node_tree.nodes['Background'].inputs['Strength'].default_value=.5;scene.world=world
        light=bpy.data.lights.new('CageReviewSun','SUN');light.energy=3;light.angle=math.radians(3);sun=bpy.data.objects.new(light.name,light);scene.collection.objects.link(sun);sun.rotation_euler=Vector((35,-55,-85)).to_track_quat('-Z','Y').to_euler()
        data=bpy.data.cameras.new('CageReviewCamera');camera=bpy.data.objects.new(data.name,data);scene.collection.objects.link(camera);scene.camera=camera;data.lens=40;data.clip_end=3000
        pos,aim=((30,-174,10),(55,-189,21)) if view=='detail' else ((0,-160,9),(49,-194,19))
        if view=='lagoon':pos,aim=(0,-113,3.2),(0,-232,27);data.lens=24
        if view=='focus':
            focus=json.loads((H.with_name('cliff-shading-study-v001')/'flat.json').read_text())['camera'];pos,aim=focus['position'],focus['aim'];data.lens=focus['lens']
        camera.location=pos;camera.rotation_euler=(Vector(aim)-camera.location).to_track_quat('-Z','Y').to_euler();scene.render.filepath=str(target);bpy.ops.render.render(write_still=True)
    finally:bpy.ops.wm.open_mainfile(filepath=str(candidate),use_scripts=False,load_ui=False)
    assert not bpy.data.is_dirty and hashlib.sha256(candidate.read_bytes()).hexdigest()==sha
    r=dict(result='CONNECTED_CAGE_SOURCE_CLAY_COMPARISON',state=state,view=view,image=str(target),plants_hidden_for_geometry_review=True,source_reopened_clean=True,source_sha256=sha,comparison_parent=q['art_comparison_source'],native_acceptance=False)
    (H/(state+'-'+view+'-clay.json')).write_text(json.dumps(r,indent=2)+'\n');return r
