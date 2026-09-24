# Broken bedding: mesh sampling review — 2026-09-17

Reject33 existing-topology bedding implementation in actual Unreal. The narrower layers and irregular blend avoid32 broad rectangular panels, but inherited triangles produce saw-tooth edges and dark slits. Source and native geometric normals/import are faithful; this is a surface sampling/design issue. Keep29 as source work base and canonical V35/canopy26 as production. Preserve33 field only as a controlled diagnostic target, not approved art.

Continues verified dfc1980d. Tree replacement remains complete:589 bulky originals
replaced,233 improved retained,822 plants exact. The full NI-AAA goal remains active.

## Source change

Source33 starts from29, not rejected31/32. Eleven shallow, unequal, staggered bed
fragments replace the old ledge/seams within a bounded area (local Y168.8..179.2m,
Z13.5..21.3m). A quintic fade follows an irregular boundary. This trial evaluates
the continuous field on existing triangles instead of adding further cut faces.
The31 active-segment cutter is retained historically; it was not run on33.

Saved/reopened source: `artifacts/islands/island_02/cliff-cage-v033/DriftwoodCove_CliffCage.blend`.
SHA256 `0e577d885e663c5d6c3a270405b5bf720d727fae7a16b078301a4936a8b17420`; parent29 SHA256 `8adc6fa0e3af5aeecf290cad8b2a5cdb540584055b980d7711534c762860d82b`.
Sector04 stays184300 vertices/368082 triangles;05 stays156433/312348.
19,796 vertices change X only; max additional displacement1.073189m. Zero added
vertices/triangles, no welds or precision nudges. All topology, UVs, parent-face and
stable-chart provenance remain exact29. Protected28 ledge, outside-patch positions,
839 other objects and840 poses remain exact. All822 plants/caps/shore/arch preserved.

Source normals max0.070403degree pass unchanged0.1degree guard. Minimum areas
7.099583e-10/3.646700e-10m2. Both232-face external caps and shared7853 faces/605 edges
remain exact. Finite crossing screen has0 nonadjacent candidates; adjacent/coplanar
cases are excluded, so this is not a global self-intersection proof.
Float32-centimetre preflight passes without any correction, minima
3.984271e-6/2.503395e-6cm2. Export preserves the saved source and corner normals.

## Diagnosed sampling problem

The actual source clay shows saw-tooth edges. A read-only comparison of the intended
continuous tangent against actual flat triangles covers22,700 changed full-weight
core faces: median0.819degree,95th percentile20.949degree;628 faces exceed30degrees,
representing9.036% of the tested core surface area. Projected triangle aspect peaks
at24,375.5. Longest projected edge reaches0.397m. Centroid interpolation errors are
median0.249mm,95th percentile15.190mm and maximum123.722mm over affected triangles.
These measure how the mesh approximates the curved target, not incorrectly encoded
normals. The imported geometric normals themselves are correct. Source33 therefore
provides a controlled field for the next triangulation experiment, not approved art.

## Native verification and visual evidence

Both sections have exact triangle/position correspondence. 552223
flat faces /1656669 corners match native normals,
max0.383916degree under1degree.
128 contacts (48distributed+80focused), max error
0.001701849cm; focused contacts verify first hits
against18source meshes. Seven routes,822 plants/ground controls, jetty static contacts,
529home actors/1697home packages pass. These are editor checks, not a played arrival,
moving jetty, runtime water validity, headset or performance acceptance.

Fourteen actual images were reviewed, plus archived compact-reference6.
Fresh native before images show canonical V35/canopy26;29 is the separate art base.
All native cameras match the previous comparison exactly. Focus and detail confirm
dark slits with triangular teeth. Lagoon-wide still shows additional parallel marks.
No obvious open shared-join gap appears; large smooth fields/etched seams remain.

| View | Images |
|---|---|
| Source clay | [Before29](before-source-detail.png), [after33](after-source-detail.png) |
| Focus | [Previous29](previous29-native-focus.png), [rejected32](previous32-native-focus.png), [canonical](before-native-focus.png), [after33](after-native-focus.png) |
| Detail | [Previous29](previous29-native-detail.png), [canonical](before-native-detail.png), [after33](after-native-detail.png) |
| Whole lagoon | [Previous29](previous29-native-wide.png), [canonical](before-native-wide.png), [after33](after-native-wide.png) |
| Shared join | [Canonical](before-native-join.png), [after33](after-native-join.png) |

## Restoration and continuation

Native scene restored exactly; six trial packages archived/hash-verified, external
referencers absent, then removed. All2778 original Content packages exact. Blender5900
closed from canonical26; Unreal12644 exited; no owner/listener remains. Canonical
map/V35/canopy26, seven unrelated edits and both old launcher selectors stay exact.
No C++ or Blueprint changes. Prior strict package PASS stands. Startup foreground
readiness remains unanswered; no retry or launcher switch occurred.

Create34 from29, keeping the same bounded patch and holding33 continuous target field initially fixed. Rebuild or condition the local triangle layout to sample narrow beds without the inherited long skinny cut faces; reduce redundant interior geometry, preserve exact boundary, closure, UV provenance and other poses. Use parent-face/stable-chart provenance to reconstruct affected interior patches rather than piling more cuts onto already thin triangles.33 diagnostic:22,700 full-weight core faces;628 exceed30degrees from analytic tangent, representing9.0357percent core area; projected aspect max24,375.5; centroid field error max12.372cm,p951.519cm. Measure the same errors after conditioning and inspect matched clay/native views; do not solve this by relaxing geometric-normal gates or smoothing away actual errors. If cleanly sampled layers still look like repetitive slits, change the field after that isolated comparison. Keep exact float32-centimetre preflight and native correspondence checks. Protect822plants,shore,arch,home,jetty and flight/taxi envelopes. Broader environment, motion/performance and verified startup remain open; do not retry startup without outstanding foreground readiness.
