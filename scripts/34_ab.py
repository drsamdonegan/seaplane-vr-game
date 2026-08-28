"""Compact A/B of the v2 targets against the current renders."""
import sys, importlib.util, numpy as np
spec = importlib.util.spec_from_file_location("ts", "scripts/33_target_stats.py")
ts = importlib.util.module_from_spec(spec); spec.loader.exec_module(ts)

# python3 scripts/34_ab.py [render_dir]      default renders/final_v9
D = sys.argv[1].rstrip("/") if len(sys.argv) > 1 else "renders/final_v9"
PAIRS = [
    ("T1_COVE_PHOTO", "references/target_v2/T1_COVE_PHOTO.png",   f"{D}/CAM_REF_03_INTERIOR_UPWARD.png"),
    ("T2_ARCH",       "references/target_v2/T2_ARCH_EXTERIOR.png", f"{D}/CAM_REF_02_ARCH_APPROACH.png"),
    ("T3_AERIAL",     "references/target_v2/T3_ISLAND_AERIAL.png", f"{D}/CAM_REF_06_ISLAND_AERIAL.png"),
    ("T4_LAGOON",     "references/target_v2/T4_LAGOON_AERIAL.png", f"{D}/CAM_REF_04_LAGOON_TOPDOWN.png"),
]
KEYS = ["water", "sand", "foam", "rock", "veg"]

def row(d, k):
    for c in d["classes"]:
        if c["name"] == k:
            return c
    return None

for name, ref, ren in PAIRS:
    R = ts.report(ref); M = ts.report(ren)
    print(f"\n=== {name} ===   ref {R['size']}  render {M['size']}")
    print(f"{'class':6} {'cov%':>12} {'mean RGB':>28} {'p50 RGB':>28} {'lum p05/50/95':>26}")
    for k in KEYS:
        a, b = row(R, k), row(M, k)
        if not a or not b or "mean" not in a or "mean" not in b: 
            print(f"{k:6}  (missing)"); continue
        fm = lambda v: f"{v[0]:5.0f}{v[1]:5.0f}{v[2]:5.0f}"
        print(f"{k:6} {a['cover']:5.1f}/{b['cover']:5.1f}  "
              f"{fm(a['mean'])} | {fm(b['mean'])}  {fm(a['p50'])} | {fm(b['p50'])}  "
              f"{a['lum_p05']:5.0f}{a['lum_p50']:5.0f}{a['lum_p95']:5.0f} |{b['lum_p05']:5.0f}{b['lum_p50']:5.0f}{b['lum_p95']:5.0f}")
