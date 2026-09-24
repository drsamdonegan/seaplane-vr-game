# Connected fracture group — 2026-09-17

REJECT Cage30 as an art replacement. The connected group makes larger box-like extrusions, triangular dark pockets and an oversized underside shadow in actual Unreal focus/detail/wide views. It is technically qualified diagnostic evidence, not a new visual baseline. Keep Cage29 as the local art base; retain the active-segment cutting method for the next construction. Production remains canonical V35/canopy26.

Continues verified checkpoint552a4f2b. The requested tree replacement remains complete:
589 original bulky plants replaced,233 improved plants retained,822 plants preserved.
The full NI-AAA goal remains active.

## Shape and construction

One connected group replaces the old ledge2 profile and extends across the faces above
and below it. Three overlapping asymmetric planar masses and a bounded oblique recess
break the continuous shelf profile. Other nearby outcrops and sector05 remain.
Only sector04 changes relative to the immediate parent29: all839 other objects and840
poses are exact. Relative to canonical canopy26,838 other objects remain unchanged.

Source30: `artifacts/islands/island_02/cliff-cage-v030/DriftwoodCove_CliffCage.blend`.
SHA256 `869dfcf3ed2c7a5ffbdb75cf4bac2b37c4ef3bd9b89db40080553cfd1b0354f7`.
Immediate parent29 SHA256 `8adc6fa0e3af5aeecf290cad8b2a5cdb540584055b980d7711534c762860d82b`.

Sector04 has189495 vertices/378472 triangles, +5195/+10390 from29. Sector05 stays
156433/312348. Maximum added displacement of original29 vertices is1.150230408m.
Minimum triangle areas remain7.09958e-10/3.64670e-10m2. Area guard1e-10m2 and source
normal guard0.1degree are unchanged; final maximum normal error0.070404degree.
The source saves and reopens with exact object signatures.

Affine cuts now follow bounded active face intersections, rather than continuing every
possible branch-pair plane across the entire patch. 78 inserted near-corner welds
stay within20um rendered/60um reference distance and the200-operation limit; no original
vertices are welded. Exact UVs are restored for4 original parent corners; inserted UVs
retain interpolation. Canonical-parent UV interpolation error is at most5.614e-6.

## Failed attempts retained

Attempt1 stopped at the bounded welding assertion before saving. Its failure record
does not distinguish operation count from final chained-weld distance; do not claim a
measured count. Its full-plane construction code is preserved as attempt1 files.

Attempt2 limits cuts to active intersection segments; geometry passes, but one inserted
triangle fails the normal guard at0.193244degree. Attempt3 isolates that face's normal
fan and explicitly sets its geometric normals; it does not improve the error and is
discarded. Attempt4 considers diagonal rotations within the same original parent and
nearly coplanar convex quad; none qualifies, and the same normal error remains.

Attempt5 moves the right mass's upper fracture boundary from21.00m to20.95m. This changes
the problematic intersection layout; the original normal construction now passes.
The diagonal checker applies zero rotations. The rejected normal isolation is absent
from the final source. No normal/area/weld preservation threshold was relaxed.
Construction arrays and their source/config/code hashes are cached as diagnostic
evidence, separate from the saved scene and exported sector arrays.

The first focused-ray pass encounters the opposite recess wall before two selected
surface centroids. Their contact segments are shortened from80cm to5cm total length;
the40cm/10cm/2.5cm half-length attempts and all first-hit triangles remain in the proof.
All26 focused hits are checked against all18 source meshes, alongside48 distributed
contacts. These short local contacts are not visibility or aircraft-clearance tests.

## Actual comparisons

Fresh native before images show canonical V35/canopy26. The immediate source parent is
Cage29; its separately labelled native focus/detail/wide views are the relevant local
art comparison. All native camera settings are retained exactly from29. Source clay
pairs share camera/light/render settings and temporarily hide foliage for geometry
review only. Source renders are not Unreal acceptance.

| Comparison | Images |
|---|---|
| Source29 to30 | [Before](before-source-detail.png), [after](after-source-detail.png) |
| Native focus | [Previous29](previous29-native-focus.png), [canonical before](before-native-focus.png), [after30](after-native-focus.png) |
| Native detail | [Previous29](previous29-native-detail.png), [canonical before](before-native-detail.png), [after30](after-native-detail.png) |
| Whole lagoon | [Previous29](previous29-native-wide.png), [canonical before](before-native-wide.png), [after30](after-native-wide.png) |
| Shared join | [Canonical before](before-native-join.png), [after30](after-native-join.png) |

## Verification and limits

All822 root supports,840 poses,shared7853 cap faces/605 boundary edges,both original
232-face external caps,shore heights,exterior geometry/UV/roles/shading and saved normals
pass. The finite intersection screen excludes adjacent/coplanar cases and tests0
nonadjacent pairs: it is not proof of global nonintersection. Thin triangles and high
pilot geometry cost remain; no final VR optimization claim.

Nonmutating FBX conversion preserves saved source bytes. Native coordinates match
exactly;561291 flat faces/1683873 corners match source normals, max0.383916degree
under the unchanged1degree native guard. 74 source/native contacts pass,
maximum error0.001701849cm. Seven route sweeps,822 plants/ground controls,
jetty static contacts,529 home actors and1697 home packages pass. These editor checks
do not demonstrate moving floating-jetty behavior, played arrival or headset performance.

The unsaved trial is restored exactly. Six native trial packages are archived and
removed; all2778 original Content packages remain exact. Final checkpoint preservation
checks cover the canonical map/V35/canopy26,seven unrelated files,both old launcher
selectors and empty engine/listener inventory. No package startup or launcher switch.

## Next action

Start from saved Cage29, not30. In the same bounded ledge2 area, replace the final wall surface with a few intersecting reference-led bedding planes rather than adding positive envelopes on top of the old etched field. Sample the parent boundary for an exact join, remove the old ledge2 and shallow stamped seams inside that local replacement, and use irregular broken ends with restrained recess depth. Use the active-segment cutter learned in30. Review the same native focus/detail/wide cameras early; reject extruded boxes, triangular black pockets or continuous slots. Preserve822 roots, caps, UV provenance, shore and navigation; do not roll30 across the lagoon or return to smoothing-only experiments. Optimize redundant interior triangles before wider rollout.

Whole-island appearance,water/shore/jetty/camp,integration,motion/performance,current
startup and user visual review remain open. Startup foreground readiness is unanswered.
