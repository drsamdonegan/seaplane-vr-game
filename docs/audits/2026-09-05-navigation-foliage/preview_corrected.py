"""Separate CPU review scenes; frozen source placements and geometry are not modified."""
from pathlib import Path
import hashlib,json,math
import bpy
import numpy as np
from mathutils import Matrix,Vector
HERE=Path(__file__).resolve().parent
G=Path('C:/Users/User/Desktop/seaplane-vr-game')
RENDER=set(('AileronL AileronR CockpitWell Elevator Fin FloatL FloatR FloatStrutL FloatStrutR Hull Nacelle Panel PropHub Pylon Rudder Seat Stabiliser Stick StrutL1 StrutL2 StrutL3 StrutR1 StrutR2 StrutR3 Throttle Windscreen Wing').split())
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def materials():
    mid=bpy.data.materials.new('REVIEW_ONLY_RetainedMidRecipe');mid.use_nodes=True
    nodes=mid.node_tree.nodes;links=mid.node_tree.links;bs=nodes.get('Principled BSDF')
    bs.inputs['Roughness'].default_value=.76;bs.inputs['Specular IOR Level'].default_value=.20
    geometry=nodes.new('ShaderNodeNewGeometry');scale=nodes.new('ShaderNodeVectorMath');scale.operation='SCALE';scale.inputs[3].default_value=.035
    links.new(geometry.outputs['Position'],scale.inputs[0]);noise=nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=1;links.new(scale.outputs['Vector'],noise.inputs['Vector'])
    info=nodes.new('ShaderNodeObjectInfo');add=nodes.new('ShaderNodeMath');add.operation='ADD';links.new(noise.outputs['Fac'],add.inputs[0]);links.new(info.outputs['Random'],add.inputs[1])
    half=nodes.new('ShaderNodeMath');half.operation='MULTIPLY';half.inputs[1].default_value=.5;links.new(add.outputs[0],half.inputs[0])
    mix=nodes.new('ShaderNodeMixRGB');mix.blend_type='MIX';mix.inputs[1].default_value=(.030,.072,.026,1);mix.inputs[2].default_value=(.105,.205,.070,1)
    links.new(half.outputs[0],mix.inputs[0]);links.new(mix.outputs[0],bs.inputs['Base Color'])
    bark=bpy.data.materials.new('REVIEW_ONLY_RetainedBarkRecipe');bark.use_nodes=True;bark_bs=bark.node_tree.nodes.get('Principled BSDF')
    bark_bs.inputs['Base Color'].default_value=(.30,.235,.175,1);bark_bs.inputs['Roughness'].default_value=.88
    inventory=json.loads((HERE/'prototype-inventory.json').read_text())
    for row in inventory['prototypes']:
        mesh=bpy.data.objects[row['id']].data
        for i,material in enumerate(mesh.materials):
            if material.name.startswith('MAT_Leaf_Broadleaf'):mesh.materials[i]=mid
            elif material.name=='MAT_Bark':mesh.materials[i]=bark
            else:raise ValueError('Unknown preview foliage role '+material.name)
    return {'leaf_dark_linear':list(mix.inputs[1].default_value),'leaf_light_linear':list(mix.inputs[2].default_value),'leaf_brightness':1,
        'leaf_roughness':bs.inputs['Roughness'].default_value,'leaf_specular':bs.inputs['Specular IOR Level'].default_value,
        'bark_linear':list(bark_bs.inputs['Base Color'].default_value),'bark_roughness':bark_bs.inputs['Roughness'].default_value,
        'recipe_sha256':{str(p.relative_to(G)):sha(p) for p in (G/'tools/unreal_art/build_leaves2.py',G/'tools/unreal_art/fix_bark.py')},
        'limits':'Authored recipe approximation; native current MI values not reread. Blender noise replaces native T_Noise; native two-sided foliage/subsurface not reproduced.'}

def aircraft(scene):
    boarding=HERE.parent/'2026-09-05-aircraft-boarding-source/candidate-v2';blend=boarding/'S21_RuntimeBoarding.blend'
    assert sha(blend)=='a520d159234a16e2ba83bd37415b73d46cf905f7403136ddd9f5f90aae92ede9'
    profile=boarding/'source-profile.json';assert sha(profile)=='77887b639b53a6e2c329a432ec97bdf759d784fa462cb6ec57b02e9351e12cc4';contract=json.loads(profile.read_text())
    with bpy.data.libraries.load(str(blend),link=False) as (available,loaded):
        names=RENDER|{'S21_Root'};assert names.issubset(set(available.objects));loaded.objects=sorted(names)
    for obj in loaded.objects:scene.collection.objects.link(obj)
    bpy.context.view_layer.update()
    originals={obj.name:obj.matrix_world.copy() for obj in loaded.objects if obj.name in RENDER};max_error=0.;source_points=[]
    for obj in loaded.objects:
        if obj.name not in RENDER:continue
        vertices=np.array([originals[obj.name]@v.co for v in obj.data.vertices],dtype=float)
        binding=contract['records'][obj.name];path=boarding/binding['path'];assert sha(path)==binding['sha256']
        expected=np.load(path)['vertices_source_cm'];assert vertices.shape==expected.shape
        error=float(np.abs(vertices-expected).max());assert error<.001,(obj.name,error);max_error=max(max_error,error);source_points.extend(vertices)
    source_bounds=[np.min(source_points,axis=0).tolist(),np.max(source_points,axis=0).tolist()]
    # Measured render-only bounds; the taller collision/helper envelope is excluded.
    assert np.allclose(source_bounds,[[-415,-525,-55],[410,525,241.99998474121094]],atol=.001),source_bounds
    pose=contract['aircraft_pose'];placement=Matrix.Translation(pose['source_root_world_m'])@Matrix.Rotation(math.radians(pose['heading_source_deg']),4,'Z')@Matrix.Scale(.01,4)
    for obj in loaded.objects:
        if obj.name not in RENDER:obj.hide_render=True;obj.hide_set(True);continue
        original=originals[obj.name];obj.parent=None;obj.matrix_world=placement@original;obj.hide_render=False;obj.hide_set(False)
    bpy.context.view_layer.update()
    points=[obj.matrix_world@v.co for obj in loaded.objects if obj.name in RENDER for v in obj.data.vertices]
    bounds=[[min(p[i] for p in points) for i in range(3)],[max(p[i] for p in points) for i in range(3)]]
    assert np.allclose(np.subtract(bounds[1],bounds[0]),[10.5,8.25,2.9699998474121094],atol=.001),bounds
    return {'source_render_parts':len(RENDER),'source_bounds_cm':source_bounds,'source_vertices_max_error_cm':max_error,
        'preview_world_bounds_m':bounds,'source_blend_sha256':sha(blend),'source_profile_sha256':sha(profile)}

def prepare(view,label):
    c=json.loads((HERE/'placement-config.json').read_text());p=json.loads((HERE/'runtime-profile.json').read_text());source=HERE/p['source_blend']
    assert sha(source)==p['source_blend_sha256'];assert view in c['preview']['views'];assert label in ('aerial-corrected','lagoon')
    folder=HERE/'reviews';image=folder/(label+'.png');review=folder/('Review_'+label+'.blend');preflight=folder/(label+'-prepared.json')
    assert not image.exists() and not review.exists() and not preflight.exists()
    bpy.ops.wm.open_mainfile(filepath=str(source));scene=bpy.context.scene
    for obj in scene.objects:
        if obj.type!='MESH':continue
        visible=bool(obj.get('nav_foliage_instance_id')) or (obj.get('kind') in ('render','fixed_prop','moving_prop') and int(obj.get('lod',0))==0)
        obj.hide_render=not visible;obj.hide_set(not visible)
    material_readback=materials()
    bpy.ops.mesh.primitive_plane_add(size=6000,location=(0,0,0));water=bpy.context.object;water.name='REVIEW_ONLY_Water'
    material=bpy.data.materials.new('REVIEW_ONLY_Water');material.use_nodes=True;bs=material.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=(.015,.18,.24,1);bs.inputs['Roughness'].default_value=.12;bs.inputs['IOR'].default_value=1.333;bs.inputs['Transmission Weight'].default_value=.45;water.data.materials.append(material)
    aircraft_readback=aircraft(scene)
    world=bpy.data.worlds.new('FoliageReviewSky');world.use_nodes=True;world.node_tree.nodes.get('Background').inputs['Color'].default_value=(.43,.64,.85,1)
    world.node_tree.nodes.get('Background').inputs['Strength'].default_value=c['preview']['world_strength'];scene.world=world
    light=bpy.data.lights.new('FoliageReviewSun','SUN');light.energy=c['preview']['sun_energy'];light.angle=.03
    obj=bpy.data.objects.new('FoliageReviewSun',light);scene.collection.objects.link(obj);obj.rotation_euler=tuple(math.radians(v) for v in c['preview']['sun_euler_deg'])
    settings=c['preview']['views'][view];camera=bpy.data.cameras.new('FoliageReviewCamera');obj=bpy.data.objects.new('FoliageReviewCamera',camera);scene.collection.objects.link(obj)
    obj.location=settings['eye_m'];obj.rotation_euler=(Vector(settings['target_m'])-obj.location).to_track_quat('-Z','Y').to_euler();camera.lens=settings['lens_mm'];camera.clip_start=.05;camera.clip_end=10000;scene.camera=obj
    scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=c['preview']['samples'];scene.cycles.use_denoising=True
    scene.render.threads_mode='FIXED';scene.render.threads=c['preview']['threads'];scene.render.resolution_x,scene.render.resolution_y=c['preview']['resolution'];scene.render.resolution_percentage=100;scene.view_settings.view_transform='AgX'
    scene.render.filepath=str(image);bpy.ops.wm.save_as_mainfile(filepath=str(review));bpy.ops.wm.open_mainfile(filepath=str(review))
    result={'label':label,'view':view,'review_scene':review.name,'review_scene_sha256':sha(review),'source_blend_sha256':sha(source),'config_sha256':sha(HERE/'placement-config.json'),
        'preview_builder_sha256':sha(__file__),'materials':material_readback,'aircraft':aircraft_readback,'camera':settings,'renderer':'Cycles CPU','samples':c['preview']['samples'],
        'threads':c['preview']['threads'],'tree_instances':p['instance_count'],'sun_euler_deg':c['preview']['sun_euler_deg'],'sun_energy':c['preview']['sun_energy']}
    preflight.write_text(json.dumps(result,indent=2)+'\n');return result

def render_prepared(label):
    folder=HERE/'reviews';record=json.loads((folder/(label+'-prepared.json')).read_text());review=folder/record['review_scene'];image=folder/(label+'.png')
    assert label in ('aerial-corrected','lagoon') and sha(review)==record['review_scene_sha256'] and not image.exists()
    assert sha(__file__)==record['preview_builder_sha256'] and sha(HERE/'placement-config.json')==record['config_sha256']
    assert len(list(folder.glob('*.png')))<3,'Three-render cap includes first invalid preview'
    bpy.ops.wm.open_mainfile(filepath=str(review));assert Path(bpy.context.scene.render.filepath)==image
    bpy.ops.render.render(write_still=True)
    p=json.loads((HERE/'runtime-profile.json').read_text());source=HERE/p['source_blend'];bpy.ops.wm.open_mainfile(filepath=str(source));assert sha(source)==p['source_blend_sha256']
    result={**record,'image':image.name,'image_sha256':sha(image),'status':'COMPOSITION_REVIEW_ONLY','acceptance_eligible':False,
        'limits':['Authored green leaf/bark recipe approximation; not native Unreal shader equivalence','Flat preview water and source terrain materials are not final environment look','No runtime import, headset, LOD or frame-time acceptance','Frozen boarding aircraft is a scale reference only']}
    (folder/(label+'.json')).write_text(json.dumps(result,indent=2)+'\n');return result
