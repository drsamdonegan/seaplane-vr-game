"""Author the isolated pine pilot through Blender MCP, including texture preparation."""
from pathlib import Path
from collections import deque
import hashlib
import json
import math
import bpy
import numpy as np
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[2]
PROFILE = ROOT / 'scripts/game/canopy_detail_profile.json'

def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8-sig'))

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def pixels(image):
    data = np.empty(len(image.pixels), np.float32)
    image.pixels.foreach_get(data)
    return data.reshape(image.size[1], image.size[0], 4)

def save_image(name, values, output, color_space, size):
    # The 16-bit source PNGs load as scene-linear float buffers. Keep that domain
    # during preparation so PNG saving performs the single intended sRGB encoding.
    image = bpy.data.images.new(name, width=values.shape[1], height=values.shape[0], alpha=True, float_buffer=True)
    image.colorspace_settings.name = color_space
    image.alpha_mode = 'STRAIGHT'
    image.pixels.foreach_set(np.asarray(values, np.float32).ravel())
    image.update()
    image.scale(*size)
    image.filepath_raw = str(output / (name + '.png'))
    image.file_format = 'PNG'
    image.save()
    expected = pixels(image)
    loaded = bpy.data.images.load(image.filepath_raw, check_existing=False)
    loaded.colorspace_settings.name = color_space
    actual = pixels(loaded)
    if color_space == 'sRGB' and not loaded.is_float:
        rgb = actual[..., :3]
        actual[..., :3] = np.where(rgb <= .04045, rgb/12.92, ((rgb+.055)/1.055)**2.4)
    # RGB under zero alpha is undefined; verify visible texels and all opacity.
    visible = expected[...,3] > .98
    error = max(float(np.max(np.abs(actual[visible,:3]-expected[visible,:3]))), float(np.max(np.abs(actual[...,3]-expected[...,3]))))
    assert error < .01, f'Texture color-space round trip failed: {name} {error}'
    bpy.data.images.remove(loaded)
    return image

def prepare_textures(p, out):
    manifest = read(ROOT / p['source_manifest'])
    images = {}
    for row in manifest['files']:
        path = ROOT / row['path']
        assert sha(path) == row['sha256'], 'Texture source changed'
        image = bpy.data.images.load(str(path), check_existing=False)
        image.colorspace_settings.name = 'sRGB' if '_diff_' in path.name else 'Non-Color'
        images[path.name] = image
    diffuse = pixels(images['pine_tree_01_twig_diff_4k.png'])
    alpha = pixels(images['pine_tree_01_twig_alpha_4k.png'])
    normal = pixels(images['pine_tree_01_twig_nor_gl_4k.png'])
    assert diffuse.shape == alpha.shape == normal.shape == (4096, 4096, 4)
    x0, y0, x1, y1 = p['twig_crop_pixels_xyxy_top_left']
    region = (slice(4096-y1, 4096-y0), slice(x0, x1))
    color = diffuse[region].copy()
    opacity = alpha[region][..., 0].copy()
    # Remove atlas padding connected to the crop edge; retain the isolated needle sprig.
    mask = opacity > 0.05
    outside = np.zeros(mask.shape, bool)
    queue = deque()
    h, w = mask.shape
    for x in range(w):
        for y in (0, h-1):
            if mask[y, x]:
                outside[y, x] = True
                queue.append((y, x))
    for y in range(h):
        for x in (0, w-1):
            if mask[y, x] and not outside[y, x]:
                outside[y, x] = True
                queue.append((y, x))
    while queue:
        y, x = queue.popleft()
        for yy, xx in ((y-1, x), (y+1, x), (y, x-1), (y, x+1)):
            if 0 <= yy < h and 0 <= xx < w and mask[yy, xx] and not outside[yy, xx]:
                outside[yy, xx] = True
                queue.append((yy, xx))
    opacity[outside] = 0
    assert 0.08 < float(np.mean(opacity > p['alpha_clip'])) < 0.55, 'Wrong twig crop/opacity'
    color[..., 3] = opacity
    needle = save_image('T_PineNeedle_RGBA', color, out, 'sRGB', p['twig_output_pixels'])
    n = normal[region].copy()
    n[..., 3] = 1
    needle_normal = save_image('T_PineNeedle_NormalGL', n, out, 'Non-Color', p['twig_output_pixels'])
    bark_diff = images['pine_tree_01_bark_diff_4k.png']
    bark_normal = images['pine_tree_01_bark_nor_gl_4k.png']
    bark = save_image('T_PineBark_BaseColor', pixels(bark_diff), out, 'sRGB', p['bark_output_pixels'])
    bark_n = save_image('T_PineBark_NormalGL', pixels(bark_normal), out, 'Non-Color', p['bark_output_pixels'])
    return (needle, needle_normal, bark, bark_n), {'needle_alpha_coverage': float(np.mean(opacity > p['alpha_clip'])), 'removed_border_padding_pixels': int(outside.sum()), 'original_bark_size': list(bark_diff.size)}

def material(name, diffuse, normal, roughness, p, leaf=False):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    bsdf = nodes.get('Principled BSDF')
    texture = nodes.new('ShaderNodeTexImage')
    texture.image = diffuse
    links.new(texture.outputs['Color'], bsdf.inputs['Base Color'])
    bsdf.inputs['Roughness'].default_value = roughness
    bsdf.inputs['Specular IOR Level'].default_value = 0.2
    n = nodes.new('ShaderNodeTexImage')
    n.image = normal
    norm = nodes.new('ShaderNodeNormalMap')
    links.new(n.outputs['Color'], norm.inputs['Color'])
    links.new(norm.outputs['Normal'], bsdf.inputs['Normal'])
    if leaf:
        mix = nodes.new('ShaderNodeMixRGB')
        mix.blend_type = 'MULTIPLY'
        mix.inputs[0].default_value = 1
        mix.inputs[2].default_value = p['leaf_tint_linear']
        links.new(texture.outputs['Color'], mix.inputs[1])
        links.new(mix.outputs[0], bsdf.inputs['Base Color'])
        threshold = nodes.new('ShaderNodeMath')
        threshold.operation = 'GREATER_THAN'
        threshold.inputs[1].default_value = p['alpha_clip']
        links.new(texture.outputs['Alpha'], threshold.inputs[0])
        links.new(threshold.outputs[0], bsdf.inputs['Alpha'])
        mat.surface_render_method = 'DITHERED'
    return mat

class Mesh:
    def __init__(self):
        self.v, self.f, self.uv, self.roles, self.smooth = [], [], [], [], []

    def face(self, indices, uv, role, smooth=True):
        self.f.append(indices)
        self.uv.append(uv)
        self.roles.append(role)
        self.smooth.append(smooth)

    def tube(self, path, radii, sides, tile):
        points = [Vector(v) for v in path]
        first = len(self.v)
        distance = [0]
        for i, center in enumerate(points):
            tangent = (points[min(i+1, len(points)-1)] - points[max(i-1, 0)]).normalized()
            u = tangent.cross(Vector((0, 1, 0))).normalized()
            if u.length < .5:
                u = tangent.cross(Vector((1, 0, 0))).normalized()
            v = tangent.cross(u).normalized()
            if i:
                distance.append(distance[-1] + (center-points[i-1]).length)
            for j in range(sides):
                angle = j * math.tau / sides
                radius = float(radii[i]) * (1 + .07*math.sin(j*3.0+i*.7))
                self.v.append(tuple(center + radius*(math.cos(angle)*u + math.sin(angle)*v)))
        for i in range(len(points)-1):
            for j in range(sides):
                a = first+i*sides+j
                b = first+i*sides+(j+1)%sides
                c, d = b+sides, a+sides
                u0, u1 = j/sides, (j+1)/sides
                v0, v1 = distance[i]/tile, distance[i+1]/tile
                self.face([a,b,c], [(u0,v0),(u1,v0),(u1,v1)], 0)
                self.face([a,c,d], [(u0,v0),(u1,v1),(u0,v1)], 0)
        # Caps remain out of the playable ground at the root and under foliage at tips.
        for ring, reverse in ((0, True), (len(points)-1, False)):
            for j in range(1, sides-1):
                indices = [first+ring*sides, first+ring*sides+j, first+ring*sides+j+1]
                if reverse:
                    indices.reverse()
                self.face(indices, [(0,0),(1,0),(1,1)], 0, False)

    def twig(self, base, direction, roll, length, width, planes):
        axis = Vector(direction).normalized()
        right = axis.cross(Vector((0,0,1))).normalized()
        if right.length < .5:
            right = axis.cross(Vector((0,1,0))).normalized()
        normal = right.cross(axis).normalized()
        for plane in range(planes):
            angle = roll + plane*math.pi*.5
            u = math.cos(angle)*right + math.sin(angle)*normal
            origin = Vector(base)
            a = len(self.v)
            self.v.extend([tuple(origin-u*width/2), tuple(origin+u*width/2), tuple(origin+axis*length+u*width/2), tuple(origin+axis*length-u*width/2)])
            self.face([a,a+1,a+2], [(0,0),(1,0),(1,1)], 1, False)
            self.face([a,a+2,a+3], [(0,0),(1,1),(0,1)], 1, False)

    def finish(self, name, materials, collection):
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(self.v, [], self.f)
        mesh.update()
        for mat in materials:
            mesh.materials.append(mat)
        uv = mesh.uv_layers.new(name='UVMap')
        for index, polygon in enumerate(mesh.polygons):
            polygon.material_index = self.roles[index]
            polygon.use_smooth = self.smooth[index]
            for loop, value in zip(polygon.loop_indices, self.uv[index]):
                uv.data[loop].uv = value
        obj = bpy.data.objects.new(name, mesh)
        collection.objects.link(obj)
        return obj

def skeleton(p):
    rng = np.random.default_rng(p['seed'])
    h, radius = p['height_m'], p['crown_radius_m']
    lx, ly = p['trunk_lean_m']
    trunk = [(lx*t*t, ly*t*t, h*.76*t) for t in np.linspace(0,1,10)]
    wood = [(trunk, [p['trunk_radius_m']*(1-.9*t)**.7 for t in np.linspace(0,1,10)], True)]
    twigs = []
    for major in range(p['major_branches']):
        angle = major*math.tau/p['major_branches'] + rng.uniform(-.16,.16)
        radial = Vector((math.cos(angle),math.sin(angle),0))
        tangent = Vector((-radial.y,radial.x,0))
        reach = radius*rng.uniform(.70,1.0)
        z = h*rng.uniform(.75,.87)
        start = Vector((lx*.40,ly*.40,h*rng.uniform(.33,.57)))
        end = radial*reach + Vector((lx,ly,z))
        middle = start.lerp(end,.55) + Vector((0,0,.5))
        wood.append(([start,middle,end], [.14,.075,.02], False))
        for secondary in range(p['secondary_branches']):
            t = .47 + secondary*.16
            joint = middle.lerp(end,max(0,(t-.5)*2)) if t>=.5 else start.lerp(middle,t*2)
            sign = -1 if secondary%2 else 1
            spread = rng.uniform(.42,.85)
            secondary_end = joint + tangent*sign*spread + radial*rng.uniform(.15,.50) + Vector((0,0,rng.uniform(.2,.65)))
            wood.append(([joint,joint.lerp(secondary_end,.55)+Vector((0,0,.15)),secondary_end], [.045,.022,.006], False))
            for terminal in range(p['terminal_branches']):
                lateral = (terminal-1)*rng.uniform(.25,.45)
                tip = secondary_end + tangent*lateral + radial*rng.uniform(-.20,.28) + Vector((0,0,rng.uniform(-.1,.22)))
                base = joint.lerp(secondary_end,.60)
                wood.append(([base,base.lerp(tip,.5),tip], [.018,.010,.002], False))
                for _ in range(p['twigs_per_terminal']):
                    azimuth = rng.uniform(0,math.tau)
                    elevation = rng.uniform(.0,1.05)
                    direction = np.array((math.cos(azimuth)*math.cos(elevation),math.sin(azimuth)*math.cos(elevation),math.sin(elevation)))
                    base = np.asarray(tip) + rng.normal(0,[.22,.22,.12])
                    twigs.append((base,direction,rng.uniform(0,math.tau),rng.uniform(*p['twig_length_m'])))
    return wood,twigs

def main():
    p = read(PROFILE)
    assert p['campaign_status'] == 'ACTIVE', 'This authoring campaign is parked; no fourth attempt'
    assert bpy.data.filepath == '' and not bpy.data.is_dirty
    assert set(bpy.data.objects.keys()) == {'Camera','Cube','Light'}, 'Inspect fresh factory scene first'
    out = ROOT / p['destination']
    assert not out.exists(), 'Retain prior candidate'
    out.mkdir(parents=True)
    textures, texture_stats = prepare_textures(p,out)
    materials = [material('M_PineBark',textures[2],textures[3],p['roughness_bark'],p), material('M_PineNeedles',textures[0],textures[1],p['roughness_leaf'],p,True)]
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj,do_unlink=True)
    collection = bpy.data.collections.new('CanopyDetailPilot')
    bpy.context.scene.collection.children.link(collection)
    bpy.context.scene.unit_settings.system = 'METRIC'
    bpy.context.scene.unit_settings.scale_length = 1
    wood,twigs = skeleton(p)
    rows = []
    for lod, setting in enumerate(p['lods']):
        builder = Mesh()
        for path,radii,trunk in wood:
            builder.tube(path,radii,setting['wood_sides'] if trunk else setting['branch_sides'],p['bark_uv_tile_m'])
        for base,direction,roll,length in twigs[::setting['twig_stride']]:
            length *= setting['twig_scale']
            builder.twig(base,direction,roll,length,length*p['twig_width_ratio'],setting['twig_planes'])
        name = p['object_name'] + ('' if lod==0 else '_LOD'+str(lod))
        obj = builder.finish(name,materials,collection)
        obj.hide_render = lod != 0
        obj.hide_set(lod != 0)
        mesh = obj.data
        values = np.asarray(builder.v)
        assert np.isfinite(values).all() and len(mesh.uv_layers)==1 and len(mesh.materials)==2
        assert all(poly.area>1e-10 for poly in mesh.polygons), 'Degenerate geometry'
        rows.append({'name':name,'lod':lod,'triangles':len(mesh.polygons),'vertices':len(mesh.vertices),'bounds_m':[values.min(axis=0).tolist(),values.max(axis=0).tolist()],'twig_count':len(twigs[::setting['twig_stride']])})
    # Preview is saved separately from export selection; only four named meshes are assets.
    preview = p['preview']
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    scene.cycles.samples = preview['samples']
    scene.cycles.use_denoising = True
    scene.render.resolution_x,scene.render.resolution_y = preview['resolution']
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'PNG'
    scene.view_settings.view_transform = 'AgX'
    world = bpy.data.worlds.new('PineReviewWorld')
    world.use_nodes = True
    world.node_tree.nodes['Background'].inputs['Color'].default_value = (.45,.58,.73,1)
    world.node_tree.nodes['Background'].inputs['Strength'].default_value = preview['world_strength']
    scene.world = world
    sun_data = bpy.data.lights.new('PineReviewSun','SUN')
    sun_data.energy = preview['sun_energy']
    sun_data.angle = math.radians(2)
    sun = bpy.data.objects.new('PineReviewSun',sun_data)
    scene.collection.objects.link(sun)
    sun.rotation_euler = [math.radians(v) for v in preview['sun_rotation_deg']]
    camera_data = bpy.data.cameras.new('PineReviewCamera')
    camera = bpy.data.objects.new('PineReviewCamera',camera_data)
    scene.collection.objects.link(camera)
    camera.location = preview['camera_m']
    camera.rotation_euler = (Vector(preview['target_m'])-camera.location).to_track_quat('-Z','Y').to_euler()
    camera_data.lens = preview['lens_mm']
    scene.camera = camera
    bpy.ops.mesh.primitive_plane_add(size=200, location=(0,0,-.02))
    ground = bpy.context.object
    ground.name = 'PineReviewGround'
    ground_mat = bpy.data.materials.new('PineReviewGroundMaterial')
    ground_mat.diffuse_color = (.26,.26,.22,1)
    ground.data.materials.append(ground_mat)
    for img in textures:
        img.filepath = '//' + Path(img.filepath_raw).name
    texture_hashes = {Path(img.filepath).name:sha(out/Path(img.filepath).name) for img in textures}
    blend = out/'UmbrellaPine_Pilot.blend'
    bpy.ops.wm.save_as_mainfile(filepath=str(blend),compress=True)
    bpy.ops.wm.open_mainfile(filepath=str(blend),use_scripts=False)
    assert all(bpy.data.objects[row['name']].type=='MESH' for row in rows)
    report = {'schema':'canopy-detail-author-v1','result':'SAVED_REOPENED','profile_sha256':sha(PROFILE),'script_sha256':sha(__file__),'source_manifest_sha256':sha(ROOT/p['source_manifest']),'blend':blend.relative_to(ROOT).as_posix(),'blend_sha256':sha(blend),'textures':texture_hashes,'texture_preparation':texture_stats,'wood_paths':len(wood),'lods':rows,'production_changed':False,'production_accepted':False}
    (out/'author.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    return report
