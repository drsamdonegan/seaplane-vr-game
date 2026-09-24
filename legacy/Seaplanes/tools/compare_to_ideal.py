"""
Grade a render against its ideal reference frame, and say honestly what is being graded.

WHAT THIS MEASURES, AND WHAT IT DOES NOT
    The two images do not share a camera, so a pixel-wise difference is meaningless -- it would
    mostly measure framing. What CAN be compared between differently-framed photographs of the
    same place is their DISTRIBUTIONS: the spread of tone, and the spread of colour.

    So this reports three numbers, and each is a genuine claim about the picture:

      tone      histogram intersection of luma. Does the render use the same range of light
                and dark, in the same proportions? Catches washed-out, crushed, and flat.
      colour    histogram intersection over the a*/b* plane of CIE Lab. Does it use the same
                PALETTE? Lab because a* and b* are perceptually spaced and independent of
                lightness, so a correctly-hued render that is merely too dark still scores
                well on colour and is penalised on tone, where it belongs.
      contrast  ratio of the p95:p05 contrast ratios.

    It does NOT measure composition, shape, or whether the landform is right. A render of the
    wrong island in the right palette scores well here. That is a real limitation and the
    reason this is a supplement to looking at the picture, never a replacement. `shot_stats.py`
    grades absolute values against fixed bands; this grades similarity to the reference. A shot
    can pass one and fail the other, and both facts are worth knowing.

    Histogram intersection is used rather than a correlation or an earth-mover distance because
    it has a plain reading: 0.72 means 72% of the render's pixels fall in tonal buckets the
    reference also populates, at the same density.
"""
import os
import sys
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
IDEAL = os.path.join(ROOT, "docs", "reference", "ideal")

# ideal frame -> render. Only pairs that genuinely show the same subject from a similar station.
PAIRS = [
    ("ideal-01-island-from-sea.png", "ue02-island-from-sea.png", "island from sea"),
    ("ideal-02-cove-from-water.png", "ue01-cove-from-water.png", "cove from water"),
]


def load(path, long_edge=512):
    im = Image.open(path).convert("RGB")
    s = long_edge / max(im.size)
    im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)
    return np.asarray(im).astype(np.float64) / 255.0


def to_lab(rgb):
    """sRGB -> CIE Lab (D65). Written out rather than pulling in skimage."""
    m = rgb > 0.04045
    lin = np.where(m, ((rgb + 0.055) / 1.055) ** 2.4, rgb / 12.92)
    mat = np.array([[0.4124, 0.3576, 0.1805],
                    [0.2126, 0.7152, 0.0722],
                    [0.0193, 0.1192, 0.9505]])
    xyz = lin @ mat.T
    white = np.array([0.95047, 1.0, 1.08883])
    t = xyz / white
    d = 6.0 / 29.0
    f = np.where(t > d ** 3, np.cbrt(np.clip(t, 1e-12, None)), t / (3 * d * d) + 4.0 / 29.0)
    L = 116 * f[..., 1] - 16
    a = 500 * (f[..., 0] - f[..., 1])
    b = 200 * (f[..., 1] - f[..., 2])
    return L, a, b


def intersect(h1, h2):
    """Histogram intersection of two densities, in 0..1."""
    h1 = h1 / max(h1.sum(), 1e-12)
    h2 = h2 / max(h2.sum(), 1e-12)
    return float(np.minimum(h1, h2).sum())


def grade(ideal_path, render_path):
    a, b = load(ideal_path), load(render_path)
    La, aa, ba = to_lab(a)
    Lb, ab, bb = to_lab(b)

    tone = intersect(np.histogram(La, bins=32, range=(0, 100))[0],
                     np.histogram(Lb, bins=32, range=(0, 100))[0])

    ha = np.histogram2d(aa.ravel(), ba.ravel(), bins=24, range=[[-60, 60], [-60, 60]])[0]
    hb = np.histogram2d(ab.ravel(), bb.ravel(), bins=24, range=[[-60, 60], [-60, 60]])[0]
    colour = intersect(ha, hb)

    def cr(L):
        p5, p95 = np.percentile(L, 5), np.percentile(L, 95)
        return float(p95 / max(p5, 1.0))

    ca, cb = cr(La), cr(Lb)
    contrast = float(min(ca, cb) / max(ca, cb))

    return {"tone": tone, "colour": colour, "contrast": contrast,
            "ideal_contrast": ca, "render_contrast": cb,
            # Equal weight: a render that nails the palette but not the tonal range is not
            # closer to the reference than one that does the reverse.
            "overall": (tone + colour + contrast) / 3.0}


def palette(path, k=6):
    """
    The k most-occupied colour cells, as sRGB swatches with their share of frame.

    "colour match is 9%" is a true statement that tells you nothing about what to change.
    Which hues the reference spends its pixels on, against which hues the render spends its
    pixels on, names the actual gap: a missing turquoise, a surplus of grey.

    Quantised in Lab so the cells are perceptually even, then converted back for reading.
    """
    rgb = load(path, 256)
    L, a, b = to_lab(rgb)
    q = np.stack([np.clip(L // 12, 0, 8), np.clip((a + 60) // 15, 0, 7),
                  np.clip((b + 60) // 15, 0, 7)], axis=-1).astype(int)
    key = q[..., 0] * 64 + q[..., 1] * 8 + q[..., 2]
    flat, px = key.ravel(), rgb.reshape(-1, 3)
    out = []
    for cell, cnt in sorted(zip(*np.unique(flat, return_counts=True)),
                            key=lambda t: -t[1])[:k]:
        mean = px[flat == cell].mean(axis=0)
        out.append((tuple((mean * 255).round().astype(int)), cnt / flat.size))
    return out


def main():
    rdir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
        os.path.dirname(ROOT), "seaplane-vr-game", "renders", "unity_bridge")

    rows, missing = [], []
    for ideal, render, label in PAIRS:
        ip, rp = os.path.join(IDEAL, ideal), os.path.join(rdir, render)
        if not (os.path.isfile(ip) and os.path.isfile(rp)):
            missing.append(label)
            continue
        rows.append((label, grade(ip, rp)))

    print("\n  distribution match against the ideal frames")
    print("  (tone + palette + contrast only -- NOT composition or shape)\n")
    for label, g in rows:
        print("  %-18s tone %5.1f%%   colour %5.1f%%   contrast %5.1f%%   ->  %5.1f%%"
              % (label, g["tone"] * 100, g["colour"] * 100, g["contrast"] * 100,
                 g["overall"] * 100))
        print("  %-18s   reference contrast %.2f:1   render %.2f:1"
              % ("", g["ideal_contrast"], g["render_contrast"]))
    for label in missing:
        print("  %-18s MISSING an image; not graded" % label)

    for ideal, render, label in PAIRS:
        ip, rp = os.path.join(IDEAL, ideal), os.path.join(rdir, render)
        if not (os.path.isfile(ip) and os.path.isfile(rp)):
            continue
        print("\n  %s -- where the palette differs" % label)
        for who, path in (("reference", ip), ("render   ", rp)):
            sw = "  ".join("rgb(%3d,%3d,%3d) %4.1f%%" % (c[0], c[1], c[2], f * 100)
                           for c, f in palette(path))
            print("    %s  %s" % (who, sw))

    if rows:
        mean = sum(g["overall"] for _, g in rows) / len(rows)
        print("\n  mean %.1f%%\n" % (mean * 100))
    return 0


if __name__ == "__main__":
    sys.exit(main())
