"""Build a surf band that hugs the real waterline.

The shipped foam ribbons float in open water, detached from the shore, which reads as
an artifact rather than surf. This derives the band from the island mesh that actually
renders: grid the surface, find where it crosses the ocean plane, and lay quads in the
first few metres of water around that contour.

    blender -b --python tools/unreal_art/gen_foam_band.py -- <island.npz> <out.fbx>
"""
import bpy, sys
import numpy as np

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
NPZ, OUT = argv[0], argv[1]
CELL = 0.75         # m
RINGS = 4           # band width in cells (~3 m)
Z = 0.06            # just above the ocean plane

d = np.load(NPZ)
V, F = d["verts"].astype(np.float32), d["faces"].astype(np.int64)
cent = V[F].mean(axis=1)
gx = np.floor(cent[:, 0] / CELL).astype(np.int64)
gy = np.floor(cent[:, 1] / CELL).astype(np.int64)
x0, y0 = gx.min(), gy.min()
W, H = int(gx.max() - x0 + 1), int(gy.max() - y0 + 1)
top = np.full((W, H), -1e9, np.float32)
np.maximum.at(top, (gx - x0, gy - y0), cent[:, 2])
land = top > 0.10


def dilate(m):
    o = m.copy()
    o[1:, :] |= m[:-1, :]; o[:-1, :] |= m[1:, :]
    o[:, 1:] |= m[:, :-1]; o[:, :-1] |= m[:, 1:]
    return o


def erode(m):
    o = m.copy()
    o[1:, :] &= m[:-1, :]; o[:-1, :] &= m[1:, :]
    o[:, 1:] &= m[:, :-1]; o[:, :-1] &= m[:, 1:]
    return o


# The height grid finds ~485 land components, all but a couple of them isolated specks a
# metre or two across -- small bumps on the lagoon floor that break the surface. Each was
# getting its own ring of surf, which read as white shards floating in open water.
# An opening removes anything thinner than the kernel and leaves real coastline. Blender
# ships numpy but not scipy, so this is done by hand rather than with ndimage.
# At 0.75 m the mask is full of one-cell holes (the mesh has ~7 triangle centroids per
# m2), so a bare opening eats half the island. Close the sampling holes first.
_before = int(land.sum())
_o = land
for _ in range(3):
    _o = dilate(_o)
for _ in range(3):
    _o = erode(_o)
for _ in range(5):
    _o = erode(_o)
for _ in range(5):
    _o = dilate(_o)
land = _o
print("land cells %d -> %d after close+open" % (_before, int(land.sum())))

band = np.zeros_like(land)
cur = land.copy()
for i in range(RINGS):
    nxt = dilate(cur)
    band |= (nxt & ~cur & ~land)
    cur = nxt
print("band cells %d" % int(band.sum()))

ix, iy = np.nonzero(band)
# Translucent overdraw is the expensive part in stereo; keep a patchy subset. Surf is
# not continuous anyway, and the gaps read as wash rather than as missing geometry.
_r = np.random.default_rng(5)
_k = _r.random(len(ix)) < 0.42
ix, iy = ix[_k], iy[_k]
wx = (ix + x0) * CELL
wy = (iy + y0) * CELL
# Axis-aligned cell quads produce a visible staircase along the shore. Emit a randomly
# rotated, randomly sized quad per cell instead: surf is ragged, so the scatter reads
# as foam rather than as a grid.
n = len(ix)
rng = np.random.default_rng(17)
ang = rng.uniform(0, np.pi, n)
half = rng.uniform(0.45, 1.05, n)
jx = rng.uniform(-0.35, 0.35, n) * CELL
jy = rng.uniform(-0.35, 0.35, n) * CELL
ca, sa = np.cos(ang), np.sin(ang)
verts = np.empty((n * 4, 3), np.float32)
uvs = np.empty((n * 4, 2), np.float32)
corner = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
for j, (u, v) in enumerate(corner):
    ox = (u * ca - v * sa) * half + wx + jx + CELL * 0.5
    oy = (u * sa + v * ca) * half + wy + jy + CELL * 0.5
    verts[j::4, 0] = ox
    verts[j::4, 1] = oy
    verts[j::4, 2] = Z
    uvs[j::4, 0] = ox * 0.12
    uvs[j::4, 1] = oy * 0.12
faces = np.arange(n * 4).reshape(n, 4)

bpy.ops.wm.read_factory_settings(use_empty=True)
me = bpy.data.meshes.new("SM_T3_SurfBand")
me.from_pydata(verts.tolist(), [], faces.tolist())
me.validate(); me.update()
uvl = me.uv_layers.new(name="UVMap")
flat = []
for f in me.polygons:
    for li in f.loop_indices:
        flat.extend(uvs[me.loops[li].vertex_index])
uvl.data.foreach_set("uv", flat)
ob = bpy.data.objects.new("SM_T3_SurfBand", me)
bpy.context.collection.objects.link(ob)
ob.select_set(True); bpy.context.view_layer.objects.active = ob
bpy.ops.export_scene.fbx(filepath=OUT, use_selection=True, apply_unit_scale=True,
                         global_scale=1.0, apply_scale_options="FBX_SCALE_ALL",
                         object_types={"MESH"}, mesh_smooth_type="FACE",
                         add_leaf_bones=False, bake_space_transform=False)
print("FOAM_WRITTEN %s quads=%d tris=%d" % (OUT, n, n * 2))
