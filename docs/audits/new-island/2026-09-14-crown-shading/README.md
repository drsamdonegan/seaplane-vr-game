# Near leaf scale and crown shading

V5 halves the individual near leaves. It makes only a small visual difference in the
matched Unreal view: the large flat patches remain. V6 changes only the foliage-card
normals to a shared outward/upward field; its source render makes the planar patches
more conspicuous. **V6 is rejected before native import.** Neither prototype is assigned.

![V5 smaller individual leaves in Unreal](v5-near-leaves.png)
![V5 versus V6 source normals](v6-source-normals.png)

The evidence redirects the next change to the large intersecting cards themselves.
Use V5 geometry/shading as the parent, with the finer V4 atlas. Replace whole-lobe cards
with smaller staggered foliage sprays inside the existing crown envelopes. Do not repeat
leaf-size or V6 normal-only comparisons unchanged. Rounded/topiary-like crown clumps
remain an unresolved shape issue. A moving full-scene review and cost measurement are
still required before any retained population change.

## Controlled source changes

V5 source `leaf-clusters-v005/DriftwoodCove_LeafClusters.blend`:
`bc84be54a136b891a0507568952fa95856d6f85d63965c4d993fc7a13d493a2e`.
Individual near leaf length changes0.14to0.07m. The explicit0.07m boundary margin keeps
core card radii fixed. Exact triangle-corner position/normal/UV signatures prove the
core, trunk and branch roles unchanged from V3. The V4 atlas is retained. Four LODs have
19128/9013/5585/4477triangles, unchanged roots/bounds and no zero-area triangles or normals.

V6 source `leaf-clusters-v006/DriftwoodCove_LeafClusters.blend`:
`7b66b06a5b54c00a8c0234b9044c2d42661f1f2a9a719687d4e53765e5bae27d`.
Only role1(card) normals change, using a shared field with upward lift0.45. Card position
and UV signatures remain exact V5; full signatures of trunk, branches and individual
leaves also remain exact. Counts/bounds and normal/area validity pass. Source broadleaf
and all-LOD images were viewed. The shading result is not an improvement; no V6 FBX or
Unreal asset was created. Future source work should start from V5, not from this variant.

## V5 native checks and restoration

`/Game/SeaplaneVR/Islands/Island02/LeafClusters_V5` has one mesh and four copied V4 materials.
The two pinned V4 textures are reused without reimport or alteration. Material graphs
are copied unchanged. All four FBXs and all four native readbacks pass exact source
position/UV/normal correspondence. No collision is introduced; HISM/dithered-LOD usage
and LOD screens remain explicit. Shader compilation and saves pass.

Unreal20824 compared V4 and V5 in two close frames,29.43467seconds. Twelve trial instances
were switched; the other20groups were temporarily hidden in both conditions. The callback
restored all822 original plants, mesh/material bindings, visibility, camera/throttle and
the observed scene. Separate STATUS returned inactive. This is a still comparison, not
played movement, a LOD-transition test or native90Hz qualification.

Unreal's first launch was correctly blocked by the owner guard just after Blender14516
stopped. Fresh CIM/listener inspection found no remaining owner; launch then succeeded.
No overlapping owner was started. Later clean editor shutdown exceeded the first10-second
host wait, then exited normally. Blender24248 authored V6, saved/reopened clean and closed.
Host exits are verified, with no editor, GPU owner, callback or unsaved work left.

All14V3/V4 package hashes and production map hash remain exact. Native preservation
passes529home actor records,1697original package hashes and41owned island actors. The saved
map remains Water_V3/V11/Canopy_V2, with all822 original trees and the compact lagoon/arch/
jetty foundation. No rollout, current package, fresh-editor prototype qualification,
performance or final AAA acceptance is claimed.

`raw.zip` retains source control and render receipts, V5 native import/readback/comparison/
restore/close evidence and the helper versions used. `archive.json` pins both source
Blends and the five V5 packages. Every archive payload hash and ZIP CRC is verified.
