"""Blender MCP clay comparisons of all four walls, with accepted pier wall context."""
from pathlib import Path
import bpy,numpy as np,json,runpy,hashlib
from mathutils import Vector
H=Path(__file__).parent
SOURCE=H/'HomeLagoonBeach.blend'

def render(view):
    assert Path(bpy.data.filepath).resolve()==SOURCE.resolve() and not bpy.data.is_dirty
    before=hashlib.sha256(SOURCE.read_bytes()).hexdigest()
    make=runpy.run_path(str(H/'author.py'))['make_mesh']
    d=np.load(H.with_name('home-lagoon-geology-v001')/'faired-geometry.npz')
    make('Accepted_Pier02B',d['vertices'],d['triangles'],d['materials'],.35)
    scene=bpy.context.scene
    mat=bpy.data.materials.new('ReviewClay');mat.use_nodes=True;mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.44,.41,.36,1);mat.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.9;scene.view_layers[0].material_override=mat
    camera=bpy.data.objects.new('ReviewCamera',bpy.data.cameras.new('ReviewCamera'));scene.collection.objects.link(camera);scene.camera=camera;camera.data.lens=30
    sun=bpy.data.objects.new('ReviewSun',bpy.data.lights.new('ReviewSun','SUN'));scene.collection.objects.link(sun);sun.data.energy=3;sun.rotation_euler=Vector((.65,.4,-.75)).to_track_quat('-Z','Y').to_euler()
    scene.world=bpy.data.worlds.new('ReviewWorld');scene.world.use_nodes=True;scene.world.node_tree.nodes['Background'].inputs['Color'].default_value=(.25,.32,.45,1);scene.world.node_tree.nodes['Background'].inputs['Strength'].default_value=.65
    scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=12;scene.render.threads_mode='FIXED';scene.render.threads=8;scene.render.resolution_x=1400;scene.render.resolution_y=950;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='PNG';scene.view_settings.view_transform='AgX'
    v=json.loads((H/'views.json').read_text())[view]
    def convert(p):return Vector((p[0]/100,-(p[1]+9025)/100,p[2]/100))
    camera.location=convert(v['position_cm']);camera.rotation_euler=(convert(v['target_cm'])-camera.location).to_track_quat('-Z','Y').to_euler()
    for label in ['previous','candidate']:
        for ob in bpy.data.objects:
            if ob.name.startswith('Previous_'):ob.hide_render=label!='previous'
            elif ob.name.startswith('HomeLagoon_'):ob.hide_render=label!='candidate'
        scene.render.filepath=str(H/('clay-'+label+'-'+view+'.png'));bpy.ops.render.render(write_still=True)
    bpy.ops.wm.open_mainfile(filepath=str(SOURCE),use_scripts=False,load_ui=False)
    assert not bpy.data.is_dirty and hashlib.sha256(SOURCE.read_bytes()).hexdigest()==before
    return dict(result='PAIRED_CLAY_REVIEW_RENDERED',view=view,source_sha256=before,native=False)
