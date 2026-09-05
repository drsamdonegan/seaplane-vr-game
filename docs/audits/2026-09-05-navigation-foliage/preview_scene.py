"""Three fixed CPU composition views of the unchanged foliage source candidate."""
from pathlib import Path
import hashlib, json, math
import bpy
from mathutils import Matrix, Vector

HERE=Path(__file__).resolve().parent
RENDER=set(('AileronL AileronR CockpitWell Elevator Fin FloatL FloatR FloatStrutL FloatStrutR Hull Nacelle Panel PropHub Pylon Rudder Seat Stabiliser Stick StrutL1 StrutL2 StrutL3 StrutR1 StrutR2 StrutR3 Throttle Windscreen Wing').split())
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def render(view):
    c=json.loads((HERE/'placement-config.json').read_text());p=json.loads((HERE/'runtime-profile.json').read_text());source=HERE/p['source_blend']
    assert sha(source)==p['source_blend_sha256'];assert view in c['preview']['views']
    folder=HERE/'reviews';folder.mkdir(exist_ok=True);image=folder/(view+'.png');review=folder/('Review_'+view+'.blend');assert not image.exists() and not review.exists()
    bpy.ops.wm.open_mainfile(filepath=str(source));scene=bpy.context.scene
    for obj in scene.objects:
        if obj.type!='MESH':continue
        visible=bool(obj.get('nav_foliage_instance_id')) or (obj.get('kind') in ('render','fixed_prop','moving_prop') and int(obj.get('lod',0))==0)
        obj.hide_render=not visible;obj.hide_set(not visible)
    # This preview reproduces the retained slot-role policy (all tones->mid leaf),
    # using the imported source material. It does not claim native UE shader equivalence.
    mid=bpy.data.materials['MAT_Leaf_Broadleaf_Mid'].copy();mid.name='REVIEW_Retained_MidLeafRole'
    inventory=json.loads((HERE/'prototype-inventory.json').read_text())
    for row in inventory['prototypes']:
        mesh=bpy.data.objects[row['id']].data
        for i,material in enumerate(mesh.materials):
            if material.name.startswith('MAT_Leaf_Broadleaf'):mesh.materials[i]=mid
    leaf_shader=mid.node_tree.nodes.get('Principled BSDF') if mid.use_nodes else None
    leaf_color=list(leaf_shader.inputs['Base Color'].default_value) if leaf_shader else list(mid.diffuse_color)
    bpy.ops.mesh.primitive_plane_add(size=6000,location=(0,0,0));water=bpy.context.object;water.name='REVIEW_ONLY_Water'
    material=bpy.data.materials.new('REVIEW_ONLY_Water');material.use_nodes=True;bs=material.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=(.015,.18,.24,1);bs.inputs['Roughness'].default_value=.12;bs.inputs['IOR'].default_value=1.333;bs.inputs['Transmission Weight'].default_value=.45;water.data.materials.append(material)
    # Retained aircraft provides a real scale reference, in the frozen berth pose.
    boarding=HERE.parent/'2026-09-05-aircraft-boarding-source/candidate-v2';blend=boarding/'S21_RuntimeBoarding.blend'
    assert sha(blend)=='a520d159234a16e2ba83bd37415b73d46cf905f7403136ddd9f5f90aae92ede9'
    with bpy.data.libraries.load(str(blend),link=False) as (available,loaded):
        assert RENDER.issubset(set(available.objects));loaded.objects=sorted(RENDER)
    placement=Matrix.Translation((86.6500015258789,155.6999969482422,-.033330000936985016))@Matrix.Rotation(-math.pi/2,4,'Z')@Matrix.Scale(.01,4)
    for obj in loaded.objects:
        original=obj.matrix_world.copy();obj.parent=None;scene.collection.objects.link(obj);obj.matrix_world=placement@original;obj.hide_render=False;obj.hide_set(False)
    bpy.context.view_layer.update()
    points=[obj.matrix_world@Vector(v) for obj in loaded.objects for v in obj.bound_box]
    aircraft_bounds=[[min(p[i] for p in points) for i in range(3)],[max(p[i] for p in points) for i in range(3)]]
    assert abs(aircraft_bounds[1][0]-aircraft_bounds[0][0]-10.5)<.001,'Preview aircraft physical span'
    assert 8<aircraft_bounds[1][1]-aircraft_bounds[0][1]<8.4,'Preview aircraft physical length'
    world=bpy.data.worlds.new('FoliageReviewSky');world.use_nodes=True;world.node_tree.nodes.get('Background').inputs['Color'].default_value=(.43,.64,.85,1)
    world.node_tree.nodes.get('Background').inputs['Strength'].default_value=c['preview']['world_strength'];scene.world=world
    light=bpy.data.lights.new('FoliageReviewSun','SUN');light.energy=c['preview']['sun_energy'];light.angle=.03
    obj=bpy.data.objects.new('FoliageReviewSun',light);scene.collection.objects.link(obj);obj.rotation_euler=tuple(math.radians(v) for v in c['preview']['sun_euler_deg'])
    settings=c['preview']['views'][view];camera=bpy.data.cameras.new('FoliageReviewCamera');obj=bpy.data.objects.new('FoliageReviewCamera',camera);scene.collection.objects.link(obj)
    obj.location=settings['eye_m'];obj.rotation_euler=(Vector(settings['target_m'])-obj.location).to_track_quat('-Z','Y').to_euler();camera.lens=settings['lens_mm'];camera.clip_start=.05;camera.clip_end=10000;scene.camera=obj
    scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=c['preview']['samples'];scene.cycles.use_denoising=True
    scene.render.threads_mode='FIXED';scene.render.threads=c['preview']['threads'];scene.render.resolution_x,scene.render.resolution_y=c['preview']['resolution'];scene.render.resolution_percentage=100;scene.view_settings.view_transform='AgX'
    scene.render.filepath=str(image);bpy.ops.wm.save_as_mainfile(filepath=str(review));bpy.ops.wm.open_mainfile(filepath=str(review));bpy.ops.render.render(write_still=True)
    bpy.ops.wm.open_mainfile(filepath=str(source));assert sha(source)==p['source_blend_sha256']
    result={'view':view,'image':image.name,'image_sha256':sha(image),'review_scene':review.name,'review_scene_sha256':sha(review),
        'source_blend_sha256':sha(source),'camera':settings,'sun_euler_deg':c['preview']['sun_euler_deg'],'sun_energy':c['preview']['sun_energy'],
        'renderer':'Cycles CPU','samples':c['preview']['samples'],'threads':c['preview']['threads'],'tree_instances':p['instance_count'],
        'source_mid_leaf_rgba':leaf_color,'preview_aircraft_bounds_source_m':aircraft_bounds,'preview_builder_sha256':sha(__file__),
        'limits':['Composition/scale review only; retained coarse source trees with all leaf tones mapped to mid role','Simple source terrain and flat water are not Unreal materials or visual acceptance','Existing frozen boarding aircraft is a source-scale reference only; no runtime or headset test']}
    (folder/(view+'.json')).write_text(json.dumps(result,indent=2)+'\n');return result
