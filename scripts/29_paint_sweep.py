#!/usr/bin/env python3
"""Sweep the painted-shadow divide and report the REF_03 wall percentiles.

paint_lo/paint_hi decide how much of the wall counts as lit. The reference wants
roughly half its rock below 96 and a quarter above 182; too generous a divide
floods the frame with ivory, too mean a one leaves the gradient it is there to
remove.
"""
import os, re, subprocess, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
B = "/Applications/Blender.app/Contents/MacOS/Blender"
M = "blender/Island_Master.blend"
PAR = os.path.join(ROOT, "scripts/lib/params.py")

# (paint_lo, paint_hi, lit gamma, shadow gamma)
RIGS = [(0.34, 0.84, 0.70, 1.75), (0.46, 0.90, 0.70, 1.75),
        (0.56, 0.94, 0.70, 1.75), (0.46, 0.90, 0.60, 2.10),
        (0.56, 0.94, 0.60, 2.10), (0.64, 0.96, 0.55, 2.10)]

for lo, hi, lgam, sgam in RIGS:
    s = open(PAR).read()
    s = re.sub(r"paint_lo = [0-9.]+,", f"paint_lo = {lo},", s)
    s = re.sub(r"paint_hi = [0-9.]+,", f"paint_hi = {hi},", s)
    s = re.sub(r"paint_lit_gamma    = [0-9.]+,", f"paint_lit_gamma    = {lgam},", s)
    s = re.sub(r"paint_shadow_gamma = [0-9.]+,", f"paint_shadow_gamma = {sgam},", s)
    open(PAR, "w").write(s)
    subprocess.run([B, "-b", M, "--python", "scripts/07_materials.py", "--",
                    "--apply", "--save"], cwd=ROOT, capture_output=True, text=True)
    out = f"renders/iterations/pnt{lo}_{hi}_{lgam}_{sgam}"
    subprocess.run([B, "-b", M, "--python", "scripts/21_cliff_iter.py", "--",
                    "--out", out, "--samples", "32"], cwd=ROOT, capture_output=True, text=True)
    r = subprocess.run([sys.executable, "scripts/23_wallstat.py", out + ".png"],
                       cwd=ROOT, capture_output=True, text=True)
    lines = [l for l in r.stdout.splitlines() if l.startswith(("lum", "delta"))]
    print(f"lo{lo} hi{hi} litgam{lgam} shadgam{sgam}  " + "  ".join(l[14:].strip() for l in lines))
