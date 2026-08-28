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


def _frond(bm, base, direction, length, width, droop=0.55, segs=9, mat=0):
    """A palm frond: a thin rachis carrying pinnate leaflets.

    A single solid tapering blade - which is what this was - is a bright green
    paddle, and from above a crown of them reads as a lime starburst. Real fronds
    are pinnate: a slender central rib with dozens of narrow leaflets hanging off
    it, so most of the frond's outline is GAP. Building the leaflets individually
    costs a few hundred triangles on an instanced mesh and is the difference
    between a palm and a child's drawing of one.
    """
    d = Vector(direction).normalized()
    side = d.cross(Vector((0, 0, 1)))
    if side.length < 1e-4: side = Vector((1, 0, 0))
    side.normalize()
    down = Vector((0, 0, -1))
    spine = []
    for i in range(segs+1):
        t = i/segs
        drop = -droop*length*(t**2.2)
        spine.append(Vector(base) + d*(length*t) + Vector((0, 0, drop)))
    # the rib itself, a narrow strip so the frond still reads at a distance
    left, right = [], []
    for i, p in enumerate(spine):
        w = width*0.16*(1.0 - 0.7*(i/segs))
        left.append(bm.verts.new(p + side*w))
        right.append(bm.verts.new(p - side*w))
    bm.verts.ensure_lookup_table()
    for i in range(segs):
        try:
            f = bm.faces.new((left[i], left[i+1], right[i+1], right[i]))
            f.material_index = mat
        except ValueError:
            pass
    # leaflets: swept back along the rib and drooping away from it
    for i in range(1, segs):
        t = i/segs
        w = width*math.sin(math.pi*min(1.0, 0.18+t*0.92))*(1.0-0.5*t)
        step = (spine[i+1] - spine[i])*0.9
        for sgn in (1.0, -1.0):
            tipo = side*(sgn*w) + down*(w*0.55) - d*(length*0.045)
            try:
                a = bm.verts.new(spine[i])
                b = bm.verts.new(spine[i] + tipo)
                c = bm.verts.new(spine[i] + step*0.35 + tipo*0.82)
                f = bm.faces.new((a, b, c))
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



def _leaf_cluster(bm, centre, normal, radius, seed=0, mat=0, points=7, droop=0.25):
    """One leafy sprig: a jittered star polygon facing `normal`.

    The clump spheres give a crown its MASS but never its EDGE - a ball is convex
    from every angle, so a canopy built only from balls reads as broccoli however
    many balls it has. Real foliage is ragged: the silhouette is full of spikes and
    holes because it ends in sprays of leaves, not in a surface. Scattering these
    star polygons over the crown's outside is what puts that edge back, and at a
    few hundred triangles a tree it costs nothing - the canopy is instanced, not
    realised.
    """
    n = Vector(normal).normalized()
    up = Vector((0, 0, 1))
    if abs(n.dot(up)) > 0.95: up = Vector((1, 0, 0))
    x = n.cross(up).normalized(); y = n.cross(x).normalized()
    r = _rng(seed)
    c = bm.verts.new(Vector(centre))
    ring = []
    m = points*2
    for k in range(m):
        a = 2*math.pi*k/m + 0.18*(r.rand()*2-1)
        rad = radius*((0.42 + 0.28*r.rand()) if (k % 2) else (0.90 + 0.35*r.rand()))
        p = Vector(centre) + x*(math.cos(a)*rad) + y*(math.sin(a)*rad)
        p -= n*(droop*rad*(0.4 + 0.6*r.rand()))      # tips fall away from the face
        ring.append(bm.verts.new(p))
    for k in range(m):
        try:
            f = bm.faces.new((c, ring[k], ring[(k+1) % m]))
            f.material_index = mat
        except ValueError:
            pass


# ------------------------------------------------------------------ generators
def broadleaf(name, seed=0, height=7.5, mats=(), lean=0.10, clumps=13,
              trunk_frac=0.36):
    """Dense rounded canopy tree - the dominant species in the references.

    Mass from clumps, EDGE from leaf sprays. Clumps alone are convex from every
    angle, so a crown built only from them reads as broccoli; the sprays put spikes
    and holes back into the silhouette, which is what actually says "foliage" at
    twenty-five metres. Clumps alternate between the light and dark leaf materials
    (slots 0 and 2) so one tree carries internal tonal break-up before any lighting.
    """
    r = _rng(seed); bm = bmesh.new()
    h = height*(0.85 + 0.30*r.rand())
    tilt = Vector((lean*(r.rand()*2-1), lean*(r.rand()*2-1), 0))
    # In a closed coastal canopy the crown hides most of the trunk from every
    # reference camera. The old 0.44 fraction exposed a continuous picket fence
    # of grey trunks along both the sea-cliff and cove lips.
    trunk_h = h*trunk_frac
    pts = [Vector((0, 0, 0)), Vector((0, 0, trunk_h*0.5)) + tilt*trunk_h*0.5,
           Vector((0, 0, trunk_h)) + tilt*trunk_h]
    _taper_trunk(bm, pts, [h*0.045, h*0.032, h*0.024], sides=6, mat=1)
    top = pts[-1]
    cr = h*CROWN
    dark = 2 if len(mats) > 2 else 0
    # NOTE slot 1 is BARK. The leaf tones are 0 (light), 2 (dark), 3 (darkest).
    deep = 3 if len(mats) > 3 else dark

    # a few real branches, so the crown is carried rather than floating
    nb = 3 + int(r.rand()*3)
    tipv = []
    for i in range(nb):
        a = 2*math.pi*i/nb + r.rand()*0.8
        d = Vector((math.cos(a), math.sin(a), 0.85 + 0.5*r.rand())).normalized()
        tip = top + d*cr*(0.55 + 0.35*r.rand())
        _taper_trunk(bm, [top, top + d*cr*0.30, tip],
                     [h*0.020, h*0.013, h*0.007], sides=4, mat=1)
        tipv.append(tip)

    # A crown built as a VOLUME, not as cards. Flat leaf-spray polygons read fine
    # in silhouette but from directly overhead - which is what the lagoon aerial is
    # - they present face-on as pale flat shapes, and the canopy rendered as
    # green paper cut-outs. Filling a flattened ellipsoid with small lumpy clumps
    # gives a mass that shades from any direction, and putting the DARK material on
    # the lower clumps gives the crown its own interior shadow without relying on
    # ray-traced occlusion between neighbours.
    ch = cr*0.62                                   # umbrella: wider than tall
    nb = int(clumps*3.2)
    lobes = []
    for i in range(nb):
        # rejection-sample inside the ellipsoid, biased outward so the surface is
        # denser than the core (leaves live on the outside of a tree)
        while True:
            u = Vector((r.rand()*2-1, r.rand()*2-1, r.rand()*2-1))
            if u.length <= 1.0 and u.length > 0.25:
                break
        frac = u.length
        off = Vector((u.x*cr, u.y*cr, u.z*ch*0.85 + ch*0.55))
        rad = cr*(0.20 - 0.08*frac)*(0.70 + 0.6*r.rand())
        # lower and inner clumps take the dark tone: that IS the crown's shadow
        below = (off.z - ch*0.55) / max(ch, 1e-3)
        pdark = 0.72 - 0.55*below - 0.25*frac
        m = deep if r.rand() < pdark*0.55 else (dark if r.rand() < pdark else 0)
        # One more icosphere level keeps the close aerial from exposing large
        # triangular crown facets.  Moderate distortion retains an organic edge;
        # the leaf sprays below supply the fine ragged silhouette.
        _blob(bm, top + off, rad, squash=0.62 + 0.22*r.rand(),
              subdiv=2, lumpy=0.45, seed=seed+10+i, mat=m)
        if frac > 0.66:
            lobes.append((top + off, rad))

    # sprays only where they do something: on the OUTER clumps, aimed outward, so
    # they ragged the silhouette instead of tiling the top of the crown
    for j, (c, rad) in enumerate(lobes):
        for k in range(3):
            d = (c - top)
            d.z *= 0.35
            if d.length < 1e-4:
                d = Vector((1, 0, 0))
            d = (d.normalized()
                 + Vector((r.rand()*0.5-0.25, r.rand()*0.5-0.25, r.rand()*0.4-0.25))).normalized()
            _leaf_cluster(bm, c + d*rad*0.85, d, rad*(0.28 + 0.22*r.rand()),
                          seed=seed+400+7*j+k, mat=(dark if r.rand() < 0.5 else 0),
                          points=6 + int(r.rand()*3), droop=0.55 + 0.45*r.rand())
    for j, t in enumerate(tipv):
        d = (t - top).normalized()
        _leaf_cluster(bm, t, d, cr*(0.20 + 0.13*r.rand()), seed=seed+700+j,
                      mat=0, points=7, droop=0.30)
    # Flat shading: each facet of a clump catches the sun differently, which is what
    # gives the reference canopy its mottled light/dark texture.
    return _finish(bm, name, mats, smooth=False)


def small_tree(name, seed=0, height=4.4, mats=()):
    return broadleaf(name, seed=seed, height=height, mats=mats, lean=0.18, clumps=8)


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
        _frond(bm, top, d, fl*(0.80+0.44*r.rand()), fl*0.165,
               droop=0.55+0.40*r.rand(), mat=0)
    _blob(bm, top + Vector((0, 0, h*0.012)), h*0.045, squash=0.8, subdiv=1, seed=seed+3, mat=1)
    return _finish(bm, name, mats)


def shrub(name, seed=0, height=1.9, mats=()):
    r = _rng(seed); bm = bmesh.new()
    h = height*(0.7+0.6*r.rand())
    # Nine small lumpy clumps instead of four big smooth ones: at h*0.32-0.52 each
    # blob was up to 2.7 m across and read as a ball rather than as a bush.
    for i in range(9):
        a = 2*math.pi*i/9 + r.rand()
        off = Vector((math.cos(a), math.sin(a), 0))*h*(0.20+0.34*r.rand())
        off.z = h*(0.22+0.55*r.rand())
        _blob(bm, off, h*(0.16+0.13*r.rand()), squash=0.58, subdiv=1,
              lumpy=0.80, seed=seed+i, mat=(2 if len(mats) > 2 and r.rand() < 0.45 else 0))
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
