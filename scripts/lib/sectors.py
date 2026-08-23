"""Split the island into named Unreal mesh sectors along natural boundaries."""
import math
import numpy as np
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path: sys.path.insert(0, HERE)
import island_field as IF
from params import P

# Sector names follow the brief's naming convention.
ISLAND_SECTORS = [
    "SM_Island_Arch",
    "SM_Island_Cave_L", "SM_Island_Cave_R",
    "SM_Island_OuterCliff_F_L", "SM_Island_OuterCliff_F_R",
    "SM_Island_OuterCliff_L", "SM_Island_OuterCliff_R",
    "SM_Island_OuterCliff_Rear_L", "SM_Island_OuterCliff_Rear_R",
    "SM_Island_RearRidge",
    "SM_Island_InteriorCliff_01", "SM_Island_InteriorCliff_02",
    "SM_Island_InteriorCliff_03", "SM_Island_InteriorCliff_04",
    "SM_Island_Plateau_L", "SM_Island_Plateau_R", "SM_Island_Plateau_Rear",
]
SEABED_SECTORS = [
    "SM_Island_Beach", "SM_Island_LagoonFloor",
    "SM_Island_EntranceSeabed", "SM_Island_OuterShelf", "SM_Island_DeepSeabed",
]

NANITE = {s for s in ISLAND_SECTORS} | {"SM_Island_OuterShelf", "SM_Island_LagoonFloor"}


def classify_island(cent):
    """Assign each triangle centroid to a sector. Boundaries follow real features
    (the channel walls, the lagoon rim, the arch band, the peak), not a grid."""
    ps, hs = P["plan_scale"], P["height_scale"]
    x, y, z = cent[:, 0]/ps, cent[:, 1]/ps, cent[:, 2]/hs
    n = len(cent)
    out = np.full(n, -1, np.int32)
    idx = {s: i for i, s in enumerate(ISLAND_SECTORS)}

    d_out = IF.outer_plan(x, y, P, 74219)
    d_void, _ = IF.void_plan(x, y, P, 74219)
    H = IF.top_height(x, y, P, 74219)
    ch, _ = IF.channel_field(x, y, P)
    axis = IF.channel_axis_at(y, P)
    ang = np.degrees(np.arctan2(x - P["outer_centre"][0], -(y - P["outer_centre"][1]))) % 360.0
    pkx, pky = P["peak_centre"]
    d_peak = np.sqrt((x-pkx)**2 + (y-pky)**2)

    # 1. the hero arch: the rock bridge band, above the clear height
    arch = (np.abs(y - P["arch_y"]) < P["arch_half_depth"] + 6.0) & \
           (np.abs(x - axis) < P["arch_span"]*0.5 + P["arch_anchor"] + 6.0) & \
           (z > P["arch_clear_height"] - 4.0)
    out[arch] = idx["SM_Island_Arch"]

    # 2. cave / channel walls, split left and right of the channel axis
    cave = (out < 0) & (ch < 20.0) & (y < P["channel_y_inner"] + 10.0) & (z < H - 3.0)
    out[cave & (x < axis)] = idx["SM_Island_Cave_L"]
    out[cave & (x >= axis)] = idx["SM_Island_Cave_R"]

    # 3. the rear ridge / peak
    ridge = (out < 0) & (d_peak < P["peak_radius"]*0.95) & (z > 0.55*P["peak_height"])
    out[ridge] = idx["SM_Island_RearRidge"]

    # 4. interior cliff bowl: inside the lagoon rim
    inter = (out < 0) & (d_void < 24.0) & (y > P["channel_y_inner"])
    iang = np.degrees(np.arctan2(x - P["lagoon_centre"][0], -(y - P["lagoon_centre"][1]))) % 360.0
    for k in range(4):
        sel = inter & (iang >= k*90) & (iang < (k+1)*90)
        out[sel] = idx[f"SM_Island_InteriorCliff_{k+1:02d}"]

    # 5. plateau (upper surface) vs outer cliff face
    plateau = (out < 0) & (z > H - 9.0)
    out[plateau & (x < -18)] = idx["SM_Island_Plateau_L"]
    out[plateau & (x > 18)] = idx["SM_Island_Plateau_R"]
    out[plateau & (out < 0)] = idx["SM_Island_Plateau_Rear"]

    rest = out < 0
    bands = [(0, 45, "SM_Island_OuterCliff_F_R"), (45, 110, "SM_Island_OuterCliff_R"),
             (110, 180, "SM_Island_OuterCliff_Rear_R"), (180, 250, "SM_Island_OuterCliff_Rear_L"),
             (250, 315, "SM_Island_OuterCliff_L"), (315, 360, "SM_Island_OuterCliff_F_L")]
    for lo, hi, nm in bands:
        out[rest & (ang >= lo) & (ang < hi)] = idx[nm]
    out[out < 0] = idx["SM_Island_OuterCliff_F_L"]
    return out, ISLAND_SECTORS


def classify_seabed(cent):
    ps, hs = P["plan_scale"], P["height_scale"]
    x, y, z = cent[:, 0]/ps, cent[:, 1]/ps, cent[:, 2]/hs
    n = len(cent)
    out = np.full(n, -1, np.int32)
    idx = {s: i for i, s in enumerate(SEABED_SECTORS)}
    lc, lr = P["lagoon_centre"], P["lagoon_radii"]
    lagf = IF._ellipse_field(x, y, lc[0], lc[1], lr[0]*1.25, lr[1]*1.25, P["lagoon_rot_deg"])
    ch, _ = IF.channel_field(x, y, P)
    r = np.sqrt((x - P["outer_centre"][0])**2 + (y - P["outer_centre"][1])**2)
    out[(z > -2.0) & (lagf < 8.0)] = idx["SM_Island_Beach"]
    out[(out < 0) & (lagf < 6.0)] = idx["SM_Island_LagoonFloor"]
    out[(out < 0) & (ch < 10.0)] = idx["SM_Island_EntranceSeabed"]
    out[(out < 0) & (r < P["shelf_radius"]*1.05)] = idx["SM_Island_OuterShelf"]
    out[out < 0] = idx["SM_Island_DeepSeabed"]
    return out, SEABED_SECTORS


def split(verts, faces, labels, names, min_tris=24):
    """Return {name: (verts, faces, index_map)} with vertices compacted per sector."""
    out = {}
    for i, nm in enumerate(names):
        sel = labels == i
        if sel.sum() < min_tris: continue
        f = faces[sel]
        used = np.unique(f)
        remap = -np.ones(len(verts), np.int32)
        remap[used] = np.arange(len(used))
        out[nm] = (verts[used], remap[f], used)
    return out
