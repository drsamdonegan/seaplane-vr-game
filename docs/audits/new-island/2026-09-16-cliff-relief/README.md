# Cliff relief study: revise, do not retain

The existing thin rock fragments remain visible with a neutral material. This confirms
a geometry problem. A two-section trial removes the blades but rounds and flattens the
wall too much, losing the projecting ledges in the references. V2 is not accepted into
the production scene. V35/c26 remains the canonical island.

| Saved V35 | V2 trial, rejected for insufficient rock relief |
|---|---|
| ![Close wall before](before-detail.png) | ![Softer trial wall](after-detail.png) |
| ![Flank before](before-flank.png) | ![Flank trial](after-flank.png) |
| ![Whole lagoon before](before-wide.png) | ![Only two sections changed](after-wide.png) |

These are actual Unreal screenshots at identical camera definitions, with unchanged
materials and lights. Water animation differs. All ten images in visual-review.json
were inspected. This is still-image evidence, not moving or headset approval.

## Diagnosis and source checks

![Neutral flank showing the same geometric blades](neutral-flank.png)

The white neutral material clips some sunlit detail; use it only to distinguish shape
from texture. All17 temporary rock bindings were restored exactly after diagnosis.

Source inspection found7,560 and6,590 sharp inner edges in sectors04/05. The first
trial preserved the822 approved plants but produced three finite triangle crossings,
including contacts with the curved cap. It was rejected before export or native import.

V2 deforms in the original angular chart and reapplies the retained island-composition
warp. Cap perimeters stay exact for this pilot. It changes31,407 vertices with maximum
movement1.82959m; both meshes stay closed with positive volume. The finite crossing
check finds no crossings (shared-vertex neighbours and coplanar containment excluded).
All9,269 shared positions,840 object poses and822 plant assets/placements remain exact.
All822 root-support checks pass. The other16 terrain meshes, arch, shoreline below3m
and height coordinates remain unchanged.

Native import verifies both mesh coordinates and topology. The preview passes48 source
contact traces, seven route sweeps,822 root checks, jetty checks and protected-home checks
(529 actors/1697 packages). Only two mesh references change in the complete observed
world. Six versioned native packages were created for the unbound study.

## Next art action

Keep the stable deformation chart, but build stronger projecting beds, flatter fracture
faces and irregular overhangs. Diagnose crease normals without restoring every obsolete
sharp edge. First compare the same close/flank/wide views; then solve curved shared caps
before applying the treatment continuously around the lagoon. Do not retain this
rounded trial just because its technical checks pass.

The [live state](../../../goals/GAME-STATE.md) records exact restoration and ownership.
`raw.zip` preserves controllers, receipts, executed helpers, logs and original images.
The public playable build is unchanged and the full NI-AAA goal remains active.
