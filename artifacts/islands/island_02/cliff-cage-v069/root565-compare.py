"""Matched source views and full vertical hit stacks at the largest changed base sample."""
from pathlib import Path
import bpy,numpy as np,json,hashlib,time,traceback,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent;S=H.with_name('cliff-cage-v067')/'DriftwoodCove_ContinuousStudy.blend'
def run():
    assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==S.resolve()
    assert not (H/'root565-review.json').exists();start=time.monotonic();r=dict(images=[],vertical_hits=[],source_saved=False,native_accepted=False)
    point=np.array([8.48781681060791,-251.79217529296875,36.3267707824707]);name='Island02_Tree_0565'
    try:
        for label,source,terrain in [('before67',S,'SM_Island02_Continuous67'),('after69',H/'DriftwoodCove_AngularStudy.blend','SM_Island02_Continuous69')]:
            bpy.ops.wm.open_mainfile(filepath=str(source),use_scripts=False,load_ui=False)
            bvh=BVHTree.FromObject(bpy.data.objects[terrain],bpy.context.evaluated_depsgraph_get());z=110;hits=[]
            for _ in range(32):
                hit,n,face,dist=bvh.ray_cast(Vector((point[0],point[1],z)),Vector((0,0,-1)),160)
                if hit is None:break
                hits.append(dict(z_m=float(hit.z),normal_z=float(n.z),face=int(face),gap_from_base_m=float(point[2]-hit.z)));z=hit.z-.0001
            r['vertical_hits'].append(dict(source=label,point_blender_m=point.tolist(),hits=hits));del bvh
            scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=24;scene.cycles.use_denoising=True;scene.render.threads_mode='FIXED';scene.render.threads=8;scene.render.resolution_x=1000;scene.render.resolution_y=800;scene.render.resolution_percentage=100;scene.view_settings.view_transform='AgX'
            for obj in bpy.data.objects:
                if obj.name.startswith('Island02_Tree_'):obj.hide_render=obj.name!=name
            mat=bpy.data.materials.new('Root565Clay');mat.use_nodes=True;bs=mat.node_tree.nodes['Principled BSDF'];bs.inputs['Base Color'].default_value=(.42,.4,.36,1);bs.inputs['Roughness'].default_value=.9;bpy.context.view_layer.material_override=mat
            world=bpy.data.worlds.new('Root565World');world.use_nodes=True;world.node_tree.nodes['Background'].inputs['Color'].default_value=(.45,.5,.6,1);world.node_tree.nodes['Background'].inputs['Strength'].default_value=.8;scene.world=world
            light=bpy.data.lights.new('Root565Sun','SUN');light.energy=3;light.angle=math.radians(3);sun=bpy.data.objects.new(light.name,light);scene.collection.objects.link(sun);sun.rotation_euler=Vector((35,-55,-85)).to_track_quat('-Z','Y').to_euler()
            data=bpy.data.cameras.new('Root565Camera');camera=bpy.data.objects.new(data.name,data);scene.collection.objects.link(camera);scene.camera=camera;data.clip_end=3000;data.lens=40
            camera.location=(2,-243.5,37.2);aim=Vector((7.4,-251,36.4));camera.rotation_euler=(aim-camera.location).to_track_quat('-Z','Y').to_euler()
            path=H/('root565-'+label+'.png');assert not path.exists();scene.render.filepath=str(path);bpy.ops.render.render(write_still=True)
            r['images'].append(dict(path=str(path),sha256=hashlib.sha256(path.read_bytes()).hexdigest(),camera=list(camera.location),aim=list(aim),lens=data.lens))
        r['result']='ROOT565_MATCHED_SOURCE_CLAYS_AND_VERTICAL_STACKS'
    except Exception:r.update(result='ROOT565_COMPARE_FAILED',error=traceback.format_exc());raise
    finally:
        bpy.ops.wm.open_mainfile(filepath=str(S),use_scripts=False,load_ui=False);assert not bpy.data.is_dirty;r.update(source67_restored_clean=True,elapsed=time.monotonic()-start);(H/'root565-review.json').write_text(json.dumps(r,indent=2)+'\n')
    return r
