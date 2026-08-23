"""Sample the reference art's colour key so materials are matched, not guessed."""
import os, sys, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import imgutil as IU
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))

# (reference, x0,x1,y0,y1) normalised patches, chosen from the grid overlays
PATCHES = {
    "rock_sunlit":     [("REF_03_INTERIOR_UPWARD", .32, .52, .42, .56),
                        ("REF_05_CAVE_PASSAGE",    .42, .58, .12, .40),
                        ("REF_04_LAGOON_TOPDOWN",  .60, .70, .05, .18)],
    "rock_shadow":     [("REF_05_CAVE_PASSAGE",    .06, .18, .30, .66),
                        ("REF_02_ARCH_APPROACH",   .63, .71, .32, .44)],
    "rock_strata_dark":[("REF_04_LAGOON_TOPDOWN",  .30, .52, .06, .20),
                        ("REF_03_INTERIOR_UPWARD", .30, .60, .60, .70)],
    "rock_cliff_face": [("REF_01_EXTERIOR_WIDE",   .13, .22, .595, .655),
                        ("REF_01_EXTERIOR_WIDE",   .85, .93, .545, .615),
                        ("REF_02_ARCH_APPROACH",   .10, .22, .18, .34)],
    "canopy_lit":      [("REF_06_ISLAND_AERIAL",   .22, .38, .28, .42),
                        ("REF_04_LAGOON_TOPDOWN",  .04, .20, .60, .82)],
    "canopy_shadow":   [("REF_04_LAGOON_TOPDOWN",  .82, .96, .70, .92),
                        ("REF_06_ISLAND_AERIAL",   .18, .30, .45, .58)],
    "sand_dry":        [("REF_04_LAGOON_TOPDOWN",  .63, .72, .36, .44),
                        ("REF_04_LAGOON_TOPDOWN",  .68, .76, .40, .50)],
    "sand_wet":        [("REF_04_LAGOON_TOPDOWN",  .44, .55, .30, .34)],
    "lagoon_shallow":  [("REF_04_LAGOON_TOPDOWN",  .45, .60, .58, .66),
                        ("REF_02_ARCH_APPROACH",   .42, .56, .71, .74)],
    "lagoon_deep":     [("REF_04_LAGOON_TOPDOWN",  .30, .40, .60, .74)],
    "ocean_deep":      [("REF_01_EXTERIOR_WIDE",   .10, .30, .86, .96),
                        ("REF_06_ISLAND_AERIAL",   .02, .10, .20, .40)],
    "ocean_shelf":     [("REF_01_EXTERIOR_WIDE",   .30, .50, .74, .80)],
    "sky_horizon":     [("REF_01_EXTERIOR_WIDE",   .000, .045, .55, .625),
                        ("REF_01_EXTERIOR_WIDE",   .985, 1.00, .55, .625)],
    "sky_zenith":      [("REF_01_EXTERIOR_WIDE",   .30, .50, .02, .08)],
    "peak_bare_rock":  [("REF_01_EXTERIOR_WIDE",   .625, .685, .345, .420),
                        ("REF_06_ISLAND_AERIAL",   .66, .72, .13, .22)],
}


def dominant(px, k=3, iters=14):
    """Centroid of the largest colour cluster.

    A per-channel median goes wrong on a mixed patch (sky + a foreground stack
    returns a colour that appears nowhere in the image). Clustering returns a
    colour that is actually present. Deterministic: seeded from luminance quantiles.
    """
    px = px.reshape(-1, 3).astype(np.float64)
    lum = px @ np.array([0.2126, 0.7152, 0.0722])
    qs = np.quantile(lum, np.linspace(0.15, 0.85, k))
    C = np.array([px[np.argmin(np.abs(lum - q))] for q in qs])
    for _ in range(iters):
        d = ((px[:, None, :] - C[None, :, :])**2).sum(-1)
        lab = d.argmin(1)
        for i in range(k):
            m = lab == i
            if m.any(): C[i] = px[m].mean(0)
    counts = np.bincount(lab, minlength=k)
    return C[int(np.argmax(counts))]


def srgb_to_linear(c):
    c = np.asarray(c, np.float64)
    return np.where(c <= 0.04045, c/12.92, ((c+0.055)/1.055)**2.4)


def sample(save=True):
    cache = {}
    out = {}
    for key, regions in PATCHES.items():
        cols = []
        for (ref, x0, x1, y0, y1) in regions:
            if ref not in cache:
                cache[ref] = IU.to_arr(IU.load_rgb(os.path.join(ROOT, "references/original", ref+".png"), 1200))
            a = cache[ref]; H, W, _ = a.shape
            patch = a[int(y0*H):int(y1*H), int(x0*W):int(x1*W)].reshape(-1, 3)
            cols.append(dominant(patch))
        srgb = np.median(np.array(cols), 0)
        out[key] = dict(srgb=[round(float(v), 4) for v in srgb],
                        linear=[round(float(v), 4) for v in srgb_to_linear(srgb)],
                        hex="#%02X%02X%02X" % tuple(int(round(v*255)) for v in srgb))
    if save:
        p = os.path.join(ROOT, "references/analysis/palette.json")
        with open(p, "w") as f: json.dump(out, f, indent=2)
    return out


def swatch_sheet(pal, path):
    from PIL import ImageDraw, ImageFont
    keys = list(pal.keys()); n = len(keys)
    w, h = 300, 56
    im = Image.new("RGB", (w*2+20, h*((n+1)//2)+10), (22, 22, 26))
    d = ImageDraw.Draw(im)
    try: font = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial.ttf", 14)
    except Exception: font = ImageFont.load_default()
    for i, k in enumerate(keys):
        c = tuple(int(round(v*255)) for v in pal[k]["srgb"])
        col, row = i % 2, i//2
        x = 6 + col*(w+8); y = 6 + row*h
        d.rectangle([x, y, x+70, y+h-6], fill=c)
        d.text((x+80, y+6), k, fill=(240, 240, 240), font=font)
        d.text((x+80, y+26), pal[k]["hex"], fill=(160, 160, 170), font=font)
    im.save(path)
    return path


if __name__ == "__main__":
    pal = sample()
    for k, v in pal.items(): print(f"{k:18s} {v['hex']}  linear={v['linear']}")
    print(swatch_sheet(pal, os.path.join(ROOT, "references/analysis/palette.png")))
