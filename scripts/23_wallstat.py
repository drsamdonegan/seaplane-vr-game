#!/usr/bin/env python3
"""Measure the REF_03 cliff face against the reference.

    python3 scripts/23_wallstat.py renders/iterations/cliffNNN.png [--strip]

Masks out sky, water and foliage and compares what is left - the rock - on tone,
contrast and banding. A narrow strip straddles the shadow boundary and reports a
bimodal histogram that means nothing; the default region is the whole face.
"""
import sys, numpy as np
from PIL import Image

REF = "references/original/REF_03_INTERIOR_UPWARD.png"
# The rock occupies the upper two thirds; below ~y=820 is beach and lagoon.
Y0, Y1 = 120, 820


def rock_mask(a):
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    lum = a.mean(2)
    foliage = (g > r + 10) & (g > b + 10)
    # Sky, cloud and lagoon are all NEUTRAL-to-blue and bright; sunlit limestone is
    # warm - the reference's ivory measures 207/202/180, a 27-level red bias, and
    # mine is wider still. Testing only for blue let white cloud through as "rock",
    # which pinned the 95th percentile at 255 and made every lighting rig look
    # blown no matter what the cliff was doing.
    sky = (b > r - 12) & (lum > 120)
    return ~(foliage | sky) & (lum > 6)


def stats(a):
    s = a[Y0:Y1]
    m = rock_mask(s)
    flat = s[m]
    lum = flat.mean(1)
    o = np.argsort(lum)
    n = max(len(o)//10, 1)
    # banding: autocorrelate the row-mean of rock pixels only
    rows = np.array([s[i][m[i]].mean() if m[i].any() else np.nan for i in range(s.shape[0])])
    good = ~np.isnan(rows)
    rr = np.interp(np.arange(len(rows)), np.where(good)[0], rows[good])
    d = rr - rr.mean()
    ac = np.correlate(d, d, 'full')[len(d)-1:]
    ac = ac/ac[0]
    pk = [i for i in range(8, 160) if ac[i] > ac[i-1] and ac[i] >= ac[i+1] and ac[i] > 0.08]
    return dict(pct=np.percentile(lum, [5, 25, 50, 75, 95]).round(0),
                dark=flat[o[:n]].mean(0).round(1),
                light=flat[o[-n:]].mean(0).round(1),
                cover=round(m.mean(), 3), period=pk[:4])


r = stats(np.asarray(Image.open(REF).convert("RGB"), float))
g = stats(np.asarray(Image.open(sys.argv[1]).convert("RGB").resize((640, 1064)), float))
print(f"              {'reference':>28}   {'render':>28}")
print(f"lum p05..95   {str(r['pct']):>28}   {str(g['pct']):>28}")
print(f"darkest 10%   {str(r['dark']):>28}   {str(g['dark']):>28}")
print(f"lightest 10%  {str(r['light']):>28}   {str(g['light']):>28}")
print(f"rock cover    {r['cover']:>28}   {g['cover']:>28}")
print(f"band period   {str(r['period']):>28}   {str(g['period']):>28}  (px; 38 px = one 2.2 m bed)")
d = g['pct'] - r['pct']
print(f"delta         {'':>28}   {str(d.astype(int)):>28}")
