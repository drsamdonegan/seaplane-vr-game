"""Two actual source views of the rounded crest; restore parent after temporary cameras."""
from pathlib import Path
import bpy,json,math,hashlib,time
from mathutils import Vector
H=Path(__file__).parent
def run():
    q=json.loads((H/'config.json').read_text());S=H.parent/q['parent_source'];assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==S.resolve();result=dict(source_sha256=q['parent_sha256'],images=[],source_saved=False);start=time.monotonic()
    try:
        scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=16;scene.cycles.use_denoising=True;scene.render.threads_mode='FIXED';scene.render.threads=8;scene.render.resolution_x=1120;scene.render.resolution_y=788;scene.render.resolution_percentage=100;scene.view_settings.view_transform='AgX'
        for o in bpy.data.objects:
            if o.name.startswith('Island02_Tree_'):o.hide_render=True
        mat=bpy.data.materials.new('CrestClay');mat.use_nodes=True;bs=mat.node_tree.nodes['Principled BSDF'];bs.inputs['Base Color'].default_value=(.42,.4,.36,1);bs.inputs['Roughness'].default_value=.9;bpy.context.view_layer.material_override=mat
        world=bpy.data.worlds.new('CrestWorld');world.use_nodes=True;world.node_tree.nodes['Background'].inputs['Color'].default_value=(.45,.5,.6,1);world.node_tree.nodes['Background'].inputs['Strength'].default_value=.5;scene.world=world
        data=bpy.data.lights.new('CrestSun','SUN');data.energy=3;data.angle=math.radians(3);sun=bpy.data.objects.new(data.name,data);scene.collection.objects.link(sun);sun.rotation_euler=Vector((35,-55,-85)).to_track_quat('-Z','Y').to_euler()
        data=bpy.data.cameras.new('CrestCamera');cam=bpy.data.objects.new(data.name,data);scene.collection.objects.link(cam);scene.camera=cam;data.clip_end=3000
        for name,pos,aim,lens in [('front',(-40,-132,40),(-75,-130,44),35),('oblique',(-42,-105,72),(-74,-135,46),35)]:
            p=H/('parent-crest-'+name+'.png');assert not p.exists();cam.location=pos;cam.rotation_euler=(Vector(aim)-cam.location).to_track_quat('-Z','Y').to_euler();data.lens=lens;scene.render.filepath=str(p);bpy.ops.render.render(write_still=True);result['images'].append(dict(path=str(p),sha256=hashlib.sha256(p.read_bytes()).hexdigest(),camera=pos,target=aim,lens=lens))
        result['result']='ACTUAL_PARENT_CREST_VIEWS_RENDERED'
    finally:
        bpy.ops.wm.open_mainfile(filepath=str(S),use_scripts=False,load_ui=False);assert not bpy.data.is_dirty;result.update(parent9_restored_clean=True,elapsed=time.monotonic()-start);(H/'parent-crest-views.json').write_text(json.dumps(result,indent=2)+'\n')
    return result
