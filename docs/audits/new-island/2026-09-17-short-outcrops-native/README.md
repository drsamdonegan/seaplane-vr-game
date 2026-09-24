# Short outcrops and isolated shading experiment — 2026-09-17

Cage26 breaks up Cage25's long dark shelves, but remains visually unsuitable for
production. Triangular undersides, broad smooth faces and thin etched joints still
differ substantially from the reference limestone. Cage27's attempted normal treatment
failed before saving or rendering. The approved tree replacement is complete and
preserved; this checkpoint does not complete NI-AAA.

## Actual comparisons

Eleven actual images were opened and inspected. The six fresh Unreal views use the
same stored cameras and existing material. The three previous Cage25 captures were
also revisited. Source clays hide vegetation for form review. Compact-arch reference
photo6 was inspected again for fractured beds, recesses and irregular shelf edges.

| View | Fresh canonical V35 | Previous Cage25 | Cage26 trial |
|---|---|---|---|
| Detail | [Before](before-native-detail.png) | [Previous](previous-cage25-native-detail.png) | [Trial](after-native-detail.png) |
| Shared join | [Before](before-native-join.png) | [Previous](previous-cage25-native-join.png) | [Trial](after-native-join.png) |
| Lagoon | [Before](before-native-wide.png) | [Previous](previous-cage25-native-wide.png) | [Trial](after-native-wide.png) |

The [detail clay](after-detail-clay.png) and [wide clay](after-wide-clay.png) expose
the faceted outcrop undersides. The fresh before images show canonical V35/canopy26,
not the source's immediate Cage24 parent. No Cage27 image was produced.

## Source and technical result

Saved and reopened source:
`artifacts/islands/island_02/cliff-cage-v026/DriftwoodCove_CliffCage.blend`, SHA256
`39f9894e0bce9c7092899cc31441bdfa5ed5644b036bcc9af09479b6bb525ce5`.
Its immediate parent is qualified Cage24. Nineteen short fragments (16 outcrops and
3 recesses) use varied depth, width, dip, end fades and quintic asymmetric profiles.
They alter X only, preserving topology, UV, Y/Z, shared closure, original shore and
external caps. Maximum added relief is 0.469819m.

The two meshes retain 337,698/312,348 triangles. All 822 plants, 840 poses and 838
other objects remain exact. Shared closure has 7,853 paired faces and 605 edges;
13,158 shared positions match. Source checks report no detected proper crossings,
excluding adjacent/shared-vertex neighbours and coplanar containment. The screen
reported zero nonadjacent candidate pairs; it is not a complete intersection proof.
Minimum triangle areas are 1.13021e-9 and 3.64670e-10m². Maximum corrected geometric
normal errors are 0.070404° and 0.053582°, under the existing 0.1° limit.

The corrected FBX export leaves Blender mesh data unchanged. Native inspection
matched all 523,840 explicitly corrected source faces / 1,571,520 corners, maximum
normal drift 0.383916° against the existing 1° transport limit. Forty-eight contact
queries passed with maximum impact error 0.001702cm; all seven routes were clear.
Plant roots, floating jetty, 529 home actors and 1,697 protected home packages passed.
These focused checks establish neither frame rate nor final visual acceptance.

## Cage27 failure record

The experiment held Cage26 geometry fixed and attempted area-weighted normals inside
the original geological crease boundaries. All four attempts are preserved.

1. The initial strict encoding check failed at 0.676204° on original smooth corners.
2. Restoring original smoothing flags before encoding did not remove that error.
3. Packed-normal restoration failed because the custom-normal setter changed sharp
   flags. Its copied treatment JSON is from the prior attempt; the failure traceback
   is the evidence for this attempt.
4. A documented new experiment contract allowed 1° original smooth-corner encoding
   drift, preserving both 0.1° flat geometric and 0.1° requested curved-normal guards.
   It failed the curved guard at 0.40499537°. Flat error was 0.03817264° and original
   smooth drift was 0.67620359°.

No Cage27 source, export, render or native import was made. Its prepared helpers are
not qualified output. The new contract change is explicit; no exact preservation of
untreated cliff normals was established. Blender returned to clean Cage26 and then
reopened canonical canopy-v026 before closing.

## Restoration and durable continuation

The unsaved Cage26 preview was restored exactly. Its six new native packages were
archived with hashes and removed after checking external references. All 2,778
original Content packages are byte-exact. Canonical map, massing-v035, canopy-v026,
seven unrelated dirty files and both existing launch selectors remain exact.
Blender10380 and Unreal7992 closed; no engine or listener remains. The close client's
ReadError coincides with normal engine shutdown and is not an unresolved mutation.

C: approached zero free space during this work. Historical canopy-v001 through v007
were copied to `D:/SeaplaneVR-Authoring/new-island/sources/`, hashed, and replaced by
workspace junctions. Every file read back identically through its original path.
About 305MB became available. The operation and hashes are retained in raw evidence.

The previous strict package check remains applicable because runtime files were
restored. Foreground startup readiness remains unanswered; no boot retry or launcher
change was made. No headset, movement, performance or final user approval is claimed.

Next, isolate the visible shading on one existing Cage26 outcrop with an explicitly
unsaved comparison of flat versus crease-preserving automatic normals. Keep geometry
fixed and restore cleanly. Diagnose the worst custom-normal encoding/fan cases before
writing another saved version. Only pursue that variant if the actual diagnostic
improves the underside; avoid another ledge-width loop or broad cell redesign.

`manifest.json` binds source files, images, preservation evidence and `raw.zip`.
Raw evidence contains serial source13/native6 requests, failures, logs, results,
the storage offload and fresh owner inventories. GAME-STATE owns the live queue.
