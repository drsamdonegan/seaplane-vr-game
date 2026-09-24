"""Blender MCP source review of the upper entrance in its accepted neighbours."""
from pathlib import Path
import bpy,json
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[2]

def main(revision=39):
    assert revision in [39,40,41,42,43,44,45,46,47,48,49]
    out=ROOT/f'artifacts/environment/continuation/cliff-mass-v{revision}'
    assert Path(bpy.data.filepath).resolve()==(out/'CliffMass.blend').resolve() and not bpy.data.is_dirty
    scene=bpy.context.scene
    for obj in scene.objects:obj.hide_render=True
    if revision in [47,49]:
        with bpy.data.libraries.load(str(ROOT/'artifacts/environment/continuation/cliff-mass-v43/CliffMass.blend'),link=False) as (src,dst):dst.objects=['SM_CliffMass_EntranceUpper']
        obj=dst.objects[0];obj.name='SM_CliffMass_EntranceUpper_V43';scene.collection.objects.link(obj);obj.hide_render=True
    previous=bpy.data.objects['SM_CliffMass_EntranceUpper_V43' if revision in [45,47,49] else 'SM_NAV_EntranceCliffs_Previous'];candidate=bpy.data.objects['SM_CliffMass_EntranceUpper']
    for version,name in [(35,'SM_CliffMass_Cave_R'),(27,'SM_CliffMass_Cave_L'),(38,'SM_CliffMass_OuterFront_R')]:
        with bpy.data.libraries.load(str(ROOT/f'artifacts/environment/cliff-mass-v{version}/CliffMass.blend'),link=False) as (src,dst):dst.objects=[name]
        obj=dst.objects[0];scene.collection.objects.link(obj);obj.hide_render=False
    with bpy.data.libraries.load(str(ROOT/'artifacts/navigation/island-nav-900x30-runtime-v1/Island_Navigable_Runtime.blend'),link=False) as (src,dst):dst.objects=['SM_NAV_OuterCliff_F_L']
    scene.collection.objects.link(dst.objects[0]);dst.objects[0].hide_render=False
    clay=bpy.data.materials.new('EntranceReviewClay');clay.use_nodes=True;clay.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.45,.42,.36,1);clay.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.85
    scene.view_layers[0].material_override=clay
    bpy.ops.mesh.primitive_plane_add(size=1200,location=(0,-300,0));plane=bpy.context.object;plane.name='ReviewSeaLevelPlane';plane.hide_render=False
    camera=bpy.data.objects.new('EntranceReviewCamera',bpy.data.cameras.new('EntranceReviewCamera'));scene.collection.objects.link(camera);scene.camera=camera
    sun=bpy.data.objects.new('EntranceReviewSun',bpy.data.lights.new('EntranceReviewSun','SUN'));scene.collection.objects.link(sun);sun.data.energy=3;sun.rotation_euler=Vector((.2,.4,-.8)).to_track_quat('-Z','Y').to_euler()
    scene.world=bpy.data.worlds.new('EntranceReviewWorld');scene.world.use_nodes=True;scene.world.node_tree.nodes['Background'].inputs['Strength'].default_value=.55
    scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=12;scene.render.threads_mode='FIXED';scene.render.threads=8
    scene.render.resolution_x=1400;scene.render.resolution_y=850;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='PNG';scene.view_settings.view_transform='AgX'
    views=[('right',(65,-370,2),(90,-309,19),26),('left',(-65,-415,2),(-85,-335,20),27),('entrance',(0,-395,3),(0,-300,25),18)]
    if revision in [45,47,49]:views.append(('right-crown',(65,-370,2),(90,-309,29),30))
    for label,origin,target,lens in views:
        camera.location=origin;camera.rotation_euler=(Vector(target)-camera.location).to_track_quat('-Z','Y').to_euler();camera.data.lens=lens
        for name in ['previous','candidate']:
            previous.hide_render=name!='previous';candidate.hide_render=name!='candidate';scene.render.filepath=str(out/(name+'-'+label+'.png'));assert not Path(scene.render.filepath).exists();bpy.ops.render.render(write_still=True)
    bpy.ops.wm.open_mainfile(filepath=str(out/'CliffMass.blend'),use_scripts=False,load_ui=False)
    return dict(result='SOURCE_CONTEXT_REVIEW_RENDERED',native_evidence=False,water_plane='Flat source-space z=0 plane for contact visibility only; not game water.')
