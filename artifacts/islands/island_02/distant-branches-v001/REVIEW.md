# AAA190 — distant twig geometry prototype

The playable environment remains H182, including the softer, broader cliff caustics
and the H181 home-island refresh. This prototype is saved **unassigned**. It retains
the reviewed canopy but did not demonstrate a useful total-scene performance gain.

## Geometry and verification

The canonical distant model contains 8,116 triangles: 1,637 trunk, 3,429 twigs and
3,050 leaves. The Blender mesh is triangle soup. Index connectivity incorrectly
suggested 3,429 separate components; exact-position connectivity establishes 1,125:
1,116 tiny three-face, four-position tapered cones and nine compound components.
The original index-based inspection is retained, superseded by `topology-summary.json`.

For 1,080 sufficiently thin cones, the derivative retains one original triangle plus
its reverse winding. Back-face corners come from the corresponding original opposite
sides; smooth normals are not arbitrarily negated. No twig component is deleted.
The effective component branch material is one-sided, confirmed in the live editor
and again after fresh restart. Mesh default materials and component overrides differ;
`current-wind-materials.json` records the effective overrides, while
`asset-default-materials.json` records the unused mesh defaults.

The far model becomes 7,036 triangles, a 13.307% reduction. Its maximum positional
surface change is 2.868 mm before instance scaling. This is a continuous positional
bound: the candidate is an original convex triangle, and the distance to it on each
original triangle is bounded by the original vertices. Independent Blender BVH
measurements verified the saved geometry. It is not a bound on interpolated UVs,
normals, wind deformation or pixels. A nominal transition pixel estimate is recorded
as a design aid only; actual HISM traversal, nonuniform scales and projection matter.

Source `DistantBranches01.blend` was saved, reopened, measured and exported through
official Blender MCP. Source SHA is `e7066b93bf88d2dae98ba7c77d93df1d7942a449eaf4b35621baa53cc4c4c88c`.
The original TwigContinuity source remains unchanged.

Native `/Game/SeaplaneVR/Islands/Island02/DistantBranches_V1Trial/SM_Island02_DistantBranches01`
has LOD counts `[258427, 7036, 8116, 8116]`. Only held LOD1 changes. Near and unused
lower-LOD buffers are exact; the LOD1 trunk and leaf render buffers are exact.
Every imported oriented triangle matches exported positions, winding and UVs; maximum
normal quantization error is 0.358 degrees. Bounds, thresholds, materials, collision,
wind, shadow and plant policies remain unchanged. It was saved explicitly and verified
in fresh editor 14652 against all four full render-buffer signatures and metadata.
Asset SHA: `7d3440d98f18d390bc54665a7962e3af89d3f7ec703f68928757731a7e03226c`.

An initial import verification assumed valid vertex colours and stopped with a
`KeyError`. Neither original nor derivative contains them. The partial import was
inspected and recovered without reimporting. The failed snapshot is retained.
A later read-only material inspection called an unavailable statistics API; its
failed receipt is retained and the graph-only retry succeeded. Neither failure
changed production assets or the saved world.

## Actual native appearance and cost

The temporary pilot replaced one home component containing 281 trees. Three native
still pairs were reviewed: distant exterior, closer exterior and inner approach.
Two twelve-second camera moves were captured at 24 sparse points each; every actual
camera position matched the native motion record. Pairs 004, 007 and 022 were viewed.
These retain comparable canopy fullness and outlines without obvious missing limbs.
Local foliage pose/lighting differences remain; no pixel-identity, continuous-video,
absence-of-flicker, gameplay or headset approval is claimed.

The fixed inner-approach A/B/A trial measured 600 frames per phase after eight-second
warmups. Baseline GPU median was 46.117475 ms; pilot 46.038550 ms. The 0.078925 ms
(0.171%) difference is smaller than 0.609% bracketing baseline drift. Do not expand
this small reduction to the remaining seventeen variants on that evidence.

One native foliage frame confirms the pilot's LOD1 branch section uses 2,349 triangles
per gathered instance, including main and shadow batches. These are HISM gather
batches before final GPU culling, not exact rasterized geometry or unique plant counts.
As documented in AAA189, D3D11 indirect foliage triangles are absent from the reported
RHI primitive counter. Identical RHI counters do not establish unchanged foliage work.

## Preservation and next action

Both editors and Blender closed; all 625 world actors and settings were restored.
Map, built data, current package receipt, both launchers, 21 original meshes,
18 source variants, prior four prototypes, 19 unrelated tracked files and 31 external
files match their recorded hashes. Raw native buffers and all three owned process
receipts/logs are retained in verified archives. No new playable package was needed.

The effective breeze graph already evaluates its trigonometric waves as uniform
expressions; do not propose moving per-vertex trigonometry out again. Next inspect
the far-leaf radial-normal expression (`Leaves03`, `MaterialExpressionCustom_2`).
Its pre-normalization vector appears affine in pre-skinned position for fixed instance
and bounds inputs. Resolve the Bounds space and exact Lo/Hi output indices first.
Then test whether that affine calculation and instance transform can move through a
VertexInterpolator while normalization and TwoSidedSign blending remain in the pixel
stage. Prove the expression split numerically under the existing nonuniform instance
transforms before a separate compiled material pilot. Require actual native moving
appearance, fresh reopen and a relevant bracketed timing gain. Preserve geometry,
coverage, density, shadows, wind, bounds and thresholds. This is a hypothesis, not an
accepted change. Full AAA, played route and headset performance remain open.

The system drive filled during the final GAME-STATE write, truncating that file.
Its unchanged prior history was recovered from `af0339691`, combined with this stage,
and atomically restored and verified. No previous checkpoint history was lost.
The current prototype and four prior unassigned native prototypes were moved to
D-backed junctions at their original project paths, with every asset hash verified.
`native-storage.json`, `prior-prototype-storage.json` and `checkpoint-recovery.json`
retain the storage/recovery evidence. C remains low on space; use D-backed destinations
for further generated assets. The first proposed move/delete-empty-folder command was
automatically rejected; a checked directory move requiring no separate deletion worked.
