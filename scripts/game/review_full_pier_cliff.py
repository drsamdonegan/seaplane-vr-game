"""Paired source review of the complete wall against its backing plus overlay."""
from pathlib import Path
import bpy,json,math
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[2]

def main(revision=68,view_manifest='gates/environment-art-next/cliff60-views.json',previous_source=None,previous_object=None,review_suffix='',sun_direction=(.5,-.2,-.8)):
    folder=ROOT/f'artifacts/environment/continuation/cliff-mass-v{revision}';out=ROOT/f'gates/environment-art-next/cliff{revision}-source-review{review_suffix}'
    assert Path(bpy.data.filepath).resolve()==(folder/'CliffMass.blend').resolve() and not bpy.data.is_dirty and not out.exists();out.mkdir()
    manifest=json.loads((folder/'manifest.json').read_text());scene=bpy.context.scene
    if previous_source:
        assert previous_object
        with bpy.data.libraries.load(str(ROOT/previous_source),link=False) as (src,dst):
            assert previous_object in src.objects;dst.objects=[previous_object]
        prior=dst.objects[0];scene.collection.objects.link(prior)
        objects=[prior,bpy.data.objects[manifest['candidate_object']]]
    else:
        keys=['previous_object','candidate_object'] if 'previous_object' in manifest else ['original_object','previous_overlay','candidate_object']
        objects=[bpy.data.objects[manifest[k]] for k in keys]
    for obj in scene.objects:obj.hide_render=True
    for obj in objects:obj.scale=(.7,.7,1);obj.location=(0,57,0)
    mat=bpy.data.materials.new('FullWallReviewClay');mat.use_nodes=True;mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.45,.42,.36,1);mat.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.85;scene.view_layers[0].material_override=mat
    camera=bpy.data.objects.new('FullWallCamera',bpy.data.cameras.new('FullWallCamera'));scene.collection.objects.link(camera);scene.camera=camera;camera.data.lens=18;camera.data.sensor_width=36;camera.data.sensor_fit='HORIZONTAL'
    sun=bpy.data.objects.new('FullWallSun',bpy.data.lights.new('FullWallSun','SUN'));scene.collection.objects.link(sun);sun.hide_render=False;sun.data.energy=3;sun.rotation_euler=Vector(sun_direction).to_track_quat('-Z','Y').to_euler()
    scene.world=bpy.data.worlds.new('FullWallWorld');scene.world.use_nodes=True;scene.world.node_tree.nodes['Background'].inputs['Strength'].default_value=.55
    scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=12;scene.render.threads_mode='FIXED';scene.render.threads=8;scene.render.resolution_x=1600;scene.render.resolution_y=620;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='PNG';scene.view_settings.view_transform='AgX'
    views=json.loads((ROOT/view_manifest).read_text())['views'];files=[]
    for view in views:
        pose=view['arguments']['captureTransform'];p=pose['location'];r=pose['rotation'];a,b=math.radians(r['pitch']),math.radians(r['yaw']);camera.location=(p['x']/100,-p['y']/100,p['z']/100);camera.rotation_euler=Vector((math.cos(a)*math.cos(b),-math.cos(a)*math.sin(b),math.sin(a))).to_track_quat('-Z','Y').to_euler()
        for phase in ['previous','candidate']:
            for i,obj in enumerate(objects):obj.hide_render=(i==len(objects)-1) if phase=='previous' else (i!=len(objects)-1)
            file=out/(phase+'-'+view['name']+'.png');scene.render.filepath=str(file);bpy.ops.render.render(write_still=True);files.append(str(file))
    (out/'result.json').write_text(json.dumps(dict(result='PAIRED_SOURCE_REVIEW',files=files,scope='Source clay only; native visual and collision acceptance pending'),indent=2)+'\n')
    bpy.ops.wm.open_mainfile(filepath=str(folder/'CliffMass.blend'),use_scripts=False,load_ui=False)
    return dict(result='PAIRED_SOURCE_REVIEW',views=len(files))
