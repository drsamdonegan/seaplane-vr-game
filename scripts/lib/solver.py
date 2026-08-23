"""In-Blender silhouette fitting: fast Workbench renders + IoU against reference masks."""
import bpy, bmesh, os, sys, math, json, time
import numpy as np
from mathutils import Euler

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path: sys.path.insert(0, HERE)
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
TMP = os.path.join(ROOT, "renders/diagnostics/_fit")


def setup_silhouette_render():
    """Workbench, flat single colour, white world -> a binary silhouette in ~0.1 s."""
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_WORKBENCH'
    sh = sc.display.shading
    sh.light = 'FLAT'
    sh.color_type = 'SINGLE'
    sh.single_color = (0.0, 0.0, 0.0)
    sh.show_specular_highlight = False
    sh.show_cavity = False
    sc.render.film_transparent = True          # background -> alpha 0
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_mode = 'RGBA'
    sc.render.resolution_percentage = 100
    sc.view_settings.view_transform = 'Standard'
    os.makedirs(TMP, exist_ok=True)


FIT_OBJ = "NOEXPORT_FitClip"

def build_fit_geometry(sources=("SM_Island_Macro", "SM_Island_Seabed"), waterline=0.0):
    """A single mesh = (island + seabed) clipped to z >= waterline.

    The sea hides everything below it, so clipping at the waterline is exactly what
    a camera above the water sees. Without it the silhouette metric is inflated by
    submerged rock that no reference image can show.
    """
    old = bpy.data.objects.get(FIT_OBJ)
    if old:
        me = old.data
        bpy.data.objects.remove(old, do_unlink=True)
        if me and me.users == 0: bpy.data.meshes.remove(me)
    srcs = [bpy.data.objects[n] for n in sources if n in bpy.data.objects]
    if not srcs: return None
    bm = bmesh.new()
    dg = bpy.context.evaluated_depsgraph_get()
    for o in srcs:
        bm.from_object(o, dg)
    bmesh.ops.bisect_plane(bm, geom=list(bm.verts)+list(bm.edges)+list(bm.faces),
                           plane_co=(0, 0, waterline), plane_no=(0, 0, 1), clear_inner=True)
    me = bpy.data.meshes.new(FIT_OBJ)
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(FIT_OBJ, me)
    c = bpy.data.collections.get("00_REFERENCE") or bpy.context.scene.collection
    c.objects.link(ob)
    return ob


def isolate(names_visible):
    """Only these objects render."""
    for ob in bpy.data.objects:
        if ob.type == 'MESH':
            ob.hide_render = (ob.name not in names_visible)


def render_mask(cam_name, w, h):
    sc = bpy.context.scene
    sc.camera = bpy.data.objects[cam_name]
    sc.render.resolution_x = int(w); sc.render.resolution_y = int(h)
    p = os.path.join(TMP, "fit.png")
    sc.render.filepath = p[:-4]
    bpy.ops.render.render(write_still=True)
    img = bpy.data.images.load(p, check_existing=False)
    px = np.empty(len(img.pixels), np.float32)
    img.pixels.foreach_get(px)
    bpy.data.images.remove(img)
    a = px.reshape(int(h), int(w), 4)[::-1, :, 3]      # alpha, flip vertically
    return a > 0.5


_MASK_CACHE = {}
def ref_mask(name, w, h):
    key = (name, w, h)
    if key in _MASK_CACHE: return _MASK_CACHE[key]
    p = os.path.join(ROOT, "references/masks", f"{name}_island.png")
    img = bpy.data.images.load(p, check_existing=False)
    W, H, CH = img.size[0], img.size[1], img.channels
    px = np.empty(len(img.pixels), np.float32); img.pixels.foreach_get(px)
    bpy.data.images.remove(img)
    a = px.reshape(H, W, CH)[::-1, :, 0] > 0.5
    yi = (np.linspace(0, H-1, int(h))).astype(int)
    xi = (np.linspace(0, W-1, int(w))).astype(int)
    m = a[yi][:, xi]
    _MASK_CACHE[key] = m
    return m


def iou(a, b):
    u = (a | b).sum()
    return float((a & b).sum()/u) if u else 0.0


def balanced_iou(a, b):
    """Mean of IoU(land) and IoU(void).

    Plain land-IoU is biased: on the enclosed views the reference land mask covers
    90%+ of the frame, so "add more rock everywhere" always scores better and the
    optimiser will happily close the lagoon, pinch the channel and delete the
    interior overhang. Scoring the negative space equally removes that bias -
    the lagoon opening, the sky gap and the arch aperture become real targets.
    """
    return 0.5*iou(a, b) + 0.5*iou(~a, ~b)


# ------------------------------------------------------------------ parameters
class Knob:
    def __init__(self, name, get, set_, step, lo=None, hi=None):
        self.name, self.get, self.set, self.step = name, get, set_, step
        self.lo, self.hi = lo, hi
    def clamp(self, v):
        if self.lo is not None: v = max(self.lo, v)
        if self.hi is not None: v = min(self.hi, v)
        return v


# Physically meaningful limits, so the fit cannot "solve" a wrong island by
# flying a sea-level camera up into the air.
CAM_BOUNDS = {
    "CAM_REF_01_EXTERIOR_WIDE":   {"z": (5.0, 16.0), "y": (-1400.0, -700.0)},
    "CAM_REF_02_ARCH_APPROACH":   {"z": (1.5, 6.0), "y": (-200.0, -100.0)},
    "CAM_REF_03_INTERIOR_UPWARD": {"z": (1.4, 3.0), "x": (-6.0, 30.0), "y": (8.0, 40.0)},
    "CAM_REF_05_CAVE_PASSAGE":    {"z": (1.2, 3.0), "x": (-14.0, 18.0), "y": (-78.0, -22.0)},
    "CAM_REF_04_LAGOON_TOPDOWN":  {"z": (70.0, 220.0)},
    "CAM_REF_06_ISLAND_AERIAL":   {"z": (110.0, 380.0)},
}

def cam_knobs(cam_name, dx=6.0, dy=18.0, dz=4.0, dpitch=1.6, dyaw=1.4, dlens=1.6,
              lens=True, allow=("x", "y", "z", "pitch", "yaw", "lens")):
    ob = bpy.data.objects[cam_name]
    B = CAM_BOUNDS.get(cam_name, {})
    K = []
    def mk(i, name, step):
        lo, hi = B.get(name, (None, None))
        K.append(Knob(f"{cam_name}.{name}",
                      lambda i=i: ob.location[i],
                      lambda v, i=i: ob.location.__setitem__(i, v), step, lo, hi))
    if "x" in allow: mk(0, "x", dx)
    if "y" in allow: mk(1, "y", dy)
    if "z" in allow: mk(2, "z", dz)
    if "pitch" in allow:
        K.append(Knob(f"{cam_name}.pitch",
                      lambda: math.degrees(ob.rotation_euler[0]),
                      lambda v: ob.rotation_euler.__setitem__(0, math.radians(v)), dpitch, 0.0, 179.0))
    if "yaw" in allow:
        K.append(Knob(f"{cam_name}.yaw",
                      lambda: math.degrees(ob.rotation_euler[2]),
                      lambda v: ob.rotation_euler.__setitem__(2, math.radians(v)), dyaw))
    if lens and "lens" in allow and ob.data.type == 'PERSP':
        K.append(Knob(f"{cam_name}.lens", lambda: ob.data.lens,
                      lambda v: setattr(ob.data, "lens", v), dlens, 8.0, 200.0))
    return K


def obj_scale_knobs(obj_names, xy=True, z=True, sxy=0.05, sz=0.06):
    obs = [bpy.data.objects[n] for n in obj_names if n in bpy.data.objects]
    K = []
    if xy:
        K.append(Knob("island.xy",
                      lambda: obs[0].scale[0],
                      lambda v: [ (o.scale.__setitem__(0, v), o.scale.__setitem__(1, v)) for o in obs ],
                      sxy, 0.45, 2.4))
    if z:
        K.append(Knob("island.z", lambda: obs[0].scale[2],
                      lambda v: [ o.scale.__setitem__(2, v) for o in obs ], sz, 0.45, 3.2))
    return K


def coordinate_descent(objective, knobs, passes=4, shrink=0.55, verbose=True):
    for k in knobs:                       # pull any out-of-range start into range
        v = k.get()
        if k.clamp(v) != v: k.set(k.clamp(v))
    best = objective()
    if verbose: print(f"    start score {best:.4f}", flush=True)
    stale = 0
    for p in range(passes):
        improved = False
        for k in knobs:
            base = k.get()
            for sgn in (+1, -1):
                v = k.clamp(base + sgn*k.step)
                if abs(v - base) < 1e-9: continue
                k.set(v)
                s = objective()
                if s > best + 1e-5:
                    best = s; base = v; improved = True
                else:
                    k.set(base)
        if verbose: print(f"    pass {p+1}: {best:.4f}"
                          f"{' (no gain)' if not improved else ''}", flush=True)
        for k in knobs: k.step *= shrink
        stale = 0 if improved else stale + 1
        if stale >= 2: break
    return best
