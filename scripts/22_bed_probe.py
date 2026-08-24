#!/usr/bin/env python3
"""Print the bedding displacement profile up a vertical line on the interior wall.

Judging bed relief from a render costs three minutes; this costs none, and it is
the only way to tell "the ledges are too small" from "the ledges are not there".
"""
import sys, os, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
from params import P, SEED
import island_field as IF

x = float(sys.argv[1]) if len(sys.argv) > 1 else 6.0
y = float(sys.argv[2]) if len(sys.argv) > 2 else 34.0
n = 220
X = np.full((1, 1, n), x, np.float32)
Y = np.full((1, 1, n), y, np.float32)
Z = np.linspace(0, 55, n).astype(np.float32).reshape(1, 1, n)
off = IF.strata(X, Y, Z, P, SEED, np.zeros_like(X)).ravel()
z = Z.ravel()
steps = [i for i in range(1, n-1) if off[i] > off[i-1] and off[i] >= off[i+1] and off[i] > 0.10]
big = [i for i in steps if off[i] > 0.5]
print(f"off {off.min():+.2f} .. {off.max():+.2f} m   spread {off.max()-off.min():.2f}")
print(f"visible steps (>0.10 m): {len(steps)}   benches (>0.50 m): {len(big)}")
print(f"mean step spacing: {(55.0/max(len(steps),1)):.2f} m   (reference wall ~2.2 m)")
if "-v" in sys.argv:
    for i in range(0, n, 2):
        print(f"{z[i]:5.1f} {off[i]:+6.2f} " + "#"*int(max(0, off[i]+0.5)*16))
