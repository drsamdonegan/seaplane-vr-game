# AAA65: mature foliage transition trial

This continues AAA64's rooted upper woodland. The separate saved candidate is
`/Game/SeaplaneVR/Islands/Island02/FoliageEdge_V1Trial/L_FoliageEdge01`, SHA256
`f77c58acf605e501c97f824c4a671a0aa3a0702dcf0f51e4696cc9a9cb12d526`.
Production and both playable launchers remain AAA63. The 18.5 m rickety jetty is
already delivered and remains exact; do not halve it again. NI-AAA remains active.

## Diagnosis and retained change

The actual AAA64 orbit frame 052 showed conspicuous screen-door patches in mature
crowns. The same frozen camera did not. Temporarily disabling foliage.DitheredLOD
removed patches in the sampled diagnostic orbit. That global setting was restored;
the candidate retains the original MSAA4 and normal dither settings.

Local UE5.8 sources explain the temporal LOD transition's whole-pixel clipping:
SceneManagement.cpp (`lod.TemporalLag`, default 0.5 seconds), MaterialTemplate.ush
(`ClipLODTransition`), LocalVertexFactory.ush and HierarchicalInstancedStaticMesh.cpp.
No engine code or console configuration was edited. ForceLOD0 was not used.

SmallEdge01: three copied small-plant materials disable dither, with graphs/settings
otherwise exact. Nine bindings across 589 small plants changed temporarily. Mature
crown dots remained in sampled motion. Rejected and original materials restored.

FarHold01: all 18 mature source variants have identical LOD2/3 arrays; their recorded
native import buffers also match exactly. Eighteen copied meshes set thresholds to
[1, 0.3, 0.1, 0] to skip the redundant final transition. Dots remained. Rejected as
the complete fix, restored original bindings. These copies remain unassigned evidence.

MidHold01: eighteen copied meshes use [1, 0.3, 0, 0]. The original 258,427-triangle
near model and its 0.3 threshold stay intact. Farther trees retain the existing
9,891-triangle model instead of switching to the 8,116-triangle models. The two zero
thresholds remove normal-world selection of those lower models. All four source
models remain stored. Only 18 mesh bindings across 748 mature trees change; the
589 small plants retain their original meshes/materials. All 594 actor records,
instance transforms and custom root data are exact except those bindings.

`mid-geometry-proof.json` compares all four LODs' live positions, indices, normals,
UVs, sections, material slots and collision flags, plus bounds/build settings and
body flags. Original and copied values match for all 18 variants. No new Blender
geometry or placement source is needed: retain CanopyFill03 and its pinned links.

## Visual and timing evidence

The conspicuous patches are absent in the eight reviewed MidHold01 orbit frames
(010, 032, 049–054). Only these samples are claimed, not all 66 frames or every
remaining transition. Close canopy, leaf and inner-wall captures were also viewed.
Near leaves remain angular with hard edges. The inner-wall shot has a thin dotted
diagonal in the sky whose cause was not established; it is not a crown patch.
The unchanged near LOD0→1 transition still requires moving approach review.

At the exact original frame052 camera, 600-frame Original/Mid/Original/Mid GPU
medians were 14.3179 / 14.31485 / 14.2305 / 14.2381 ms. No material median cost in
this view; first candidate maximum 24.1209 ms retained. Mono D3D11 SM5 editor
measurements are not packaged/stereo/90 Hz acceptance. See performance-summary.json.

All four motion sequences and raw timing CSVs are retained. The capture clients
returned exit 0 and complete/restored receipts, followed by the known HTTP202
session-cleanup warning. `visual-review.json` lists only actually inspected images.

## Operations and next action

Official serial Unreal MCP only; one editor owner, no Blender owner this pass.
NewIslandTools.operate prefix `ART_ROCK_PATCH_FOLIAGE_EDGE1_` routes here.
On exact production: INSPECT then LOAD_SAVED verifies the saved trial's world,
40 package hashes and assigned mesh thresholds/counts/materials. VIEW_CANOPY,
VIEW_LEAF or VIEW_INNER can capture it. RESTORE then CLOSE releases the owner.
Historical preparation modes require the original trial map and are not replayed
against an existing destination. Callback status/cancel only while timing/motion runs.

Next: scoped playable delivery of the rooted canopy plus MidHold01, with current
package comparisons, moving close approach and broader performance checks. Preserve
AAA63 rollback and unrelated combat changes. Continue connected seabed shelf work;
played arrival/turning/escape and user visual review remain open. Do not repeat the
three completed diagnostics without new evidence. See GAME-STATE for owner and
fresh-validation status.

## Checkpoint

Native18668 saved/reopened the separate map; fresh2424 verified its exact world,
all40package hashes and the18 assigned mesh policies/materials. The fresh canopy
capture reproduces the retained appearance. Both editors restored production and
closed; no owner/listener remains.371unique protected files,31unrelated files,
2launcher selectors, AAA64 linked source03/rooted map and40newpackages are exact.
An initial reconnect occurred before fresh editor startup finished; waiting for its
loopback listener resolved it without restarting or launching another owner.
