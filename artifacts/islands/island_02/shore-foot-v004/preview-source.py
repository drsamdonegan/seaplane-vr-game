"""Matched source clays reveal submerged geometry without water occlusion."""
from pathlib import Path
import bpy,json,runpy,time,math,hashlib,traceback
from mathutils import Vector
H=Path(__file__).parent;S=H.with_name('shore-foot-v003')/'DriftwoodCove_ShoreFoot.blend';T=H/'DriftwoodCove_ShoreFoot.blend'
def write(n,r):(H/n).write_text(json.dumps(r,indent=2)+'\n')
def run():
    assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==S.resolve();assert not (H/'preview-review.json').exists();start=time.monotonic();r=dict(images=[],native_accepted=False,reused_baseline='../shore-foot-v003/preview-review.json',scope='Candidate-only clays with unchanged source3 cameras/light; compare original source3 clays retained in shore-foot-v003.')
    q=json.loads((H/'config.json').read_text());manifest=json.loads((H/'source-manifest.json').read_text());assert manifest['result']=='SHORE_FOOT_SOURCE_SAVED_REOPENED';G=runpy.run_path(str(H.with_name('massing-v035')/'author-qualified-source.py'));snapshot=runpy.run_path(str(H.with_name('cliff-cage-v067')/'save-study.py'))['plant_snapshot'];plants=json.loads((S.parent/'source-readback.json').read_text())['plant_signatures']
    shots=[('inner',(20,-170,7),(53,-180,-3),35),('outer',(151,-155,8),(110,-170,-3),35)]
    try:
        for label,source,digest in [('after',T,manifest['source_sha256'])]:
            assert hashlib.sha256(source.read_bytes()).hexdigest()==digest;bpy.ops.wm.open_mainfile(filepath=str(source),use_scripts=False,load_ui=False);assert not bpy.data.is_dirty and snapshot(G['signature'])==plants
            expected=json.loads((source.parent/'source-readback.json').read_text())['terrain_signature'];assert json.loads(json.dumps(G['signature'](bpy.data.objects['SM_Island02_Continuous69'])))==expected
            scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=16;scene.cycles.use_denoising=True;scene.render.threads_mode='FIXED';scene.render.threads=8;scene.render.resolution_x=1120;scene.render.resolution_y=788;scene.render.resolution_percentage=100;scene.view_settings.view_transform='AgX'
            for o in bpy.data.objects:
                if o.name.startswith('Island02_Tree_'):o.hide_render=True
            mat=bpy.data.materials.new('ShoreFootClay');mat.use_nodes=True;bs=mat.node_tree.nodes['Principled BSDF'];bs.inputs['Base Color'].default_value=(.42,.4,.36,1);bs.inputs['Roughness'].default_value=.9;bpy.context.view_layer.material_override=mat
            world=bpy.data.worlds.new('ShoreFootWorld');world.use_nodes=True;world.node_tree.nodes['Background'].inputs['Color'].default_value=(.45,.5,.6,1);world.node_tree.nodes['Background'].inputs['Strength'].default_value=.5;scene.world=world
            data=bpy.data.lights.new('ShoreFootSun','SUN');data.energy=3;data.angle=math.radians(3);sun=bpy.data.objects.new(data.name,data);scene.collection.objects.link(sun);sun.rotation_euler=Vector((35,-55,-85)).to_track_quat('-Z','Y').to_euler()
            data=bpy.data.cameras.new('ShoreFootCamera');camera=bpy.data.objects.new(data.name,data);scene.collection.objects.link(camera);scene.camera=camera;data.clip_end=3000
            for shot,pos,aim,lens in shots:
                path=H/(label+'-'+shot+'.png');assert not path.exists();camera.location=pos;camera.rotation_euler=(Vector(aim)-camera.location).to_track_quat('-Z','Y').to_euler();data.lens=lens;scene.render.filepath=str(path);write('preview-progress.json',dict(stage=label+'_'+shot,elapsed=time.monotonic()-start,images=r['images']));bpy.ops.render.render(write_still=True);r['images'].append(dict(path=str(path),sha256=hashlib.sha256(path.read_bytes()).hexdigest(),source_sha256=digest,camera=list(pos),aim=list(aim),lens=lens))
        r['result']='SHORE_FOOT_MATCHED_SOURCE_CLAYS'
    except Exception:r.update(result='SHORE_FOOT_PREVIEW_FAILED',error=traceback.format_exc());raise
    finally:
        bpy.ops.wm.open_mainfile(filepath=str(S),use_scripts=False,load_ui=False);assert not bpy.data.is_dirty;r.update(parent_source3_restored_clean=True,elapsed=time.monotonic()-start);write('preview-review.json',r)
    return r
