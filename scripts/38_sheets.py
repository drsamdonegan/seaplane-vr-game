#!/usr/bin/env python3
"""Reference-beside-render sheets for the v2 (photographic) targets."""
import os, sys
from PIL import Image, ImageDraw
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
# python3 scripts/38_sheets.py [render_dir]
OUT = os.path.join(ROOT, sys.argv[1]) if len(sys.argv) > 1 else os.path.join(ROOT, "renders/final_v9")
PAIRS = [
    ("T1_COVE_PHOTO", "CAM_REF_03_INTERIOR_UPWARD", "cove from the water"),
    ("T4_LAGOON_AERIAL", "CAM_REF_04_LAGOON_TOPDOWN", "lagoon from above"),
    ("T3_ISLAND_AERIAL", "CAM_REF_06_ISLAND_AERIAL", "the whole island"),
    ("T2_ARCH_EXTERIOR", "CAM_REF_02_ARCH_APPROACH", "the arch from the sea"),
]


def fit(p, h):
    im = Image.open(p).convert("RGB")
    return im.resize((int(im.width*h/im.height), h), Image.LANCZOS)


def sheet(pairs, name, h=430):
    rows = []
    for ref, cam, label in pairs:
        rp = os.path.join(ROOT, "references/target_v2", ref + ".png")
        mp = os.path.join(OUT, cam + ".png")
        if not os.path.exists(mp):
            mp = os.path.join(OUT, cam + "_half.png")
        if not (os.path.exists(rp) and os.path.exists(mp)):
            continue
        rows.append((fit(rp, h), fit(mp, h), label))
    if not rows:
        return None
    W = max(a.width + b.width for a, b, _ in rows) + 12
    H = sum(h for _ in rows) + 26*len(rows) + 12
    s = Image.new("RGB", (W, H), (16, 16, 18))
    d = ImageDraw.Draw(s)
    y = 6
    for a, b, label in rows:
        d.text((8, y), f"reference  {label}", fill=(200, 200, 205))
        d.text((a.width + 14, y), "render", fill=(200, 200, 205))
        y += 20
        s.paste(a, (4, y)); s.paste(b, (a.width + 10, y))
        y += h + 6
    p = os.path.join(OUT, name)
    s.save(p)
    return p


if __name__ == "__main__":
    print(sheet(PAIRS[:2], "SHEET_A_cove_and_lagoon.png", 430))
    print(sheet(PAIRS[2:], "SHEET_B_island_and_arch.png", 430))
