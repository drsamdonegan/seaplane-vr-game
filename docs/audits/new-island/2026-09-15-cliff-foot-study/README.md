# Lower cliff and beach study — 2026-09-15

**NI-AAA remains active. This turn is progress, not environment completion.**
All 822 original bulky plants remain replaced by the approved natural models in the
saved V30/canopy-v021 island. The new lower-cliff study is technically checked but is
not retained in the game map. The public package is still the previous build.

## What was tested

Blender MCP owner 9128 inspected the exact retained 840-object scene. The original
rear cliff foot starts uniformly at 2.4 m; the following low rows form conspicuous
smooth ledges. A continuous field lowered and varied the cliff feet and dry-beach
grading on sectors 03–12. It changes only original vertices between 0.35 and 10 m,
protects the entire jetty-facing strip and retains all object poses. On the narrow
beach margins, inward toe movement is limited to 42% of the available beach width.
Dense boundary samples follow the adjacent coarse outline; planar closures are rebuilt.

Source: `artifacts/islands/island_02/cliff-foot-v001/DriftwoodCove_CliffFoot.blend`.
SHA256: `8da620865e50ff37c3a4a1a8b1b8c7088c01ebeba873a0a844aaf8b7dac6b54d`.
It was saved, reopened and independently compared with retained c21.

Checks pass: 18 closed terrain solids, positive areas and volume, 9,269 exact shared
positions, other eight terrain meshes and all 822 plant geometries/poses unchanged,
all 822 root height/slope/five-point support checks. Nine actual rear joins, sampled
from 0.4 m up through the wall, remain below 0.009 m radial difference. Finite BVH
checks find no proper nonadjacent intersections; this is not an intersection theorem.
Ten FBXs and 160 low-wall contact rays were exported, with exact source restoration.

Unreal MCP owner 15308 inspected the retained scene, saved 14 new unbound CliffFoot_V1
packages, and temporarily changed ten mesh bindings. Native coordinates match the
source exactly. All 822 plant checks pass (maximum ground error 0.005567 cm), 160
contacts pass (maximum error 0.001611 cm), seven route sweeps remain clear, and all
16 jetty contacts pass. The actual shore hinge, 529 home actors and 1,697 protected
packages remain unchanged. No C++ or Blueprint changes were made.

## Actual visual decision

Both matched 1280×900 native pairs were opened and reviewed:

- `cliff-foot-v001/native-before-foot.png` and `native-after-foot.png`.
- `cliff-foot-v001/native-before-inner.png` and `native-after-inner.png`.

The lower beach slope and varied outline improve, but broad smooth collars and
rectangular lower ledges remain. Some sunlit lower faces also become more sharply
faceted. Lowering and bending the original outline does not fix its artificial surface
structure. Do not repeat a broader radial/height adjustment or qualify this alone.
No motion or cost run was performed on this unretained study.

The next art pass should inspect and reshape a **small actual surface section**, around
Sector08/local X -28..-9 m and Z 0.35..6 m, away from the jetty attachment. Identify the
faces forming the smooth collar and rectangular recess, then create a coherent fractured
rock-to-beach transition. Resolve this local form in source and native close views
before extending it. Preserve the arch, shore contact, water geometry and all plants.
The checked V1 source is evidence and a possible beach-grading reference, not the canonical map.

## Restoration and persistence

`aaa03-foot-restore-1` proves exact full-world restoration and all 822 retained plant
instances. The saved map remains
`dfe4a6b702d3f9427a402080290893cb8b2fd3233819c24729cdaf370082de6e`;
terrain V30 remains `78ce37dfc7b5e2158f75ba3c04d8653a110fe342ec8f9a897ceeebb40972dbb8`;
canopy c21 remains `b2d43575d3e058c6a36f4003a7db7dcce4ce3b780ddd43e1842a4cfd8d2f7b37`.
The fresh restored aerial was also reviewed and is saved as `retained-aerial.png`.

Both owners clean-closed; final 8000/9876 listener and process checks are empty.
No callbacks or unsaved previews remain. The 14 CliffFoot_V1 packages are unbound.
Controllers are `aaa03-cliff-foot-source-1` and `aaa03-cliff-foot-native-1` on D.
The archive script verifies canonical pins, protected native assets and selectors,
then verifies every member of `raw.zip`. `manifest.json` records exact files and receipts.
Scoped checkpoint verification is `aaa03-cliff-foot-checkpoint-1` on D.

The full AAA goal still requires the visible art defects, moving review, measured final
performance, current package, played arrival and the user's final visual review.
