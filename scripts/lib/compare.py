"""Reference-vs-render comparison: contact sheets, overlays, silhouette IoU."""
import os, sys, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import imgutil as IU
from PIL import Image, ImageDraw, ImageFont
from params import CAMERAS

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
ORIG = os.path.join(ROOT, "references/original")

PAIRS = [(cam, spec["ref"]) for cam, spec in CAMERAS.items()]


def render_island_mask(path):
    """Island mask from a CLAY or SILHOUETTE render: anything not sky-blue / white."""
    im = IU.load_rgb(path, max_w=900)
    a = IU.to_arr(im)
    h, s, v = IU.rgb_to_hsv(a)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    sky = (b > r*1.06) & (b > g*1.0) & (v > 0.30)
    white = (v > 0.92) & (s < 0.10)
    return (~(sky | white)), im


def ref_island_mask(name):
    p = os.path.join(ROOT, "references/masks", f"{name}_island.png")
    if not os.path.exists(p): return None
    return np.asarray(Image.open(p).convert("L")) > 127


def _resize_mask(m, size):
    return np.asarray(Image.fromarray((m*255).astype(np.uint8)).resize(size, Image.NEAREST)) > 127


def sheet(render_dir, out_path, label=""):
    items = []
    for cam, ref in PAIRS:
        rp = os.path.join(render_dir, cam + ".png")
        refp = os.path.join(ORIG, ref + ".png")
        items.append((ref + "  [REFERENCE]", refp))
        items.append((cam + "  [RENDER]", rp))
    return IU.contact_sheet(items, out_path, cols=2, cell=(620, 430))


def overlays(render_dir, out_dir, alpha=0.5):
    os.makedirs(out_dir, exist_ok=True)
    made = []
    for cam, ref in PAIRS:
        rp = os.path.join(render_dir, cam + ".png")
        refp = os.path.join(ORIG, ref + ".png")
        if not (os.path.exists(rp) and os.path.exists(refp)): continue
        o = os.path.join(out_dir, f"{ref}__overlay.png")
        IU.overlay_pair(refp, rp, o, alpha)
        made.append(o)
    return made


def silhouette_scores(render_dir):
    out = {}
    for cam, ref in PAIRS:
        rp = os.path.join(render_dir, cam + ".png")
        if not os.path.exists(rp): continue
        rm, rim = render_island_mask(rp)
        gm = ref_island_mask(ref)
        if gm is None: continue
        gm2 = _resize_mask(gm, (rm.shape[1], rm.shape[0]))
        out[ref] = dict(iou=round(IU.iou(rm, gm2), 4),
                        render_cov=round(float(rm.mean()), 4),
                        ref_cov=round(float(gm2.mean()), 4),
                        bbox_render=IU.bbox_norm(rm), bbox_ref=IU.bbox_norm(gm2))
    return out


def diff_sheet(render_dir, out_path):
    """Red = reference-only, green = render-only, grey = agreement."""
    items = []
    for cam, ref in PAIRS:
        rp = os.path.join(render_dir, cam + ".png")
        if not os.path.exists(rp): continue
        rm, rim = render_island_mask(rp)
        gm = ref_island_mask(ref)
        if gm is None: continue
        gm2 = _resize_mask(gm, (rm.shape[1], rm.shape[0]))
        rgb = np.zeros((*rm.shape, 3), np.uint8)
        rgb[..., 0] = np.where(gm2 & ~rm, 235, 0)
        rgb[..., 1] = np.where(rm & ~gm2, 235, 0)
        both = rm & gm2
        for c in range(3): rgb[..., c] = np.where(both, 130, rgb[..., c])
        items.append((f"{ref}  IoU={IU.iou(rm, gm2):.3f}  (red=ref only, green=render only)",
                      Image.fromarray(rgb)))
    return IU.contact_sheet(items, out_path, cols=2, cell=(620, 430))
