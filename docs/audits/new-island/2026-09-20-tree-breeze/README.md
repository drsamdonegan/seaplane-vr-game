# Tree breeze — retained working revision

All 1,162 destination plants now sway gently together through their wood and leaves.
Their roots remain fixed and the current leaf geometry is preserved. This changes
22 copied materials and81 slot overrides; accepted cliffs, beach/stone geometry, original
water, home environment and gameplay state are unchanged.

The initial per-vertex wave pilot cost+0.17–0.22 ms. The retained uniform wave version
cost+0.04–0.12 ms for 36 trees and+0.28–0.33 ms across the full canopy in matched 600-frame ABAB
desktop-editor measurements. This is an art tradeoff, not a 90 Hz headset performance pass.
Analytic added displacement is below 9.487 cm and the declared bound is 10 cm. Existing
root-contact offsets and full leaf colour/normal/alpha/AO/subsurface outputs are preserved.

Fresh editor 12916 verified saves from 21988. Normal startup state, complete source/cook/
archive verification, and three packaged camera captures pass. Both launchers select
`D:/SeaplaneVR-Builds/new-island-tree-breeze-1/archive/Windows`.

| Packaged view | GPU median (600 frames, mono 1600x900) |
|---|---:|
| Canopy | 10.9128ms |
| Close foliage | 12.3069ms |
| Lagoon | 8.8074ms |

![Current canopy](packaged-canopy_detail.png)
![Current lagoon](packaged-bowl_waterline.png)

Stationary and moving camera sequences are in raw-evidence.zip. The evidence manifest
lists the exact sampled frames actually viewed; whole-clip/played/stereo approval is
not claimed. The original 4 Breeze01 controls remain saved and unassigned.
Native authoring hit one incorrect Sine pin name; the inspected unreferenced copy was
reset and successfully rebuilt with the native empty pin. Original assets were preserved.
The raw SAVE receipt inherited stale preceding-stage metadata; the fresh manifest filters
it. Scope proof of 81 bindings/22 materials is authoritative.

See preservation.json, evidence-manifest.json and tree-breeze-v001/AUTHORING.md.
Map `0b8773cb400135c0fd066819411502c83b367c8c5cb869a0d0a7d9b2ba562df4`; package `61f11ca8c41ea76624d5267d067c1e7d2c98a46eee53c454425c41ecd143cced`.
169 protected files and seven unrelated edits are exact. Previous archive retained.
Next work: beach/rock contact and distinct diagnosis of the arch reflection. NI-AAA active.
