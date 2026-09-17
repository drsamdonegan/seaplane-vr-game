# Limestone ledge retopology — 2026-09-17

Retain37 as a WORKING lower-triangle topology base only. The actual Unreal images confirm
removal of most sawtooth ledge edges, but long straight slots, smooth slab-like bands and the
abrupt neighbouring-wall transition remain unacceptable as final limestone. No production or
final art approval.

Continues verified602e6776. Tree replacement COMPLETE:589 originals replaced,
233 improved retained,822 plants exact. Full NI-AAA remains active.

## Source and UV policy

Source37 SHA256: `c3dc8070a69801d15d0cccc4aeec1615f252ee4a5fac3a2373c23ad0699b8653`.
Parent36 SHA256: `a4a9be4eeda51ab397f17693f024093177eb62c0913e82744611aa654a87cb23`.

Source37 replaces the inherited cut/sliver topology inside a connected Sector04 inner-wall
patch. A constrained triangulation follows dipping bedding knots and keeps the exact 1,167-edge
boundary. It replaces 326,323 faces with 10,913 faces, reducing Sector04 from 421,474 to 106,064
triangles. All 213,292 pre-existing vertex positions and 95,151 outside faces remain exact36;
4,874 new vertices bring the stored count to 218,166. Maximum additional displacement against
the sampled36 surface is 0.613057 m. The 165,132 unreferenced Sector04 vertices remain source
bookkeeping, not rendered triangles. Sector05 stays byte-exact36 at 156,433 vertices /312,348
triangles. No performance approval is inferred from the triangle reduction.

The clean patch retains the36 cubic macro fit. Bedding knot heights and offsets now interpolate
between profile columns before the vertical field evaluation, with dipping beds, unequal lateral
extents and a 1.1 m blend to the old boundary. All mesh edge incidences are two, winding checks
pass, and source volume is positive. New faces cross old parent boundaries: each new vertex
retains its source36 face and barycentric provenance, while new face parent IDs identify their
centroid sample only. Do not claim one canonical parent triangle per rebuilt face.

The first proposal failed its one-UV-per-vertex assumption before authoring. A separate survey
found 28,073 vertices with UV spread above0.01, including123 on the boundary; maximum
spread31.396533 UV units. Source37 deliberately uses continuous Y/Z coordinates at8 m per tile
on rebuilt faces only, close to the measured median old density0.127114 UV units/m. All95,151
outside face UVs remain exact36. The historical single-parent UV check excludes precisely the
rebuilt faces; an independent local-delta check verifies the new projection with zero error and
validates new-vertex provenance. This does not claim UV continuity across old chart boundaries.

All839 other objects and840 poses remain exact36; all822 plants and roots pass. Shared
closure7,853 faces /605 edges and both232-face original end caps stay exact. Minimum source
areas04/05 are1.1805003e-9 /3.6466995e-10 m2; centimetre-float32 minimum areas are1.1539465e-5
/2.5033951e-6 cm2, with no collapsed triangles. Source flat-normal error04 is0.037077 degrees
under the unchanged0.1 degree guard, with no numeric conditioning needed. The finite
intersection screen excludes adjacent/coplanar pairs and tests no nonadjacent pairs here; it is
not a global nonintersection proof.

## Actual native evidence

Native triangle/position correspondence is exact. 301,606 flat faces / 904,818 corners pass,
maximum normal error 0.388101 degrees under the unchanged 1 degree guard. All 112 contacts pass
(48 distributed + 64 focused + 0 retained obstructions), maximum error 0.0017018493 cm.

Seven route probes,822 plant ground controls,16 jetty STATIC contacts and home preservation(529
actors /1,697 packages) pass. These editor queries do not establish played arrival, moving
jetty, runtime water, headset performance or final visual quality.

Thirteen actual images reviewed, plus compact-reference6. The rebuilt surface materially reduces
triangulation teeth at close range. It also makes the unresolved overly straight, continuous
ledges clearer. Focus/detail show long black slits and broad smooth faces; the wide view retains
visible horizontal stripes. Join view shows a pronounced vertical change to the old etched
surface. These defects require geological form and transition work; they are not solved by a
successful import or lower triangle count.

Thirteen images actually viewed, plus compact-reference6. Source clays compare36 to37.
Fresh native before images show canonicalV35/canopy26; previous36 images provide
the immediate working-base comparison at identical cameras.

| View | Evidence |
|---|---|
| Source | [Before36](before-source-detail.png), [after37](after-source-detail.png) |
| Focus | [Previous36](previous36-native-focus.png), [canonical](before-native-focus.png), [after37](after-native-focus.png) |
| Detail | [Previous36](previous36-native-detail.png), [canonical](before-native-detail.png), [after37](after-native-detail.png) |
| Lagoon | [Previous36](previous36-native-wide.png), [canonical](before-native-wide.png), [after37](after-native-wide.png) |
| Join | [Canonical](before-native-join.png), [after37](after-native-join.png) |

## Restoration and next action

Production restored exactly; six trial packages archived, hash-verified, checked for external
referencers and removed. All2,778 prior packages are exact. Blender15228 closed from
canonical26; Unreal20220 exited normally; final owners/listeners empty. Canonical
map/V35/canopy26, seven unrelated edits and both old selectors remain exact. No C++ or Blueprint
changes. Strict package PASS stands, but foreground-startup readiness remains unanswered; no
blind boot retry or selector switch. Full NI-AAA remains active.

Create38 from saved37 as a clean mesh working base, keeping36 as visual rollback. Work only the
rebuilt Sector04 interior first: vary bed thickness and ledge projection, interrupt the long
shadow slots with staggered shorter terminations, and add a small number of angular
fracture/chipped-edge groups that follow the bedding. Use the existing aligned topology where it
supports the form; do not restart global refinement, additive boxes or fine noise over the same
continuous slots. Inspect the current native material mapping before changing texture
coordinates again. Address the visible transition to the neighbouring etched surface through
coherent local shapes and material continuity while keeping the exact protected interface.
Preserve boundary/caps/shore, all822 plants, routes and canonical production. Judge matched
native focus/detail/wide/join before further rollout. Continue remaining cliffs, water/shore,
beach/jetty, lighting, motion/performance and verified playable delivery afterward. Outstanding
foreground-startup readiness is unanswered: no blind boot retry.
