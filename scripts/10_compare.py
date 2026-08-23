#!/usr/bin/env python3
"""Build comparison sheets + silhouette scores for one render directory."""
import os, sys, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import compare as C

ROOT = C.ROOT
rd = sys.argv[1] if len(sys.argv) > 1 else "renders/iterations/iter000"
tag = os.path.basename(rd.rstrip("/"))
RD = os.path.join(ROOT, rd)
out = os.path.join(ROOT, "renders/comparisons", tag)
os.makedirs(out, exist_ok=True)
C.sheet(RD, os.path.join(out, "sheet.png"))
C.diff_sheet(RD, os.path.join(out, "diff.png"))
C.overlays(RD, os.path.join(out, "overlays"))
s = C.silhouette_scores(RD)
with open(os.path.join(out, "scores.json"), "w") as f: json.dump(s, f, indent=2)
for k, v in s.items(): print(f"{k:26s} IoU={v['iou']:.3f}  cov r={v['render_cov']:.3f} / ref={v['ref_cov']:.3f}")
print("->", os.path.relpath(out, ROOT))
