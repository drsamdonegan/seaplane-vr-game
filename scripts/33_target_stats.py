"""Measure the v2 (photographic) targets: water, sand, foam, rock, canopy.

Classification is by colour, not by hand-drawn masks, so the same rules can be
run against a render and the two numbers compared directly.
"""
import sys, json
import numpy as np
from PIL import Image


def classes(rgb):
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    mx = rgb.max(2); mn = rgb.min(2)
    sat = (mx - mn) / np.maximum(mx, 1e-3)
    lum = 0.2126 * r + 0.7152 * g + 0.0722 * b
    water = (b > r + 0.06) & (g > r + 0.02) & (lum < 0.85)
    veg = (g > r + 0.02) & (g > b + 0.04)
    sand = (lum > 0.62) & (sat < 0.30) & (r >= g - 0.01) & (g >= b - 0.02)
    foam = (lum > 0.78) & (sat < 0.22)
    # `foam` must be subtracted from `rock`. Without it, CLOUD lands in the rock
    # class: a bright cloud edge is ~(230,241,252) - luminance 0.94 (just under the
    # 0.95 cap), saturation 0.09, not water (too bright), not sand (b > r). It was
    # inflating the reference's rock luminance p95 to 230 against a true 157, which
    # made the render's correctly-lit cove rock look 83 levels too dark and sent
    # two iterations chasing a highlight that was never rock in the first place.
    rock = (lum > 0.20) & (lum < 0.95) & (sat < 0.34) & ~water & ~veg & ~sand & ~foam
    return dict(water=water, veg=veg, sand=sand, rock=rock, foam=foam)


def pct(rgb, m, name):
    n = int(m.sum())
    if n < 200:
        return dict(name=name, n=n)
    sel = rgb[m]
    q = lambda p: [round(float(np.percentile(sel[:, c], p) * 255), 1) for c in range(3)]
    lum = 0.2126 * sel[:, 0] + 0.7152 * sel[:, 1] + 0.0722 * sel[:, 2]
    return dict(name=name, cover=round(100.0 * n / m.size, 2),
                mean=[round(float(sel[:, c].mean() * 255), 1) for c in range(3)],
                p10=q(10), p50=q(50), p90=q(90),
                lum_p05=round(float(np.percentile(lum, 5) * 255), 1),
                lum_p50=round(float(np.percentile(lum, 50) * 255), 1),
                lum_p95=round(float(np.percentile(lum, 95) * 255), 1),
                lum_spread=round(float(np.percentile(lum, 95) - np.percentile(lum, 5)) * 255, 1))


def report(path, crops=None):
    rgb = np.asarray(Image.open(path).convert("RGB"), np.float32) / 255.0
    out = {"file": path, "size": list(rgb.shape[:2])}
    cl = classes(rgb)
    out["classes"] = [pct(rgb, m, k) for k, m in cl.items()]
    if crops:
        out["crops"] = []
        for name, (x0, y0, x1, y1) in crops.items():
            h, w = rgb.shape[:2]
            sub = rgb[int(y0 * h):int(y1 * h), int(x0 * w):int(x1 * w)]
            m = np.ones(sub.shape[:2], bool)
            d = pct(sub, m, name)
            out["crops"].append(d)
    return out


if __name__ == "__main__":
    for p in sys.argv[1:]:
        print(json.dumps(report(p), indent=1))
