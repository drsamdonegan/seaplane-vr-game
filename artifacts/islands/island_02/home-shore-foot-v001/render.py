"""Fresh clay shoreline comparisons; unsaved review rig, no texture edits."""
from pathlib import Path
import bpy,json,hashlib
from mathutils import Vector
H=Path(__file__).parent;SOURCE=H/'HomeShoreFoot.blend'
def render(view):
    assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==SOURCE.resolve();before=hashlib.sha256(SOURCE.read_bytes()).hexdigest();scene=bpy.context.scene
    rock=bpy.data.materials.new('ReviewClay');rock.diffuse_color=(.5,.46,.4,1);rock.use_nodes=True;rock.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.5,.46,.4,1);rock.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.85
    for o in bpy.data.objects:
        if o.type=='MESH':
            for i in range(len(o.data.materials)):o.data.materials[i]=rock
    bpy.ops.mesh.primitive_plane_add(size=400,location=(0,52.5,0));water=bpy.context.object;water.name='ReviewSea';mat=bpy.data.materials.new('ReviewWater');mat.diffuse_color=(.025,.13,.18,1);mat.use_nodes=True;mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.025,.13,.18,1);mat.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.32;water.data.materials.append(mat)
    camera=bpy.data.objects.new('ReviewCamera',bpy.data.cameras.new('ReviewCamera'));scene.collection.objects.link(camera);scene.camera=camera;camera.data.lens=18;camera.data.clip_start=.05
    sun=bpy.data.objects.new('ReviewSun',bpy.data.lights.new('ReviewSun','SUN'));scene.collection.objects.link(sun);sun.data.energy=3;sun.rotation_euler=Vector((.65,.4,-.75)).to_track_quat('-Z','Y').to_euler()
    scene.world=bpy.data.worlds.new('ReviewWorld');scene.world.use_nodes=True;scene.world.node_tree.nodes['Background'].inputs['Color'].default_value=(.25,.32,.45,1);scene.world.node_tree.nodes['Background'].inputs['Strength'].default_value=.65
    scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=20;scene.render.threads_mode='FIXED';scene.render.threads=8;scene.render.resolution_x=1400;scene.render.resolution_y=650;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='PNG';scene.view_settings.view_transform='AgX'
    views=json.loads((H/'views.json').read_text());v=views[view]
    def convert(p):return Vector((p[0]/100,-(p[1]+9025)/100,p[2]/100))
    camera.location=convert(v['position_cm']);camera.rotation_euler=(convert(v['target_cm'])-camera.location).to_track_quat('-Z','Y').to_euler()
    for label in ['previous','candidate']:
        bpy.data.objects['Previous_Rear03'].hide_render=label!='previous';bpy.data.objects['HomeShoreFoot01'].hide_render=label!='candidate';scene.render.filepath=str(H/('clay-'+label+'-'+view+'.png'));bpy.ops.render.render(write_still=True)
    bpy.ops.wm.open_mainfile(filepath=str(SOURCE),use_scripts=False,load_ui=False);assert not bpy.data.is_dirty and hashlib.sha256(SOURCE.read_bytes()).hexdigest()==before
    return dict(result='PAIRED_CLAY_REVIEW_RENDERED',view=view,source_sha256=before,native=False)
