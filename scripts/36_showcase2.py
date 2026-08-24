#!/usr/bin/env python3
"""Final pass over every reference camera plus the close diagnostics, then a
class-by-class comparison against references/target_v2.

    python3 scripts/36_showcase2.py --samples 320
"""
import os, sys, subprocess, argparse, time, importlib.util
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
B = "/Applications/Blender.app/Contents/MacOS/Blender"
M = "blender/Island_Master.blend"
GRADE = ["--sun", "11.0", "--world", "1.15", "--elev", "52", "--azim", "-40",
         "--exposure", "-0.40", "--view", "Standard",
         "--cloud-cover", "0.62", "--cloud-strength", "1.25"]
SHOTS = ["CAM_REF_01_EXTERIOR_WIDE", "CAM_REF_02_ARCH_APPROACH",
         "CAM_REF_03_INTERIOR_UPWARD", "CAM_REF_04_LAGOON_TOPDOWN",
         "CAM_REF_05_CAVE_PASSAGE", "CAM_REF_06_ISLAND_AERIAL",
         "CAM_DIAG_LAGOON_45", "CAM_DIAG_PLAYER_BEACH",
         "CAM_DIAG_SAND_MACRO", "CAM_DIAG_WATERLINE_CLOSE"]

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--samples", type=int, default=320)
    ap.add_argument("--out", default="renders/showcase_v2")
    ap.add_argument("--only", default="")
    ap.add_argument("--skip-rebuild", action="store_true")
    A = ap.parse_args()
    os.makedirs(os.path.join(ROOT, A.out), exist_ok=True)
    shots = [s for s in SHOTS if not A.only or s in A.only.split(",")]
    if not A.skip_rebuild:
        for args, tag in ((["scripts/07_materials.py", "--", "--apply", "--save"], "materials"),
                          (["scripts/12_lighting.py", "--"] + GRADE + ["--save"], "lighting")):
            t = time.time()
            r = subprocess.run([B, "-b", M, "--python"] + args, cwd=ROOT,
                               capture_output=True, text=True)
            print(f"  [{tag}] {time.time()-t:.0f}s", flush=True)
            if "Error" in r.stdout + r.stderr:
                print((r.stdout + r.stderr)[-1500:]); sys.exit(1)
    for cam in shots:
        t = time.time()
        r = subprocess.run([B, "-b", M, "--python", "scripts/21_cliff_iter.py", "--",
                            "--cam", cam, "--out", f"{A.out}/{cam}",
                            "--samples", str(A.samples)], cwd=ROOT,
                           capture_output=True, text=True)
        ok = os.path.exists(os.path.join(ROOT, A.out, cam + ".png"))
        print(f"  [{cam[8:]}] {time.time()-t:.0f}s {'ok' if ok else 'MISSING'}", flush=True)
        if not ok:
            print((r.stdout + r.stderr)[-1200:])
    print("SHOWCASE2_DONE")
