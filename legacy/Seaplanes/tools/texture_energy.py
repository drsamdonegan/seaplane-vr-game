"""Where does the frame's local texture actually live?

`shot_stats.look_gates` reports rule 9 as ONE number -- the median std of luma in 16 px
blocks over the whole frame. That number is a fine gate but a useless diagnosis: sky and
open water are legitimately smooth, so a frame can fail on a flat cliff while the median
is dragged by something that was never supposed to be textured.

This splits the same measurement by region and prints our renders beside the reference
frames, so a cycle can be aimed at the region that is actually starved.

Measured 2026-09-01, before any rule-9 work:

    REF aerial (ideal-04)   overall 22.2   water 17.4  veg 29.5  rock/sand 31.5
    REF cove   (ideal-02)   overall 18.4   water 14.1  veg 27.1  rock/sand 21.6

Every region in the references carries texture, including open water. That is the whole
finding: the deficit is not "the cliffs need a better map", it is global.

    python tools\texture_energy.py
"""
import glob
import os
import sys

import numpy as np
from PIL import Image

REND = r"C:\Users\User\Desktop\seaplane-vr-game\renders\unity_bridge"
REFS = os.path.join("docs", "reference", "ideal")
BS = 16                      # must match shot_stats.look_bible_stats


def regions(path):
    a = np.asarray(Image.open(path).convert("RGB")).astype(np.float64)
    lum = 0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]
    hh, ww = lum.shape
    hb, wb = hh // BS, ww // BS

    def blk(ch):
        return ch[:hb * BS, :wb * BS].reshape(hb, BS, wb, BS)

    te = blk(lum).std(axis=(1, 3))
    m = blk(lum).mean(axis=(1, 3))
    R = blk(a[..., 0]).mean(axis=(1, 3))
    G = blk(a[..., 1]).mean(axis=(1, 3))
    B = blk(a[..., 2]).mean(axis=(1, 3))

    # Block classes by mean colour. Deliberately coarse -- this is a diagnosis aid, not a
    # gate, and the same rule is applied to reference and render so the comparison is fair.
    sky = (B > R + 20) & (m > 140)
    water = (B > R + 10) & (m <= 140)
    veg = (G > R + 6) & (G > B + 6)
    rock = (~sky) & (~water) & (~veg)
    return te, {"sky": sky, "water": water, "veg": veg, "rock/sand": rock}


def report(path, label):
    te, cls = regions(path)
    print("%-30s overall %5.1f" % (label, np.median(te)))
    for nm in ("sky", "water", "veg", "rock/sand"):
        msk = cls[nm]
        if msk.sum() > 20:
            print("      %-10s %5.1f%% of frame   median %5.1f   p90 %5.1f"
                  % (nm, 100.0 * msk.mean(), np.median(te[msk]), np.percentile(te[msk], 90)))


def main():
    print("=== reference ===")
    for p in sorted(glob.glob(os.path.join(REFS, "ideal-*.png"))):
        report(p, os.path.basename(p)[:28])
    print("\n=== current render ===")
    shots = sorted(glob.glob(os.path.join(REND, "*.png")))
    if not shots:
        print("  no PNGs in %s" % REND)
        return 1
    for p in shots:
        report(p, os.path.basename(p)[:28])
    return 0


if __name__ == "__main__":
    sys.exit(main())
