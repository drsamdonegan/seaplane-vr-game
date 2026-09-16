# Broken ledge native study — 2026-09-17

The Cage25 trial is technically checked but visually rejected for production. It adds
depth to Cage24, yet the shelves are too long and uniform and their dark undersides have
triangular teeth. Shorter, staggered outcrops with varied profiles are the next step.
The approved tree replacement remains intact. This checkpoint does not complete NI-AAA.

## Actual comparisons

All13 images were opened and inspected. Native captures use the same stored cameras and
existing limestone material. Source clays hide plants for geometry review. References
were revisited, especially compact-arch photo6's irregular shelves and recessed walls.

| View | Canonical V35 | Qualified parent Cage24 | Cage25 trial |
|---|---|---|---|
| Detail | [Before](before-native-detail.png) | [Parent](parent-native-detail.png) | [Trial](after-native-detail.png) |
| Shared join | [Before](before-native-join.png) | [Parent](parent-native-join.png) | [Trial](after-native-join.png) |
| Lagoon | [Before](before-native-wide.png) | [Parent](parent-native-wide.png) | [Trial](after-native-wide.png) |

The [detail](after-detail-clay.png) and [wide](after-wide-clay.png) clays compare to
[parent detail](before-detail-clay.png) and [parent wide](before-wide-clay.png).
The fresh native before images are canonical V35, not Cage24. The previous Cage24
captures are explicitly separate and were also inspected during this continuation.

## Source and failures

Final source `artifacts/islands/island_02/cliff-cage-v025/DriftwoodCove_CliffCage.blend`,
SHA256 `367403c9d2b2275f62b3b99d08dd4815bc2630fe3a0ac2871c77395b4b4f4d5c`.
Six X-only ledge windows retain337,698/312,348triangles and allUV/Y/Z coordinates.
Maximum added displacement0.758824m. The saved blend reopens exactly.

Attempt1 moved internal shoreline-cap vertices; fixed Dirichlet constraints addressed
that. Attempt2 moved8 root-support surfaces because the angular chart included exterior
ground; an explicit original inner-wall domain fixed it. Attempt3 passed every root but
exposed36 wall/cap intersections. Final author4 ends ledges before the shared join using
a2–4m fade and retains the entire qualified Cage24 cap. All failures and scripts are
archived. No thresholds were weakened and no old vertex-specific repairs were reused.

Current scope/roots, joins, exterior/UV, stored normals and finite geometry checks pass:
822plants,840poses,838otherobjects exact;7,853paired cap faces/605boundary edges exact;
13,158shared position comparisons exact;zero detected proper crossings. Minimum stored
areas1.10998e-9/3.64670e-10m². The finite screen excludes shared-vertex neighbours and
coplanar containment; it is not a global intersection proof. Source normal error<0.046°.

## Native verification and restoration

The corrected exporter bakes100× insideFBX without editing Blender mesh coordinates or
encoded normals. Native verification matches523,840selected faces/1,571,520corners to
saved source, max0.378524°. Imports are explicitly saved. Native CHECK passes48contacts
(maxerror0.001189cm),7route sweeps,822plants/roots,jetty and529homeactors/1,697homepackages.
No C++ or Blueprint changes were made.

The preview was unsaved. Exact world restoration and archival/removal of all6trial
packages succeeded; all2,778pre-existing Content packages are byte-exact. Blender10740
closed clean from canonicalc26; Unreal2572 exited normally. The close transport reported
ReadError during shutdown; the engine log and fresh empty owner/listener inventory prove
closure. Initial tool discovery was attempted before the listener was ready, then
retried successfully after readiness. No engine or operation remains active.

Canonicalmap,V35,c26,the seven unrelated edits and both launch selectors remain exact.
The prior strict package PASS stands because no runtime change was retained. Foreground
readiness is still unanswered; no package startup retry or launcher promotion occurred.

## Next action

Start from qualified Cage24 and reuse Cage25's exact inner-wall domain and cap guard.
Replace the long rails with shorter staggered outcrops and variable depth, thickness and
ends. Smooth abrupt profile transitions that create triangular underside teeth. Review
actual native close/join/wide views early, preserving roots, shoreline and routes. Do
not stack more long shelves onto Cage25 or restart a broad source-only control redesign.
Material/weathering variation follows the corrected form; moving/performance evidence,
played arrival/current startup and final user visual approval remain outstanding.

See manifest.json for exact source/image/raw hashes and restoration evidence. The raw
archive contains both serial controllers and all Cage25 native requests and receipts.
GAME-STATE owns the current queue. Full NI-AAA remains active.
