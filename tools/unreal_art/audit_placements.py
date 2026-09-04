"""Audit planned placements against the surface that ACTUALLY renders.

Flags three failure modes the user reported:
  submerged  - below the ocean plane at z=0
  floating   - no island surface within reach (detached, or on geometry that
               decimation removed)
  buried     - island surface sits well ABOVE the plant at the same column, so
               the plant is inside the rock or under an overhang
"""
import numpy as np, json, sys

PLAC = json.load(open("tools/unreal_art/out/placements.json"))
isl = np.load("exports/fbx/SM_Island_T3_Hi_decimated.npz")
sea = np.load("exports/fbx/SM_Seabed_T3_Hi_decimated.npz") if len(sys.argv) > 1 else None

V, F = isl["verts"].astype(np.float32), isl["faces"].astype(np.int64)
tri = V[F]                       # (n,3,3)
cent = tri.mean(axis=1)
print("render mesh: %d tris  x %.0f..%.0f  y %.0f..%.0f  z %.1f..%.1f" % (
    len(tri), V[:,0].min(), V[:,0].max(), V[:,1].min(), V[:,1].max(), V[:,2].min(), V[:,2].max()))

# column grid: per (x,y) cell keep the min and max surface z seen
CELL = 2.0
gx = np.floor(cent[:,0]/CELL).astype(np.int64)
gy = np.floor(cent[:,1]/CELL).astype(np.int64)
x0, y0 = gx.min(), gy.min()
W, H = int(gx.max()-x0+1), int(gy.max()-y0+1)
zmax = np.full((W,H), -1e9, np.float32)
zmin = np.full((W,H),  1e9, np.float32)
np.maximum.at(zmax, (gx-x0, gy-y0), cent[:,2])
np.minimum.at(zmin, (gx-x0, gy-y0), cent[:,2])
occupied = zmax > -1e8
print("columns with surface: %d of %d" % (occupied.sum(), W*H))

rows = []
for g in PLAC["groups"]:
    P = np.array([[i[0],i[1],i[2]] for i in g["instances"]], np.float32)
    if not len(P): continue
    cx = np.clip(np.floor(P[:,0]/CELL).astype(np.int64)-x0, 0, W-1)
    cy = np.clip(np.floor(P[:,1]/CELL).astype(np.int64)-y0, 0, H-1)
    occ  = occupied[cx, cy]
    top  = zmax[cx, cy]
    bot  = zmin[cx, cy]
    sub  = P[:,2] < 0.0                      # below the ocean plane
    # no island in this column at all -> hanging over open water
    nocol = ~occ
    # island surface is >3m above the plant in the same column -> inside/under rock
    buried = occ & (P[:,2] < top - 3.0)
    # plant is >3m above the highest surface in its column -> floating in the air
    float_ = occ & (P[:,2] > top + 3.0)
    rows.append((g["name"], len(P), sub.sum(), nocol.sum(), buried.sum(), float_.sum()))

print("\n%-11s %7s %9s %9s %8s %9s" % ("group","count","submerged","no-column","buried","floating"))
tot=[0]*5
for n,c,s,nc,b,f in rows:
    print("%-11s %7d %9d %9d %8d %9d" % (n,c,s,nc,b,f))
    for i,v in enumerate((c,s,nc,b,f)): tot[i]+=v
print("%-11s %7d %9d %9d %8d %9d" % ("TOTAL",*tot))
bad = tot[1]+tot[2]+tot[3]+tot[4]
print("\n%d of %d instances are wrong (%.1f%%)" % (bad, tot[0], 100.0*bad/tot[0]))
