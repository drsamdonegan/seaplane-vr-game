#!/usr/bin/env python3
"""Fit the open sea's colour and its grazing reflection to REF_01's measurement.

REF_01 looks along the water at a few degrees, where Fresnel approaches one and the
sea is mostly a mirror for the sky. That is physically right and it renders bright
violet-blue; the reference paints navy. Two knobs: how much sky the surface is
allowed to return, and what the deep water scatters on its own.
"""
import os, re, subprocess, sys
import numpy as np
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
B = "/Applications/Blender.app/Contents/MacOS/Blender"
M = "blender/Island_Master.blend"
W = os.path.join(ROOT, "scripts/lib/water.py")
R1 = os.path.join(ROOT, "references/original/REF_01_EXTERIOR_WIDE.png")
TARGET = np.array([19.7, 80.9, 112.1])
SIZE = Image.open(R1).size

RIGS = [(0.35, (0.004, 0.052, 0.086)),
        (0.18, (0.004, 0.052, 0.086)),
        (0.08, (0.004, 0.052, 0.086)),
        (0.18, (0.002, 0.036, 0.056)),
        (0.08, (0.002, 0.036, 0.056))]


def sea(path):
    a = np.asarray(Image.open(path).convert("RGB").resize(SIZE, Image.LANCZOS), float)
    h = a.shape[0]
    a = a[int(h*0.72):int(h*0.98)]
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    return a[(b > r + 8)].mean(0)


for fcap, deep in RIGS:
    s = open(W).read()
    s = re.sub(r"sv\(fcap, 1, [0-9.]+\)", "sv(fcap, 1, %.2f)" % fcap, s)
    s = re.sub(r"P_DEEP_SCATTER = \([0-9.]+, [0-9.]+, [0-9.]+, 1\.0\)",
               "P_DEEP_SCATTER = (%.3f, %.3f, %.3f, 1.0)" % deep, s)
    open(W, "w").write(s)
    subprocess.run([B, "-b", M, "--python", "scripts/12_lighting.py", "--",
                    "--sun", "11.0", "--world", "1.15", "--elev", "52", "--azim", "-40",
                    "--exposure", "-0.40", "--view", "Standard", "--cloud-cover", "0.40",
                    "--cloud-strength", "1.6", "--save"], cwd=ROOT, capture_output=True, text=True)
    subprocess.run([B, "-b", M, "--python", "scripts/21_cliff_iter.py", "--",
                    "--cam", "CAM_REF_01_EXTERIOR_WIDE", "--out", "renders/iterations/seasolve",
                    "--samples", "64"], cwd=ROOT, capture_output=True, text=True)
    got = sea(os.path.join(ROOT, "renders/iterations/seasolve.png"))
    print(f"fcap {fcap:4.2f} deep {deep} -> RGB {got.round(1)}  err {np.abs(got-TARGET).mean():.1f}")
