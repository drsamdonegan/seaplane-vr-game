"""Compare rock tone WITHOUT a brightness threshold in the mask.

An earlier mask required lum>105, which excluded the shadow tail -- the very thing
being measured -- so contrast could never appear to improve however the lighting moved.
Rock is identified by hue and saturation only.
"""
import numpy as np, sys
from PIL import Image

def load(p, w=880):
    return np.array(Image.open(p).convert("RGB").resize((w, int(w * 9 / 16))), float)

def rock_mask(a):
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    mx, mn = a.max(2), a.min(2)
    sat = np.where(mx > 1, (mx - mn) / np.maximum(mx, 1), 0)
    warm = b <= r + 12                      # limestone is never blue-dominant
    notveg = g <= r * 1.06                  # exclude foliage
    return warm & notveg & (sat < 0.30) & (mx > 25)

for label, path in (("REF_A", "references/art_target/REF_A_aerial_high.png"),
                    ("render", sys.argv[1] if len(sys.argv) > 1
                     else "tools/unreal_art/out/cmp/f.0004.png")):
    a = load(path); m = rock_mask(a); lum = a.mean(2)[m]
    print("%-7s rock %4.1f%%  lum %5.1f  std %5.1f  p5 %5.1f  p50 %5.1f  p95 %5.1f" % (
        label, 100 * m.mean(), lum.mean(), lum.std(),
        np.percentile(lum, 5), np.percentile(lum, 50), np.percentile(lum, 95)))
