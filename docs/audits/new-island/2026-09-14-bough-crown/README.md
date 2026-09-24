# Source-derived bough crown and darker native palette

2026-09-14 · NI-AAA / AAA-05 · **PROGRESS; prototypes remain unassigned.**

The new A01 crown is fuller and has a finer, irregular silhouette than the coarse tree.
Its middle and distant foliage follows the actual natural tree's leaf distribution.
The darker V2 palette is preferred over V1's bright lime green. This is a 17-tree study;
the other coarse foliage still dominates the island and does not meet the AAA goal.

| View | Coarse original | Bright bough V1 | Darker bough V2 |
|---|---|---|---|
| Island aerial | [Original](coarse-aerial.png) | [V1](bright-aerial.png) | [V2](palette-aerial.png) |
| Lagoon waterline | [Original](coarse-waterline.png) | [V1](bright-waterline.png) | [V2](palette-waterline.png) |
| Raised near view | [Original](coarse-close.png) | [V1](bright-close.png) | [V2](palette-close.png) |

The source [side comparison](source-side.png), [overhead comparison](source-overhead.png),
[side LODs](source-lods.png) and [overhead LODs](source-lods-overhead.png) support the geometry
study. The source retains its initial preview palette; the native V2 recipe owns the
subsequent material colour. Source renders are not Unreal or performance evidence.

## What changed

- One A01 crown fits its original allowed box with a root-preserving, signed-axis scale
  and a .985 margin. This fills more of the available envelope than the earlier uniform
  XY fit. Actual source branches and leaves stretch together; no plant moves.
- Deterministic spatial clustering assigns all 35,885 original leaf polygons to 64 boughs.
  Three principal projections per bough bake 192 unique tiles into 4096px albedo/normal
  atlases. Convex silhouette cards follow those projections and stay inside the original
  bounds. This avoids the generic spherical bouquets rejected in earlier experiments.
- Near foliage keeps its complete geometry. Middle/distant foliage uses those 192 cards
  with source wood LODs. Triangle counts are **258,676 / 10,122 / 8,347 / 8,347**.
  LOD2 and LOD3 intentionally share a representation; there is no additional LOD3 reduction.
  The atlas normals encode actual leaf normals in each projection frame. They do not bake
  the source leaf micro-normal texture or directional lighting.
- Native BoughCrown_V1 has one mesh, four material roles and two atlas textures.
  BoughCrown_V2 copies the mesh/materials and shares V1's atlas textures. Leaf tint changes
  from `[.5,.68,.38]` to `[.30,.34,.25]`; placement, geometry, alpha cutoff and LOD distances
  remain the same. Both versions are saved assets, neither is retained in the map.
- Native atlas validation now accepts explicit declared dimensions for a new recipe,
  retaining the previous 2048px default. This recipe requires 4096x4096; no dimension check
  was removed. Source and native normal-map conventions remain checked.

## Verification and observed limits

Blender19860 saved and reopened the final source clean. Four FBX exports matched the source
positions, triangles, material roles, UVs and custom normals. Both native imports passed
the same four-LOD correspondence: positions exact, maximum normal-angle difference
0.383345 degrees, no zero normals. All four material slots survived import, including
roles unused by individual LODs. Material compilation and explicit saves passed.

`aaa05-bough-views-1` captured six 1280x900 images in 185.75s; `aaa05-bough2-views-1` captured
the six matched palette views in 95.65s. The latter baseline is V1, not the coarse original.
Both kept all 822 plants visible and only changed bindings for the 17 A01 instances.
Every binding checked poses, transformed bounds and 102 face-box queries. Memory restoration
and separate saved-map reload passed with no remaining dirty packages or saved-asset changes.
These stills do not establish motion, LOD transition quality or headset performance.

`aaa05-bough-cost-aerial-1` measured V1 against the 17 original coarse A01 trees with all 822
plants visible: six balanced 240-frame stages, 230 retained samples each, qualified bounds
and complete restoration/reload. Candidate-minus-baseline GPU medians were
**−0.01945 / −0.28535 / −0.26710ms**. Candidate total GPU medians were
**7.97185 / 7.89335 / 7.64720ms**. Base pass rose about .031ms and prepass about .020ms;
independent pass medians must not be summed to reconstruct total GPU time.

This single-view, 17-tree RTX3070 D3D11 SM5 mono editor test showed no total GPU regression.
It does not prove a universal speedup, close-view cost, all-822 scalability, V2 performance,
stereo, a 90Hz result or package/play acceptance. V2 leaf shader statistics are 1316 pixel
instructions versus V1's 1314; unchanged geometry alone is not identical GPU cost.

The first source preview call returned a list instead of the MCP-required dictionary.
The two renders had completed before that response error. Their files and later clean
source proof were inspected; they were not rerun or described as a failed render.
An initial host verifier invocation used the native config and failed before verification;
the subsequent invocation used the required source config and passed. Existing engine
debug-view shader warnings remain separate from the successfully compiled tree materials.

## Persistence and next action

The saved production map remains
`06228492149f979a86462e02fd55dab974677d1a8be6a1b9c0aea9484193e886`.
V25 terrain, compact lagoon, rock arch, aircraft, jetty and all 822 plant transforms are
unchanged. The saved population remains 12 retained natural crowns plus 810 coarse plants.
529 home actors, 1697 protected packages and 41 destination actors were preserved.
Blender19860 and Unreal14520 are closed; ports9876/8000 have no listeners.

Source: `artifacts/islands/island_02/bough-crown-v001/DriftwoodCove_BoughCrown.blend`, SHA
`5e36ab93d6470062e5aa9bccac7d5ebb68202efcd0a56672f27b921665f85c0b`.
Native: `/Game/SeaplaneVR/Islands/Island02/BoughCrown_V1` and `BoughCrown_V2`.
Source, native destinations and this audit use verified D-drive junctions. Do not remove
their backing directories. New LFS cache objects use only previously absent hash buckets
on D or existing buckets; no old storage was relocated or deleted in this turn.

Next, reopen Unreal and inspect V2 in that new editor. Prepare a finite angular moving
review of the bough cards and their LOD transitions, plus a focused close-view cost trial
against the original coarse 17 A01 trees. The saved V2 recipe currently uses V1 as the
palette baseline; declare the correct coarse baseline in the next cost recipe. Preserve
the successful palette comparison. If motion and cost qualify, retain this pilot and
extend the same technique to varied crowns across the rim. Do not restart the old rounded
cluster experiments, repeat unchanged aerial timings, or hide neighbouring trees.

The [raw archive](raw.zip) includes requests, receipts, source comparisons, native captures,
profiling data, executed helper snapshots and a SHA256 manifest. [Verification](archive-verification.json)
pins source/native bytes. Packaging, played arrival, final movement/performance review and
user visual acceptance still belong to the active NI-AAA goal.
