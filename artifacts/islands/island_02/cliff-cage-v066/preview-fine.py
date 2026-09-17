"""Matched source clays for identical refined topology, before and after volume map."""
from pathlib import Path
import bpy,numpy as np,json,runpy,hashlib,math,time,traceback
from mathutils import Vector
H=Path(__file__).parent;S=H.with_name('cliff-cage-v063')/'DriftwoodCove_CliffCage.blend'
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(n,d):(H/n).write_text(json.dumps(d,indent=2)+'\n')
def run(variant):
    assert variant in ['continuous','scanned','fine','fine-scanned','unprojected','unprojected-scanned']
    assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==S.resolve()
    q=json.loads((H/'config.json').read_text());assert sha(S)==q['source_sha256']
    assert not (H/(variant+'-preview-review.json')).exists();started=time.monotonic()
    lib=runpy.run_path(str(H.with_name('cliff-cage-v064')/'scan-beds-study.py'));normal=lib['proto_normals'];arr=lib['readarray'];report=dict(variant=variant,images=[],records=[],source_saved=False,native_accepted=False)
    try:
        d=np.load(H/(variant+'-exterior.npz'));v=d['vertices'];f=d['triangles']
        for o in list(bpy.data.objects):
            if o.name.startswith('SM_Island02_'):o.hide_render=True
        mesh=bpy.data.meshes.new('Continuous66Preview');mesh.from_pydata(v.tolist(),[],f.tolist());mesh.update();obj=bpy.data.objects.new(mesh.name,mesh);bpy.context.scene.collection.objects.link(obj);mesh.materials.append(bpy.data.materials['Island02_rock'])
        n=normal(v,f);attr=mesh.attributes.new('custom_normal','FLOAT_VECTOR','CORNER');attr.data.foreach_set('vector',n.ravel());mesh.polygons.foreach_set('use_smooth',np.ones(len(f),bool));mesh.update()
        report['records'].append(dict(name=obj.name,triangles=len(f),temporary_continuous_mesh=True))
        scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=16;scene.cycles.use_denoising=True;scene.render.threads_mode='FIXED';scene.render.threads=8;scene.render.resolution_x=1120;scene.render.resolution_y=788;scene.render.resolution_percentage=100;scene.view_settings.view_transform='AgX'
        for o in bpy.data.objects:
            if o.name.startswith('Island02_Tree_'):o.hide_render=True
        mat=bpy.data.materials.new('Continuous66Clay');mat.use_nodes=True;bs=mat.node_tree.nodes['Principled BSDF'];bs.inputs['Base Color'].default_value=(.42,.4,.36,1);bs.inputs['Roughness'].default_value=.9;bpy.context.view_layer.material_override=mat
        world=bpy.data.worlds.new('Continuous66World');world.use_nodes=True;world.node_tree.nodes['Background'].inputs['Color'].default_value=(.45,.5,.6,1);world.node_tree.nodes['Background'].inputs['Strength'].default_value=.5;scene.world=world
        data=bpy.data.lights.new('Continuous66Sun','SUN');data.energy=3;data.angle=math.radians(3);sun=bpy.data.objects.new(data.name,data);scene.collection.objects.link(sun);sun.rotation_euler=Vector((35,-55,-85)).to_track_quat('-Z','Y').to_euler()
        data=bpy.data.cameras.new('Continuous66Camera');camera=bpy.data.objects.new(data.name,data);scene.collection.objects.link(camera);scene.camera=camera;data.lens=24;data.clip_end=3000
        for label,pos,aim in [('context',(0,-160,9),(49,-194,19)),('wide',(0,-113,3.2),(0,-232,27)),('right',(28,-195,12),(46,-211,21))]:
            path=H/(variant+'-'+label+'.png');assert not path.exists();camera.location=pos;camera.rotation_euler=(Vector(aim)-camera.location).to_track_quat('-Z','Y').to_euler();scene.render.filepath=str(path);bpy.ops.render.render(write_still=True);report['images'].append(dict(path=str(path),sha256=sha(path)));write(variant+'-preview-progress.json',dict(images=report['images'],elapsed=time.monotonic()-started))
        report['result']='CONTINUOUS66_SOURCE_CLAY_ONLY'
    except Exception:
        report['result']='CONTINUOUS66_PREVIEW_ERROR';report['error']=traceback.format_exc();raise
    finally:
        bpy.ops.wm.open_mainfile(filepath=str(S),use_scripts=False,load_ui=False);assert not bpy.data.is_dirty and sha(S)==q['source_sha256'];report['source63_restored_clean']=True;report['elapsed']=time.monotonic()-started;write(variant+'-preview-review.json',report)
    return report
