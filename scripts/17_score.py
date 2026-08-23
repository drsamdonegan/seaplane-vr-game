#!/usr/bin/env python3
"""Final scoring: silhouette IoU, landmark offsets, colour agreement -> ACCEPTANCE.json

python3 scripts/17_score.py
"""
import os, sys, json
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import imgutil as IU
from palette import dominant
from params import CAMERAS
import state as ST
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
FINAL = os.path.join(ROOT, "renders/final")
SIL = os.path.join(FINAL, "silmask")


def lum_stats(path, w=900):
    a = IU.to_arr(IU.load_rgb(path, w))
    lum = a @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    h, s, v = IU.rgb_to_hsv(a)
    return dict(mean=float(lum.mean()), p10=float(np.percentile(lum, 10)),
                p50=float(np.percentile(lum, 50)), p90=float(np.percentile(lum, 90)),
                sat=float(s.mean()))


def bbox_offset(m1, m2):
    b1, b2 = IU.bbox_norm(m1), IU.bbox_norm(m2)
    if not b1 or not b2: return None
    return dict(dx0=round(b1["x0"]-b2["x0"], 4), dx1=round(b1["x1"]-b2["x1"], 4),
                dy0=round(b1["y0"]-b2["y0"], 4), dy1=round(b1["y1"]-b2["y1"], 4),
                dcx=round(b1["cx"]-b2["cx"], 4), dcy=round(b1["cy"]-b2["cy"], 4))


def main():
    iou = json.load(open(os.path.join(SIL, "iou.json")))
    out = {}
    for cam, spec in CAMERAS.items():
        ref = spec["ref"]
        rp = os.path.join(FINAL, cam + ".png")
        refp = os.path.join(ROOT, "references/original", ref + ".png")
        if not os.path.exists(rp): continue
        rs, gs = lum_stats(rp), lum_stats(refp)
        rm = np.asarray(Image.open(os.path.join(SIL, f"{ref}_render.png")).convert("L")) > 127
        gm = np.asarray(Image.open(os.path.join(ROOT, "references/masks", f"{ref}_island.png")).convert("L")) > 127
        gm = np.asarray(Image.fromarray((gm*255).astype(np.uint8)).resize(
            (rm.shape[1], rm.shape[0]), Image.NEAREST)) > 127
        out[ref] = dict(
            silhouette_iou=round(iou.get(ref, {}).get("iou", 0.0), 4),
            landmark_offset=bbox_offset(rm, gm),
            luminance=dict(render={k: round(v, 3) for k, v in rs.items()},
                           reference={k: round(v, 3) for k, v in gs.items()},
                           d_mean=round(rs["mean"]-gs["mean"], 3),
                           d_sat=round(rs["sat"]-gs["sat"], 3)))
    json.dump(out, open(os.path.join(ROOT, "references/analysis/final_scores.json"), "w"), indent=2)
    for k, v in out.items():
        lo = v["landmark_offset"]
        worst = max(abs(lo["dcx"]), abs(lo["dcy"]), abs(lo["dx0"]), abs(lo["dx1"]),
                    abs(lo["dy0"]), abs(lo["dy1"])) if lo else None
        print(f"{k:24s} IoU {v['silhouette_iou']:.3f}  worst landmark offset "
              f"{worst:.3f}  dLum {v['luminance']['d_mean']:+.3f}  dSat {v['luminance']['d_sat']:+.3f}")
    return out


if __name__ == "__main__":
    main()
