# Interrupted inner limestone retained as V33/c24

2026-09-16. NI-AAA progress. The qualified inner-face-v003 improvement is now integrated,
saved and reopened in the game map. All 822 approved tree/shrub placements remain intact.
The full AAA environment goal remains open.

![Saved and reopened inner wall](reopened-close.png)

The interrupted layers and repaired shading join match the reviewed study. The neighbouring
cliff still has jagged repeated slabs; broad masses remain soft, and the pale rim/beach
surfaces and regular bowl composition need further work. This retention preserves a useful
local improvement. It does not establish final reference-quality appearance.

| Lagoon flank | Whole island |
|---|---|
| ![Integrated flank](flank.png) | ![Integrated aerial](aerial.png) |

All four images were opened and inspected, including the saved/reopened close view. The
first `close.png` has coarse texture streaming; the later flank and reopened close resolve
the detail. Texture warmup and foliage wind are not counted as geometry changes.

## Verified retained state

- Complete terrain source: `massing-v033/DriftwoodCove_Massing.blend`,
  SHA `a180d643a1035dace9a59c24f3e4224af1d3c1e3374432fb9662de99d9fcb2c1`.
- Complete terrain and vegetation source: `canopy-v024/DriftwoodCove_Canopy.blend`,
  SHA `dabdc1180c4144ec8874b89126b108939223cada7fb3feb1ee9f969f4a8d4a81`.
- Saved map: `/Game/SeaplaneVR/Maps/L_IslandJourney_V1`,
  SHA `8d20a618bda986aaa59fc121f7bc777ee2ab7151d3bc89c159e43918ada608f8`.
- Native mesh directory: `/Game/SeaplaneVR/Islands/Island02/Massing_V33`.
  Eighteen meshes and four embedded materials imported and explicitly saved. Active
  selectors now use V33/c24. Existing water and all six shoreline material overrides
  remain bound to their previously qualified assets.

The Blender snapshots save/reopen exactly: 18 closed terrain meshes, 1,981,118 triangles,
9,269 matching shared controls, 15 clear passage rays, nine arch contacts, 19 depth
samples and all 822 roots. The two modified FBXs are exported with canonical names;
the other 16 FBXs and arrays are copied exactly from V32. Every qualified terrain
geometry/UV/sharp-edge/corner-normal signature and all 840 object poses are preserved.

The complete canonical optical coordinates and triangles match the prior full V3 raster
input exactly. Its PNG and raw/filtered depth and coverage arrays are carried byte-for-byte
into the canonical source, with provenance updated and checked. No water asset, shader
graph or pixel data changes. The existing ShoreDepth_V1 remains the correct optical source.

Native 02/03 oriented positions, normals, UV0, tangents and handedness are **bit-exact**
to the reviewed V3 study meshes. The observed world matches that preview after changing
only 18 canonical mesh references/tags and removing the inspected address from a white
light-colour struct representation. Actual colour channels and all other fields match.

Checks pass for 105 cliff contacts (maximum 0.0004665 cm error), 19 depth samples, seven
route sweeps, 822 native roots (maximum 0.0055664 cm error), 16 jetty contacts, the complete
water chain, six local overrides, 529 home actors and 1,697 home packages. These are
static/editor checks, not a played flight or taxi demonstration.

The map was explicitly saved and reopened. World observations and package hashes match
after reopen; only the map package changes after the imports. The post-reopen native audit
passes 35 shore/seabed bindings, 34 cliff/ground bindings and their physical/preservation
checks. The actual reopened close image shows the qualified wall retained.

## Ownership and evidence

Blender 3776 / controller `aaa02-inner-retention-source-1` closed normally before Unreal
15716 / controller `aaa02-inner-retention-native-1` started. Unreal closed normally after
the audit and reopened image. Its native close receipt preceded the expected HTTP read
error. Fresh inventory has no editor owners or listeners on 8000/9876, and no pending
operations or callbacks remain. Closed disk readback verifies the complete package set.

The baseline waited for existing water textures; the original live operation was allowed
to finish. No overlapping call, duplicate import or restarted editor was used. The source
and integration checks passed without relaxing their tolerances. No C++ or Blueprint
changed. Baseline D3D11 diagnostic-view shader warnings remain recorded in the raw logs;
no production material graph changed in this revision.

`manifest.json` records exact files, source/selector/package hashes and images. `raw.zip`
contains serial MCP discovery, source authoring, native integration, save/reopen, audit
and close evidence. The pre-integration map and selectors are preserved in the APPLY
receipt and in Git. The earlier study and its diagnosed failures remain in
`../2026-09-16-inner-fragments-study/`.

Public launchers still select `lagoon-ripples1-1`. No new package, continuous moving review,
fresh cost comparison or headset acceptance is claimed. Continue from the single current
NEW-ISLAND block in GAME-STATE; do not repeat this integration or the tree replacement.
