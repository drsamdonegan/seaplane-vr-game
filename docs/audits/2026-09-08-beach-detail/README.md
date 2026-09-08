# Beach ground transitions — 8 September 2026

The user's current priority is the beach and lagoon cliffs. The grove is adequate
background detail for now; further forest planting, distance work and fade reviews
are deferred. The full Unreal/PSVR2 game and AAA target remain unchanged.

This pass adds irregular gravel and shell-fragment patches around the fifteen existing
shore rocks. One beach material override changes; the terrain, collision, walking and
boarding routes, plants, water, lighting and aircraft remain unchanged. Five held
Unreal comparisons improve the close and medium ground views. The beach/pier/aerial
composition changes little. This is local detail, not completion of the beach or cliffs.

## Source and material

[Coast Sand 03](https://polyhaven.com/a/coast_sand_03) by Rob Tuytel is
[CC0](https://polyhaven.com/license). Publisher sizes and MD5 values, local SHA256
hashes and metadata are retained. The first metadata request returned HTTP 403;
the publisher request succeeded with the project's identified User-Agent.

Blender MCP reviews the original 4K diffuse, DirectX normal and packed AO/roughness/
metal maps at their measured 3 m tile size. The saved 9 m review plane reveals clear
shell fragments and pebbles, as well as repetition across a broad surface. The source
therefore supplies local blended patches rather than a replacement for the whole beach.
No source pixels are edited. The initial source script stops at an object-name guard
before mutation; the corrected guard uses object names and the saved derivative reopens
clean. Source cycle 1/3, native visual cycle 1/3.

The existing sand colour texture reports DXT1 with sRGB enabled. The new inspection
does not support the suspected forest-floor colour-format fault, so no encoding or
brightness repair is applied to the old sand material.

Unreal MCP imports three new textures and copies the current beach parent/instance.
It adds a world-space coverage mask derived from the inspected rock bounds, irregular
edges, two rotated 3 m samples and a normal blended in a stable world basis. The gravel
fades out below 75 cm and is absent below 20 cm, preserving the wet edge and adjoining
seabed. Existing sand inputs and parameters are retained. The material compiles with
zero errors; native statistics are 1,756 pixel instructions, 357 vertex instructions
and 14 samplers. All five new assets are explicitly saved.

## Performance and persistence

The close beach view uses six 240-frame material comparisons in candidate/previous,
previous/candidate, candidate/previous order. Four seconds of warmup precede each
capture; 230 frames per capture are retained. The callback restores material binding,
camera, Game View, console variables, editor throttling, dirty state and native bytes.

The added base-pass median is 0.159–0.161 ms. Whole-scene differences are
−0.098 / +0.039 / −0.001 ms, which vary around zero; the negative pairs do not establish
an optimization. Candidate whole-scene medians are 8.262 / 8.322 / 8.307 ms, with no
additional draw calls. This is an RTX 3070, D3D11 SM5, monoscopic editor measurement;
it does not establish native 90 Hz, stereo performance or texture memory cost.

Fresh editor 44988 verifies 344 actors and all 1,295 native package hashes, with no dirty assets. All foliage poses and recorded distance policies are preserved. The three fresh shore/beach/pier images confirm saved appearance. Only the previous map changes; all 1,289 previous non-map packages and six unrelated working-tree edits remain intact.

Map SHA256: `505893d4085b1ec992582d0c57340c9591dd1026fcee31da05d364ceb7e99bb3`.

The three owned Unreal editors exit normally; the final log closes at 09/08/26 15:01:16 Sydney. Blender 42352 was stopped after its saved source reopened clean. No engine is left open. The archive contains 126 hash-verified payloads totaling 153,185,628 bytes.

![Previous rock-to-sand contact](before-shore.png)

![Saved gravel transitions in Unreal](saved-shore.png)

![Current broader beach and cliffs — still below target](saved-beach.png)

## Next

Focus on the cliff faces dominating the walking and pier views: repetitive strata,
sharp joins between scanned patches and backing terrain, and weak natural relief.
The fresh native read-only survey finds five main cliff components using
`MI_Rock_Island`. Both `RockBaseA` and `RockBaseB` use the identical generated
`T_Limestone_Reference_BaseColor_v2`; both normal channels likewise use the identical
reference normal. `RockWorldScale` is 0.000526 and normal strength is 3.2. Three
separate scanned cladding components use `M_ScannedLimestone`. This identifies inputs
and coverage, not the sole cause of the visible repetition or a measured tile size.

Inspect the current material projection and physical source scale before choosing a
bounded correction to the main backing material. Review source texture variation
from beach distance; do not disguise the geometry joins with more stacked patches.
Keep the parked cladding, edge extensions, stretched scan assemblies
and heightfield studies closed; do not restart them as another cosmetic retune.
Preserve the current background grove and completed beach material comparisons.
