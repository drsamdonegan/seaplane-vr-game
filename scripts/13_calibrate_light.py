"""Sweep lighting/exposure and score each against the reference's colour statistics.

blender -b blender/Island_Master.blend --python scripts/13_calibrate_light.py -- [--cam CAM_REF_06_ISLAND_AERIAL]
"""
import bpy, os, sys, json, math, argparse, itertools
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import blender_common as BC
import solver as S
from params import CAMERAS
import importlib
LT = importlib.import_module("13_calibrate_light") if False else None
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

ROOT = BC.ROOT
argv = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--cam", default="CAM_REF_06_ISLAND_AERIAL")
ap.add_argument("--res", type=int, default=340)
ap.add_argument("--samples", type=int, default=24)
A = ap.parse_args(argv)

REF = CAMERAS[A.cam]["ref"]
TMP = os.path.join(ROOT, "renders/diagnostics/_light")
os.makedirs(TMP, exist_ok=True)


def img_stats(path, max_w=340):
    img = bpy.data.images.load(path, check_existing=False)
    W, H, CH = img.size[0], img.size[1], img.channels
    px = np.empty(len(img.pixels), np.float32); img.pixels.foreach_get(px)
    bpy.data.images.remove(img)
    a = px.reshape(H, W, CH)[::-1, :, :3]
    return stats_from(a)


def stats_from(a):
    lum = a @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    mx = a.max(-1); mn = a.min(-1)
    sat = np.where(mx > 1e-5, (mx-mn)/np.maximum(mx, 1e-5), 0)
    return dict(mean=float(lum.mean()), p10=float(np.percentile(lum, 10)),
                p50=float(np.percentile(lum, 50)), p90=float(np.percentile(lum, 90)),
                sat=float(sat.mean()),
                warm=float((a[..., 0]-a[..., 2]).mean()))


def ref_stats():
    p = os.path.join(ROOT, "references/original", REF + ".png")
    img = bpy.data.images.load(p, check_existing=False)
    W, H, CH = img.size[0], img.size[1], img.channels
    px = np.empty(len(img.pixels), np.float32); img.pixels.foreach_get(px)
    bpy.data.images.remove(img)
    a = px.reshape(H, W, CH)[::-1, :, :3]
    # references are sRGB-encoded; Blender loads them linearised, so re-encode
    a = np.clip(a, 0, 1) ** (1/2.2)
    return stats_from(a.astype(np.float32))


RS = ref_stats()
print("REF   ", {k: round(v, 4) for k, v in RS.items()}, flush=True)

sc = bpy.context.scene
BC.setup_render(samples=A.samples)
ob = bpy.data.objects[A.cam]
sc.camera = ob
rx, ry = ob["res_x"], ob["res_y"]
sc.render.resolution_x = A.res; sc.render.resolution_y = max(4, int(A.res*ry/rx))

import subprocess
lightmod = os.path.join(ROOT, "scripts/12_lighting.py")
spec = importlib.util.spec_from_file_location("lightmod", lightmod)
LM = importlib.util.module_from_spec(spec)
sys.argv = [lightmod]                   # stop its argparse from seeing our argv
spec.loader.exec_module(LM)

results = []
# The painted references are HIGH KEY: REF_06 has p10 = 0.51, i.e. essentially
# no deep shadow. Reaching that needs an ambient-dominant rig, so the sweep
# runs low sun against high sky rather than the other way round.
GRID = list(itertools.product([1.6, 2.6, 3.6], [3.5, 5.0, 7.0], [0.0, 0.4, 0.8], ["Standard"]))
for sun, world, expo, view in GRID:
    LM.sky_world(world); LM.sun(sun, 54.0, -34.0)
    try:
        sc.view_settings.view_transform = view
        sc.view_settings.look = 'None'
    except Exception: pass
    sc.view_settings.exposure = expo
    p = os.path.join(TMP, "cal")
    sc.render.filepath = p
    bpy.ops.render.render(write_still=True)
    st = img_stats(p + ".png")
    err = (abs(st["mean"]-RS["mean"])*2.0 + abs(st["p50"]-RS["p50"])*1.8
           + abs(st["p10"]-RS["p10"])*2.4
           + abs(st["p90"]-RS["p90"])*1.2 + abs(st["sat"]-RS["sat"])*2.6
           + abs(st["warm"]-RS["warm"])*1.4)
    results.append((err, sun, world, expo, view, st))
    print(f"  sun={sun} world={world} expo={expo:+.2f} view={view:8s} "
          f"err={err:.4f} mean={st['mean']:.3f} sat={st['sat']:.3f} warm={st['warm']:+.3f}", flush=True)

results.sort(key=lambda r: r[0])
best = results[0]
print(f"BEST sun={best[1]} world={best[2]} exposure={best[3]} view={best[4]} err={best[0]:.4f}", flush=True)
json.dump(dict(ref=RS, best=dict(sun=best[1], world=best[2], exposure=best[3], view=best[4],
                                 err=best[0], stats=best[5]),
               all=[dict(err=r[0], sun=r[1], world=r[2], exposure=r[3], view=r[4], stats=r[5])
                    for r in results]),
          open(os.path.join(ROOT, "references/analysis/light_calibration.json"), "w"), indent=2)
