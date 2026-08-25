#!/usr/bin/env python3
"""Solve a camera's pitch and lens against a reference's frame COMPOSITION.

Matching a photograph means matching what fraction of the frame is sky, water and
rock and where each sits vertically - not just the colours inside them. Rendered
small and noisy, because composition survives both.
"""
import os, sys, subprocess, argparse, itertools, json
import numpy as np
from PIL import Image
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
B = "/Applications/Blender.app/Contents/MacOS/Blender"
M = "blender/Island_Master.blend"


def frac(path):
    im = np.asarray(Image.open(path).convert("RGB"), np.float32)
    r, g, b = im[..., 0], im[..., 1], im[..., 2]
    lum = 0.2126*r + 0.7152*g + 0.0722*b
    sky = (b > r + 40) & (b > 120) & (lum > 110)
    water = (b > r + 40) & (g > r + 2) & (lum < 110) & ~sky
    h, w, _ = im.shape
    rows = np.arange(h)[:, None]*np.ones((1, w))
    out = dict(sky=float(sky.mean()), water=float(water.mean()))
    out["sky_row"] = float(rows[sky].mean()/h) if sky.any() else 0.0
    out["water_row"] = float(rows[water].mean()/h) if water.any() else 1.0
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--cam", required=True)
    ap.add_argument("--ref", required=True)
    ap.add_argument("--pitch", default="")
    ap.add_argument("--lens", default="")
    ap.add_argument("--z", default="")
    ap.add_argument("--y", default="")
    ap.add_argument("--samples", type=int, default=24)
    ap.add_argument("--scale", type=float, default=0.45)
    A = ap.parse_args()
    tgt = frac(os.path.join(ROOT, A.ref))
    print("target", {k: round(v, 3) for k, v in tgt.items()})
    pitches = [float(v) for v in A.pitch.split(",")] if A.pitch else [None]
    lenses = [float(v) for v in A.lens.split(",")] if A.lens else [None]
    zs = [float(v) for v in A.z.split(",")] if A.z else [None]
    ys = [float(v) for v in A.y.split(",")] if A.y else [None]
    best = None
    for p, l, z, yy in itertools.product(pitches, lenses, zs, ys):
        tag = f"/tmp/frame_{A.cam[8:]}_{p}_{l}_{z}_{yy}"
        expr = (f"import bpy,math\n"
                f"ob=bpy.data.objects['{A.cam}']\n"
                + (f"ob.rotation_euler[0]=math.radians({p})\n" if p else "")
                + (f"ob.data.lens={l}\n" if l else "")
                + (f"ob.location[2]={z}\n" if z else "")
                + (f"ob.location[1]={yy}\n" if yy else "")
                + "import sys,os\n"
                  "sys.path.insert(0, os.path.join(os.getcwd(),'scripts/lib'))\n"
                  "import blender_common as BC\n"
                  f"BC.setup_render(samples={A.samples})\n"
                  f"BC.render_camera('{A.cam}', '{tag}', scale={A.scale}, samples={A.samples})\n")
        subprocess.run([B, "-b", M, "--python-expr", expr], cwd=ROOT,
                       capture_output=True, text=True)
        if not os.path.exists(tag + ".png"):
            print("  render failed", p, l, z); continue
        f = frac(tag + ".png")
        err = (abs(f["sky"]-tgt["sky"])*4.0 + abs(f["water"]-tgt["water"])*3.0
               + abs(f["water_row"]-tgt["water_row"])*1.5
               + abs(f["sky_row"]-tgt["sky_row"])*1.0)
        print(f"  pitch {p} lens {l} z {z} y {yy}: sky {f['sky']*100:5.1f}% water {f['water']*100:5.1f}% "
              f"waterrow {f['water_row']:.2f} -> err {err:.4f}")
        if best is None or err < best[0]:
            best = (err, p, l, z, f, yy)
    print("BEST", json.dumps(dict(err=round(best[0], 4), pitch=best[1], lens=best[2],
                                 z=best[3], y=best[5])))
