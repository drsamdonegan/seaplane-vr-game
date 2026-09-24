# Ninety-one broad crowns retained — AAA-05 progress

The compact island keeps its enclosed lagoon, navigable rock arch and existing jetty.
This change replaces91 coarse B00..B05 trees with six differently shaped branched crowns.
It brings the retained natural crowns to170 of822 plants;652 coarse plants remain.
The island is still far from the reference quality. This is an environment-art checkpoint,
not final AAA, package, played-flight or headset acceptance.

## Visual result

The first broad family had finer silhouettes but opened too much bare ground in the
aerial view. It remains unassigned. The second version expands and offsets the upper
crowns inside each original envelope while keeping the lower quarter, trunk and root
fixed. All four LODs receive the same deformation per tree variant.

V2 improves coverage over V1 and gives the lagoon rim finer leaves and branching than
the coarse baseline. Exposed pale ground, coarse neighbouring plants, regular cliff
bedding, the overly circular bowl, hard shadows and bright water-edge artifacts remain.
Six deformations of one source tree are not six species. The references call for much
more coherent dense woodland and geology than the present map delivers.

| View | Before | Retained candidate |
|---|---|---|
| Whole island | [Baseline](baseline-whole_island.png) | [Candidate](candidate-whole_island.png) |
| Lagoon wall | [Baseline](baseline-inner_wall.png) | [Candidate](candidate-inner_wall.png) |
| Trees above arch | [Baseline](baseline-tree_distance.png) | [Candidate](candidate-tree_distance.png) |

All822 plants stayed visible during these matched captures. Native motion captured60
sparse mono frames over35..65m with60degrees of angular travel; frames000,020,040,057,059
were inspected. Branch form persists and no conspicuous darkening recurrence was seen
in those samples. This is not smooth video, stereo or exhaustive LOD acceptance.

## Source and native verification

- V1 source: `bough-broad-v001`, SHA
  `a219dee240a3093a0fbede2ebd2d248c69de86e1c00b6d152a4b4b50c959b720`.
- V2 source: `bough-broad-v002`, SHA
  `08b3aadbcd9a7306198ae859f467d4266f170e4299ffb8c0f5af3820702fa695`.
- Retained complete840-object source: `canopy-v016`, SHA
  `0134bde8acf24e482bb18de194817a13e22c581e7028177f1f272896516c18e2`.
- Saved map: `L_IslandJourney_V1`, SHA
  `8441ff6fa98b923240e61378bf8b205597e9ff6259cdef5f3f83523f196cf15f`.

Both broad source versions passed24 LOD geometry, UV, topology, material-role, normal,
envelope and FBX checks. V2's upper expansion ranges1.05..1.36224 with offsets at most
.70553m; analytic normal transforms have finite-difference error below6e-11. Native
BoughBroad_V2 import and host source correspondence passed24 LODs and10 saved packages.
Materials reuse the previously qualified V6 graphs and exact V5 atlas textures.

Blender saved/reopened canopy-v016: all822 positions, other731 plant meshes and18 terrain
objects preserved. Unreal retained only six HISM mesh/material bindings; pose roundtrip
error is at most2.67e-15. Separate canopy check and full save passed105 terrain contacts,
19 depths,7 route sweeps,16 jetty contacts and822 root/bounds/pose checks. All529 home
actors,1697 protected packages and41 destination actors were preserved.

Saved-map aerial: [retained view](retained-aerial.png). Fresh Unreal22324 audit passed
with identical source/map pins and the full checks above. The reviewed
[entrance view](retained-arch.png) confirms the real roofed arch remains, while its rock
forms and shore shading still need refinement. All owned scene processes were closed
cleanly; `final-ownership.json` confirms no scene owner or MCP listener remains.

## Measured affected cost

Six balanced240-frame aerial stages, all822 plants visible;230 interior frames per stage
used for statistics. Native bounds and546 face-box queries per stage passed, followed by
exact memory/saved-map reload and no dirty packages.

| Paired run | Candidate GPU median | Candidate minus baseline |
|---|---:|---:|
| 1 | 8.19350ms | +.48795ms |
| 2 | 8.17235ms | +.28960ms |
| 3 | 8.23175ms | +.29390ms |

Base pass increases .1802.. .1813ms, prepass .0891.. .08965ms and draw calls18. Shadow
depths decrease .4721.. .53765ms. GPU memory allocation varies between stages; do not
interpret it as a stable per-tree saving. These are monoscopic D3D11 SM5 editor samples,
not90Hz headset performance or authorization to replace all remaining plants unchanged.

## Persistence and next work

Raw evidence lives in `D:/SeaplaneVR-Authoring/new-island/aaa05-bough-broad-source-1`
and matching `art-native/aaa05-bough-broad*` runs. The verified archive preserves both
versions, comparisons, motion frames, cost CSVs, helper snapshots and retention receipts.
The archive contains389 payloads,362431458 bytes, SHA256
`393efeeb91dbdf5a80fe3e6b3b27f939bb11f3ea0612de71c6857d617091be33`.
The source/native/audit folders use new verified D-drive storage junctions. No old cache
or archived data was deleted. V1/V2 trial recipes pin the former coarse map and must not
be replayed blindly against the retained map.

Next: the63 remaining coarse rim trees and589 small plants, then continue the larger
geology, shore, jetty and lighting defects in GAME-STATE. Keep the compact enclosed
lagoon and real roofed taxi passage. Public launchers still select the old package at
`D:/SeaplaneVR-Builds/lagoon-ripples1-1/archive/Windows`; current packaged arrival,
performance and final visual review remain outstanding. NI-AAA stays active.
