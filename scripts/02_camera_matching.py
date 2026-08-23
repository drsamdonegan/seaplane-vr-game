"""Phase 3: solve reference cameras + global island proportions by silhouette IoU.

blender -b blender/Island_Master.blend --python scripts/02_camera_matching.py -- [--res 260] [--passes 5]
Writes references/analysis/camera_solution.json and re-saves the .blend.
"""
import bpy, os, sys, math, json, time, argparse
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import blender_common as BC
import solver as S
from params import CAMERAS

ROOT = BC.ROOT
argv = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--res", type=int, default=260)
ap.add_argument("--passes", type=int, default=6)
ap.add_argument("--cams", default="CAM_REF_01_EXTERIOR_WIDE,CAM_REF_06_ISLAND_AERIAL")
ap.add_argument("--scale", action="store_true", help="also solve global island XY/Z scale")
ap.add_argument("--reset", action="store_true", help="reset cameras + island scale from params.py first")
A = ap.parse_args(argv)

if A.reset:
    BC.build_cameras()
    for n in ("SM_Island_Macro", "SM_Island_Seabed", S.FIT_OBJ):
        if n in bpy.data.objects: bpy.data.objects[n].scale = (1, 1, 1)
    print("reset cameras + island scale from params.py", flush=True)

S.setup_silhouette_render()
ISLAND = "SM_Island_Macro"
FIT = S.build_fit_geometry()
print("fit mesh:", len(FIT.data.polygons), "tris (clipped at the waterline)", flush=True)
S.isolate({S.FIT_OBJ})

FIT = [c.strip() for c in A.cams.split(",") if c.strip()]
DIMS = {}
for c in FIT:
    ob = bpy.data.objects[c]
    rx, ry = ob["res_x"], ob["res_y"]
    w = A.res; h = max(4, int(round(A.res*ry/rx)))
    DIMS[c] = (w, h)

def score_cam(c):
    w, h = DIMS[c]
    return S.balanced_iou(S.render_mask(c, w, h), S.ref_mask(CAMERAS[c]["ref"], w, h))

def score_all():
    return float(np.mean([score_cam(c) for c in FIT]))

t0 = time.time(); n_eval = [0]
_orig = S.render_mask
def counted(*a, **k):
    n_eval[0] += 1; return _orig(*a, **k)
S.render_mask = counted

print("=== initial ===", flush=True)
for c in FIT: print(f"  {c}: IoU {score_cam(c):.4f}", flush=True)

# --- stage 1: coarse per-camera pose ---------------------------------------
for c in FIT:
    print(f"=== solving {c} (coarse pose) ===", flush=True)
    S.coordinate_descent(lambda c=c: score_cam(c), S.cam_knobs(c), passes=3)

# --- stage 2: global island proportions, cameras re-fitted at every step ----
if A.scale:
    print("=== solving island proportions ===", flush=True)
    def obj_with_refit():
        for c in FIT:
            S.coordinate_descent(lambda c=c: score_cam(c), S.cam_knobs(
                c, dx=4, dy=12, dz=2.5, dpitch=1.0, dyaw=0.9, dlens=1.0), passes=3, verbose=False)
        return score_all()
    S.coordinate_descent(obj_with_refit, S.obj_scale_knobs([S.FIT_OBJ], sxy=0.10, sz=0.18),
                         passes=6, shrink=0.6, verbose=True)

# --- stage 3: fine per-camera polish ---------------------------------------
for c in FIT:
    print(f"=== polishing {c} ===", flush=True)
    S.coordinate_descent(lambda c=c: score_cam(c), S.cam_knobs(
        c, dx=3, dy=8, dz=2, dpitch=0.8, dyaw=0.7, dlens=0.8), passes=A.passes)

print("=== final ===", flush=True)
sol = {"island_scale": [round(v,4) for v in bpy.data.objects[S.FIT_OBJ].scale], "cameras": {}, "scores": {}}
for c in FIT:
    ob = bpy.data.objects[c]
    sol["cameras"][c] = dict(
        loc=[round(v, 3) for v in ob.location],
        rot=[round(math.degrees(v), 3) for v in ob.rotation_euler],
        lens=round(ob.data.lens, 3),
        hfov=round(BC.hfov_deg(ob), 2) if ob.data.type == 'PERSP' else None)
    sol["scores"][CAMERAS[c]["ref"]] = round(score_cam(c), 4)
    print(f"  {c}: IoU {sol['scores'][CAMERAS[c]['ref']]:.4f}  {sol['cameras'][c]}", flush=True)
sol["evals"] = n_eval[0]; sol["seconds"] = round(time.time()-t0, 1)
print(f"  {n_eval[0]} renders in {sol['seconds']}s", flush=True)

out = os.path.join(ROOT, "references/analysis/camera_solution.json")
with open(out, "w") as f: json.dump(sol, f, indent=2)
for ob in bpy.data.objects:
    if ob.type == 'MESH': ob.hide_render = False
BC.setup_render(samples=32)
BC.save_blend(os.path.join(ROOT, "blender/Island_Master.blend"))
print("SOLUTION", json.dumps(sol["scores"]))
