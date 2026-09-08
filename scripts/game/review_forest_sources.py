"""Blender MCP: review the two independently inspected coastal crown sources."""
from pathlib import Path
import hashlib,json,math,os
import bpy
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[2]
def main():
    p=json.loads((ROOT/'scripts/game/broadleaf_forest.json').read_text());assert p['stage']=='SOURCE_QUALIFICATION'
    assert not bpy.data.filepath and sorted(o.name for o in bpy.data.objects)==['island_tree_02_LOD1','tree_small_02_LOD1']
    out=ROOT/p['review_directory'];assert not out.exists();out.mkdir(parents=True)
    for asset in p['assets']:
        folder=ROOT/'artifacts/environment/forest-source'/asset
        for name,row in json.loads((folder/'provenance.json').read_text())['files'].items():assert hashlib.sha256((folder/name).read_bytes()).hexdigest()==row['sha256']
    scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=p['review']['samples'];scene.cycles.use_denoising=True;scene.cycles.transparent_max_bounces=16
    scene.render.threads_mode='FIXED';scene.render.threads=12;scene.render.resolution_percentage=100;scene.render.resolution_x=1400;scene.render.resolution_y=1100;scene.render.image_settings.file_format='PNG'
    scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - Medium High Contrast';scene.view_settings.exposure=0
    world=bpy.data.worlds.new('Forest_Review_World');world.use_nodes=True;scene.world=world
    world.node_tree.nodes['Background'].inputs['Color'].default_value=p['review']['world_color'];world.node_tree.nodes['Background'].inputs['Strength'].default_value=p['review']['world_strength']
    light=bpy.data.lights.new('Forest_Review_Sun','SUN');light.energy=p['review']['sun_energy'];light.angle=math.radians(3)
    sun=bpy.data.objects.new('Forest_Review_Sun',light);scene.collection.objects.link(sun);sun.rotation_euler=(-Vector(p['review']['sun_source'])).to_track_quat('-Z','Y').to_euler()
    camera=bpy.data.objects.new('Forest_Review_Camera',bpy.data.cameras.new('Forest_Review_Camera'));scene.collection.objects.link(camera);scene.camera=camera;camera.data.lens=45
    views=[]
    for asset in p['assets']:
        for other in p['assets']:bpy.data.objects[other+'_LOD1'].hide_render=other!=asset
        for view in p['review']['views']:
            camera.location=view['eye'];camera.rotation_euler=(Vector(view['target'])-camera.location).to_track_quat('-Z','Y').to_euler()
            name=asset+'-'+view['name'];scene.render.filepath=str(out/(name+'.png'));bpy.ops.render.render(write_still=True);views.append(name)
    scene.unit_settings.system='METRIC';scene.unit_settings.scale_length=1
    bpy.ops.wm.save_as_mainfile(filepath=str(out/'ForestSourceReview.blend'))
    result=dict(result='FOREST_ORIGINAL_SOURCE_REVIEW_SAVED',pid=os.getpid(),dirty_after_save=bpy.data.is_dirty,geometry_materials_unmodified=True,views=views,parameters=p['review'],files={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in out.iterdir() if f.is_file()})
    (out/'result.json').write_text(json.dumps(result,indent=2)+'\n');return result
