"""Exact 'is there rendered land under this point' test.

Bins triangles of the mesh that actually renders into an XY hash, then for each
placement does a real point-in-triangle test and takes the highest hit. A coarse
max-of-centroids grid says yes far too often near a cliff edge, which is exactly
where trees were spilling out over the sea.
"""
import numpy as np, json, sys

MESH = sys.argv[1] if len(sys.argv) > 1 else "exports/fbx/SM_Island_T3_Hi_decimated.npz"
PLAC = sys.argv[2] if len(sys.argv) > 2 else "tools/unreal_art/out/placements.json"
d = np.load(MESH)
V, F = d["verts"].astype(np.float64), d["faces"].astype(np.int64)
tri = V[F]
lo = tri[:, :, :2].min(axis=1)
hi = tri[:, :, :2].max(axis=1)
CELL = 4.0
ox, oy = lo[:, 0].min() - 1, lo[:, 1].min() - 1

buckets = {}
c0 = np.floor((lo - [ox, oy]) / CELL).astype(np.int64)
c1 = np.floor((hi - [ox, oy]) / CELL).astype(np.int64)
for i in range(len(tri)):
    for gx in range(c0[i, 0], c1[i, 0] + 1):
        for gy in range(c0[i, 1], c1[i, 1] + 1):
            buckets.setdefault((gx, gy), []).append(i)
print("hashed %d tris into %d cells" % (len(tri), len(buckets)))

a, b, c = tri[:, 0], tri[:, 1], tri[:, 2]
def height_at(p):
    key = (int((p[0] - ox) // CELL), int((p[1] - oy) // CELL))
    idx = buckets.get(key)
    if not idx:
        return None
    idx = np.array(idx)
    A, B, C = a[idx], b[idx], c[idx]
    v0 = B[:, :2] - A[:, :2]; v1 = C[:, :2] - A[:, :2]; v2 = p[:2] - A[:, :2]
    den = v0[:, 0] * v1[:, 1] - v1[:, 0] * v0[:, 1]
    den[np.abs(den) < 1e-12] = 1e-12
    u = (v2[:, 0] * v1[:, 1] - v1[:, 0] * v2[:, 1]) / den
    v = (v0[:, 0] * v2[:, 1] - v2[:, 0] * v0[:, 1]) / den
    ok = (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6)
    if not ok.any():
        return None
    z = A[ok, 2] + (B[ok, 2] - A[ok, 2]) * u[ok] + (C[ok, 2] - A[ok, 2]) * v[ok]
    return float(z.max())

P = json.load(open(PLAC))
print("\n%-11s %7s %9s %9s %9s" % ("group", "n", "no-land", "under-sea", "floating>2m"))
bad_pts = []
for g in P["groups"]:
    A_ = np.array([[i[0], i[1], i[2]] for i in g["instances"]])
    if not len(A_):
        continue
    noland = sea = flo = 0
    for p in A_:
        h = height_at(p)
        if h is None:
            noland += 1; bad_pts.append((g["name"], *p, None)); continue
        if h < 0.0:
            sea += 1; bad_pts.append((g["name"], *p, h)); continue
        if p[2] - h > 2.0:
            flo += 1; bad_pts.append((g["name"], *p, h))
    print("%-11s %7d %9d %9d %9d" % (g["name"], len(A_), noland, sea, flo))
print("\ntotal bad: %d" % len(bad_pts))
json.dump([[str(x[0])] + [float(y) if y is not None else None for y in x[1:]] for x in bad_pts],
          open("tools/unreal_art/out/bad_placements.json", "w"))
