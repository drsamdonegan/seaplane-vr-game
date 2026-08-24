#!/usr/bin/env python3
"""One water/beach iteration: rebuild the rig, render two frames, measure them.

    python3 scripts/35_water_iter.py <tag> [--samples 64] [--cams ...] [--geo]

--geo also re-runs the field build and bootstrap, which is only needed when the
BATHYMETRY changed; a shader-only change skips it and the loop is ~2 minutes.
"""
import os, sys, subprocess, argparse, time
import numpy as np
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
B = "/Applications/Blender.app/Contents/MacOS/Blender"
M = "blender/Island_Master.blend"
GRADE = ["--sun", "11.0", "--world", "1.15", "--elev", "52", "--azim", "-40",
         "--exposure", "-0.40", "--view", "Standard",
         "--cloud-cover", "0.62", "--cloud-strength", "1.25"]

# Distribution targets, measured off references/target_v2 with the same colour
# classifier that reads the render (scripts/33_target_stats.py). Fixed crops kept
# drifting onto whatever the last bathymetry change put under them; a percentile
# of the whole water class does not care where the camera is pointing.
TARGETS = {
    "CAM_REF_06_ISLAND_AERIAL": dict(
        ref="T3", water=dict(p10=(1, 51, 85), p50=(16, 87, 124), p90=(101, 174, 216)),
        sand=dict(p50=(218, 201, 172)), foam_cov=2.5, water_cov=62.0),
    "CAM_REF_04_LAGOON_TOPDOWN": dict(
        ref="T4", water=dict(p10=(0, 31, 35), p50=(5, 67, 72), p90=(96, 145, 137)),
        sand=dict(p50=(221, 205, 184)), foam_cov=2.9, water_cov=15.1),
    "CAM_REF_03_INTERIOR_UPWARD": dict(
        ref="T1", water=dict(p10=(0, 28, 29), p50=(15, 66, 66), p90=(122, 179, 247)),
        sand=dict(p50=(239, 224, 198)), foam_cov=6.0, water_cov=23.0),
}

def run(args, tag):
    t = time.time()
    r = subprocess.run(args, cwd=ROOT, capture_output=True, text=True)
    bad = [l for l in (r.stdout + r.stderr).splitlines()
           if "Error" in l or "Traceback" in l or "error:" in l]
    print(f"  [{tag}] {time.time()-t:.0f}s" + ("  " + bad[0] if bad else ""))
    if bad:
        print("\n".join((r.stdout + r.stderr).splitlines()[-25:]))
        sys.exit(1)
    return r.stdout


def measure(out, cams=None):
    import importlib.util
    spec = importlib.util.spec_from_file_location("ts", os.path.join(ROOT, "scripts/33_target_stats.py"))
    ts = importlib.util.module_from_spec(spec); spec.loader.exec_module(ts)
    for cam, T in TARGETS.items():
        if cams and cam not in cams:
            continue
        p = os.path.join(ROOT, out, cam + ".png")
        if not os.path.exists(p):
            continue
        rep = ts.report(p)
        cl = {c["name"]: c for c in rep["classes"]}
        print(f"\n  {cam[8:]}  vs {T['ref']}")
        w = cl.get("water", {})
        if "p50" in w:
            for q in ("p10", "p50", "p90"):
                t = T["water"][q]; m = w[q]
                print(f"    water {q}  target {t[0]:5.0f}{t[1]:5.0f}{t[2]:5.0f}   "
                      f"render {m[0]:5.0f}{m[1]:5.0f}{m[2]:5.0f}   "
                      f"d {m[0]-t[0]:+5.0f}{m[1]-t[1]:+5.0f}{m[2]-t[2]:+5.0f}")
            print(f"    water cover  target {T['water_cov']:5.1f}%  render {w['cover']:5.1f}%")
        sd = cl.get("sand", {})
        if "p50" in sd:
            t = T["sand"]["p50"]; m = sd["p50"]
            print(f"    sand  p50  target {t[0]:5.0f}{t[1]:5.0f}{t[2]:5.0f}   "
                  f"render {m[0]:5.0f}{m[1]:5.0f}{m[2]:5.0f}   "
                  f"d {m[0]-t[0]:+5.0f}{m[1]-t[1]:+5.0f}{m[2]-t[2]:+5.0f}")
        fo = cl.get("foam", {})
        if "cover" in fo:
            print(f"    foam  cover  target {T['foam_cov']:5.1f}%  render {fo['cover']:5.1f}%")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("tag")
    ap.add_argument("--samples", type=int, default=64)
    ap.add_argument("--cams", default="CAM_REF_06_ISLAND_AERIAL,CAM_REF_04_LAGOON_TOPDOWN")
    ap.add_argument("--geo", action="store_true")
    ap.add_argument("--mats", action="store_true")
    ap.add_argument("--shore", action="store_true")
    ap.add_argument("--measure-only", action="store_true")
    A = ap.parse_args()
    out = f"renders/iterations/{A.tag}"
    os.makedirs(os.path.join(ROOT, out), exist_ok=True)
    if not A.measure_only:
        if A.geo:
            run(["python3", "scripts/03_macro_blockout.py", "final"], "field")
            run([B, "-b", "--python", "scripts/00_bootstrap.py", "--", "final"], "bootstrap")
            run([B, "-b", M, "--python", "scripts/19_cameras.py", "--", "--save"], "cameras")
        if A.geo or A.mats:
            run([B, "-b", M, "--python", "scripts/07_materials.py", "--", "--apply", "--save"], "materials")
        if A.geo or A.shore:
            run([B, "-b", M, "--python", "scripts/16_shoreline.py", "--", "--save"], "shoreline")
        if A.geo:
            run([B, "-b", M, "--python", "scripts/08_vegetation.py", "--",
                 "--samples", "900000", "--save"], "vegetation")
        run([B, "-b", M, "--python", "scripts/12_lighting.py", "--"] + GRADE + ["--save"], "lighting+water")
        for cam in A.cams.split(","):
            run([B, "-b", M, "--python", "scripts/21_cliff_iter.py", "--",
                 "--cam", cam, "--out", f"{out}/{cam}", "--samples", str(A.samples)], cam[8:])
    measure(out, set(A.cams.split(',')))
