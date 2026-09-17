"""Actual reopened candidate terrain and root-contact clays, not reconstructed arrays."""
from pathlib import Path
import bpy,numpy as np,json,runpy,time,math,hashlib,traceback
from mathutils import Vector
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent;PARENT=H.with_name('cliff-cage-v063')/'DriftwoodCove_CliffCage.blend'
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(n,x):(H/n).write_text(json.dumps(x,indent=2)+'\n')
def run():
    assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==PARENT.resolve();assert not (H/'saved-preview-v2-review.json').exists();manifest=json.loads((H/'source-manifest.json').read_text());source=Path(manifest['source']);assert sha(source)==manifest['source_sha256'];start=time.monotonic();report=dict(source=str(source),source_sha256=sha(source),images=[],source_saved=False,native_accepted=False)
    try:
        bpy.ops.wm.open_mainfile(filepath=str(source),use_scripts=False,load_ui=False);assert not bpy.data.is_dirty and len(bpy.data.objects)==823
        G=runpy.run_path(str(H.with_name('massing-v035')/'author-qualified-source.py'));meshobj=bpy.data.objects['SM_Island02_Continuous67'];assert json.loads(json.dumps(G['signature'](meshobj)))==json.loads((H/'source-readback.json').read_text())['terrain_signature']
        scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=16;scene.cycles.use_denoising=True;scene.render.threads_mode='FIXED';scene.render.threads=8;scene.render.resolution_x=1120;scene.render.resolution_y=788;scene.render.resolution_percentage=100;scene.view_settings.view_transform='AgX'
        plants=[o for o in bpy.data.objects if o.name.startswith('Island02_Tree_')]
        for o in plants:o.hide_render=True
        mat=bpy.data.materials.new('Saved67Clay');mat.use_nodes=True;bs=mat.node_tree.nodes['Principled BSDF'];bs.inputs['Base Color'].default_value=(.42,.4,.36,1);bs.inputs['Roughness'].default_value=.9;bpy.context.view_layer.material_override=mat
        world=bpy.data.worlds.new('Saved67World');world.use_nodes=True;world.node_tree.nodes['Background'].inputs['Color'].default_value=(.45,.5,.6,1);world.node_tree.nodes['Background'].inputs['Strength'].default_value=.5;scene.world=world
        data=bpy.data.lights.new('Saved67Sun','SUN');data.energy=3;data.angle=math.radians(3);sun=bpy.data.objects.new(data.name,data);scene.collection.objects.link(sun);sun.rotation_euler=Vector((35,-55,-85)).to_track_quat('-Z','Y').to_euler()
        data=bpy.data.cameras.new('Saved67Camera');camera=bpy.data.objects.new(data.name,data);scene.collection.objects.link(camera);scene.camera=camera;data.clip_end=3000
        shots=[('context',(0,-160,9),(49,-194,19),24),('wide',(0,-113,3.2),(0,-232,27),24),('right',(28,-195,12),(46,-211,21),24),('aerial',(245,50,245),(0,-161,20),38),('entrance',(15,40,8),(0,-110,22),35)]
        tree=BVHTree.FromObject(meshobj,bpy.context.evaluated_depsgraph_get())
        for i in [456,638]:
            o=bpy.data.objects[f'Island02_Tree_{i:04d}'];p=np.array(o.location);inward=np.array([0,-161.16])-p[:2];inward/=np.linalg.norm(inward);eye=p+np.r_[inward*5.5,2.5];ground=tree.ray_cast(Vector((eye[0],eye[1],110)),Vector((0,0,-1)),150)[0]
            if ground is not None:eye[2]=max(eye[2],ground.z+1)
            shots.append((f'root{i}',tuple(eye),tuple(p+[0,0,.5]),40))
        for label,pos,aim,lens in shots:
            for o in plants:o.hide_render=not (label.startswith('root') and o.name==f"Island02_Tree_{int(label[4:]):04d}")
            path=H/('saved-'+label+'.png');assert not path.exists();camera.location=pos;camera.rotation_euler=(Vector(aim)-camera.location).to_track_quat('-Z','Y').to_euler();data.lens=lens;scene.render.filepath=str(path);bpy.ops.render.render(write_still=True);report['images'].append(dict(path=str(path),sha256=sha(path),camera=list(pos),aim=list(aim),lens=lens));write('saved-preview-v2-progress.json',dict(images=report['images'],elapsed=time.monotonic()-start))
        report['result']='SAVED67_ACTUAL_SOURCE_CLAYS';report['scope']='Saved candidate terrain, prototype normals, neutral override; individual trees visible only in two root studies. No Unreal/material/foliage appearance acceptance.'
    except Exception:report.update(result='SAVED67_PREVIEW_ERROR',error=traceback.format_exc());raise
    finally:
        bpy.ops.wm.open_mainfile(filepath=str(PARENT),use_scripts=False,load_ui=False);assert not bpy.data.is_dirty and sha(source)==manifest['source_sha256'];report.update(parent63_restored_clean=True,elapsed=time.monotonic()-start);write('saved-preview-v2-review.json',report)
    return report
