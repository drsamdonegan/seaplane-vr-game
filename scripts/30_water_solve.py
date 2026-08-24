#!/usr/bin/env python3
"""Fit the lagoon's absorption and in-scatter to the reference's measured colour.

REF_04 looks straight down at the lagoon and measures RGB 54/121/129. Two knobs
set that: how fast each channel is absorbed with depth, and how much sunlight is
scattered back out of the water column before it ever reaches the bottom. The
second is what actually makes a tropical lagoon GLOW rather than merely tint, and
guessing at it is how the water ended up either navy or swimming-pool cyan.
"""
import os, re, subprocess, sys
import numpy as np
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
B = "/Applications/Blender.app/Contents/MacOS/Blender"
M = "blender/Island_Master.blend"
W = os.path.join(ROOT, "scripts/lib/water.py")
REF = os.path.join(ROOT, "references/original/REF_04_LAGOON_TOPDOWN.png")
TARGET = np.array([53.8, 121.2, 128.7])

RIGS = [((0.28, 0.058, 0.026), 1.00),
        ((0.22, 0.058, 0.026), 1.00),
        ((0.16, 0.058, 0.026), 1.00),
        ((0.22, 0.062, 0.028), 1.05)]


def lagoon(path, size):
    im = Image.open(path).convert("RGB").resize(size, Image.LANCZOS)
    a = np.asarray(im, float)[300:900, 600:1400]
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    return a[(b > r + 15) & (b >= g - 25)].mean(0)


size = Image.open(REF).size
for absb, scat in RIGS:
    s = open(W).read()
    s = re.sub(r"P_ABSORB = \([0-9.]+, [0-9.]+, [0-9.]+\)",
               "P_ABSORB = (%.3f, %.3f, %.3f)" % absb, s)
    s = re.sub(r'scat\.outputs\[0\]\.default_value = L\("lagoon_shallow", [0-9.]+, [0-9.]+\)',
               'scat.outputs[0].default_value = L("lagoon_shallow", %.2f, 1.20)' % scat, s)
    open(W, "w").write(s)
    subprocess.run([B, "-b", M, "--python", "scripts/12_lighting.py", "--",
                    "--sun", "11.0", "--world", "1.15", "--elev", "52", "--azim", "-40",
                    "--exposure", "-0.40", "--view", "Standard", "--cloud-cover", "0.40",
                    "--cloud-strength", "1.6", "--save"], cwd=ROOT, capture_output=True, text=True)
    out = "renders/iterations/wsolve"
    subprocess.run([B, "-b", M, "--python", "scripts/21_cliff_iter.py", "--",
                    "--cam", "CAM_REF_04_LAGOON_TOPDOWN", "--out", out, "--samples", "64"],
                   cwd=ROOT, capture_output=True, text=True)
    got = lagoon(os.path.join(ROOT, out + ".png"), size)
    print(f"absorb {absb} scatter {scat:4.2f} -> RGB {got.round(1)}  "
          f"delta {(got-TARGET).round(1)}  err {np.abs(got-TARGET).mean():.1f}")
