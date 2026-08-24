"""In-Blender helpers. Import from every NN_*.py script that runs inside Blender."""
import bpy, bmesh, os, sys, math, json
import numpy as np
from mathutils import Vector, Euler

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
if HERE not in sys.path: sys.path.insert(0, HERE)
from params import P, CAMERAS, DIAG_CAMERAS, SEED, SEAPLANE_WINGSPAN

COLLECTIONS = [
    "00_REFERENCE", "01_CAMERAS", "02_BLOCKOUT", "03_ISLAND_MACRO", "04_ARCH_CAVE",
    "05_CLIFF_DETAIL", "06_BEACH_SEABED", "07_ROCK_DEBRIS", "08_VEGETATION_SOURCE",
    "09_VEGETATION_INSTANCES", "10_WATER_PREVIEW", "11_LIGHTING", "12_COLLISION",
    "13_EXPORT", "REF_SCALE_ONLY",
]

# ------------------------------------------------------------------ scene setup
def ensure_collections():
    sc = bpy.context.scene
    made = {}
    for name in COLLECTIONS:
        c = bpy.data.collections.get(name)
        if c is None:
            c = bpy.data.collections.new(name)
        if name not in {ch.name for ch in sc.collection.children}:
            try: sc.collection.children.link(c)
            except RuntimeError: pass
        made[name] = c
    return made

def coll(name):
    c = bpy.data.collections.get(name)
    if c is None: c = ensure_collections()[name]
    return c

def clear_collection(name):
    """Remove only the objects this collection owns. Never touches anything else."""
    c = bpy.data.collections.get(name)
    if not c: return
    for ob in list(c.objects):
        c.objects.unlink(ob)
        if not ob.users_collection:
            data = ob.data
            bpy.data.objects.remove(ob, do_unlink=True)
            if data and data.users == 0:
                for lib in (bpy.data.meshes, bpy.data.curves, bpy.data.lights, bpy.data.cameras):
                    try:
                        if data.rna_type.identifier.lower() in str(lib): pass
                    except Exception: pass
                try: bpy.data.meshes.remove(data)
                except Exception: pass

def setup_units():
    sc = bpy.context.scene
    sc.unit_settings.system = 'METRIC'
    sc.unit_settings.scale_length = 1.0
    sc.unit_settings.length_unit = 'METERS'

# ------------------------------------------------------------------ mesh import
def mesh_from_arrays(name, verts, faces, colors=None, collection="03_ISLAND_MACRO",
                     shade_smooth=True, uv_smart=False):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts.tolist()], [], [tuple(f) for f in faces.tolist()])
    me.update()
    me.validate(verbose=False)
    ob = bpy.data.objects.new(name, me)
    coll(collection).objects.link(ob)
    if colors is not None:
        set_vertex_colors(ob, colors)
    if shade_smooth:
        for p in me.polygons: p.use_smooth = True
        # Marching cubes resolves a bedding step in one or two voxels. Fully smooth
        # normals average straight across that step, which turns every ledge into a
        # rounded tube - the "stacked pillows" look. Splitting normals above a
        # threshold angle keeps the flat bed faces flat and the contacts crisp,
        # while the macro form stays smooth.
        shade_auto_smooth(ob, math.radians(SMOOTH_ANGLE_DEG))
    return ob


SMOOTH_ANGLE_DEG = 34.0


def shade_auto_smooth(ob, angle):
    """Angle-limited smooth shading, without depending on a UI operator context."""
    me = ob.data
    try:
        me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), np.int8))
    except Exception:
        pass
    try:
        # Blender 4.1+ dropped mesh.use_auto_smooth; sharp edges are explicit now.
        import bmesh as _bm
        bm = _bm.new(); bm.from_mesh(me)
        n = 0
        for e in bm.edges:
            if len(e.link_faces) == 2:
                a = e.link_faces[0].normal.angle(e.link_faces[1].normal)
                if a > angle:
                    e.smooth = False; n += 1
        bm.to_mesh(me); bm.free()
        me.update()
        return n
    except Exception as exc:
        print("  ! auto-smooth failed:", exc)
        return 0

def set_vertex_colors(ob, colors, layer="MASKS"):
    """colors: (nverts,4) float array -> a POINT/FLOAT_COLOR attribute (exports as vertex colour)."""
    me = ob.data
    att = me.color_attributes.get(layer)
    if att is None:
        att = me.color_attributes.new(name=layer, type='FLOAT_COLOR', domain='POINT')
    flat = np.asarray(colors, np.float32).ravel()
    att.data.foreach_set("color", flat)
    me.update()
    return att

def npz_into_scene(path, name, collection, shade_smooth=True):
    d = np.load(path)
    ob = mesh_from_arrays(name, d["verts"], d["faces"],
                          d["colors"] if "colors" in d.files else None,
                          collection=collection, shade_smooth=shade_smooth)
    if "cavity" in d.files:
        set_vertex_colors(ob, d["cavity"], layer="CAVITY")
    return ob

# --------------------------------------------------------------------- cameras
def make_camera(name, spec):
    cam = bpy.data.cameras.get(name) or bpy.data.cameras.new(name)
    ob = bpy.data.objects.get(name)
    if ob is None or ob.type != 'CAMERA':
        ob = bpy.data.objects.new(name, cam)
        coll("01_CAMERAS").objects.link(ob)
    ob.data = cam
    ob.location = spec["loc"]
    ob.rotation_euler = Euler([math.radians(a) for a in spec["rot"]], 'XYZ')
    if spec.get("ortho"):
        cam.type = 'ORTHO'; cam.ortho_scale = spec["ortho"]
    else:
        cam.type = 'PERSP'; cam.sensor_fit = 'HORIZONTAL'
        cam.sensor_width = 36.0; cam.lens = spec.get("lens", 35.0)
    cam.clip_start = 0.10; cam.clip_end = 4000.0
    ob["res_x"], ob["res_y"] = spec["res"]
    if spec.get("ref"): ob["ref"] = spec["ref"]
    return ob

def build_cameras():
    for n, s in CAMERAS.items(): make_camera(n, s)
    for n, s in DIAG_CAMERAS.items(): make_camera(n, s)

def hfov_deg(cam_ob):
    c = cam_ob.data
    if c.type == 'ORTHO': return None
    return math.degrees(2*math.atan(0.5*c.sensor_width/c.lens))

# ------------------------------------------------------------------ scale proxies
def build_scale_proxies():
    clear_collection("REF_SCALE_ONLY")
    c = coll("REF_SCALE_ONLY")
    # 1 m cube at the origin of the beach
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(P["beach_centre"][0]-14, P["beach_centre"][1], 4.0))
    cube = bpy.context.active_object; cube.name = "NOEXPORT_ScaleCube_1m"
    _relink(cube, c)
    # player capsule 1.8 m
    bpy.ops.mesh.primitive_cylinder_add(radius=0.28, depth=1.8,
        location=(P["beach_centre"][0]-10, P["beach_centre"][1], 4.3))
    cap = bpy.context.active_object; cap.name = "NOEXPORT_PlayerCapsule_1m8"
    _relink(cap, c)
    # the real Savoia S.21, 11.5 m wingspan (assets/Seaplane_S21.blend)
    plane = _seaplane("NOEXPORT_SeaplaneProxy")
    _relink(plane, c)
    plane.location = SEAPLANE_POSE["loc"]
    plane.rotation_euler = Euler([math.radians(a) for a in SEAPLANE_POSE["rot"]], 'XYZ')
    return c

def _relink(ob, target):
    for cc in list(ob.users_collection): cc.objects.unlink(ob)
    target.objects.link(ob)

SEAPLANE_ASSET = os.path.join(ROOT, "assets", "Seaplane_S21.blend")
SEAPLANE_SRC_OBJ = "NOEXPORT_Seaplane_S21"
# Airborne over the lagoon, matching REF_04 and REF_06: both show the aircraft
# above the water heading roughly -X with a little nose-toward-camera yaw.
# The asset's origin is at the float keels and its nose is along -Y.
# Moored where REF_03 actually looks: the camera sits at (2.3, 20.8) facing bearing
# 50 degrees, so the old position at (-6, 24) was behind its left shoulder and the
# hero frame had thirty per cent of its area as empty water. The reference puts the
# plane on the water just off the beach.
# z is the bottom of the floats: the asset is built with its origin there, so
# 2.9 m parked it in mid-air. -0.35 sits it in the water.
SEAPLANE_POSE = dict(loc=(22.0, 46.0, -0.35), rot=(0.0, 0.0, -118.0))


def _seaplane(name):
    """Append the Savoia S.21 asset built by scripts/18_seaplane_asset.py.

    Falls back to the old block proxy if the asset has not been generated, so a
    fresh clone still produces a scale reference of the right size.
    """
    if os.path.exists(SEAPLANE_ASSET):
        try:
            with bpy.data.libraries.load(SEAPLANE_ASSET, link=False) as (src, dst):
                if SEAPLANE_SRC_OBJ not in src.objects:
                    raise KeyError(SEAPLANE_SRC_OBJ + " not in asset")
                dst.objects = [SEAPLANE_SRC_OBJ]
            ob = dst.objects[0]
            ob.name = name
            for cc in list(ob.users_collection): cc.objects.unlink(ob)
            coll("REF_SCALE_ONLY").objects.link(ob)
            return ob
        except Exception as e:
            print("  ! seaplane asset load failed, using block proxy:", e)
    return _seaplane_blocks(name)


def _seaplane_blocks(name):
    """Blocky stand-in for an ~11.5 m span single-engine floatplane."""
    W = SEAPLANE_WINGSPAN
    bm = bmesh.new()
    def box(cx, cy, cz, sx, sy, sz):
        m = bmesh.new()
        bmesh.ops.create_cube(m, size=1.0)
        bmesh.ops.scale(m, vec=Vector((sx, sy, sz)), verts=m.verts)
        bmesh.ops.translate(m, vec=Vector((cx, cy, cz)), verts=m.verts)
        me = bpy.data.meshes.new("tmp"); m.to_mesh(me); m.free()
        bm.from_mesh(me); bpy.data.meshes.remove(me)
    box(0, 0, 0.55, 1.05, 8.0, 1.05)          # fuselage
    box(0, 0.9, 1.45, W, 1.55, 0.20)          # upper wing
    box(0, 0.6, 0.10, W*0.78, 1.30, 0.18)     # lower wing
    box(0, -3.5, 1.25, 3.4, 0.9, 0.16)        # tailplane
    box(0, -3.6, 1.85, 0.14, 1.2, 1.3)        # fin
    box(-1.9, 0.4, -0.85, 0.9, 5.2, 0.85)     # float L
    box(1.9, 0.4, -0.85, 0.9, 5.2, 0.85)      # float R
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me)
    mat = bpy.data.materials.get("MAT_Proxy_Red") or bpy.data.materials.new("MAT_Proxy_Red")
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (0.55, 0.045, 0.03, 1)
        bsdf.inputs["Roughness"].default_value = 0.35
    me.materials.append(mat)
    coll("REF_SCALE_ONLY").objects.link(ob)
    return ob

# -------------------------------------------------------------------- lighting
def build_lighting(sun_elev=52.0, sun_azim=-38.0, strength=4.2):
    clear_collection("11_LIGHTING")
    c = coll("11_LIGHTING")
    sd = bpy.data.lights.get("SUN_Key") or bpy.data.lights.new("SUN_Key", 'SUN')
    sd.energy = strength; sd.angle = math.radians(1.6)
    sd.color = (1.0, 0.965, 0.90)
    ob = bpy.data.objects.get("SUN_Key")
    if ob is None:
        ob = bpy.data.objects.new("SUN_Key", sd); c.objects.link(ob)
    ob.data = sd
    ob.rotation_euler = Euler((math.radians(90 - sun_elev), 0, math.radians(sun_azim)), 'XYZ')
    ob.location = (0, 0, 200)
    build_world()
    return c

def build_world(horizon=(0.52, 0.72, 0.92), zenith=(0.10, 0.30, 0.72), strength=1.5):
    w = bpy.data.worlds.get("WORLD_Tropical") or bpy.data.worlds.new("WORLD_Tropical")
    bpy.context.scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld"); out.location = (600, 0)
    bg = nt.nodes.new("ShaderNodeBackground"); bg.location = (400, 0)
    bg.inputs["Strength"].default_value = strength
    ramp = nt.nodes.new("ShaderNodeValToRGB"); ramp.location = (150, 0)
    ramp.color_ramp.interpolation = 'EASE'
    e = ramp.color_ramp.elements
    e[0].position = 0.44; e[0].color = (*horizon, 1)
    e[1].position = 0.62; e[1].color = (*zenith, 1)
    sea = ramp.color_ramp.elements.new(0.40); sea.color = (0.06, 0.18, 0.34, 1)
    mapr = nt.nodes.new("ShaderNodeMapRange"); mapr.location = (-60, 0)
    mapr.inputs[1].default_value = -1.0; mapr.inputs[2].default_value = 1.0
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); sep.location = (-260, 0)
    tex = nt.nodes.new("ShaderNodeTexCoord"); tex.location = (-450, 0)
    nt.links.new(tex.outputs["Generated"], sep.inputs[0])
    nt.links.new(sep.outputs["Z"], mapr.inputs[0])
    nt.links.new(mapr.outputs[0], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    return w

# --------------------------------------------------------------------- materials
def clay_material(name="MAT_Clay", color=(0.62, 0.60, 0.57)):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    n = m.node_tree.nodes.get("Principled BSDF")
    if n:
        n.inputs["Base Color"].default_value = (*color, 1)
        n.inputs["Roughness"].default_value = 0.88
        try: n.inputs["Specular IOR Level"].default_value = 0.22
        except Exception: pass
    return m

def assign_material(ob, mat, slot=0):
    if len(ob.data.materials) <= slot:
        ob.data.materials.append(mat)
    else:
        ob.data.materials[slot] = mat

# ---------------------------------------------------------------------- render
def setup_render(engine="CYCLES", samples=48, gpu=True):
    try:
        bpy.context.scene.cycles.feature_set = 'EXPERIMENTAL'
    except Exception:
        pass
    sc = bpy.context.scene
    sc.render.engine = engine
    if engine == "CYCLES":
        prefs = bpy.context.preferences.addons["cycles"].preferences
        if gpu:
            try:
                prefs.compute_device_type = 'METAL'; prefs.get_devices()
                for d in prefs.devices: d.use = (d.type == 'METAL')
                sc.cycles.device = 'GPU'
            except Exception:
                sc.cycles.device = 'CPU'
        else:
            sc.cycles.device = 'CPU'
        sc.cycles.samples = samples
        sc.cycles.use_denoising = True
        sc.cycles.max_bounces = 6
        sc.cycles.diffuse_bounces = 3
        sc.cycles.transmission_bounces = 6
        sc.cycles.caustics_reflective = False
        # Refractive caustics ON. This is not a nicety: with it off Cycles culls
        # every light -> refraction -> diffuse -> camera path, which means sunlight
        # never reaches the lagoon FLOOR through the water surface. The floor then
        # renders unlit, and the water above it comes back as an opaque dark teal
        # sheet no matter how the transmission is tuned. It is also what puts the
        # dancing light on the sand.
        sc.cycles.caustics_refractive = True
        if hasattr(sc.cycles, "blur_caustics"):
            sc.cycles.blur_caustics = 0.35      # tame the fireflies
        sc.cycles.transmission_bounces = 8
    sc.render.image_settings.file_format = 'PNG'
    sc.render.film_transparent = False
    # DO NOT touch view_transform / look / exposure here. scripts/12_lighting.py owns
    # the colour pipeline and writes it into the .blend; this function used to force
    # AgX Punchy at exposure 0 on every render, which silently discarded the whole
    # grade and capped the brightest rock ~30 sRGB levels below the reference.
    if not sc.view_settings.view_transform:
        sc.view_settings.view_transform = 'Standard' 

def render_camera(cam_name, out_path, scale=1.0, samples=None):
    sc = bpy.context.scene
    ob = bpy.data.objects.get(cam_name)
    if ob is None: raise RuntimeError(f"no camera {cam_name}")
    sc.camera = ob
    rx, ry = ob.get("res_x", 960), ob.get("res_y", 540)
    sc.render.resolution_x = max(4, int(rx*scale)); sc.render.resolution_y = max(4, int(ry*scale))
    sc.render.resolution_percentage = 100
    if samples is not None and sc.render.engine == 'CYCLES': sc.cycles.samples = samples
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    sc.render.filepath = out_path
    bpy.ops.render.render(write_still=True)
    return out_path

def save_blend(path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=path)
    return path
