from pathlib import Path
import bpy,json,runpy,math,time,hashlib
from mathutils import Vector
H=Path(__file__).parent;P=H.with_name('cliff-cage-v067');S=P/'DriftwoodCove_ContinuousStudy.blend'
def run():
    assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==S.resolve();start=time.monotonic();report=dict(images=[],source_saved=False)
    try:
        rows=json.loads((H/'footprint-review.json').read_text())['rows'];scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=20;scene.cycles.use_denoising=True;scene.render.threads_mode='FIXED';scene.render.threads=8;scene.render.resolution_x=1120;scene.render.resolution_y=788;scene.render.resolution_percentage=100;scene.view_settings.view_transform='AgX'
        mat=bpy.data.materials.new('Root68Clay');mat.use_nodes=True;bs=mat.node_tree.nodes['Principled BSDF'];bs.inputs['Base Color'].default_value=(.42,.4,.36,1);bs.inputs['Roughness'].default_value=.9;bpy.context.view_layer.material_override=mat
        world=bpy.data.worlds.new('Root68World');world.use_nodes=True;world.node_tree.nodes['Background'].inputs['Color'].default_value=(.45,.5,.6,1);world.node_tree.nodes['Background'].inputs['Strength'].default_value=.65;scene.world=world
        light=bpy.data.lights.new('Root68Sun','SUN');light.energy=3;light.angle=math.radians(3);sun=bpy.data.objects.new(light.name,light);scene.collection.objects.link(sun);sun.rotation_euler=Vector((35,-55,-85)).to_track_quat('-Z','Y').to_euler()
        data=bpy.data.cameras.new('Root68Camera');camera=bpy.data.objects.new(data.name,data);scene.collection.objects.link(camera);scene.camera=camera;data.clip_end=3000;data.lens=38
        for i in [329,194,131,638]:
            row=next(x for x in rows if x['id']==i);p=Vector(row['location_blender_m']);worst=Vector(row['worst_point_blender_m']);out=worst-p;out.z=0;out.normalize();eye=p+out*7+Vector((0,0,2));aim=p+Vector((0,0,-.2))
            for o in bpy.data.objects:
                if o.name.startswith('Island02_Tree_'):o.hide_render=o.name!=row['name']
            camera.location=eye;camera.rotation_euler=(aim-eye).to_track_quat('-Z','Y').to_euler();path=H/f'base-before-{i}.png';assert not path.exists();scene.render.filepath=str(path);bpy.ops.render.render(write_still=True);report['images'].append(dict(path=str(path),camera=list(eye),aim=list(aim),lens=38,sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
    finally:
        bpy.ops.wm.open_mainfile(filepath=str(S),use_scripts=False,load_ui=False);report.update(source67_restored_clean=not bpy.data.is_dirty,elapsed=time.monotonic()-start);(H/'footprint-preview-review.json').write_text(json.dumps(report,indent=2)+'\n')
    return report
