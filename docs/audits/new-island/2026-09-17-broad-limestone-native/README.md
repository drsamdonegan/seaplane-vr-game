# Source59 Unreal review: selected working version, AAA art still incomplete

Continues verified `559dd22ec5eb63bec20e04aecd8d9dcead267115` and the
[source59 studies](../2026-09-17-broad-limestone-source/README.md). Native26 imported
and previewed the two source59 cliff sections, checked their actual geometry and
contacts, captured five matched views, and restored the canonical world. Source59
is selected as the next art working version. Canonical production remains V35/C26.
The tree replacement remains complete:589 original bulky plants replaced,233
improved plants retained,822 total preserved.

## Visual findings

All ten fresh native images, three prior57 images and compact-arch reference6
were actually inspected. Fresh before views are canonical V35/C26, not57.
The five before/after camera positions and targets match. Four also match prior57
camera definitions; right-transition is new. FOV was not independently measured.

| View | Canonical before | Source59 preview | Prior57 |
|---|---|---|---|
| Wall context | [Before](before-context-native.png) | [After](after-context-native.png) | [Prior](prior57-context-native.png) |
| Cliff foot | [Before](before-foot-native.png) | [After](after-foot-native.png) | [Prior](prior57-foot-native.png) |
| Whole lagoon | [Before](before-wide-native.png) | [After](after-wide-native.png) | [Prior](prior57-wide-native.png) |
| Right transition | [Before](before-right-native.png) | [After](after-right-native.png) | No prior capture |
| Relief detail | [Before](before-detail-native.png) | [After](after-detail-native.png) | Not included in this review |

The edited middle and upper beds are more irregular, with shorter recesses and
less prominent long straight grooves than57. This is a useful local improvement.
Its effect is modest in the whole-lagoon view, and only the two edited sections
have changed. The overall environment remains substantially short of the references.

The preserved lower8m still shows flat triangular/trapezoidal facets and slit-like
grooves. The8..13m blend reads as a pronounced shelf in the foot view. The adjoining
right cliff remains coarse, while unworked upper/left panels look soft. Repeated
scan motifs, inherited straight fractures, waterline streaks and the unfinished
beach remain open defects. No final user visual approval is inferred.

## Verified native results

- Source59 blend SHA `eb6f0024130da0eb5326f9ad65365e8770a1aabdc308fd5462b406bf40b81965`
  and parent57 SHA `9c5be963590b3e14ea8b8943a01066e7a68c67cc16fb7b919de22aa0b32b4016`
  remain exact. Historical source-only status files are retained;
  `cliff-cage-v059/native-decision.json` owns the current selection.
- All801,186 imported triangles and vertex coordinates match the source exactly.
  All980 shared edges match, with a closed, consistently wound paired exterior.
- All673,502 declared smooth faces /2,020,506 corners pass normal correspondence.
  Maximum errors are0.378719917 and0.382227230 degrees, below the existing1-degree gate.
- All450 native first-hit probes pass, maximum point error0.001067396cm. Coverage:
  318 distributed/focused,24 broad-wall,24 waterline,24 lower-wall,12 right-transition
  and48 actual-seam probes. The queries and2cm threshold were not changed.
- All822 plant ground controls pass. Seven static landing/taxi/arch/turning sweeps
  remain clear;16 static jetty contacts pass. The home529 actors/1697 packages and
  destination41 actors are preserved.

These are editor/static checks. `water_valid=false` in the editor jetty proof is
not moving-water or floating-jetty evidence. No played arrival, moving performance,
VR performance, new package boot or headset result is claimed. Triangle count is
unchanged from57; performance remains unmeasured. No C++ or Blueprint changed.

## Initial contact failure and independent diagnosis

CHECK1 stopped because `SM_Island02_Sector_04-role0-1` hit sector03 instead of04,
with0.000938131cm point error. A complete read-only diagnosis recorded all450
contacts. Its only other actor discrepancy was the already-proved exact05/06 cap
tie; that diagnostic intentionally does not apply the tie allowance.

Independent float64 segment intersection against all18 source arrays found04 first,
then03 only0.000336882cm behind it. These are different triangulations of an external
boundary, not identical triangles. The exact-coincident-triangle exception was
therefore not extended to this query.

A separate source calculation applied the documented FBX conversion to float32
centimetre vertices and repeated intersections against all18 arrays. This predicts
a unique03 first hit,0.000041455cm before04. CHECK-precision-2 then independently
found both predicted triangles, with their exact centimetre coordinates, in the
actual imported native meshes. It accepts only the predicted03 owner for this
unchanged probe. All18 source-array hashes, the original source-ray hash, metre
proof and precision-proof hash are checked. No native hit position was used to
author a replacement expected point.

There remain449 unique native owners and one independently proved exact05/06 tie.
The original rays/export manifest, failed CHECK, complete diagnosis, metre/precision
proof scripts/results and successful CHECK are retained. The correction concerns
the expected imported representation; neither geometry nor the position gate changed.

## Restoration and next action

RESTORE verified the full canonical world. Six trial packages were hash-archived
under59/native-packages, checked for outside references, and removed through Unreal.
All2778 pre-existing packages remain exact. Unreal8416 exited normally; the log
contains `LogExit: Exiting.` and final process/listener inspection is empty.
The close client reported ReadError as its server exited and was not retried.
Blender was not opened in this native session.

Canonical map/V35/C26, both launcher selectors and the seven unrelated tracked
edits remain exact. The prior package foreground-readiness question is still
unanswered, so no boot retry or launcher switch occurred.

Next: fresh source40, candidate60 from59. Address the visibly faceted lower8m and
pronounced8..13m shelf with connected overlapping limestone planes that continue
into the middle wall. Inspect full context/foot/right views early against reference6.
Preserve actual external supports, paired topology,822 roots and gameplay envelopes;
do not repeat the rejected broad smoothing or crossing-prone lower displacement.
Use fresh native27 for the selected revision, without requalifying unchanged59.
The broader cliff/shore/water/beach/jetty/light/motion/performance/package work remains.

`manifest.json` records the source/helpers, thirteen viewed native images, reference,
native proof/restoration and protected hashes. `raw.zip` preserves native26 and all
native59 operation evidence, including failed checks and the close transport error.
The checkpoint is verified against the Git index/commit and referenced LFS objects.
