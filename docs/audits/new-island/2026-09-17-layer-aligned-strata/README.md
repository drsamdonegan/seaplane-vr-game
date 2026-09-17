# Layer-aligned limestone study and native review

Version45 improves the cliff's interior shading and ledge continuity with **29.33% fewer
triangles** across the two edited sectors. It is a validated working source, not final
AAA art or a production-map promotion. The native images still show long black bands,
shelf-like courses, stepped joints and a conspicuous transition around the worked area.

The tree replacement remains complete:589 original bulky trees replaced,233 improved
trees retained,822 total. Every saved root and all native canopy instances remain exact.

## What changed

Ten temporary44 images separate the problems: smoothing alone leaves jagged silhouettes;
a mesh aligned with bedding shoulders reduces aliasing; quieter erosion reduces chatter;
bounded normals improve broad faces while retaining large creases. All10 were viewed.
The original35/75-degree transitive smoothing studies were not accepted.

The final source45 preserves every original43 vertex and all unselected faces/UV corners.
It replaces two simple, positively projected local disks, preserving their exact boundaries,
shared caps and outer caps. New vertices retain barycentric reference provenance. New
triangles receive a coherent physical(-Y,Z) metre UV chart because the old mesh contains
real per-corner seams; the runtime limestone uses world mapping.

Normal encoding initially merged intended shading fans. Explicit fan boundaries resolve
that error without changing geometry, weakening the0.1-degree source guard or rotating
corners. Deliberate smoothing is limited to25 degrees from each face. The original flat
normals and new smooth normals are checked separately in source and together in Unreal.

Source45 SHA256: `d587dd009a6a2d453e521ef4e5f1ecce6db52f0bb1e79489814165c3d323eb7a`.
Parent43 SHA256: `b62edd9051fdf3b68a15ebedb0caf1fb0841a586820dac3e44a273ccb2886812`.

## Validation and limits

- Saved/reopened source:840 object poses preserved;838 other objects and822 plants exact.
- Both sectors:441552 triangles versus624820 before; closed oriented edges and finite
  triangles survive centimetre float32 export. Shared6333-face caps/605-edge boundary and
  both232-face outer caps remain exact.
- Source roots, provenance, normal readback and joins pass. Flat normal errors are below
  0.054 degrees; deliberate smooth-intent error is below0.085 degrees.
- Native import preserves all441552 triangles.218316 declared flat/smooth triangles,
  654948 corners, match source normals within0.376 degrees (1-degree native guard).
- 208 first-hit contact probes pass, maximum error0.000935cm. Seven route sweeps are clear;
  16 static jetty contacts pass. Home529 actors/1697 packages and destination41 actors
  remain preserved.
- These are editor geometry checks. Jetty `water_valid=false`; no dynamic-water/jetty,
  played arrival, VR or performance pass is claimed. The source crossing screen tested
  zero nonadjacent pairs after exclusions, so it is not a global nonintersection proof.

Three saved-source clay views, the43 detail baseline and ten fresh native before/after
views were actually viewed:24 archived images including the10 temporary studies.
Native before is canonical production V35; after is the temporary45 preview. Cameras,
materials and lighting match. Source43 is a separate working-source comparison.

## Native comparison

![Production baseline](C:/Users/User/Desktop/seaplane-vr-game/docs/audits/new-island/2026-09-17-layer-aligned-strata/before-detail-native.png)

![Temporary45 candidate](C:/Users/User/Desktop/seaplane-vr-game/docs/audits/new-island/2026-09-17-layer-aligned-strata/after-detail-native.png)

The smooth interior is an improvement, but the long black bedding bands remain too strong.
The patch boundary is obvious from the lagoon. Keep the topology and bounded-normal
method as the next working basis; do not propagate this relief profile unchanged.

Next: shallower, varied bed relief with finite runouts; controlled narrow fracture edges;
organic transitions within the proven domain. Continue using matched real-material views.
Do not widen into42's failed root/crossing region or hide serrations with more smoothing.

## Preservation and continuation

The native preview was restored exactly. Six trial packages were archived under45 then
removed after referencer checks. All2778 production packages and the complete world match
the baseline. Blender reopened canonical26 clean and closed; Unreal exited normally.
Its CLOSE transport ended with a read error during exit; the engine log and empty final
process/listener inventories confirm closure.

Canonical sources/map, seven unrelated edits and both launch selectors remain unchanged.
No package boot retry or launcher switch occurred. Foreground startup readiness is still
unanswered. NI-AAA remains active.

`manifest.json` records file/image hashes and source/native results. `raw.zip` retains
C30/native20 controls, failures, diagnostics and native captures. Resume from the single
NEW-ISLAND block in `docs/goals/GAME-STATE.md` and saved source45.
