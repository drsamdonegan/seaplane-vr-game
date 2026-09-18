# Connected inner-wall replacement — topology004

2026-09-18. Continued `4667038502b3bb1d9679732a547cbad61372217c`; **PROGRESS**.
Retain a local cliff improvement as a versioned working map. NI-AAA remains active.
All 822 plants remain exact; the 589 bulky original trees were replaced previously.

## Actual visual decision

The rebuilt inner-wall patch replaces long triangular lips with shorter shelves, irregular
fractured faces and vertical breaks. Ten actual matched Unreal images were inspected:
panel, close detail, lagoon context, overhead and arch, before and after. The detail and
context views show useful local improvement over saved ShoreFoot04 and rejected panel6.
The compact lagoon, real arch, shoreline, wooded rim and jetty composition remain intact.

![Before: repeated lips](before-detail.png)
![After: shorter shelves and fractures](after-detail.png)
![Working patch in the lagoon](after-context.png)

This is not an integrated or finished cliff. **T4-V1:** a bounded rectangular transition
is visible against the surrounding long repeated beds. **T4-V2:** coarse stepped
protrusions and some soft faces remain close up; periodic scan reuse needs a wider and
moving review. N70-V1 is reduced only locally. The 233 inherited root-footprint defects,
outer-cliff plainness, beach/jetty/camp, lighting, motion, cost and current package remain
open. The normal and geometry checks do not establish art acceptance.

Next: continue from topology004 and integrate adjoining inner-wall sectors with irregular
boundaries and coherent fractured forms, preserving the roots, shore and arch. Judge
the same close and lagoon-context views before extending around the full ring. Avoid
more Voronoi masonry, blended porous relief or the folded source triangles that caused
the prior sharp teeth. Keep ShoreFoot04 as rollback; do not overwrite it.

## Source development and rejected attempts

Original photo 2 and compact photo 6 were reinspected. The already archived CC0 Poly Haven
`cliff_side` preview and albedo were also inspected. Only its displacement supplies relief;
the existing native limestone material remains assigned. This does not identify the scan's
rock type as limestone. Archived metadata records an 18.3 m square scan, retained here.
Displacement SHA256: `5862340f3ac119c715e857ad858aaf2cdc10b7a8c4573c62ccb127c0e84a10d4`.

The first selection found a forked boundary vertex and an unintended outer-wall component.
The affected fan was expanded by three faces and the outer component excluded. The final
inner patch has 54,105 faces, 927 boundary vertices and a simple projected boundary;
30 reversed projected interior faces motivate rebuilding its interior connectivity.

| Variant | Actual source review | Decision |
|---|---|---|
| 001 | 85 closed polygon faces remove the spikes but read as fitted masonry. | Reject; finite geometry screen passes, no saved source/native import. |
| 002 | 227 smaller faces and sparse joints still read as tessellated panels. | Reject; no geometry/root screen, saved source or native import. |
| 003 | Blended half-scale scan becomes porous and soft; coherent faces are lost. | Reject; no geometry/root screen, saved source or native import. |
| 004 | Direct scan mapping retains fractured faces, narrower ledges and vertical breaks. | Qualify in native, then retain local working improvement. |

Each variant has a `clay-review.json` listing exactly which generated clays were actually
inspected. Do not equate generated image count with inspected image count.

Topology004 uses a connected constrained triangulation at 0.12 m spacing, direct 18.3 m
scan mapping, 4 m relief and a 0.035 m displacement filter. A 3 m transition blends to
the original first-hit envelope. All 927 seam vertices/edges and 1,616,213 outside faces,
positions, UVs and corner normals remain exact. New interior: 179,371 triangles, replacing
54,105. Total: 897,814 vertices and 1,795,584 triangles, 125,266 triangles above parent4
(about 7.5%). Maximum radial change from the parent first-hit envelope: 2.603499 m.

The full mesh has 2,693,376 consistently wound two-face edges. The changed-vs-full finite
intersection screen detected zero proper crossings; shared-vertex, coplanar containment
and unchanged-only pairs are excluded. This is not an exhaustive self-intersection proof.
All 338,601 actual plant-base samples have identical support/gap; no new exposed roots,
and 233 inherited exposed bases remain. All 822 plant signatures are exact. No terrain
below 3 m, water material/settings, plant or aircraft/jetty change.

## Persistence and native verification

Source: `artifacts/islands/island_02/cliff-topology-v004/DriftwoodCove_CliffTopology.blend`,
saved/reopened SHA256 `0c5fd091dd624eb4d62650d20f3b4f80e112d76c5360765e533cab677b7093da`,
336,881,928 bytes. FBX SHA256 `6b0def241d94e93635bbbc54675e03221c83ffa570e9116bc88b5950929142dd`,
168,679,580 bytes. The normal gate remains 8 degrees (measured maximum 8.000003).

Map: `/Game/SeaplaneVR/Islands/Island02/CliffTopology_V4Trial/L_Island02CliffTopology04`,
SHA256 `ccf9aa5503adac6603ef822e703c1aa059ce288e30cd9add1ecb0f406313c849`.
Only the terrain mesh binding changes from parent4. Six owned packages: mesh, four unused
importer materials and the working map. All prior materials remain assigned.

Every imported LOD0 triangle position/material role and all 5,386,752 corner UVs match
the source after the V flip. Maximum normal correspondence error: 0.386294 degrees;
zero invalid normals. All 54 sampled contacts pass (51 hits, three clear controls), maximum
error 0.000418394 cm. Nineteen depth samples and seven static route sweeps pass. These
are static samples, not a played flight/taxi or exhaustive collision proof.

Whole-world Save As/reopen matches. A separate saved-map handle reopened the full world;
actual saved detail and overhead images were inspected and retain the reviewed result.
See `saved-review.json`. This uses the same editor process, not a cold restart.

Blender PID 15820 restored C26 and closed before sole Unreal PID 19316. Both native
preview/review handles closed and restored the exact canonical world. The editor's clean
close receipt and empty final process/listener inventory resolve the shutdown transport
ReadError; no authoring/game owner or listener on ports 8000/9876 remains. Prior sources,
native packages, public selectors and seven unrelated tracked edits remain exact.

No C++ or Blueprint change. Editor-only native array extraction warns that CPU access is
disabled for cooked extraction; no cooked extraction was attempted or claimed. Engine
diagnostics in raw logs are not represented as a clean performance/build result.

The hash manifest inventories sources, scoped packages, protected originals and raw source/
native controls. Public launchers retain `lagoon-ripples1-1`; no new playable package,
performance/headset evidence, moving review or user visual approval is claimed here.
