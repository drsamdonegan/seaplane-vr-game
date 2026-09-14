# Sixty-three rim crowns — AAA-05 progress

The compact island retains its enclosed lagoon, navigable rock arch and floating jetty.
This checkpoint replaces63 coarse rim trees with six varied branched crowns, bringing
the retained natural crowns to233 of822 plants. The remaining589 small plants and major
geology, ground, shore and lighting defects still need work. NI-AAA remains active.

## Visual result

The six rim shapes vary in spread, lean, twist and upper-crown coverage. They use the
same continuous deformation across all four LODs, fitted inside the original envelopes.
Upper filling preserves the lower quarter of each fitted tree. Roots and placements
stay unchanged. The trial improves uneven branch silhouettes in aerial, lagoon-wall
and tree-distance views. Six deformations of one source are not six species.

| View | Before | Candidate |
|---|---|---|
| Whole island | [Baseline](baseline-whole_island.png) | [Candidate](candidate-whole_island.png) |
| Lagoon wall | [Baseline](baseline-inner_wall.png) | [Candidate](candidate-inner_wall.png) |
| Trees above arch | [Baseline](baseline-tree_distance.png) | [Candidate](candidate-tree_distance.png) |

All822 plants remained visible in the matched comparisons. The motion trial captured57
sparse native mono frames through60degrees at35..65m. Frames000,019,038,055,056 were
reviewed: finer branches and a consistent palette persist, without conspicuous recurring
dark LOD popping in those samples. This is not smooth video, stereo or exhaustive LOD
acceptance. The [saved aerial](retained-aerial.png) was also inspected.

Brown rectangular ground streaks on sloping cliff shoulders are conspicuous in baseline
and candidate motion. Their cause has not been established. Large exposed pale shoulders,
coarse small neighbours, regular bowl/cliff forms, abrupt shore joins, hard shadows and
bright water edges remain. The island is still far from the references.

## Source and native checks

- Rim source `bough-rim-v001`, SHA256
  `f95fc35a0957526dbed72e67e1dcaae595810dfb137774eabcef5c3fc08c29e9`.
- Complete840-object source `canopy-v017`, SHA256
  `85ebe137956f356b7d5f138b0171aa998262949588218cfeb162758bfb1353d0`.
- Saved map `L_IslandJourney_V1`, SHA256
  `e0ae7e0827999860ffbc2d94464d7f0741b4d06e0cc861e81283b134df464503`.

Twenty-four source LODs passed topology, UV, material-role, normal, envelope and FBX
correspondence checks. Their counts are258676/10122/8347/8347 triangles per variant.
Upper filling ranges1.04376..1.15381 with offsets at most.4001m. Analytic normal
Jacobians passed finite-difference checks below7.7e-11. Native BoughRim_V1 import and
host/source correspondence passed24 LODs and10 saved packages. Materials reuse the
qualified V6 colour balance and exact V5 atlas textures.

Blender saved and reopened all840 objects:63 plant mesh bindings changed,822 placements,
759 other plant meshes and18 V25 terrain objects preserved. Unreal changed only six
HISM mesh/material bindings, with pose error below1.8e-15. Separate check and full save
passed105 terrain contacts,19 depths,7 route sweeps,16 jetty contacts,822 root/pose/bounds
checks and preservation of529 home actors,1697 protected packages and41 destination actors.
Fresh Unreal11384 audit passed with identical source/map pins and the same complete
checks. The reviewed [fresh entrance](retained-arch.png) preserves the real roofed arch;
its regular rock forms and water/shore shading still need refinement. All owned scene
processes and MCP listeners are closed, verified by `final-ownership.json` in the archive.

One source-preparation request initially referenced the old broad-family config; its
existing-folder guard stopped before writes. The generated request and generator were
corrected before the new empty canopy-v017 destination was used. The first host verifier
call used the native recipe instead of the source recipe and stopped before checks;
the correct source recipe passed. A Blender launch guard also stopped while the prior
Unreal process was exiting; process/listener absence was verified before retrying.
Existing editor CPU-access/navigation warnings remain; no C++ or Blueprint changed.

## Affected desktop cost

Six balanced240-frame aerial stages kept all822 plants visible. Bounds checks and exact
memory/saved-map restoration passed after views, motion and cost; no dirty packages.

| Paired run | Candidate GPU median | Candidate minus baseline |
|---|---:|---:|
| 1 | 8.94040ms | +.28815ms |
| 2 | 8.64565ms | +.41955ms |
| 3 | 8.67730ms | +.44740ms |

Base pass increases.1444.. .1454ms, shadows.07575.. .13005ms, prepass.0666.. .0675ms,
and draw calls23..24. Memory allocation varies between stages. This is a limited
monoscopic D3D11 SM5 editor sample, not90Hz headset or whole-canopy acceptance.

## Persistence and next work

Raw source and qualification evidence lives in
`D:/SeaplaneVR-Authoring/new-island/aaa05-bough-rim-source-1`; native runs use the
`art-native/aaa05-bough-rim-` prefix. Recipes pin the pre-retention canopy-v016/map
and must not be replayed blindly against the retained map. New source/native/audit
folders and new LFS objects use verified storage; no old caches or archives were removed.
The verified raw archive contains305 payloads,290408973 bytes, SHA256
`ab785bb0721639b4f026077b67065bb418d091b565529f3640d2a63e7e067678`.

Next: inspect the cliff-top ground streaks and current material/geometry relationship,
then author efficient varied small plants for the remaining198/205/186 instances.
The read-only `tree_small_02` source inventory found2,062,487 near and495,533 LOD1
triangles; direct deployment to589 plants is not qualified. Preserve the compact cosy
lagoon, roofed taxi passage and aircraft/jetty scale while improving the environment.
Current package, played arrival, final performance and user visual review remain open.
Public launchers still select `D:/SeaplaneVR-Builds/lagoon-ripples1-1/archive/Windows`.
