# Cage17 fitted rock cells — source study, rejected for native import

2026-09-17. NI-AAA / AAA-03 progress, not completion. Previous checkpoint1710fe76
preserved Cage13–16 controls. This checkpoint fits the corrected Cage16 control to
the full canonical V35/c26 island. It saves useful source and diagnoses remaining
folds. **Cage17 must not be exported or promoted.** No Unreal or runtime changes.
The approved replacement of all822 plants remains complete and preserved.

## Saved result and actual comparison

Source: `artifacts/islands/island_02/cliff-cage-v017/DriftwoodCove_CliffCage.blend`,
SHA256 `992f7b72449731453179fff860a1ed102de4f71b2547f276a7147c4a7e381102`.
Parent c26 SHA `6237d61d8cbe5f59bfa28ce8123664a39bc24e86b4dbf812ab35218fbe54159a`.
Cage16 control SHA `e16fa8bd1916e5348e59616ff67a1d7bd3621d4d91df03eae0b2d039ef082782`.
All840 objects saved/reopened;838 untouched object signatures,822 plants and840
poses exact. Only sectors04/05 change, to318242/306322 triangles.

All four1120x788 actual Blender clays were viewed: before/after detail and wide.
The after images replace the old jagged/melted relief with finite adjoining rock
masses and broken layered edges. They still look like stylized slabs. The wide
image shows a conspicuous rectangular patch with abrupt right/bottom transitions.
Neutral material, camera, light and exposure match; plants are hidden only in the
temporary reviews. Each review reopens the clean candidate. These are supporting
source images, not native or motion acceptance. Compact reference6 and Cage16
wide were also actually re-viewed.

## Source checks and rejection

| Check | Observed result |
|---|---|
| Coverage |111553/111585 vertex/face-centre/edge-midpoint samples; no missing active owner. Finite sampling only. |
| Solids | Both closed with positive volumes96897.35050/112797.00875m3; stored-area minima2.277735e-10/2.999954e-10m2 exceed unchanged1e-10 floor. |
| Shared join |7787 identical oppositely oriented cap faces,541 identical boundary edges; both external232-face caps exact. |
| Preservation | OriginalZ, original below3m, all822 roots/plants,840 poses and838 untouched objects pass. |
| Planes/shading |72405/70297 selected cage-contained faces checked; maximum distance1.46443e-5/7.71568e-6m. Selected shading-vs-geometric maxima0.03611/0.03612deg. All explicit normals max0.04077/0.04040deg. |
| Exterior/UV |35851/35559 untouched faces retain exact geometry/UV/roles/smoothing. Parent-interpolation UV residual maxima3.33786e-6/3.35773e-6, reported rather than asserted exact.507 combined faces below1e-7m2 remain above the area floor. |
| Intersections |04 has0 reported crossings.05 has700; independent double ray tests confirm all700.696 involve two surface triangles and4 involve the common cap. **FAIL.** |

Plane containment is positional, not a guarantee every tiny triangle follows its
control normal: maximum geometric-normal-vs-control outliers20.17/68.47deg remain
reported. The finite intersection screen excludes shared-vertex neighbors and
coplanar containment; it is not a global theorem. Confirmed crossing locations
span approximately X43.96–49.65,Y−216.19–−191.24,Z4.43–34.62m.

No FBX export, contact-ray export, native import, route, motion or cost acceptance
was run for this rejected study. The export helper's existing geometry guard would
reject it. The production map and package inputs are unchanged.

## Failure history and repairs

Exact failed code/config/reports are retained in `attempt-1` through `attempt-8`.
Root `author-failure.json` is historical attempt8; successful author9/manifest and
`candidate-status.json` state the final outcome. Do not interpret an old error as
a still-running author job.

| Attempt | Outcome / next repair |
|---|---|
|1|35 retained-parent winding failures, area0; adaptive subdivision plus exact clipping creates excess intersections. |
|2|Deferring fully weighted triangles to exact clipping reduces failures to4. Fade/perimeter refinement stays active. |
|3|Float64 reference interpolation fixes retained winding in both sectors; rendered positions remain float32. Final area guard fails. |
|4|Prioritize truly invalid-area faces within unchanged200-collapse cap; protected microscopic UV seam intersections still fail. |
|5|Snap coincident source-corner/same-edge intersections BEFORE UV subdivision (10µm reference/20µm evaluated render), preserving original vertices and recomputing barycentrics. Stored areas pass, global BMesh area reports0 on one face. |
|6|Independent identical-triangle local-origin test proves BMesh area precision loss. Final area uses serialized edge differences at the SAME1e-10 threshold. One shading-normal guard now fails. |
|7|Diagnostic:04 face170954 has one0.410975deg corner error, incorrect automatic[0,1,0] normal. The short edge is a protected UV seam. |
|8|Flip an internal SAME-PARENT diagonal without changing any vertex/UV value/seam.04 passes,05 has one0.106394deg corner failure. |
|9|Second guarded same-parent internal diagonal repair. Both explicit-normal checks pass, full source saves/reopens. Subsequent finite intersection screen rejects the fitted result. |

The two diagonal repairs retain all vertices, winding, original parents, UV values,
UV seam set and manifold topology. Worst triangle shape quality improves by>2x;
quad plane residuals remain<2e-5m. Rejected seam/different-parent/reference-degenerate
flip options are recorded, not applied. No area, normal, closure, UV, displacement
or200-collapse acceptance limit was increased.

Author6 onward reused exact author5 subdivision/intersection arrays. The cache
proof binds source, config, control and preprocessing helpers plus both cache
SHA256s; originals, caps and coarse positions are rechecked. Conditioning, closure,
all final checks, saving and reopening still execute. Changed preprocessor/config
inputs require fresh subdivision; do not carry these caches into a new trial.

## Read-only transition experiments

`blend-diagnostic.json` screens sector05 without caps using ratios of the saved
displacement field. The baseline is byte-exact at all vertices. Surface crossing
counts for(boundary fade width, lower fade end) are:
`(1.3,7):696; (2.5,7):159; (4,7):60; (6,7):75; (4,9):52; (6,9):50; (8,9):39`.
Even the best sample still fails. This is a direction for repair, not a qualified
source: new refinement, evaluator behavior and shared closure still require checks.

The first uncalibrated re-evaluation had a0.439968m baseline mismatch and is retained
as `blend-diagnostic-uncalibrated.json`; do not use it as a matched comparison.
Its MCP return also used a list where the API required a dict. The function had
completed; the return schema was fixed and the calibrated screen ran successfully.

## Resume

Keep the production map/c26 and approved trees. Use a fresh version for a transition
repair; inspect before any editor mutation. Account for displacement derivatives
through the side and lower fades and rebuild the common cap from that result.
Do not merely increase fade width or exclude the detected crossings. Begin with
the diagnosed boundary/low-fade groups, establish a nonfolding map, then rebuild
and run all source checks plus matched clays. Remove the rectangular perimeter
and reduce slab regularity. A qualified source may then receive a matched Unreal
lit/plain comparison; preserve production until evidence supports retention.

Blender19152 reopened clean canonicalc26 and closed normally through MCP. Final
process/listener inventory is empty. Controller receipts are in `raw.zip`; its
manifest binds every member, source file and four actually viewed images. No live
job remains. Seven unrelated edits and both old launcher selectors are byte-exact.
Prior strict current-package PASS stands; no changed runtime inputs justified a
repeat. Foreground boot readiness remains unanswered; automatic goal continuation
does not supply it. AAA-03 and the full NI-AAA goal remain active.
