# Limestone01: warmer dry stone

Retained as a working revision; the AAA goal remains active. The change is modest:
sunlit limestone is warmer and shaded rock less blue, with soil and canopy preserved.
The short initial fade made the cliff foot read too distinctly; the retained fade is
gradual over20–600cm. The existing wet-foot strip and dark shadows remain visible.

| View | Before | Retained | Saved / cold |
|---|---|---|---|
| Sunlit wall | [Before](before-sunlit.png) | [Retained](revised-sunlit.png) | [Cold](cold-sunlit.png) |
| Shaded wall / foot | [Before](before-context.png) | [Retained](revised-context.png) | [Cold](cold-context.png) |
| Close cliff | [Before](before-detail.png) | [Retained](revised-detail.png) | — |
| Entrance | [Before](before-arch.png) | [Retained](revised-arch.png) | — |
| Lagoon | [Before](before-overhead.png) | [Retained](revised-overhead.png) | [Saved](saved-overhead.png) |
| Wooded shoulder | [Before](before-oblique.png) | [Retained](revised-oblique.png) | — |

All23 actual native images were inspected. `after-*` records the rejected shorter fade;
`revised-*` is retained. Matched cameras, Lit mode, forward renderer and exposure; animated
water/foliage phases are not locked. References rechecked: original2 and compact6.

Only the new island terrain's rock material override changed. Three new native packages:
cloned parent, instance and working map. No geometry, plants, collision, water, soil,
sediment, lights or shared production material changed. Original observable graph nodes,
settings and other outputs were compared; the graph API has hidden/ambiguous-edge limits.
Both material compiles returned no errors. Full world save/reopen and cold-process
comparison passed. Existing geometry/route evidence is inherited, not rerun or relabelled.

During restoration, the first editor crashed because the helper loaded/held a component
from an inactive map. The log identifies that Python reference. Fixed the lifetime;
fresh editor3720 reopened the saved world and the corrected restore/close path passed.
Canonical restored and editor exited cleanly. Full incident and controls are in raw.zip.

The C drive reached zero free space. One old generated build archive was copied to D,
all51files SHA-verified, and its original directory replaced with a junction. All bytes
remain accessible at the original path;2.29GB moved. This is separate from current assets.

Remaining: deep shadows, wet-foot/water interface, large rock forms and repeated motifs,
inherited roots, beach/jetty finish, moving review, measured cost, current package and user
review. The inherited debug visualization shader warning is not a failed limestone compile,
and successful material compilation is not proof of a clean packaged shader build.

Resume and exact hashes: manifest.json and ../../../goals/GAME-STATE.md.
