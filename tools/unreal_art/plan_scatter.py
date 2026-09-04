"""Plan every vegetation placement from the full-resolution island NPZ.

Runs OUTSIDE Unreal so it can chew the 4.05M-triangle source with numpy in seconds --
reading that through the editor's Python would be hopeless. Emits a JSON placement list
that apply_scatter.py turns into HISM instances.

Surfaces are classified by face normal and height:
    cliff  near-vertical rock          shrubs, ferns, vines
    ledge  broken shelf                shrubs, small trees
    canopy plateau tops                pines
    under  plateau tops (second layer) groundcover, ferns, moss
    shore  just above the waterline    shore rocks, driftwood
"""
import numpy as np, json, sys, os

CFG = json.load(open(sys.argv[1]))
NPZ = CFG["npz"]
OUT = CFG["out"]
rng = np.random.default_rng(CFG.get("seed", 4242))

d = np.load(NPZ)
V = d["verts"].astype(np.float32)
F = d["faces"].astype(np.int64)
print("loaded %d verts %d faces" % (len(V), len(F)))

p0, p1, p2 = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]
cent = (p0 + p1 + p2) / 3.0
cr = np.cross(p1 - p0, p2 - p0)
area = 0.5 * np.linalg.norm(cr, axis=1)
nl = np.linalg.norm(cr, axis=1)
nl[nl < 1e-12] = 1.0
nrm = cr / nl[:, None]
nz = nrm[:, 2]
z = cent[:, 2]
print("area total %.0f m2, z range %.1f..%.1f" % (area.sum(), z.min(), z.max()))

# the NPZ covers a wider skirt than the island; keep the island proper
R = np.hypot(cent[:, 0] - CFG.get("cx", 0.0), cent[:, 1] - CFG.get("cy", 0.0))
inside = R < CFG.get("radius_m", 190.0)


def pick(mask, per_m2, jitter_scale, name):
    idx = np.nonzero(mask)[0]
    if len(idx) == 0:
        return np.zeros((0, 3)), np.zeros((0, 3))
    a = area[idx]
    k = a * per_m2
    n = np.floor(k).astype(np.int64) + (rng.random(len(k)) < (k - np.floor(k)))
    total = int(n.sum())
    if total == 0:
        return np.zeros((0, 3)), np.zeros((0, 3))
    rep = np.repeat(idx, n)
    u = rng.random(len(rep))
    v = rng.random(len(rep))
    flip = (u + v) > 1.0
    u[flip] = 1.0 - u[flip]
    v[flip] = 1.0 - v[flip]
    a0, a1, a2 = V[F[rep, 0]], V[F[rep, 1]], V[F[rep, 2]]
    pts = a0 + (a1 - a0) * u[:, None] + (a2 - a0) * v[:, None]
    nms = nrm[rep]
    print("  %-7s faces=%d -> %d points" % (name, len(idx), len(pts)))
    return pts, nms


def clump(pts, cell, thresh, seed):
    """Gate placements by smooth value noise so vegetation gathers in gullies and
    leaves bare rock between, the way the reference cliff does. Uniform stipple over
    a whole cliff face is the single biggest tell that a scatter is procedural."""
    if len(pts) == 0:
        return np.ones(0, bool)
    g = pts / cell
    g0 = np.floor(g).astype(np.int64)
    f = g - g0
    f = f * f * (3.0 - 2.0 * f)                       # smoothstep

    def h(ix, iy, iz):
        n = (ix * 73856093) ^ (iy * 19349663) ^ (iz * 83492791) ^ (seed * 2654435761)
        n = (n ^ (n >> 13)) * 1274126177
        return ((n ^ (n >> 16)) & 0xFFFFFF) / float(0xFFFFFF)

    v = 0.0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                w = (f[:, 0] if dx else 1 - f[:, 0]) *                     (f[:, 1] if dy else 1 - f[:, 1]) *                     (f[:, 2] if dz else 1 - f[:, 2])
                v = v + w * h(g0[:, 0] + dx, g0[:, 1] + dy, g0[:, 2] + dz)
    return v > thresh


def thin(pts, nms, spacing):
    if len(pts) == 0:
        return pts, nms
    key = np.floor(pts / spacing).astype(np.int64)
    _, keep = np.unique(key, axis=0, return_index=True)
    keep.sort()
    return pts[keep], nms[keep]


# ---- distance-to-cliff-edge, from the mesh that actually RENDERS ----
# Trees planted right on the rim are geometrically on land but read as floating: from
# the lagoon and from the air they hang over a 40 m drop with no ground visible beneath.
# The references keep a bare rock margin along the edge. Build a land mask and reject
# anything within `edge_inset_m` of the drop-off.
EDGE = None
if CFG.get("render_mesh_npz"):
    from scipy import ndimage
    _d = np.load(CFG["render_mesh_npz"])
    _V, _F = _d["verts"].astype(np.float32), _d["faces"].astype(np.int64)
    _c = _V[_F].mean(axis=1)
    EC = CFG.get("edge_cell_m", 2.0)
    _hi = _c[_c[:, 2] >= CFG.get("edge_land_z", 6.0)]
    _gx = np.floor(_hi[:, 0] / EC).astype(np.int64)
    _gy = np.floor(_hi[:, 1] / EC).astype(np.int64)
    _x0, _y0 = _gx.min(), _gy.min()
    _W, _H = int(_gx.max() - _x0 + 1), int(_gy.max() - _y0 + 1)
    land = np.zeros((_W, _H), bool)
    land[_gx - _x0, _gy - _y0] = True
    land = ndimage.binary_closing(land, np.ones((3, 3), bool))    # bridge sampling holes
    dist = ndimage.distance_transform_edt(land) * EC              # metres from the edge
    EDGE = (dist, _x0, _y0, _W, _H, EC)
    print("edge map %dx%d cells, land %d, max inset %.1f m"
          % (_W, _H, int(land.sum()), float(dist.max())))


def edge_dist(pts):
    dist, x0, y0, W, H, EC = EDGE
    ix = np.clip(np.floor(pts[:, 0] / EC).astype(np.int64) - x0, 0, W - 1)
    iy = np.clip(np.floor(pts[:, 1] / EC).astype(np.int64) - y0, 0, H - 1)
    return dist[ix, iy]


groups = []
for g in CFG["groups"]:
    m = inside.copy()
    m &= (z >= g["z_min"]) & (z <= g["z_max"])
    m &= (nz >= g["nz_min"]) & (nz <= g["nz_max"])
    pts, nms = pick(m, g["per_m2"], 1.0, g["name"])
    pts, nms = thin(pts, nms, g.get("spacing_m", 2.0))
    if g.get("max"):
        if len(pts) > g["max"]:
            sel = rng.choice(len(pts), g["max"], replace=False)
            pts, nms = pts[sel], nms[sel]
    meshes = g["meshes"]
    mi = rng.integers(0, len(meshes), len(pts))
    lo, hi = g.get("scale", [0.7, 1.2])
    sc = rng.uniform(lo, hi, len(pts))
    yaw = rng.uniform(0, 360, len(pts))
    # sink slightly so nothing floats off the surface
    sink = g.get("sink_m", 0.25)
    pts = pts - nms * sink

    # Gullies and bare rock, not even stipple.
    cl = g.get("clump")
    if cl and len(pts):
        keep = clump(pts, cl["cell_m"], cl["threshold"], cl.get("seed", 7))
        print("  %-7s clump %d -> %d" % (g["name"], len(pts), int(keep.sum())))
        pts, nms, sc, yaw, mi = pts[keep], nms[keep], sc[keep], yaw[keep], mi[keep]

    ins = g.get("edge_inset_m")
    if ins and EDGE is not None and len(pts):
        keep = edge_dist(pts) >= ins
        print("  %-7s edge inset %.1fm  %d -> %d" % (g["name"], ins, len(pts), int(keep.sum())))
        pts, nms, sc, yaw, mi = pts[keep], nms[keep], sc[keep], yaw[keep], mi[keep]

    # Nothing grows below the waterline. The ocean plane is z=0; give leaf groups a
    # margin so a plant is never half-drowned at the shoreline.
    wc = g.get("water_clear_m")
    if wc is not None and len(pts):
        dry = pts[:, 2] >= wc
        if (~dry).sum():
            print("  %-7s drowned %d dropped" % (g["name"], int((~dry).sum())))
        pts, nms, sc, yaw, mi = pts[dry], nms[dry], sc[dry], yaw[dry], mi[dry]
    # optional radial split: trees near the bowl overhang it and drop shadows on the
    # lagoon, so they are emitted as a separate group whose shadows can be disabled
    sp = g.get("split")
    if sp:
        cx2, cy2, rad = sp["cx"], sp["cy"], sp["radius_m"]
        d2 = np.hypot(pts[:, 0] - cx2, pts[:, 1] - cy2)
        near = d2 < rad
        for tag, sel in ((sp["near_name"], near), (g["name"], ~near)):
            if sel.sum() == 0:
                continue
            groups.append({
                "name": tag, "meshes": meshes, "lean": g.get("lean", 0.2),
                "instances": [
                    [round(float(pts[i, 0]), 3), round(float(pts[i, 1]), 3), round(float(pts[i, 2]), 3),
                     round(float(nms[i, 0]), 3), round(float(nms[i, 1]), 3), round(float(nms[i, 2]), 3),
                     round(float(sc[i]), 3), round(float(yaw[i]), 1), int(mi[i])]
                    for i in np.nonzero(sel)[0]]})
            print("  %-7s split -> %d" % (tag, int(sel.sum())))
        continue

    groups.append({
        "name": g["name"], "meshes": meshes, "lean": g.get("lean", 0.2),
        "instances": [
            [round(float(pts[i, 0]), 3), round(float(pts[i, 1]), 3), round(float(pts[i, 2]), 3),
             round(float(nms[i, 0]), 3), round(float(nms[i, 1]), 3), round(float(nms[i, 2]), 3),
             round(float(sc[i]), 3), round(float(yaw[i]), 1), int(mi[i])]
            for i in range(len(pts))]
    })
    print("  %-7s kept %d" % (g["name"], len(pts)))

total = sum(len(g["instances"]) for g in groups)
json.dump({"groups": groups, "total": total}, open(OUT, "w"))
print("WROTE %s total=%d" % (OUT, total))
