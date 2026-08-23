#!/usr/bin/env python3
"""Regenerate the measured-dimensions table in reports/DIMENSIONS.md."""
import os, sys, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
from params import P
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

ps, hs = P["plan_scale"], P["height_scale"]
meta = {}
mp = os.path.join(ROOT, "blender/export/meta_working.json")
if os.path.exists(mp): meta = json.load(open(mp))
bb = meta.get("island_bbox")

rows = [
    ("plan_scale (solved)",        ps, "", ""),
    ("height_scale (solved)",      hs, "", ""),
    ("Island width (X)",           (bb[1][0]-bb[0][0]) if bb else None, "m", "200-240"),
    ("Island depth (Y)",           (bb[1][1]-bb[0][1]) if bb else None, "m", "170-220"),
    ("Highest point",              (bb[1][2]) if bb else None, "m", ""),
    ("Sea floor (field bottom)",   (bb[0][2]) if bb else None, "m", ""),
    ("Outer cliff top, front-left",  P["top_points"][1][2]*hs, "m", "18-35"),
    ("Outer cliff top, front-right", P["top_points"][2][2]*hs, "m", "18-35"),
    ("Outer cliff top, left flank",  P["top_points"][3][2]*hs, "m", "18-35"),
    ("Outer cliff top, right flank", P["top_points"][4][2]*hs, "m", "18-35"),
    ("Channel-mouth headlands",      P["top_points"][0][2]*hs, "m", "18-35"),
    ("Rear peak height",           P["peak_height"]*hs, "m", "50-65"),
    ("Rear peak centre X",         P["peak_centre"][0]*ps, "m", ""),
    ("Rear peak centre Y",         P["peak_centre"][1]*ps, "m", ""),
    ("Lagoon diameter (X)",        2*P["lagoon_radii"][0]*ps, "m", "75-95"),
    ("Lagoon diameter (Y)",        2*P["lagoon_radii"][1]*ps, "m", "75-95"),
    ("Lagoon centre Y",            P["lagoon_centre"][1]*ps, "m", ""),
    ("Interior bowl max overhang", max(e[1] for e in P["bowl_expand"])*ps, "m", ""),
    ("Entrance channel width (mouth)", 2*P["channel_half_w"]*ps, "m", "20-30"),
    ("Entrance channel throat width",  2*P["channel_throat_w"]*ps, "m", ""),
    ("Channel mouth Y",            P["channel_y_mouth"]*ps, "m", ""),
    ("Arch clear span",            P["arch_span"]*ps, "m", "32-44"),
    ("Arch clear height",          P["arch_clear_height"]*hs, "m", "16-24"),
    ("Arch roof thickness at apex",   (P["arch_roof_apex"]-P["arch_clear_height"])*hs, "m", ""),
    ("Arch roof thickness at haunch", (P["arch_roof_haunch"]-P["arch_clear_height"])*hs, "m", "12-25"),
    ("Arch depth front-to-back",   2*P["arch_half_depth"]*ps, "m", ""),
    ("Arch Y position",            P["arch_y"]*ps, "m", ""),
    ("Beach crescent radius",      P["beach_radius"]*ps, "m", ""),
    ("Beach band depth",           P["beach_width"]*ps, "m", "15-28"),
    ("Beach dry-sand height",      P["beach_back_z"]*hs, "m", ""),
    ("Lagoon floor (deepest)",     P["lagoon_floor_z"]*hs, "m", ""),
    ("Channel floor",              P["channel_floor_z"]*hs, "m", ""),
    ("Shallow shelf depth",        P["shelf_z"]*hs, "m", ""),
    ("Shallow shelf radius",       P["shelf_radius"]*ps, "m", ""),
    ("Limestone bed spacing",      P["strata_period"]*hs, "m", ""),
    ("Wave-cut notch height",      P["undercut_z"]*hs, "m", ""),
]
lines = ["", "## Measured dimensions", "",
         "| Dimension | Value | Unit | Brief range |", "|---|---:|---|---|"]
for name, v, unit, rng in rows:
    lines.append(f"| {name} | {'-' if v is None else f'{v:.2f}'} | {unit} | {rng} |")
if meta:
    lines += ["", f"Mesh at `working` quality: **{meta.get('island_tris', 0):,} triangles** "
                  f"(voxel {meta.get('voxel')} m), seabed {meta.get('seabed_tris', 0):,} triangles.", ""]

p = os.path.join(ROOT, "reports/DIMENSIONS.md")
src = open(p).read()
i = src.find("\n## Measured dimensions")
if i >= 0: src = src[:i]
open(p, "w").write(src.rstrip() + "\n" + "\n".join(lines) + "\n")
print("\n".join(lines))
