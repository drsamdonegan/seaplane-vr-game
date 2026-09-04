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
import numpy as np, json, sys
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

out = {"verts": V.astype(np.float32), "faces": F.astype(np.int32)}
for k in ("colors", "cavity"):
    if k in d.files:
        out[k] = d[k]
np.savez_compressed(DST, **out)
print("WROTE", DST)
