# Varied ridge-aligned outcrop group — 2026-09-17

Retain Cage29 as a local construction base, NOT as production-ready cliff art. The three new outcrops have cleaner rock edges and varied end planes in actual Unreal views, but several still read as long dark slots against broad smooth faces. The wider lagoon remains visibly unfinished. No unchanged rollout or production promotion.

This continues AAA-03 from verified checkpoint702d64bb. The user-approved tree
replacement remains complete: all822 approved plants are intact. Full NI-AAA is active.

## What changed

Three existing rounded outcrops (indices1,2,5) now have mesh edges aligned to their
rock planes, varied upper/lower slopes, oblique ends and different front-plane lean.
The previously selected28ledge3 retains its original vertices. Only sector04 changes
relative to immediate parent28; sector05 geometry/shading/NPZ remain exact28.
All839 other objects and840 poses are exact immediate parent; canonical unchanged-object
count is838 because both pilot sectors differ from the production source.

Source: `artifacts/islands/island_02/cliff-cage-v029/DriftwoodCove_CliffCage.blend`.
SHA256 `8adc6fa0e3af5aeecf290cad8b2a5cdb540584055b980d7711534c762860d82b`.
Immediate parent28 SHA256 `9c30cf3616ed4c9e400b8947397abdfdd45936e30b5aedba7d8a8971be5512cc`.

Sector04:184300 vertices/368082 triangles, +12070/+24140 from28. Sector05 stays
156433/312348. Maximum added displacement of original28 vertices is0.454281m.
Both meshes closed; minimum areas7.09958e-10/3.64670e-10m2. The established1e-10m2
area guard and0.1degree source geometric-normal guard are unchanged. Maximum source
normal error0.070404degree. 77 inserted linked near-corners were welded within60um
reference/20um rendered distance, below the200-operation limit; original vertices never
welded. Exact source UVs are retained for original parent corners; inserted corners
retain interpolation. Final UV provenance error to canonical parents is4.831e-6max.

## Failures and fixes

Attempt1 failed the exact uncut UV check: BMesh interpolation changed7 original corners,
max5.72205e-6. Explicit transfer from the original parent corner restores exact values;
this changes construction, not the check or its tolerance. Executed first code and
failure records are retained.

Attempt2 saved and rendered, then failed the external-cap topology check. No original
cap vertices moved, but15 original cap faces were replaced by86 subdivided faces
(303 cap faces instead of232). `attempt-2/` preserves that failed source, code, arrays,
manifests and two actually reviewed clays. Its SHA starts8bbc7418; it is not the final
source. Original cap triangles occupy the same column range as wall vertices, so the
old column-only mask admitted them. Author3 excludes cap parents plus the incident
vertex ring from cuts. A construction guard now asserts exact external cap faces/positions
before saving. Final independent join check passes both232-face external caps and the
7853 paired shared faces/605 boundary edges. No preservation guard was relaxed.

## Actual comparisons

Fresh native before images show canonical massingV35/canopyV26. The immediate source
parent is cliff-cage-v028. Its previous native detail/wide/join are separate comparisons.
Focus29 is a new camera aimed at ledge2, so do not directly pair it with old focus28.
Final source clay pairs use identical camera/light/render settings; foliage is hidden
only for these clay images. Fresh native before/after pairs keep their cameras/settings.

| Comparison | Files |
|---|---|
| Final source28 to29 | [Before](before-source-detail.png), [after](after-source-detail.png) |
| Rejected attempt2, separate evidence | [Before](attempt2-before-source-detail.png), [after](attempt2-after-source-detail.png) |
| Fresh native focus | [Before](before-native-focus.png), [after](after-native-focus.png) |
| Native detail | [Previous28](previous28-native-detail.png), [fresh before](before-native-detail.png), [after29](after-native-detail.png) |
| Whole lagoon | [Previous28](previous28-native-wide.png), [fresh before](before-native-wide.png), [after29](after-native-wide.png) |
| Shared join | [Previous28](previous28-native-join.png), [fresh before](before-native-join.png), [after29](after-native-join.png) |

## Verification and practical limits

Root822, pose840, source scope, shared/external closure, exterior/UV and saved-normal
checks pass. The finite intersection screen reports no proper crossings, with0
nonadjacent candidate pairs; adjacent/coplanar cases are excluded. This is not a global
nonintersection theorem. Thin triangles remain, and this pilot is not optimized for VR.
Avoid treating its current triangle count as a final performance result.

Nonmutating FBX conversion preserves source bytes. Imported coordinates match exactly;
552223 explicit flat faces/1656669 corners match source shading, maximum0.383916degree
under the existing1degree native guard. Native checks pass68 contacts:47 distributed
plus21 focused on the three new outcrops, maximum error0.001701849cm.
All7 routes clear; all822 plants/ground controls, jetty static contacts,529homeactors
and1697homepackages pass. These are editor checks, not moving floating-jetty,
played-arrival, package startup or headset performance evidence.

The unsaved native trial is restored exactly. Six temporary packages are archived under
source29/native-packages and removed from Content; all2778 original packages remain exact.
The checkpoint manifest verifies the canonical map, canopy26, seven unrelated dirty
files, old launcher selectors and final empty owner/listener inventory. Blender16040
closed clean from canonical canopy26; native1096 closed after restoration.

## Next action

Build one connected fractured rock group spanning ledge2 and the faces immediately above/below it, starting from29. Use a few asymmetric intersecting planes and broken recessed contacts to interrupt the broad flat fields and continuous underside shadow. Retain the ridge-aligned topology method and explicit cap exclusion. Compare the same focus/detail/wide Unreal cameras early. Do not merely apply the same ledge profile to the remaining15 fragments, repeat smoothing-only work, or reset to a broad cage redesign. Preserve822 roots, shared/external closures, UVs, shore and navigation; optimize thin/redundant triangles before any wider production rollout.

The broader goal still includes the complete island appearance, water/shore, jetty/camp,
integrated light, measured motion/performance and verified playable delivery. Foreground
startup readiness is unanswered; no blind boot retry or launcher switch was made.
No final user visual approval is inferred.
