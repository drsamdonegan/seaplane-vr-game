# Finite ledge comparison

V15 terminates the continuous V14 bands but still reads as smooth wall areas carrying stacked dark shelf-like slots. Reject this field and preserve canonical V35/c26. The next geometry model must establish connected three-dimensional fractured faces before subordinate bedding.

| Canonical V35 | V15 candidate |
|---|---|
| ![Before detail](C:/Users/User/Desktop/seaplane-vr-game/docs/audits/new-island/2026-09-16-finite-ledge-review/before-detail.png) | ![V15 detail](C:/Users/User/Desktop/seaplane-vr-game/docs/audits/new-island/2026-09-16-finite-ledge-review/after-detail.png) |
| ![Before flank](C:/Users/User/Desktop/seaplane-vr-game/docs/audits/new-island/2026-09-16-finite-ledge-review/before-flank.png) | ![V15 flank](C:/Users/User/Desktop/seaplane-vr-game/docs/audits/new-island/2026-09-16-finite-ledge-review/after-flank.png) |
| ![Before wide](C:/Users/User/Desktop/seaplane-vr-game/docs/audits/new-island/2026-09-16-finite-ledge-review/before-wide.png) | ![V15 wide](C:/Users/User/Desktop/seaplane-vr-game/docs/audits/new-island/2026-09-16-finite-ledge-review/after-wide.png) |
| ![Before join](C:/Users/User/Desktop/seaplane-vr-game/docs/audits/new-island/2026-09-16-finite-ledge-review/before-join.png) | ![V15 join](C:/Users/User/Desktop/seaplane-vr-game/docs/audits/new-island/2026-09-16-finite-ledge-review/after-join.png) |

## Findings

- All eight fresh matched detail, flank, whole-lagoon and shared-join images were viewed. The field diagnostic and actual source cross-sections were also viewed, including the final plot with limits covering all samples.
- Ledge ends now appear, confirming that allowing exposure to reach zero solves the uninterrupted-band problem. However, the repeated cross-section remains obvious in separate stacks; smooth gaps between them look eroded or melted rather than fractured limestone.
- The defect remains conspicuous from across the lagoon. The shared join shows no obvious open crack in the inspected still, but the low wall and external pilot transitions are unfinished.
- 48 first-hit contacts, seven route sweeps, 822 approved plants, static jetty and protected home checks pass. Geometry correctness does not establish art acceptance.
- V15's 262188 triangles are fewer than V14's 422342. No GPU, memory, stereo or motion benefit has been established.
- Historical scan studies were inspected: new-island 2026-09-14 inner-cliff, 2026-09-10 bedding and cleanup, and 2026-09-11 eastern scan refinement/opposite cliff. They already cover stretched scan projections and full-scan overlays. Reopening those unchanged methods is not the next action.
- The engine's existing PCD3D_SM5 CustomDepthWorldUnits/FDebugViewModePS X8000 compile failure occurs in this and the V14 logs. This is a debug-view material failure, not a successful compile. Normal lit images were inspected; no new island material, Blueprint or C++ change was made.

## Evidence and limits

Source/native geometry matches exactly. All 48 first-hit contacts
pass (maximum error 0.001864 cm), seven route sweeps,
822 plants, static jetty, 529 home actors and 1697 protected packages pass.

Six explicitly saved trial packages were archived outside Content, checked for external
referencers, then removed through Unreal MCP after exact world restoration. All
2778 preexisting Content packages are byte-exact.
No current package startup, final AAA or user visual approval is claimed.

Not run for V15 because all four still comparisons already reject the visible shape model. V14 motion samples are not V15 evidence.

Paired GPU benchmarking was not run for this rejected candidate. Earlier revision timings do not apply to V15.

## Next action

Author a bounded connected rock-face cage in the same two-section window. Use explicit shared control vertices and planar three-dimensional faces for several adjoining fractured masses; interpolate their final island-space positions rather than adding a per-bed radial profile to a smooth wall. Retain original heights, both external boundaries, the low shore, shared cap closure and all plants. Check actual face planarity and shading-normal continuity in the saved source, then inspect a plain-material source/native comparison before adding small bedding or texture detail. This addresses the dominant smooth backdrop plus repeated shelves; do not spend the next cycle tuning another exposure mask, depth multiplier or per-layer zero-return profile. Keep full AAA scope and route/collision/package requirements open.
