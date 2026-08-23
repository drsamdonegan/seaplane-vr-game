#!/usr/bin/env python3
"""Phase 2: reference segmentation + landmark scaffolding.
Runs on HOST python3 (PIL/numpy/scipy). Idempotent.
Produces references/masks/*, references/analysis/*.json, references/landmarks/*grid.png
"""
import os, sys, json
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "lib"))
import imgutil as IU
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
ORIG = os.path.join(ROOT, "references/original")
MASKS = os.path.join(ROOT, "references/masks")
LAND = os.path.join(ROOT, "references/landmarks")
ANA = os.path.join(ROOT, "references/analysis")
for d in (MASKS, LAND, ANA): os.makedirs(d, exist_ok=True)

REFS = ["REF_01_EXTERIOR_WIDE", "REF_02_ARCH_APPROACH", "REF_03_INTERIOR_UPWARD",
        "REF_04_LAGOON_TOPDOWN", "REF_05_CAVE_PASSAGE", "REF_06_ISLAND_AERIAL"]

# per-reference segmentation tweaks
SEG_TUNE = {
    # name: (sky_on, water_blue_ratio, water_min_sat, water_min_value)
    # water_min_value keeps deep-shadow ROCK (very low value) out of the water class,
    # which matters for the two low-key interior views.
    "REF_01_EXTERIOR_WIDE":   (True,  1.24, 0.24, 0.10),
    "REF_02_ARCH_APPROACH":   (True,  1.22, 0.26, 0.22),
    "REF_03_INTERIOR_UPWARD": (True,  1.10, 0.20, 0.34),
    "REF_04_LAGOON_TOPDOWN":  (False, 1.02, 0.16, 0.14),
    "REF_05_CAVE_PASSAGE":    (False, 1.02, 0.14, 0.30),
    "REF_06_ISLAND_AERIAL":   (True,  1.20, 0.26, 0.10),
}

def segment(name, im):
    """Colour-rule segmentation tuned for these bright tropical references."""
    a = IU.to_arr(im); h, s, v = IU.rgb_to_hsv(a)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    H, W = v.shape
    yy = np.arange(H)[:, None] / H

    sky_on, wratio, wsat, wval = SEG_TUNE.get(name, (True, 1.24, 0.24, 0.10))
    # vegetation: green dominant
    veg = (g > r * 1.06) & (g > b * 1.02) & (v > 0.12) & (s > 0.14)
    # sky: blue, high value, upper part of frame, low-ish saturation OR white cloud
    blue = (b > r * 1.10) & (b > g * 1.02)
    sky = blue & (v > 0.55) & (yy < 0.75)
    cloud = (v > 0.86) & (s < 0.14) & (yy < 0.70)
    sky = (sky | cloud) if sky_on else np.zeros_like(veg)
    # water: blue/cyan, generally lower in frame
    water = ((b > r*wratio) & (s > wsat) & ~veg) & ~sky
    cyan = (b > r*wratio) & (g > r*1.04) & (s > wsat) & ~veg
    water = (water | cyan) & ~sky & (v > wval)
    # sand: warm pale
    sand = (r > 0.55) & (r >= g * 1.0) & (g > b) & (s < 0.42) & (v > 0.55) & ~veg
    # rock: everything else that isn't sky/water/veg
    rock = ~(veg | sky | water | sand)
    return dict(veg=veg, sky=sky, water=water, sand=sand, rock=rock)


# --- per-reference silhouette overrides -----------------------------------
# For sea-level exterior views the island silhouette is exactly: the sky/land
# boundary above, and the (level) waterline below. Detecting the boundary is
# reliable; the waterline is a known image row read from the grid overlay.
WATERLINE_Y = {"REF_01_EXTERIOR_WIDE": 0.688}

# How the "solid land visible" mask is formed per reference.
#   horizon : sky/land boundary down to a level waterline   (open-sea exterior views)
#   largest : biggest connected land blob                   (island seen whole, water all round)
#   full    : every pixel that is neither sky nor water     (interior / enclosed views)
# How the detected water class is cleaned before it is subtracted from land.
#   none   : trust the colour rule as-is
#   largest: keep only the biggest water blob (an enclosed lagoon)
#   bottom : keep only blobs touching the bottom edge (open sea in front of camera)
WATER_CLEAN = {
    "REF_01_EXTERIOR_WIDE":   "none",
    "REF_02_ARCH_APPROACH":   "bottom",
    "REF_03_INTERIOR_UPWARD": "bottom",
    "REF_04_LAGOON_TOPDOWN":  "largest",
    "REF_05_CAVE_PASSAGE":    "bottom",
    "REF_06_ISLAND_AERIAL":   "none",
}

MASK_MODE = {
    "REF_01_EXTERIOR_WIDE":   "horizon",
    "REF_02_ARCH_APPROACH":   "full",
    "REF_03_INTERIOR_UPWARD": "full",
    "REF_04_LAGOON_TOPDOWN":  "full",
    "REF_05_CAVE_PASSAGE":    "full",
    "REF_06_ISLAND_AERIAL":   "largest",
}

def horizon_silhouette(im, waterline_y, sky_hi=0.72, min_run=6):
    from scipy import ndimage
    a = IU.to_arr(im); h, s, v = IU.rgb_to_hsv(a)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    H, W = v.shape
    yy = np.arange(H)[:, None] / H
    sky = (((b > r*1.12) & (v > 0.50)) | ((v > 0.75) & (s < 0.22))) & (yy < sky_hi)
    land = ~sky
    tops = np.full(W, -1)
    for x in range(W):
        run = np.convolve(land[:, x].astype(float), np.ones(min_run), "valid")
        i = np.nonzero(run >= min_run)[0]
        if len(i): tops[x] = i[0]
    xs = np.arange(W)
    T = tops.astype(float).copy()
    if (tops >= 0).any():
        T[tops < 0] = np.interp(xs[tops < 0], xs[tops >= 0], tops[tops >= 0])
    T = ndimage.uniform_filter1d(T, 3)
    base = waterline_y * H
    ys = np.arange(H)[:, None]
    return (ys >= T[None, :]) & (ys <= base) & (T < base)[None, :]


def clean_water(water, mode):
    from scipy import ndimage
    if mode == "none" or water.sum() == 0: return water
    water = ndimage.binary_opening(water, np.ones((3, 3)))
    lab, n = ndimage.label(water)
    if n == 0: return water
    if mode == "largest":
        sizes = ndimage.sum(water, lab, range(1, n+1))
        return lab == int(np.argmax(sizes)) + 1
    if mode == "bottom":
        keep = set(np.unique(lab[-3:, :])) - {0}
        return np.isin(lab, list(keep)) if keep else np.zeros_like(water)
    return water


def analyse():
    out = {}
    for name in REFS:
        p = os.path.join(ORIG, name + ".png")
        im = IU.load_rgb(p, max_w=1200)
        W, H = im.size
        seg = segment(name, im)
        seg["water"] = clean_water(seg["water"], WATER_CLEAN.get(name, "none"))
        seg["rock"] = ~(seg["veg"] | seg["sky"] | seg["water"] | seg["sand"])
        for k, m in seg.items():
            IU.save_mask(m.astype(float), os.path.join(MASKS, f"{name}_{k}.png"))
        # island silhouette = veg|rock|sand, largest filled component
        from scipy import ndimage
        mode = MASK_MODE.get(name, "largest")
        isl = seg["veg"] | seg["rock"] | seg["sand"]
        isl = ndimage.binary_opening(isl, np.ones((3, 3)))
        isl = ndimage.binary_closing(isl, np.ones((7, 7)))
        if mode == "horizon":
            isl = horizon_silhouette(im, WATERLINE_Y[name])
        elif mode == "largest":
            isl = IU.largest_component(
                ndimage.binary_closing(isl, np.ones((9, 9))))
        # "full" keeps every non-sky, non-water pixel
        isl_filled = IU.fill_holes(isl)
        IU.save_mask(isl.astype(float), os.path.join(MASKS, f"{name}_island.png"))
        IU.save_mask(isl_filled.astype(float), os.path.join(MASKS, f"{name}_island_filled.png"))
        # arch opening = holes inside the filled silhouette
        holes = isl_filled & ~isl
        holes = ndimage.binary_opening(holes, np.ones((5, 5)))
        hole_bb = None
        if holes.sum() > 200:
            holes = IU.largest_component(holes)
            hole_bb = IU.bbox_norm(holes)
            IU.save_mask(holes.astype(float), os.path.join(MASKS, f"{name}_opening.png"))
        # per-column silhouette top profile (normalised)
        top = np.full(W, np.nan)
        for x in range(W):
            col = np.nonzero(isl[:, x])[0]
            if len(col): top[x] = col.min() / H
        out[name] = dict(
            size=[W, H], aspect=round(W / H, 4),
            island_bbox=IU.bbox_norm(isl),
            opening_bbox=hole_bb,
            coverage={k: float(m.mean()) for k, m in seg.items()},
            top_profile=[None if np.isnan(t) else round(float(t), 4) for t in top[::max(1, W // 120)]],
        )
        IU.grid_overlay(im, os.path.join(LAND, f"{name}_grid.png"))
        print(f"{name}: {W}x{H} aspect={out[name]['aspect']} island={out[name]['island_bbox']}")
        print(f"   opening={hole_bb}")
    with open(os.path.join(ANA, "auto_segmentation.json"), "w") as f:
        json.dump(out, f, indent=2)
    # mask contact sheet
    items = []
    for name in REFS:
        items.append((name, os.path.join(ORIG, name + ".png")))
        items.append((name + " island", os.path.join(MASKS, f"{name}_island.png")))
        items.append((name + " veg", os.path.join(MASKS, f"{name}_veg.png")))
    IU.contact_sheet(items, os.path.join(ANA, "segmentation_sheet.png"), cols=3, cell=(520, 340))
    print("wrote", os.path.join(ANA, "auto_segmentation.json"))

if __name__ == "__main__":
    analyse()
