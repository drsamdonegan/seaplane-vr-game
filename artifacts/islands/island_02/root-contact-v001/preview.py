from pathlib import Path
import bpy,json,math,time,hashlib
from mathutils import Vector
H=Path(__file__).parent

def run():
    q=json.loads((H/'preview-request.json').read_text());i=q['id'];phase=q['phase'];row=next(r for r in json.loads((H.with_name('cliff-cage-v068')/'footprint-review.json').read_text())['rows'] if r['id']==i);pilot=next(r for r in json.loads((H/'pilot-review.json').read_text())['plants'] if r['id']==i)
    o=bpy.data.objects[row['name']];candidate=o.data;scene=bpy.context.scene;view=bpy.context.view_layer;oldworld=scene.world;oldcamera=scene.camera;override=view.material_override;hidden={x.name:x.hide_render for x in bpy.data.objects};created=[];data=[];started=time.monotonic()
    render={k:getattr(scene.render,k) for k in ['engine','threads_mode','threads','resolution_x','resolution_y','resolution_percentage','filepath']};oldtransform=scene.view_settings.view_transform
    try:
        if phase=='before':o.data=bpy.data.meshes[pilot['source_mesh']]
        else:assert phase=='after'
        for x in bpy.data.objects:
            if x.name.startswith('Island02_Tree_'):x.hide_render=x!=o
        scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=20;scene.cycles.use_denoising=True;scene.render.threads_mode='FIXED';scene.render.threads=8;scene.render.resolution_x=1120;scene.render.resolution_y=788;scene.render.resolution_percentage=100;scene.view_settings.view_transform='AgX'
        mat=bpy.data.materials.new('RootContactClay');mat.use_nodes=True;bs=mat.node_tree.nodes['Principled BSDF'];bs.inputs['Base Color'].default_value=(.42,.4,.36,1);bs.inputs['Roughness'].default_value=.9;view.material_override=mat
        world=bpy.data.worlds.new('RootContactWorld');world.use_nodes=True;world.node_tree.nodes['Background'].inputs['Color'].default_value=(.45,.5,.6,1);world.node_tree.nodes['Background'].inputs['Strength'].default_value=.65;scene.world=world
        light=bpy.data.lights.new('RootContactSun','SUN');light.energy=3;light.angle=math.radians(3);sun=bpy.data.objects.new(light.name,light);scene.collection.objects.link(sun);sun.rotation_euler=Vector((35,-55,-85)).to_track_quat('-Z','Y').to_euler();created.append(sun);data.append(light)
        camera_data=bpy.data.cameras.new('RootContactCamera');camera=bpy.data.objects.new(camera_data.name,camera_data);scene.collection.objects.link(camera);scene.camera=camera;camera_data.clip_end=3000;camera_data.lens=38;created.append(camera);data.append(camera_data)
        p=Vector(row['location_blender_m']);out=Vector(row['worst_point_blender_m'])-p;out.z=0;out.normalize();eye=p+out*7+Vector((0,0,2));aim=p+Vector((0,0,-.2));camera.location=eye;camera.rotation_euler=(aim-eye).to_track_quat('-Z','Y').to_euler()
        tag=q.get('tag',phase);path=H/f'{tag}-{i:04}.png';assert not path.exists();scene.render.filepath=str(path);bpy.ops.render.render(write_still=True)
        result=dict(path=path.name,id=i,phase=phase,camera=list(eye),aim=list(aim),sha256=hashlib.sha256(path.read_bytes()).hexdigest(),elapsed=time.monotonic()-started,scope='Blender source diagnostic; no native acceptance')
    finally:
        o.data=candidate;scene.world=oldworld;scene.camera=oldcamera;view.material_override=override
        for name,value in hidden.items():bpy.data.objects[name].hide_render=value
        for x in created:bpy.data.objects.remove(x,do_unlink=True)
        for x in data:
            if isinstance(x,bpy.types.Light):bpy.data.lights.remove(x)
            else:bpy.data.cameras.remove(x)
        bpy.data.worlds.remove(world);bpy.data.materials.remove(mat)
        for k,v in render.items():setattr(scene.render,k,v)
        scene.view_settings.view_transform=oldtransform
    (H/f'{tag}-{i:04}.json').write_text(json.dumps(result,indent=2)+'\n');return result
