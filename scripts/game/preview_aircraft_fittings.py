"""Blender MCP: disposable CPU review; reopen saved source after rendering."""
from pathlib import Path
import bpy,json,hashlib
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[2]

def main():
    p=json.loads((ROOT/'scripts/game/aircraft_fittings.json').read_text());out=ROOT/'gates/aircraft-fittings/source-1';source=ROOT/p['source_directory']/'S21_Fittings.blend'
    assert p['stage']=='BAKED' and not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==source.resolve()
    original=hashlib.sha256(source.read_bytes()).hexdigest();scene=bpy.context.scene
    for obj in scene.objects:obj.hide_render=not(obj.name.startswith('SM_S21_Fittings_') or obj.name.startswith('SM_S21_Exterior_'))
    world=bpy.data.worlds.new('ReviewWorld');world.use_nodes=True;world.node_tree.nodes['Background'].inputs[0].default_value=(.35,.4,.5,1);world.node_tree.nodes['Background'].inputs[1].default_value=.7;scene.world=world
    light=bpy.data.lights.new('ReviewSun','SUN');light.energy=3;light.angle=.3;o=bpy.data.objects.new('ReviewSun',light);scene.collection.objects.link(o);o.rotation_euler=(.5,-.5,-.6)
    cam=bpy.data.cameras.new('ReviewCamera');o=bpy.data.objects.new('ReviewCamera',cam);scene.collection.objects.link(o);scene.camera=o;cam.clip_start=.1;cam.clip_end=10000
    scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=24;scene.cycles.use_denoising=True;scene.render.threads_mode='FIXED';scene.render.threads=12;scene.render.resolution_x=1200;scene.render.resolution_y=800;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='PNG';scene.view_settings.view_transform='AgX'
    rows=[]
    for name,position,target,scale in [('assembly',(700,-1000,550),(0,0,90),1280),('hardware',(370,-390,290),(65,0,135),520)]:
        cam.type='ORTHO';cam.ortho_scale=scale;o.location=position;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();file=out/(name+'.png');assert not file.exists();scene.render.filepath=str(file);bpy.ops.render.render(write_still=True);rows.append(str(file))
    bpy.ops.wm.open_mainfile(filepath=str(source),use_scripts=False,load_ui=False)
    assert not bpy.data.is_dirty and hashlib.sha256(source.read_bytes()).hexdigest()==original
    return dict(result='FITTINGS_CPU_REVIEW_RENDERED',images=rows,source_reopened_clean=True)
