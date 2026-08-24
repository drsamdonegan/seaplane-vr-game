"""Procedural stylised tropical foliage source meshes (bmesh, deterministic).

Low-poly, flat-massed shapes chosen to read the way the painted references do:
lumpy broadleaf canopy blobs and slender palms as silhouette accents - not
photoscanned trees.
"""
import bpy, bmesh, math
import numpy as np
from mathutils import Vector, Matrix, Euler


# Crown radius as a fraction of tree height. Measured against REF_06: at 0.285 m
# per pixel a reference crown is 8-10 m across, so a 7.5 m tree wants a crown of
# roughly 7 m - not the 15-18 m blobs an earlier pass produced.
CROWN = 0.32


def _rng(seed): return np.random.RandomState(seed)


def _blob(bm, centre, radius, squash=0.72, subdiv=2, lumpy=0.30, seed=0, mat=0):
    """One canopy clump: a low-poly sphere pushed around so it never reads as a ball."""
    tmp = bmesh.new()
    bmesh.ops.create_icosphere(tmp, subdivisions=subdiv, radius=radius)
    r = _rng(seed)
    for v in tmp.verts:
        n = v.co.normalized()
        d = 1.0 + lumpy*(r.rand()*2 - 1)
        v.co = Vector((n.x*radius*d, n.y*radius*d, n.z*radius*d*squash))
    for f in tmp.faces: f.material_index = mat
    bmesh.ops.translate(tmp, vec=Vector(centre), verts=tmp.verts)
    me = bpy.data.meshes.new("_t"); tmp.to_mesh(me); tmp.free()
    bm.from_mesh(me); bpy.data.meshes.remove(me)


def _taper_trunk(bm, pts, radii, sides=6, mat=1):
    """Sweep a polygon along a poly-line: trunks, branches, palm stems."""
    rings = []
    for i, (p, rad) in enumerate(zip(pts, radii)):
        if i < len(pts)-1: d = (Vector(pts[i+1]) - Vector(p)).normalized()
        else: d = (Vector(p) - Vector(pts[i-1])).normalized()
        up = Vector((0, 0, 1))
        if abs(d.dot(up)) > 0.98: up = Vector((1, 0, 0))
        x = d.cross(up).normalized(); y = d.cross(x).normalized()
        ring = []
        for k in range(sides):
            a = 2*math.pi*k/sides
            ring.append(bm.verts.new(Vector(p) + x*(math.cos(a)*rad) + y*(math.sin(a)*rad)))
        rings.append(ring)
    bm.verts.ensure_lookup_table()
    for i in range(len(rings)-1):
        a, b = rings[i], rings[i+1]
        for k in range(sides):
            k2 = (k+1) % sides
            try:
                f = bm.faces.new((a[k], a[k2], b[k2], b[k]))
                f.material_index = mat
            except ValueError:
                pass
    try:
        f = bm.faces.new(rings[-1]); f.material_index = mat
    except ValueError:
        pass
    return rings


def _frond(bm, base, direction, length, width, droop=0.55, segs=7, mat=0):
    """A palm frond: a tapering strip that bends over under its own weight."""
    d = Vector(direction).normalized()
    side = d.cross(Vector((0, 0, 1)))
    if side.length < 1e-4: side = Vector((1, 0, 0))
    side.normalize()
    left, right = [], []
    for i in range(segs+1):
        t = i/segs
        drop = -droop*length*(t**2.2)
        p = Vector(base) + d*(length*t) + Vector((0, 0, drop))
        w = width*math.sin(math.pi*min(1.0, 0.15+t*0.95))*(1.0-0.55*t)
        left.append(bm.verts.new(p + side*w))
        right.append(bm.verts.new(p - side*w))
    bm.verts.ensure_lookup_table()
    for i in range(segs):
        try:
            f = bm.faces.new((left[i], left[i+1], right[i+1], right[i]))
            f.material_index = mat
        except ValueError:
            pass


def _finish(bm, name, mats, smooth=True):
    me = bpy.data.meshes.new(name)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = smooth
    for m in mats: me.materials.append(m)
    ob = bpy.data.objects.new(name, me)
    return ob


# ------------------------------------------------------------------ generators
def broadleaf(name, seed=0, height=7.5, mats=(), lean=0.10, clumps=11):
    """Dense rounded canopy tree - the dominant species in the references.

    Built from many small clumps rather than a few large ones. Seen from the air a
    reference crown is a ragged cauliflower of 1-2 m lobes with hard dark gaps
    between neighbours; a handful of big smooth spheres reads as moulded plastic
    instead, which is exactly what the first canopy pass looked like.

    Clumps alternate between the light and dark leaf materials (slots 0 and 2), so
    a single tree carries internal tonal break-up before any lighting is applied.
    """
    r = _rng(seed); bm = bmesh.new()
    h = height*(0.85 + 0.30*r.rand())
    tilt = Vector((lean*(r.rand()*2-1), lean*(r.rand()*2-1), 0))
    trunk_h = h*0.44
    pts = [Vector((0, 0, 0)), Vector((0, 0, trunk_h*0.5)) + tilt*trunk_h*0.5,
           Vector((0, 0, trunk_h)) + tilt*trunk_h]
    _taper_trunk(bm, pts, [h*0.045, h*0.032, h*0.024], sides=6, mat=1)
    top = pts[-1]
    cr = h*CROWN
    dark = 2 if len(mats) > 2 else 0
    _blob(bm, top + Vector((0, 0, cr*0.62)), cr*0.74, squash=0.68, subdiv=2,
          seed=seed+1, lumpy=0.42, mat=0)
    for i in range(clumps):
        a = 2*math.pi*i/clumps + r.rand()*0.9
        rad = cr*(0.30 + 0.24*r.rand())
        spread = cr*(0.52 + 0.42*r.rand())
        off = Vector((math.cos(a), math.sin(a), 0))*spread
        off.z = cr*(0.12 + 1.00*r.rand())
        _blob(bm, top + off, rad, squash=0.62 + 0.22*r.rand(), subdiv=2,
              lumpy=0.52, seed=seed+10+i, mat=(dark if r.rand() < 0.42 else 0))
    # Flat shading: the facets of a low-poly clump each catch the sun differently,
    # which is what gives the reference canopy its mottled light/dark texture.
    return _finish(bm, name, mats, smooth=False)


def small_tree(name, seed=0, height=4.4, mats=()):
    return broadleaf(name, seed=seed, height=height, mats=mats, lean=0.18, clumps=7)


def palm(name, seed=0, height=13.0, mats=(), lean=0.20, fronds=10):
    """Tall palm - used as a readable silhouette accent along the rim and beach."""
    r = _rng(seed); bm = bmesh.new()
    h = height*(0.82 + 0.36*r.rand())
    ax = lean*(r.rand()*2-1); ay = lean*(r.rand()*2-1)
    segs = 7
    pts, radii = [], []
    for i in range(segs+1):
        t = i/segs
        bend = (t**1.7)*h
        pts.append(Vector((ax*bend, ay*bend, h*t)))
        radii.append(h*0.030*(1.0 - 0.45*t) + 0.02)
    _taper_trunk(bm, pts, radii, sides=6, mat=1)
    top = pts[-1]
    fl = h*(0.34 + 0.10*r.rand())
    for i in range(fronds):
        a = 2*math.pi*i/fronds + r.rand()*0.35
        up = 0.18 + 0.42*r.rand()
        d = Vector((math.cos(a), math.sin(a), up)).normalized()
        _frond(bm, top, d, fl*(0.78+0.42*r.rand()), fl*0.135,
               droop=0.42+0.35*r.rand(), mat=0)
    _blob(bm, top + Vector((0, 0, h*0.012)), h*0.045, squash=0.8, subdiv=1, seed=seed+3, mat=1)
    return _finish(bm, name, mats)


def shrub(name, seed=0, height=1.9, mats=()):
    r = _rng(seed); bm = bmesh.new()
    h = height*(0.7+0.6*r.rand())
    for i in range(4):
        a = 2*math.pi*i/4 + r.rand()
        off = Vector((math.cos(a), math.sin(a), 0))*h*(0.18+0.30*r.rand())
        off.z = h*(0.35+0.45*r.rand())
        _blob(bm, off, h*(0.32+0.20*r.rand()), squash=0.62, subdiv=1,
              lumpy=0.42, seed=seed+i, mat=0)
    return _finish(bm, name, mats)


def fern(name, seed=0, height=1.3, mats=()):
    r = _rng(seed); bm = bmesh.new()
    h = height*(0.7+0.6*r.rand())
    n = 7
    for i in range(n):
        a = 2*math.pi*i/n + r.rand()*0.4
        d = Vector((math.cos(a), math.sin(a), 0.85+0.5*r.rand())).normalized()
        _frond(bm, Vector((0, 0, h*0.10)), d, h*(0.85+0.4*r.rand()), h*0.16,
               droop=0.55+0.3*r.rand(), segs=5, mat=0)
    return _finish(bm, name, mats)


def vine(name, seed=0, length=5.0, mats=()):
    """Hanging strand for arch undersides and cliff lips."""
    r = _rng(seed); bm = bmesh.new()
    L = length*(0.6+0.9*r.rand())
    for s in range(3):
        sx = 0.25*(r.rand()*2-1); sy = 0.25*(r.rand()*2-1)
        pts, radii = [], []
        for i in range(7):
            t = i/6
            pts.append(Vector((sx*t*L*0.35 + 0.12*math.sin(t*7+s),
                               sy*t*L*0.35 + 0.12*math.cos(t*6+s), -L*t)))
            radii.append(0.035*(1-0.5*t)+0.008)
        _taper_trunk(bm, pts, radii, sides=4, mat=1)
        for i in range(5):
            t = (i+1)/6
            _blob(bm, pts[i+1], 0.16+0.14*r.rand(), squash=0.7, subdiv=1,
                  lumpy=0.5, seed=seed+s*10+i, mat=0)
    return _finish(bm, name, mats)


def groundcover(name, seed=0, size=0.9, mats=()):
    r = _rng(seed); bm = bmesh.new()
    for i in range(5):
        a = 2*math.pi*i/5 + r.rand()
        off = Vector((math.cos(a), math.sin(a), 0))*size*0.30
        off.z = size*0.10
        _blob(bm, off, size*(0.22+0.16*r.rand()), squash=0.42, subdiv=1,
              lumpy=0.45, seed=seed+i, mat=0)
    return _finish(bm, name, mats)


def moss_clump(name, seed=0, size=0.7, mats=()):
    r = _rng(seed); bm = bmesh.new()
    for i in range(3):
        off = Vector((0.3*(r.rand()*2-1), 0.3*(r.rand()*2-1), 0.06))*size
        _blob(bm, off, size*(0.30+0.18*r.rand()), squash=0.30, subdiv=1,
              lumpy=0.5, seed=seed+i, mat=0)
    return _finish(bm, name, mats)


def driftwood(name, seed=0, length=2.6, mats=()):
    r = _rng(seed); bm = bmesh.new()
    L = length*(0.7+0.8*r.rand())
    pts = [Vector((-L/2, 0, 0.10)),
           Vector((-L/6, 0.10*(r.rand()*2-1), 0.16)),
           Vector((L/6, 0.14*(r.rand()*2-1), 0.13)),
           Vector((L/2, 0, 0.09))]
    _taper_trunk(bm, pts, [0.10, 0.13, 0.11, 0.07], sides=5, mat=1)
    return _finish(bm, name, mats)


def sea_stack(name, seed=0, height=6.0, mats=()):
    """Eroded shoreline rock / small sea stack. Wave-cut waist, broader crown."""
    r = _rng(seed); bm = bmesh.new()
    h = height*(0.6 + 0.9*r.rand())
    n = 5 + int(r.rand()*3)
    for i in range(n):
        t = i/(n-1)
        rad = h*(0.42 - 0.20*abs(t-0.35)) * (0.75 + 0.5*r.rand())
        off = Vector(((r.rand()*2-1)*h*0.16, (r.rand()*2-1)*h*0.16, h*t*0.92))
        _blob(bm, off, max(0.35, rad), squash=0.62 + 0.3*r.rand(), subdiv=2,
              lumpy=0.34, seed=seed+i*7, mat=0)
    return _finish(bm, name, mats)


def boulder(name, seed=0, size=2.2, mats=()):
    r = _rng(seed); bm = bmesh.new()
    s = size*(0.6+0.9*r.rand())
    for i in range(3):
        off = Vector(((r.rand()*2-1)*s*0.3, (r.rand()*2-1)*s*0.3, s*0.22*i))
        _blob(bm, off, s*(0.42+0.22*r.rand()), squash=0.66, subdiv=2,
              lumpy=0.38, seed=seed+i*3, mat=0)
    return _finish(bm, name, mats)
