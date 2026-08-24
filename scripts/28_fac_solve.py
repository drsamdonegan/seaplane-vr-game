#!/usr/bin/env python3
"""Solve bed_fac_lo so the bedding ramp's dark stops cover the intended area share.

The ramp's dark colours occupy the first 9% of its Fac RANGE, but what matters is
what share of the WALL lands there, and that depends on the Fac distribution -
which changes every time _bed_tone is touched. Measured, 9% of range was covering
40% of area. Bisect on the rendered result instead of assuming.
"""
import os, re, subprocess, sys
import numpy as np
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
B = "/Applications/Blender.app/Contents/MacOS/Blender"
M = "blender/Island_Master.blend"
PAR = os.path.join(ROOT, "scripts/lib/params.py")
TARGET = float(sys.argv[1]) if len(sys.argv) > 1 else 0.12


def set_lo(v):
    s = open(PAR).read()
    s = re.sub(r"bed_fac_lo = [0-9.]+,", f"bed_fac_lo = {v:.3f},", s)
    open(PAR, "w").write(s)


def dark_share():
    subprocess.run([B, "-b", M, "--python", "scripts/07_materials.py", "--",
                    "--apply", "--save"], cwd=ROOT, capture_output=True, text=True)
    subprocess.run([B, "-b", M, "--python", "scripts/24_debug_fac.py", "--",
                    "--node", "dbg_ramp", "--output",
                    "--out", "renders/iterations/dbg_ramp"], cwd=ROOT,
                   capture_output=True, text=True)
    a = np.asarray(Image.open(os.path.join(ROOT, "renders/iterations/dbg_ramp.png")
                              ).convert("RGB").resize((640, 1064)), float)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    lum = a.mean(2)
    fol = (g > r + 10) & (g > b + 10)
    sky = (b > r - 12) & (lum > 120) & ~fol
    wat = (b > r + 10) & (lum <= 120) & ~fol
    rock = ~(fol | sky | wat) & (lum > 2)
    return (rock & (lum < 60)).sum() / max(rock.sum(), 1)


lo, hi = 0.05, 0.55
for it in range(6):
    mid = 0.5*(lo + hi)
    set_lo(mid)
    d = dark_share()
    print(f"iter {it}  bed_fac_lo {mid:.3f} -> dark share {d:.3f}  (target {TARGET})")
    if abs(d - TARGET) < 0.015:
        break
    if d > TARGET:
        hi = mid          # too much dark -> lower lo
    else:
        lo = mid
print(f"FINAL bed_fac_lo {mid:.3f}")
