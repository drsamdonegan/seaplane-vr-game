#!/usr/bin/env python3
"""Sweep sun azimuth and report REF_03 frame composition for each.

The reference lights its RIGHT framing mass and shadows its LEFT one. Which mass
is lit is set purely by azimuth, and it moves the bright-rock fraction more than
any exposure change can.
"""
import os, subprocess, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
B = "/Applications/Blender.app/Contents/MacOS/Blender"
M = "blender/Island_Master.blend"
import numpy as np
from PIL import Image

TARGET = dict(sky=0.042, water=0.230, bright=0.237, dark=0.190)

def measure(path):
    a = np.asarray(Image.open(path).convert("RGB").resize((640, 1064)), float)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]; lum = a.mean(2)
    fol = (g > r+10) & (g > b+10)
    sky = (b > r-12) & (lum > 120) & ~fol
    wat = (b > r+10) & (lum <= 120) & ~fol
    rock = ~(fol | sky | wat)
    br = rock & (lum > 150); dk = rock & (lum <= 70)
    cols = br.mean(0); ci = np.where(cols > 0.04)[0]
    return dict(sky=sky.mean(), water=wat.mean(), bright=br.mean(), dark=dk.mean(),
                cmax=(ci[-1]/640.0 if len(ci) else 0.0))

RIGS = [(-40, 40, 12.0, 0.55, -0.10), (-40, 52, 12.0, 0.55, -0.10),
        (-40, 64, 12.0, 0.55, -0.10), (-40, 76, 12.0, 0.55, -0.10),
        (-40, 52, 16.0, 0.75,  0.05), (-40, 64, 16.0, 0.75,  0.05),
        (-40, 52, 20.0, 0.95,  0.18), (-40, 64, 20.0, 0.95,  0.18)]
for az, elev, sun, world, expo in RIGS:
    subprocess.run([B, "-b", M, "--python", "scripts/12_lighting.py", "--",
                    "--sun", str(sun), "--world", str(world), "--elev", str(elev),
                    "--azim", str(az), "--exposure", str(expo), "--view", "Standard",
                    "--cloud-cover", "0.40", "--cloud-strength", "1.6", "--save"],
                   cwd=ROOT, capture_output=True, text=True)
    out = f"renders/iterations/az{az:+03d}e{elev}s{int(sun)}"
    subprocess.run([B, "-b", M, "--python", "scripts/21_cliff_iter.py", "--",
                    "--out", out, "--samples", "24"], cwd=ROOT, capture_output=True, text=True)
    m = measure(os.path.join(ROOT, out + ".png"))
    sc = sum(abs(m[k]-TARGET[k]) for k in TARGET) + 0.6*abs(m["cmax"]-1.0)
    print(f"az{az:+4d} e{elev:>3} s{sun:>5} w{world} x{expo:>6} | sky {m['sky']:.3f} water {m['water']:.3f} "
          f"bright {m['bright']:.3f} dark {m['dark']:.3f} cmax {m['cmax']:.2f} | score {sc:.3f}")
print("TARGET      sky 0.042 water 0.230 bright 0.237 dark 0.190 cmax 1.00")
