"""Turn the island's outer coast from a ramp into a sea cliff.

REF_A is a mesa: 40-60 m of near-vertical limestone meeting the sea in white surf. Ours
ramps into the water on the left and front, which is why trees near the rim read as
floating -- there is no wall beneath them to anchor them.

Plan shape must not change: the reference images were painted over frames of THIS
island, so the silhouette is the target by construction. So this only remaps Z, and
only on the outer coast:

    z' = Zref * (z / Zref) ** p      blended in by nearness to the OPEN sea

p < 1 lifts low ground hard while leaving the plateau top alone, so the first few metres
inland rise into a wall. z = 0 maps to 0, so the waterline itself does not move.

The lagoon, its beach and its entrance channel are excluded by flood-filling the sea
from the grid border: only water connected to the outside counts as "open sea".
"""
import numpy as np, json, sys, os
from scipy import ndimage

SRC = sys.argv[1] if len(sys.argv) > 1 else "blender/export/island_t3_final.npz"
DST = sys.argv[2] if len(sys.argv) > 2 else "blender/export/island_t3_cliff.npz"
ZREF = float(sys.argv[3]) if len(sys.argv) > 3 else 65.0
P = float(sys.argv[4]) if len(sys.argv) > 4 else 0.45
BAND = float(sys.argv[5]) if len(sys.argv) > 5 else 55.0
LAGOON_KEEP = 26.0      # metres of protection around the lagoon and its beach
ZFADE = 7.0             # metres over which the lift ramps in above the waterline

d = np.load(SRC)
V = d["verts"].astype(np.float64)
F = d["faces"].astype(np.int64)
print("loaded %d verts %d faces  z %.1f..%.1f" % (len(V), len(F), V[:, 2].min(), V[:, 2].max()))

CELL = 2.0
gx = np.floor(V[:, 0] / CELL).astype(np.int64)
gy = np.floor(V[:, 1] / CELL).astype(np.int64)
x0, y0 = gx.min() - 2, gy.min() - 2
W = int(gx.max() - x0 + 3)
H = int(gy.max() - y0 + 3)
top = np.full((W, H), -1e9, np.float32)
np.maximum.at(top, (gx - x0, gy - y0), V[:, 2].astype(np.float32))

land = top > 0.0
sea = ~land
# The lagoon drains to the sea through an entrance channel, so a plain flood fill finds
# no enclosed water at all. Close the land mask first to bridge the channel, then fill:
# what the island outline encloses but is not land IS the lagoon (and its beach shelf).
rad = int(round(22.0 / CELL))
yy, xx = np.mgrid[-rad:rad + 1, -rad:rad + 1]
disk = (xx * xx + yy * yy) <= rad * rad
closed = ndimage.binary_closing(land, disk)
solid = ndimage.binary_fill_holes(closed)
lagoon = solid & ~land
open_sea = sea & ~lagoon
print("cells: land %d  open sea %d  lagoon %d" % (land.sum(), open_sea.sum(), lagoon.sum()))

d_open = ndimage.distance_transform_edt(~open_sea) * CELL     # m from the open sea
d_lag = ndimage.distance_transform_edt(~lagoon) * CELL        # m from the lagoon

def sample(fld, ix, iy):
    return fld[np.clip(ix, 0, W - 1), np.clip(iy, 0, H - 1)]

vi = np.clip(gx - x0, 0, W - 1)
vj = np.clip(gy - y0, 0, H - 1)
do = sample(d_open, vi, vj)
dl = sample(d_lag, vi, vj)

# full effect at the coast, fading to nothing BAND metres inland
z0 = V[:, 2].copy()
t = np.clip(do / BAND, 0.0, 1.0)
w = 1.0 - (t * t * (3.0 - 2.0 * t))
# and switched off near the lagoon so the beach and bowl survive untouched
g = np.clip(dl / LAGOON_KEEP, 0.0, 1.0)
w = w * (g * g * (3.0 - 2.0 * g))

# Ramp the lift in with HEIGHT as well. z**p is continuous but its slope at z = 0 is
# infinite, so a vertex at +0.5 m lifted ~7 m while its neighbour at -0.1 m did not move
# at all, and the triangles spanning that step stretched into long pale spikes visible
# right across the scene. Fading over the first few metres bounds the derivative and
# leaves a wave-cut platform at the base of the wall, which is what limestone does anyway.
zf = np.clip(z0 / ZFADE, 0.0, 1.0)
w = w * (zf * zf * (3.0 - 2.0 * zf))
z = V[:, 2].copy()          # copy: V[:,2] is a view, and we overwrite it below
zc = np.clip(z, 0.0, ZREF)
lifted = ZREF * np.power(zc / ZREF, P)
lifted = np.where(z > ZREF, z, lifted)                         # plateau top unchanged
# Below the waterline the target IS the current height. Zeroing the weight there
# instead tore the mesh open along z = 0: a vertex at +0.01 lifted several metres while
# its neighbour at -0.01 stayed, and the triangles spanning the gap stretched into long
# pale spikes sticking out over the lagoon. The remap already sends 0 -> 0, so leaving
# lifted == z for z <= 0 is continuous everywhere and needs no clamp.
lifted = np.where(z <= 0.0, z, lifted)
V[:, 2] = z * (1.0 - w) + lifted * w

moved = w > 0.01
lift = V[:, 2] - z
print("moved %d verts (%.1f%%)  max lift %.1f m  mean lift %.2f m  new z %.1f..%.1f" % (
    moved.sum(), 100.0 * moved.sum() / len(V),
    float(lift[moved].max()) if moved.any() else 0.0,
    float(lift[moved].mean()) if moved.any() else 0.0,
    V[:, 2].min(), V[:, 2].max()))

# ---- shallow the lagoon ----
# REF_C's bowl reads turquoise across its width because you can see the bottom. Ours
# measured 11.2 m median with 46% deeper than 12 m, so absorption takes it to deep blue
# and no grading can bring it back -- the colour was correct for the geometry. Compress
# depth above 3 m toward a cap so the floor stays visible, keeping the first few metres
# untouched so the beach shelf and waterline do not move.
# Off by default. Raising the lagoon floor tears the mesh: the basin is not a clean
# heightfield near its walls, so any column- or surface-based mask cuts through
# connected geometry and leaves 30 m fins. The same look is reachable by weakening the
# water's attenuation instead, which is safe and physically defensible for clear water.
CAP = float(os.environ.get("SEAPLANE_LAGOON_CAP", "11.0"))
K = float(os.environ.get("SEAPLANE_LAGOON_K", "14.0"))
FLAT = 3.0
FEATHER = 34.0
d_lag_v = sample(d_lag, vi, vj)
# feathered weight: full inside the lagoon, fading out over FEATHER metres. A hard mask
# edge would tear the mesh exactly the way the waterline clamp did -- one vertex lifted
# 20 m while its neighbour stayed put.
lw = np.clip(1.0 - d_lag_v / FEATHER, 0.0, 1.0)
lw = lw * lw * (3.0 - 2.0 * lw)
# Only the visible floor. The mesh is a closed solid, so a column-based mask also
# catches its underside, and moving that stretched 27k edges into fins.
top_v = sample(top, vi, vj)
on_surface = V[:, 2] > top_v - 1.5
deep = V[:, 2] < -FLAT
sel = deep & on_surface & (lw > 0.001)
# Off by default. Raising the floor tears the mesh: the basin is not a clean heightfield
# near its walls, so any column- or surface-based mask cuts through connected geometry
# and leaves 30 m fins. The same look is reachable by weakening the water's attenuation,
# which is safe and defensible for clear water.
if os.environ.get("SEAPLANE_LAGOON_CARVE", "0") != "1":
    sel = np.zeros(len(V), bool)
if sel.any():
    dep = -V[sel, 2]
    # gentle compression: keeps the basin's relative shape instead of flattening it
    # to a plate at the cap, which a hard asymptote does
    new = FLAT + (CAP - FLAT) * (1.0 - np.exp(-(dep - FLAT) / K))
    tgt = -new
    V[sel, 2] = V[sel, 2] * (1.0 - lw[sel]) + tgt * lw[sel]
    d2 = -V[sel, 2]
    print("lagoon: %d verts, depth median %.1f -> %.1f m, max %.1f -> %.1f"
          % (sel.sum(), np.median(dep), np.median(d2), dep.max(), d2.max()))

out = {"verts": V.astype(np.float32), "faces": F.astype(np.int32)}
for k in ("colors", "cavity"):
    if k in d.files:
        out[k] = d[k]
np.savez_compressed(DST, **out)
print("WROTE", DST)
