# Limestone source studies — 8 September 2026

**No new cliff artwork is accepted or imported.** Three Blender surface studies remain too
artificial for the user's reference style. The procedural surface study is parked at 3/3
source revisions, with zero native visual cycles. The production environment, collision,
vegetation, boarding and departure geometry remain unchanged.

The work started with direct Blender MCP inspection of the current EF7 source and
[Coastal Cliff 01](https://polyhaven.com/a/coastal_cliff_01), by Rob Tuytel and Rico Cilliers.
The downloaded model has four LODs: 461,824 / 230,912 / 115,455 / 57,726 triangles.
Its measured bounds span 91.98 m wide and 10.326 m tall. Its real rock relief is convincing,
but large undercuts dominate the long, low face. It was not fitted or assigned to the island.
The initial preview inherited exposure −3; the corrected review sets exposure 0, a front-lit
sun and explicit world illumination. These are source review lights, not production changes.

![Coastal scan under corrected review lighting](coastal-source.png)

The subsequent continuous 42 × 27 m sample uses scanned maps from
[Rock 06](https://polyhaven.com/a/rock_06), by Rob Tuytel, with one connected 140,868-vertex /
280,200-triangle mesh. Both source assets are [CC0](https://polyhaven.com/license). Download
sizes and published MD5 values match; SHA-256 pins and original URLs are retained.

| Source revision | What changed | Visual finding |
|---|---|---|
| 1 | Photographic displacement, macro relief, beds and fractures | Obvious repeated texture grid and excessive mottling; rejected. |
| 2 | Two differently mapped texture samples, lower colour contrast and stronger ledges | Removes obvious grid but produces smooth, regularly spaced bands; rejected. |
| 3 | Variable bed heights, staggered fractures, sharper relief and warmer stone | Still resembles a constructed stone wall; rejected for natural cliffs. |

All six study images use the same two cameras and lighting in Cycles CPU, 32 samples, AgX
Medium High Contrast, exposure 0. Every image was opened and reviewed. A technical save is
not an art pass; the final saved study is a rejected source artifact.

![Rejected final source study](surface-wide.png)
![Rejected final close view](surface-close.png)

Blender MCP 44128 reports the final study saved and clean. The exact owned background
process is then stopped; PID absence is recorded at 09:23:35 Sydney. All six unrelated
tracked edits, the EF7 source, production map and saved shadow configuration are preserved.
No Unreal process is launched during these studies, and no native packages are changed.

The [saved shadow policy](../2026-09-08-shadow-policy/README.md) remains the delivered change
from this work period. Its desktop cost reduction does not establish AAA or PSVR2 acceptance.

Next evaluate a complete scanned cliff representation whose large forms remain real geometry.
The coastal scan can inform this, but its shallow aspect and undercuts need a coherent whole-wall
design before adoption. Define the surface, corner/ground/ridge joins and any collision/root
migration in a small source example first. Do not make a fourth procedural heightfield sample,
retune the parked cladding/flat skirts, or repeat the completed shadow diagnostic. Keep the
current world until native player and wide views show an improvement. Full AAA, stereo,
current combined packaging, native90 and the complete PSVR2 journey remain open.

[Evidence index](index.json) · [source studies and raw MCP evidence](evidence.zip)

The archive retains the three study blends, source maps, images, scripts, profiles, MCP
requests/results and provenance. The downloaded coastal scan and its two temporary review
blends remain local caches, reproducible from the pinned public URLs and recorded MCP code.
The rejected study blends retain this workstation's texture paths; scripts reconstruct their
paths from the checkout root. No production asset depends on these files.
