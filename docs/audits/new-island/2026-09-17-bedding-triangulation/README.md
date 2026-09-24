# Fixed-field bedding triangulation — 2026-09-17

Retain34 as a bounded source WORKING revision for improved mesh sampling, not approved final limestone or production retention. Actual Unreal views confirm most33 saw-tooth edges are removed. The unchanged field still makes smooth repetitive slots; reject that layer design for final art. Continue from34 to revise the field without redoing the accepted tree replacement. Canonical V35/canopy26 remains the production scene.

Continues verified 52dea2e7. The tree replacement remains complete: 589 bulky originals
replaced, 233 improved trees retained, all 822 plants exact. Full NI-AAA remains active.

## Controlled source change

Saved/reopened source34: `artifacts/islands/island_02/cliff-cage-v034/DriftwoodCove_CliffCage.blend`.
SHA256 `fc9642ccbf72e3490e0907a6a15caba73f72f990fa4fddb322455c0b049a9960`.
Immediate art/asset parent29: `8adc6fa0e3af5aeecf290cad8b2a5cdb540584055b980d7711534c762860d82b`.
The continuous surface field is byte-identical to33 (SHA256
`8811504f8fa6ac99f962bf23286f372f3500f021142bf2a1c4b12bced9bff07d`).
All 184,300 original04 vertex positions are exactly33. The comparison therefore
isolates how triangles approximate the same target, without changing layer shapes.

Rebuild 2,001 eligible parent-face patches, preserving their exact boundary loops,
UV/provenance and material/smoothing roles. Skip31 mixed or unsuitable patches.
Remove redundant interior cut vertices from faces, keeping them as unused source
bookkeeping, then subdivide shared edges only where both adjacent patches participate.
New vertices sample the same33 field; protected boundaries/caps are not subdivided.
Float32 rounding permits a bounded20-micrometre nearest-edge query only for parent29
backing interpolation:165 clamps, maximum14.307 micrometres. Actual savedYZ are used
to evaluate the final field. No old position is nudged.

Sector04 now has213,292 vertices /421,474 triangles: +28,992 /+53,392 versus33.
Sector05 remains exactly29/33 at156,433 /312,348. There are2,553 unused04 bookkeeping
vertices and257 unused05 vertices. Geometry checks compare actual referenced surface
positions; a diagnostic confirms zero conflicting pairs where both vertices are used.
All333,084 faces outside rebuilt parent patches retain oriented triangles, UVs and
roles exactly. Protected28 ledge,839 other objects/840 poses exact29;838 objects exact
canonical26. All822 plants, arch and shore are preserved.

Five refinement rounds were completed (6,431;7,907;7,424;4,804;2,426 new vertices).
The next1,866 would exceed the30,000-vertex cap, so refinement STOPPED, not converged.
The higher triangle cost is not a performance-approved solution.

## Measured sampling improvement and remaining errors

| Measurement | Before33 | After34 |
|---|---:|---:|
| Core faces tested | 22,700 | 64,942 |
| Tangent angle95th percentile | 20.949 degrees | 8.541 degrees |
| Core area over30 degrees | 9.036% | 3.962% |
| Projected aspect95th percentile | 83.608 | 38.727 |
| Active centroid error95th percentile | 15.257 mm | 1.716 mm |
| Active centroid maximum error | 123.722 mm | 115.527 mm |
| Maximum tangent angle | 110.874 degrees | 137.547 degrees |

This is a substantial improvement in the bulk of the sampled surface, with unresolved
extremes and a worse maximum tangent angle. Median angle and centroid error also rise;
changed triangle counts/distributions matter. These are approximation metrics, not
incorrectly encoded saved or imported normals. Do not call the target fully resolved.

Saved-source residual localization shows110 unrebuilt faces contribute1.0290 m2 of
the over30-degree area;874 refined faces contribute0.5674 m2. The worst115.527 mm
centroid error is in an unrebuilt parent11184 nearY171.758/Z16.252 m. The worst angle
is refined face17071 in parent10732 nearY171.635/Z17.885 m, with one new corner.
This identifies distinct remaining issues rather than treating more global refinement
as a solution. The complete ranked locations are inresidual-diagnostic.json.

Source normal maximum0.070403 degrees passes the unchanged0.1 degree guard. Two freshly
diagnosed cyclic corner-order changes fix numerical normal failures without moving
positions or changing winding/connectivity; UV corner orders rotate with them.
Minimum04/05 areas4.215662e-10 /3.646700e-10 m2. Shared7,853 cap faces/605 edges and
both232-face external caps pass. No nonmanifold or winding edges. Finite intersection
screen tests0 nonadjacent pairs; adjacent/coplanar cases excluded, so it does not prove
global absence of self-intersection. Float32-centimetre preflight has no collapsed faces;
minimum areas1.526624e-6 /2.503395e-6 cm2.

## Native and visual review

Both native meshes have exact triangle/position correspondence. 593,049 flat faces / 1,779,147 corners; maximum normal error 0.383916 degrees under the unchanged 1 degree guard. 127 contacts (47 distributed + 80 focused), maximum error 0.0017954711 cm.
Seven route probes,822 plants/ground controls, jetty static contacts and home preservation
(529 actors /1,697 packages) pass. No played arrival, moving jetty, headset or performance
approval is claimed. The trial used the same native cameras as29 and33.
Unreal logs also warn that navigation exports these high-triangle collision meshes;
the trial does not qualify their navigation/collision cost for production.

Thirteen actual comparisons (2 matched clays,8 fresh native views,3 previous33 native views) plus compact-reference6. Focus/detail confirm cleaner edges, but smooth regular dark slots and isolated sharp remnants remain. Parallel bands read at lagoon distance. No obvious shared-join gap; surrounding broad planar fields/etched seams are unfinished.

| Comparison | Evidence |
|---|---|
| Source clay | [Before33](before-source-detail.png), [after34](after-source-detail.png) |
| Focus | [Previous33](previous33-native-focus.png), [canonical](before-native-focus.png), [after34](after-native-focus.png) |
| Detail | [Previous33](previous33-native-detail.png), [canonical](before-native-detail.png), [after34](after-native-detail.png) |
| Lagoon | [Previous33](previous33-native-wide.png), [canonical](before-native-wide.png), [after34](after-native-wide.png) |
| Shared join | [Canonical](before-native-join.png), [after34](after-native-join.png) |

The source comparison is33 versus34; fresh native before captures are canonical
V35/canopy26, with previous33 captures provided for the actual triangulation comparison.
Archived compact-reference6 was also actually inspected.

## Attempts and preservation

The diagonal-only CDT probe was insufficient. Initial adaptive attempts stopped on a
mixed-role patch, float32 point/backing lookup and the refinement budget. These failed
read-only attempts and code are retained inraw.zip. The final build skips mixed groups,
uses the bounded backing query, and explicitly reports the budget stop. Initial author
failed two numerical corner normals; source was reopened and repaired using a fresh
cyclic-order probe. Initial geometry check compared unused bookkeeping duplicates;
its diagnostic proved no used/used conflict and the check now scopes to surface vertices.
Source/normal/area thresholds were not relaxed.

The preview world is restored exactly. Six trial packages were archived/hash-verified,
checked for external referencers, and removed. All2,778 original Content packages exact.
Blender12496 closed from canonical26; Unreal22016 exited normally. Final process/listener
inventory is empty. Canonical map/V35/canopy26, seven unrelated edits and both old launcher
selectors stay exact. No C++ or Blueprint changes. Prior strict package PASS stands;
the outstanding foreground-readiness answer is still absent, so no boot retry or
launcher selection occurred. Bulk files are stored onD-backed workspace junctions.

## Next action

Create35 from saved34 as the working source, preserving29 as rollback. Replace the smooth repeated bump/slot field in the same bounded Y168.8..179.2,Z13.5..21.3m patch with a connected stepped limestone profile: unequal broad fractured faces, short asymmetric recesses, chipped ledge ends and restrained nonperiodic variation. Keep the current triangulation initially to isolate shape; do not add another global refinement round or repeat completed tree work. Inspect clay and actual Unreal focus/detail/wide before expanding the treatment. Residual-diagnostic.json identifies remaining sampling trouble (unrebuilt parent11184 has115.5mm centroid error; refined parent10732 has137.5degree tangent error). Address any visible remnants locally while preserving materials/UV provenance and boundary/caps; do not claim convergence or lower guards. The +53392triangle cost still needs reduction or measured performance justification before production. Preserve822plants,home,arch,shore,jetty and flight/taxi envelopes. Broader island art, water, beach/jetty/light, motion/performance and final user review remain open. Foreground startup readiness is unanswered; no blind boot retry or selector change.
