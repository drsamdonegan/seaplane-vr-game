"""Matched clays of the reduced angular study; always restore saved67 clean."""
from pathlib import Path
import bpy,numpy as np,json,math,runpy,time,hashlib,traceback
from mathutils import Vector
H=Path(__file__).parent;O=H/'protected-v4';S=H.with_name('cliff-cage-v067')/'DriftwoodCove_ContinuousStudy.blend'
def write(n,j):(H/n).write_text(json.dumps(j,indent=2)+'\n')
def build():
    q=json.loads((O/'config.json').read_text());d=np.load(O/'candidate.npz');v=d['vertices'];f=d['triangles'];obj=bpy.data.objects['SM_Island02_Continuous67'];old=obj.data
    m=bpy.data.meshes.new('Angular69_Study');m.vertices.add(len(v));m.vertices.foreach_set('co',v.ravel());m.loops.add(f.size);m.loops.foreach_set('vertex_index',f.ravel());m.polygons.add(len(f));m.polygons.foreach_set('loop_start',np.arange(len(f),dtype=np.int32)*3);m.polygons.foreach_set('loop_total',np.full(len(f),3,np.int32));m.polygons.foreach_set('material_index',d['material_indices']);m.update()
    for material in old.materials:m.materials.append(material)
    lib=runpy.run_path(str(H.with_name('cliff-cage-v064')/'scan-beds-study.py'));code=Path(H.with_name('cliff-cage-v064')/'scan-beds-study.py').read_text();start=code.index('def proto_normals');end=code.index('\ndef envelope',start);fn=code[start:end].replace('math.radians(14)',"math.radians(q['normal_clamp_degrees'])")
    space=dict(np=np,math=math,q=q,unit=lib['unit']);exec(fn,space);normals=space['proto_normals'](v,f)
    m.polygons.foreach_set('use_smooth',np.ones(len(f),bool));m.normals_split_custom_set(normals.reshape(-1,3));m.update();obj.data=m;bpy.data.meshes.remove(old)
    return obj
def run():
    assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==S.resolve();assert not (H/'saved-preview-review.json').exists();start=time.monotonic();r=dict(images=[],source_saved=True,native_accepted=False)
    try:
        q=json.loads((O/'config.json').read_text());report=json.loads((O/'author-review.json').read_text());assert report['result']=='PROTECTED69V4_REDUCED_VISUAL_PROTOTYPE'
        manifest=json.loads((H/'source-manifest.json').read_text());assert manifest['result']=='SOURCE69_ANGULAR_STUDY_SAVED_REOPENED'
        target=H/'DriftwoodCove_AngularStudy.blend'
        with target.open('rb') as stream:assert hashlib.file_digest(stream,'sha256').hexdigest()==manifest['source_sha256']
        bpy.ops.wm.open_mainfile(filepath=str(target),use_scripts=False,load_ui=False)
        G=runpy.run_path(str(H.with_name('massing-v035')/'author-qualified-source.py'));readback=json.loads((H/'source-readback.json').read_text())
        assert json.loads(json.dumps(G['signature'](bpy.data.objects['SM_Island02_Continuous69'])))==readback['terrain_signature']
        snapshot=runpy.run_path(str(S.parent/'save-study.py'))['plant_snapshot'];assert snapshot(G['signature'])==readback['plant_signatures']
        scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=q['render']['samples'];scene.cycles.use_denoising=True;scene.render.threads_mode='FIXED';scene.render.threads=q['render']['threads'];scene.render.resolution_x=q['render']['width'];scene.render.resolution_y=q['render']['height'];scene.render.resolution_percentage=100;scene.view_settings.view_transform='AgX'
        plants=[o for o in bpy.data.objects if o.name.startswith('Island02_Tree_')]
        for o in plants:o.hide_render=True
        mat=bpy.data.materials.new('Angular69Clay');mat.use_nodes=True;bs=mat.node_tree.nodes['Principled BSDF'];bs.inputs['Base Color'].default_value=(.42,.4,.36,1);bs.inputs['Roughness'].default_value=.9;bpy.context.view_layer.material_override=mat
        world=bpy.data.worlds.new('Angular69World');world.use_nodes=True;world.node_tree.nodes['Background'].inputs['Color'].default_value=(.45,.5,.6,1);world.node_tree.nodes['Background'].inputs['Strength'].default_value=.5;scene.world=world
        data=bpy.data.lights.new('Angular69Sun','SUN');data.energy=3;data.angle=math.radians(3);sun=bpy.data.objects.new(data.name,data);scene.collection.objects.link(sun);sun.rotation_euler=Vector((35,-55,-85)).to_track_quat('-Z','Y').to_euler()
        data=bpy.data.cameras.new('Angular69Camera');camera=bpy.data.objects.new(data.name,data);scene.collection.objects.link(camera);scene.camera=camera;data.clip_end=3000
        shots=[('context',(0,-160,9),(49,-194,19),24),('wide',(0,-113,3.2),(0,-232,27),24),('right',(28,-195,12),(46,-211,21),24),('aerial',(245,50,245),(0,-161,20),38)]
        for label,pos,aim,lens in shots:
            path=H/('saved-'+label+'.png');assert not path.exists();camera.location=pos;camera.rotation_euler=(Vector(aim)-camera.location).to_track_quat('-Z','Y').to_euler();data.lens=lens;scene.render.filepath=str(path);write('saved-preview-progress.json',dict(stage='render_'+label,images=r['images'],elapsed=time.monotonic()-start));bpy.ops.render.render(write_still=True)
            r['images'].append(dict(path=str(path),sha256=hashlib.sha256(path.read_bytes()).hexdigest(),camera=list(pos),aim=list(aim),lens=lens,baseline=str(H.with_name('cliff-cage-v067')/('saved-'+label+'.png'))))
        r.update(result='SAVED69_MATCHED_SOURCE_CLAYS',triangles=report['triangles'])
    except Exception:r.update(result='PROTECTED69V4_PREVIEW_FAILED',error=traceback.format_exc());raise
    finally:
        bpy.ops.wm.open_mainfile(filepath=str(S),use_scripts=False,load_ui=False);assert not bpy.data.is_dirty;r.update(source67_restored_clean=True,elapsed=time.monotonic()-start);write('saved-preview-review.json',r)
    return r
