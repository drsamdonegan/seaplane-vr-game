"""A pine-needle spray on transparent background, for foliage cards.

The crowns are clusters of ico-spheres, so they read as opaque green lumps -- the
single biggest gap left against the references, whose pines have soft, layered,
see-through foliage. Cards with an alpha-masked needle texture give that silhouette
for a fraction of the triangles (4 per clump instead of 80).

One card = a roughly elliptical spray of needles radiating from the inner edge, which
is how an umbrella pine's foliage plates actually sit.
"""
import numpy as np, os, sys
from PIL import Image

S = 512
rng = np.random.default_rng(int(sys.argv[1]) if len(sys.argv) > 1 else 11)
alpha = np.zeros((S, S), np.float32)
shade = np.zeros((S, S), np.float32)

yy, xx = np.mgrid[0:S, 0:S].astype(np.float32)

# needles fan out from the mid-left edge (the twig end) toward the right
ORIGIN = np.array([0.06 * S, 0.5 * S])
N_NEEDLES = 560
for i in range(N_NEEDLES):
    ang = rng.normal(0.0, 0.42)                       # spread about horizontal
    length = rng.uniform(0.30, 0.62) * S
    curve = rng.normal(0.0, 0.16)
    width = rng.uniform(0.9, 1.9)
    t = np.linspace(0.0, 1.0, 260)
    a = ang + curve * t * t
    px = ORIGIN[0] + np.cos(a) * length * t
    py = ORIGIN[1] + np.sin(a) * length * t
    tone = rng.uniform(0.45, 1.0)
    for k in range(len(t)):
        x0, y0 = px[k], py[k]
        if not (0 <= x0 < S and 0 <= y0 < S):
            continue
        r = int(np.ceil(width))
        xi0, xi1 = max(0, int(x0) - r), min(S, int(x0) + r + 1)
        yi0, yi1 = max(0, int(y0) - r), min(S, int(y0) + r + 1)
        d2 = (xx[yi0:yi1, xi0:xi1] - x0) ** 2 + (yy[yi0:yi1, xi0:xi1] - y0) ** 2
        w = np.exp(-d2 / (2.0 * width * width))
        # needles thin toward their tips
        w = w * (1.0 - 0.55 * t[k])
        alpha[yi0:yi1, xi0:xi1] = np.maximum(alpha[yi0:yi1, xi0:xi1], w)
        shade[yi0:yi1, xi0:xi1] = np.maximum(shade[yi0:yi1, xi0:xi1], w * tone)

alpha = np.clip(alpha * 1.35, 0, 1)
shade = np.clip(shade / (alpha + 1e-6), 0, 1)

# Mediterranean pine needle: deep olive, lighter at the tips where light passes through
dark = np.array([26, 44, 20], np.float32)
lite = np.array([104, 132, 62], np.float32)
rgb = dark[None, None, :] + (lite - dark)[None, None, :] * shade[..., None]
out = np.concatenate([rgb, (alpha * 255)[..., None]], axis=2).astype(np.uint8)
d = os.path.dirname(os.path.abspath(__file__))
Image.fromarray(out, "RGBA").save(os.path.join(d, "T_Needle_Card.png"))
print("NEEDLE_CARD written  coverage=%.3f" % float((alpha > 0.5).mean()))
