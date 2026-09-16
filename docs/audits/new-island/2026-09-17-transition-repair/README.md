# Local cliff transition repair

The approved tree replacement remains complete: 589 small plants replaced the remaining
bulky originals, with 233 previously improved plants retained. This source-only cliff
study preserves all 822 plants and their placements. It does not update the playable map.

## Cage18: derivative-aware boundary blend

Cage17 had 700 confirmed crossings. Read-only screens kept the exact stored coordinates
and tested separate depth and sideways fade powers. Cage18 rebuilt from canonical V35/c26
using a 5 m side fade, a lower fade ending at 9 m, and powers [4,1]. The fully weighted
Cage16 control surface stayed unchanged. No Cage17 preprocessing cache or old vertex-ID
repair was reused.

The first full author attempt failed its shading-normal guard on a tiny triangle. A
fresh measured same-parent diagonal flip improved its shape quality 297-fold without
moving vertices or changing UV values/seams. The second attempt reused only hash-bound
unchanged Cage18 preprocessing and saved/reopened successfully. Failed code and reports
remain under `cliff-cage-v018/attempt-1`.

Saved Cage18 is `01619a67a4fa82f6e21e1a3b72ef301bc3c52a81a2a7ee802d96de10417678e6`.
Its two closed solids contain 267,262 and 256,608 triangles. Join, plant roots, saved
normals, planes and exterior checks pass. The full finite crossing screen still fails:
one pair in sector04 and five in sector05, independently confirmed in double precision.
Four actual matched clay images were inspected. The broader fade softens the boundary,
but the visible patch and slab-like regularity still fall short of the reference.

## Cage19: bounded corrections to the six diagnosed crossings

Three tiny surface regions receive a smooth local correction toward their actual coarse
parent triangles. This moves 58 and 195 inserted transition vertices by at most 3.51 and
5.92 cm. Original vertices, all Z coordinates, fully weighted controls, cap positions and
UV values are fixed. A separate coordinate-bound diagonal flip in both shared caps
replaces a shortcut cutting through a neighbouring wall. Direct double-precision tests
include the old intersecting wall even when it shares a vertex with the repaired cap.

The coupled read-only screen reports zero tested proper crossings in both sectors. The
first author attempt passed geometry checks but failed a snapshot comparison: Python
attribute tuples were compared with their JSON list representations. Read-only diagnosis
confirmed all 838 unaffected object signatures match after lossless JSON normalization.
The failed author and diagnosis syntax-error receipt are preserved. The second author
saved/reopened `6e5a2c3b4bf38ad460c537aa4056df3b10ff3c18aa9f73479b45a15bc9f14b33`.

The saved Cage19 join, all 822 root placements, planes/shading, exterior and full finite
crossing checks pass, including 13,105 shared-position comparisons. Four fresh matched
before/after clay images were actually viewed, in addition to the four Cage18 images.
The local corrections retain the main layered composition; the wide view still exposes
a clear patch boundary and overly regular thick slabs. Keep this as a repaired source
foundation, and refine visible fracture hierarchy and transitions before native evaluation.

[Before detail](../../../../artifacts/islands/island_02/cliff-cage-v019/before-detail-clay.png) ·
[After detail](../../../../artifacts/islands/island_02/cliff-cage-v019/after-detail-clay.png) ·
[Before wide](../../../../artifacts/islands/island_02/cliff-cage-v019/before-wide-clay.png) ·
[After wide](../../../../artifacts/islands/island_02/cliff-cage-v019/after-wide-clay.png)

See `manifest.json` for terminal validation, actual image inventory, preservation checks
and decision. Raw controller requests/results and failures are archived in `raw.zip`.
The finite crossing test excludes coplanar containment and shared-vertex neighbours;
it is not a global intersection theorem. Plane checks apply only to fully weighted
single-control faces. Tiny faces and reported normal outliers remain visible in receipts.

No native import, collision, moving/performance, package or final AAA acceptance follows
from source checks. Canonical terrain V35, canopy c26 and the production map remain the
playable baseline. The existing package still needs verified foreground startup before
either public launcher is changed.
