# Connected stepped limestone — 2026-09-17

Retain35 as the next source WORKING revision. Actual Unreal focus/detail show broader rock faces
and fewer thin ribs, a useful local improvement toward the limestone references without more
polygons. Heavy ledge shadow bands, jagged lip fragments and an isolated patch appearance
remain; this is not final art or production approval. Continue from35 to integrate neighbouring
wall structure. Canonical V35/canopy26 remains the production scene.

Continues verified70f9390. Tree replacement is complete:589 bulky originals replaced,
233 improved retained,822 plants exact. Full NI-AAA remains active.

## Source and conditioning

Saved/reopened source35 SHA256: `9b114bdc9e475f873e9c1dcb03a33a0fad7939b5365660a79c4e8633a429e1d5`.
Immediate source34 SHA256: `fc9642ccbf72e3490e0907a6a15caba73f72f990fa4fddb322455c0b049a9960`.

Source35 replaces34 smooth repeated ribs with a connected stepped profile. Eight irregularly
varied columns each contain17 height/depth controls, with broad faces between unequal short
transitions. The irregular quintic patch boundary is identical to34. Only local Y168.8–179.2 /
Z13.5–21.3 m changes; 48,726 vertices move along X, maximum0.468613 m. Sector04 remains213,292
vertices /421,474 triangles;05 remains exactly34 at156,433 /312,348. No new geometry. The
previous34 triangle cost remains unqualified for performance.

Initial source save failed two tiny flat-face normal checks (maximum0.226337 degrees).
Cyclic-order tests resolved one; neither automatic-zero normals nor local sharp-edge bases fixed
the other. All probes were read-only and reopened34. A fresh float32 probe identified one X step
on vertex52817:46.69251251220703 to46.692508697509766 m (3.814697 micrometres). Face162788 and
its UV corners use cyclic rotation1. No face connectivity/winding or sharp flags change. The
complete saved mesh then passes the unchanged0.1 degree guard, maximum0.070403 degrees. No
threshold was relaxed.

All oriented topology, UVs, roles and other provenance arrays remain exact34. Y/Z and positions
outside the patch are exact. Shared7,853 cap faces/605 edges and both232-face exterior caps
pass. Sector05 arrays are byte-identical to34. All839 other objects and840 poses are exact to34,
all822 plants retained;838 other objects exact canonical26. Minimum source
areas04/05:4.691159e-10 /3.646700e-10 m2. Centimetre-float32 minimum areas:1.018525e-6
/2.503395e-6 cm2, no collapsed or repeated-corner triangles. The finite intersection screen has0
nonadjacent pairs and excludes adjacent/coplanar cases; it does not establish global absence of
self-intersection.

## Native verification and actual visual review

Native triangle/position correspondence is exact. 593,049 flat faces / 1,779,147 corners pass,
with maximum normal error 0.383916 degrees under the unchanged 1 degree guard. All 128 contacts
pass (47 distributed + 80 focused + 1 obstruction), maximum error 0.0017018493 cm.

Seven route probes (including arch passage/return and lagoon turning),822 plant ground
controls,16 jetty STATIC contacts and home preservation (529 actors /1,697 packages) pass.
These editor probes do not prove a played arrival, moving jetty, runtime water, headset
or performance quality. Unreal still warns about high-triangle navigation geometry.

Focused plane33's short normal segment hits neighbouring triangle20792 about5.43 mm
before the intended triangle20791. An X-directed query reaches the selected point;
the original obstructing first hit is preserved as an additional native query. Both
must match source. This changes the diagnostic direction and retains the obstruction;
it does not repair geometry or establish global absence of self-intersection.

Thirteen actual comparisons (2 clays,8 fresh native views,3 prior34 views), plus
compact-reference6.35 replaces the comb-like ribs with broader faces and fewer stronger ledges.
It is closer in local structure, but still forms an isolated treated patch against smooth walls
and etched seams. Jagged lip remnants remain. No obvious shared-join gap; broader island,
water/shore and lighting are unfinished.

Thirteen images were actually inspected, plus compact-reference6. Source comparison
is34 versus35; fresh native before captures show canonical V35/canopy26. The separately
provided previous34 views establish the actual field-shape comparison. Cameras match.

| View | Evidence |
|---|---|
| Source clay | [Before34](before-source-detail.png), [after35](after-source-detail.png) |
| Focus | [Previous34](previous34-native-focus.png), [canonical](before-native-focus.png), [after35](after-native-focus.png) |
| Detail | [Previous34](previous34-native-detail.png), [canonical](before-native-detail.png), [after35](after-native-detail.png) |
| Lagoon | [Previous34](previous34-native-wide.png), [canonical](before-native-wide.png), [after35](after-native-wide.png) |
| Shared join | [Canonical](before-native-join.png), [after35](after-native-join.png) |

## Restoration and continuation

The preview world was restored exactly. Six trial packages were archived, hash-verified, checked
for external referencers and removed; all2,778 original Content packages exact. Blender19236
closed from canonical26. Unreal6120 exited normally; final owners/listeners empty. Seven
unrelated edits, canonical map/V35/canopy26 and both old launcher selectors remain exact. No C++
or Blueprint changes. Prior strict package PASS stands. Foreground startup readiness is
unanswered; no blind boot retry or selector change. Bulk files remain on D-backed workspace
junctions. Full NI-AAA remains active.

Create36 from35 and broaden the useful connected stepped-face treatment into the neighbouring
inner Sector04 wall, so it reads as one geological surface instead of a small inserted patch.
Survey saved canonical/stable-chart coordinates first and fit the underlying curved wall shape;
do not extend the small35 planar fit blindly. Replace surrounding etched seam/slot geometry
within the new bounded region, blend into the retained35 form, vary ledge lengths and faces, and
add a few short oblique breaks where they improve the large structure. Preserve caps,
shoreline,822 plants, home, arch and jetty/flight/taxi envelopes; keep the existing mesh
initially and avoid another global refinement round. Judge matched focus/detail and whole-lagoon
Unreal views before adding fine detail. Address visible jagged remnants locally and keep source
normal/area and native correspondence guards. The inherited34 triangle cost remains unqualified
and needs reduction or performance evidence before production. Broader cliff art, water,
beach/jetty, light, motion/performance, verified startup and user review remain open. Do not
repeat completed tree replacement or retry startup without the outstanding foreground-readiness
answer.
