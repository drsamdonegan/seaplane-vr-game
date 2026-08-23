"""Phase 4-7 driver: solve the island's SHAPE parameters against every reference.

Rebuilds the geometry in-process for each trial, so the optimiser edits the real
design parameters in params.py - never a post-hoc object transform.

blender -b blender/Island_Master.blend --python scripts/04_shape_solve.py -- \
    [--res 240] [--voxel 2.2] [--passes 4] [--rounds 3] [--out solved_params.json]
"""
import bpy, os, sys, math, json, time, copy, argparse
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import blender_common as BC
import solver as S
import rebuild as RB
from params import P as P0, CAMERAS, SEED

ROOT = BC.ROOT
argv = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--res", type=int, default=240)
ap.add_argument("--voxel", type=float, default=2.2)
ap.add_argument("--passes", type=int, default=4)
ap.add_argument("--rounds", type=int, default=3)
ap.add_argument("--out", default="references/analysis/solved_params.json")
ap.add_argument("--load", default="")
ap.add_argument("--stages", default="", help="comma-separated subset of the shape stages")
ap.add_argument("--fix-cameras", action="store_true", help="do not move the solved cameras")
ap.add_argument("--cams", default="CAM_REF_01_EXTERIOR_WIDE,CAM_REF_06_ISLAND_AERIAL,"
                                  "CAM_REF_02_ARCH_APPROACH,CAM_REF_03_INTERIOR_UPWARD,"
                                  "CAM_REF_04_LAGOON_TOPDOWN")
A = ap.parse_args(argv)

P = copy.deepcopy(dict(P0))
if A.load and os.path.exists(os.path.join(ROOT, A.load)):
    P.update(json.load(open(os.path.join(ROOT, A.load)))["params"])
    print("loaded params from", A.load, flush=True)

FITCAMS = [c.strip() for c in A.cams.split(",") if c.strip()]
# REF_01 and REF_06 define the island's identity from outside; weight them highest.
WEIGHT = {"CAM_REF_01_EXTERIOR_WIDE": 1.6, "CAM_REF_06_ISLAND_AERIAL": 1.6,
          "CAM_REF_02_ARCH_APPROACH": 1.0, "CAM_REF_03_INTERIOR_UPWARD": 0.8,
          "CAM_REF_04_LAGOON_TOPDOWN": 1.0}

S.setup_silhouette_render()
BC.ensure_collections()
DIMS = {}
for c in FITCAMS:
    ob = bpy.data.objects[c]; rx, ry = ob["res_x"], ob["res_y"]
    DIMS[c] = (A.res, max(4, int(round(A.res*ry/rx))))

_stats = dict(rebuilds=0, renders=0)

def rebuild():
    _stats["rebuilds"] += 1
    RB.rebuild_fit(P, SEED, voxel=A.voxel, collection=BC.coll("00_REFERENCE"))
    S.isolate({RB.FIT})

def score_cam(c):
    _stats["renders"] += 1
    w, h = DIMS[c]
    return S.balanced_iou(S.render_mask(c, w, h), S.ref_mask(CAMERAS[c]["ref"], w, h))

def score_all(do_rebuild=True):
    if do_rebuild: rebuild()
    tot = sum(WEIGHT[c]*score_cam(c) for c in FITCAMS)
    return tot / sum(WEIGHT[c] for c in FITCAMS)

# ----------------------------------------------------------------- shape knobs
def pk(key, step, lo=None, hi=None, rel=None):
    """Knob on P[key]. With rel=<other key>, lo/hi are limits on (P[key] - P[rel]),
    which is how the arch roof THICKNESS is constrained rather than its absolute top."""
    if rel is None:
        return S.Knob(key, lambda k=key: P[k], lambda v, k=key: P.__setitem__(k, v), step, lo, hi)
    k = S.Knob(key, lambda k=key: P[k], lambda v, k=key: P.__setitem__(k, v), step, None, None)
    def clamp(v, k=key, r=rel, lo=lo, hi=hi):
        base = P[r]
        if lo is not None: v = max(base + lo, v)
        if hi is not None: v = min(base + hi, v)
        return v
    k.clamp = clamp
    return k

def pk_tuple(key, i, step, lo=None, hi=None):
    def get(k=key, i=i): return P[k][i]
    def set_(v, k=key, i=i):
        t = list(P[k]); t[i] = v; P[k] = tuple(t)
    return S.Knob(f"{key}[{i}]", get, set_, step, lo, hi)

PS = lambda: max(P.get("plan_scale", 1.0), 1e-3)
HS = lambda: max(P.get("height_scale", 1.0), 1e-3)


def pk_radii(group, n_groups, step):
    R = P["outer_radii"]; n = len(R)
    idx = [i for i in range(n) if i*n_groups//n == group]
    def get(idx=idx): return float(np.mean([P["outer_radii"][i] for i in idx]))
    def set_(v, idx=idx):
        R = list(P["outer_radii"]); cur = float(np.mean([R[i] for i in idx]))
        d = v - cur
        for i in idx: R[i] = max(30.0, R[i] + d)
        P["outer_radii"] = R
    return S.Knob(f"outer_radii.g{group}", get, set_, step, 70.0/PS(), 128.0/PS())

# The user explicitly rejected over-tall outer cliffs, so the OUTER control points
# are capped at the brief's 18-35 m; only the rear massif and interior rim may go higher.
OUTER_TOP_IDX = {0, 1, 2, 3, 4, 5, 6}    # channel mouth, the two front hills, the flanks

def pk_top(i, step):
    def get(i=i): return P["top_points"][i][2]
    def set_(v, i=i):
        t = [list(x) for x in P["top_points"]]; t[i][2] = max(4.0, v)
        P["top_points"] = [tuple(x) for x in t]
    if i in OUTER_TOP_IDX:
        lo, hi = 18.0/HS(), 35.0/HS()
    else:
        lo, hi = 20.0/HS(), 66.0/HS()
    return S.Knob(f"top_points[{i}].h", get, set_, step, lo, hi)

def pk_topxy(i, j, step):
    def get(i=i, j=j): return P["top_points"][i][j]
    def set_(v, i=i, j=j):
        t = [list(x) for x in P["top_points"]]; t[i][j] = v
        P["top_points"] = [tuple(x) for x in t]
    return S.Knob(f"top_points[{i}].{'xy'[j]}", get, set_, step)

def pk_bowl(step, lo=None, hi=None):
    def get(): return float(np.max([e[1] for e in P["bowl_expand"]]))
    def set_(v):
        cur = float(np.max([e[1] for e in P["bowl_expand"]]))
        k = v/max(cur, 1e-3)
        P["bowl_expand"] = [(z, e*k) for z, e in P["bowl_expand"]]
    return S.Knob("bowl_expand.max", get, set_, step, lo, hi)

GLOBAL_KNOBS = lambda: [
    pk("plan_scale", 0.035, 0.78, 1.08),      # island stays ~200-240 m across
    pk("height_scale", 0.05, 0.92, 1.55),
]
FOOTPRINT_KNOBS = lambda: [pk_radii(g, 8, 5.5) for g in range(8)] + [
    pk_tuple("outer_centre", 1, 6.0),
]
HEIGHT_KNOBS = lambda: [pk_top(i, 2.6) for i in range(len(P["top_points"]))] + [
    pk("top_base_height", 1.6, 16.0/HS(), 34.0/HS()),
]
# Bounds are design constraints, not optimiser conveniences. They keep the solved
# island inside the brief's stated ranges (converted to design units, i.e. divided
# by plan_scale / height_scale) and preserve the features the references define.
COVE_KNOBS = lambda: [
    pk_tuple("lagoon_centre", 0, 4.0), pk_tuple("lagoon_centre", 1, 5.0),
    # lagoon 75-95 m across in WORLD units -> semi-axis 37.5-47.5 / plan_scale
    pk_tuple("lagoon_radii", 0, 3.0, 37.5/PS(), 49.0/PS()),
    pk_tuple("lagoon_radii", 1, 3.0, 34.0/PS(), 46.0/PS()),
    pk_bowl(2.0, lo=9.0/PS(), hi=26.0/PS()),   # the overhang is a defining feature
    pk_tuple("beach_centre", 0, 4.0), pk_tuple("beach_centre", 1, 4.0),
    pk("beach_radius", 2.5, 24.0/PS(), 52.0/PS()),
    pk("beach_width", 2.0, 15.0/PS(), 30.0/PS()),   # beach depth 15-28 m
]
CHANNEL_KNOBS = lambda: [
    pk("channel_axis_x", 2.5, -14.0, 14.0),
    pk("channel_half_w", 1.2, 10.0/PS(), 16.0/PS()),      # channel 20-30 m wide
    pk("channel_throat_w", 1.0, 8.5/PS(), 14.0/PS()),
    pk("channel_y_inner", 4.0, -40.0, -8.0),
    pk("channel_bend", 1.5, -10.0, 10.0),
    pk("channel_throat_y", 5.0, -80.0, -34.0),
]
ARCH_KNOBS = lambda: [
    pk("arch_y", 4.0, -100.0, -50.0),                     # stays at the seaward mouth
    pk("arch_span", 2.0, 32.0/PS(), 44.0/PS()),           # brief: 32-44 m clear span
    pk("arch_clear_height", 1.2, 16.0/HS(), 24.0/HS()),   # brief: 16-24 m clear height
    pk("arch_apex_x", 2.5, -14.0, 10.0),
    pk("arch_roof_apex", 1.5, 6.0/HS(), 14.0/HS(), rel="arch_clear_height"),
    pk("arch_roof_haunch", 2.0, 14.0/HS(), 26.0/HS(), rel="arch_clear_height"),
    pk("arch_half_depth", 1.5, 11.0/PS(), 22.0/PS()),     # a bridge, not a knife edge
    pk("arch_haunch_bias", 0.08, 0.15, 0.75),             # must stay asymmetric
]
PEAK_KNOBS = lambda: [
    pk_tuple("peak_centre", 0, 4.0, 10.0/PS(), 70.0/PS()),   # rear-RIGHT: x > 0
    pk_tuple("peak_centre", 1, 4.0, 40.0/PS(), 95.0/PS()),   # rear:       y > 0
    pk("peak_height", 3.0, 50.0/HS(), 68.0/HS()),            # brief: 50-65 m
    pk("peak_radius", 3.0, 32.0/PS(), 60.0/PS()),
]

STAGES = [("global", GLOBAL_KNOBS), ("footprint", FOOTPRINT_KNOBS), ("heights", HEIGHT_KNOBS),
          ("cove", COVE_KNOBS), ("channel", CHANNEL_KNOBS), ("arch", ARCH_KNOBS),
          ("peak", PEAK_KNOBS)]
if A.stages:
    want = {x.strip() for x in A.stages.split(",") if x.strip()}
    STAGES = [st for st in STAGES if st[0] in want]
# The fit geometry is BARE ROCK but the reference masks include the canopy, which adds
# roughly 8-10 m of silhouette. Height knobs would absorb that bias by growing the rock,
# so height/global stages are normally excluded once the cameras are solved.

t0 = time.time()
rebuild()
print("=== initial ===", flush=True)
for c in FITCAMS: print(f"  {CAMERAS[c]['ref']:24s} IoU {score_cam(c):.4f}", flush=True)
best = score_all()
print(f"  weighted {best:.4f}", flush=True)

for rnd in range(A.rounds):
    print(f"\n########## ROUND {rnd+1}/{A.rounds} ##########", flush=True)
    if A.fix_cameras:
        print("--- cameras: held ---", flush=True)
    print("--- cameras ---", flush=True) if not A.fix_cameras else None
    for c in ([] if A.fix_cameras else FITCAMS):
        S.coordinate_descent(lambda c=c: score_cam(c),
                             S.cam_knobs(c, dx=4, dy=12, dz=2.5, dpitch=1.0, dyaw=0.9, dlens=1.0),
                             passes=3, verbose=False)
        print(f"  {CAMERAS[c]['ref']:24s} IoU {score_cam(c):.4f}", flush=True)
    for name, mk in STAGES:
        knobs = mk()
        print(f"--- shape: {name} ({len(knobs)} knobs) ---", flush=True)
        S.coordinate_descent(score_all, knobs, passes=A.passes, shrink=0.6, verbose=True)

print("\n=== final ===", flush=True)
rebuild()
scores = {CAMERAS[c]["ref"]: round(score_cam(c), 4) for c in FITCAMS}
for k, v in scores.items(): print(f"  {k:24s} IoU {v:.4f}", flush=True)
sol = dict(params={k: (list(v) if isinstance(v, tuple) else v) for k, v in P.items()},
           cameras={c: dict(loc=[round(x, 3) for x in bpy.data.objects[c].location],
                            rot=[round(math.degrees(x), 3) for x in bpy.data.objects[c].rotation_euler],
                            lens=round(bpy.data.objects[c].data.lens, 3)) for c in FITCAMS},
           scores=scores, stats=_stats, seconds=round(time.time()-t0, 1))
out = os.path.join(ROOT, A.out)
os.makedirs(os.path.dirname(out), exist_ok=True)
with open(out, "w") as f: json.dump(sol, f, indent=2)
print("SOLVED", json.dumps(scores), f"{_stats['rebuilds']} rebuilds in {sol['seconds']}s", flush=True)
