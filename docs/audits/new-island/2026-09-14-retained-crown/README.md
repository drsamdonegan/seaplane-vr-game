# Retained natural-crown pilot — 2026-09-14

Twelve natural Crown V2 trees are now saved in the production island through canopy-v007.
The remaining810 plants, all822 source placements and18terrain objects are preserved.
The compact enclosed lagoon, roofed navigable rock arch and floating barrel jetty remain.
This is a small retained art improvement; the environment is still well below the AAA brief.

- [Original close view](baseline-close.png) and [candidate close view](candidate-close.png):
  actual frames from the full-scene camera runs, with all822 plants visible.
- [Saved pilot after reopening](retained-close.png): the finer crown is visible among the
  original coarse trees. This fresh1280x900 capture has a different viewport aspect ratio
  from the2038x788 motion diagnostics; do not treat it as a pixel-aligned A/B frame.
- [Compact island](compact-island.png) and [rock arch](rock-arch.png): actual native views
  after assignment. Repeated cliff terraces, soil streaks, offshore seams, coarse remaining
  foliage and unfinished beach/jetty/light remain obvious. These images do not imply approval.

## Saved state and verification

| Asset | SHA256 |
|---|---|
| canopy-v007/DriftwoodCove_Canopy.blend | aeb0dcf95347fcd0f7af1a3e2784289b46be5ee956646d02707b846896ef14f5 |
| L_IslandJourney_V1.umap | cd8ea864559615d516d36199e35e3f5327ee691d5d41eada15d11c505369b3f6 |
| CrownPrototype_V2/SM_Island02_Crown_A.uasset | 90e329f4bc029f53059ddb20a8332e679312559793216f0b753904122306858d |

The source was authored through Blender MCP, saved and reopened clean. The native pilot
uses existing actors, stable placement identities and three Crown V2 materials. A fourth
unused component override remains explicitly empty. Blueprint definitions were unchanged.

SAVE-1 under24488 and fresh AUDIT-1 under2520 pass all822 roots, HISM bounds/spatial queries,
105terrain contacts,19depth controls,7route sweeps,16jetty contacts,69terrain material
bindings and water/depth/reflection verification.529home actor records and1697original
package hashes are preserved. These are static native checks, not a played flight/taxi test.
The fresh geometry-1 host check passes all4LODs with unchanged triangle positions, UVs and
normals after the bounds-only edit. LOD triangle counts are258676/130013/67088/29328.

Blender4924 and Unreal6624/24488/2520 exited; host process/listener checks verify no owner.
No C++ or Blueprint code changed. Python compilation and scoped whitespace checks pass.
Executed placement-helper bytes are archived separately from the same code normalized to
LF for a focused Git diff. The original Blender authoring script was reconstructed from
the recorded edits and its complete SHA256 verified against the source manifest.

## Motion and performance limits

Baseline motion-2 restored64frames in46.54250s; candidate-1 restored65 in46.81562s.
Both kept all822 plants visible, hid no groups, and restored bindings, poses, camera,
CVars and saved package bytes; separate STATUS calls returned inactive. Sampling is
roughly2fps, useful for gross camera/distance review, not shimmer, stereo or gameplay proof.

The historical cost runs each contain six balanced240-frame native CSV captures, with
five frames trimmed from either end and230 retained per condition. RTX3070, D3D11 SM5,
WindowsEditor, monoscopic, screen percentage100; hardware/settings are recorded in each CSV.

| View | Three candidate-minus-original GPU median differences | Candidate GPU medians |
|---|---|---|
| Close | +0.14910 / +0.37375 / +0.18275ms | 7.34930 / 7.32775 / 8.26160ms |
| Aerial | +0.25975 / +0.22110 / +0.13750ms | 8.21965 / 8.22220 / 8.11610ms |

These are provisional diagnostics before the bounds correction. The mesh-swap harness
did not rebuild/check cached HISM spatial bounds; the later retained-pilot checks exposed
that omission. Its reported restoration covers its recorded scene properties, not those
internal bounds. Correct the harness and measure the final retained mesh before expanding
this pilot. Do not extrapolate twelve-tree cost to822 trees, a packaged game or native90Hz VR.

## Failures and corrections retained

1. First motion capture omitted a camera struct which this engine requires despite the
   optional schema. Capture failed; explicit cancellation restored clean. The corrected
   adapter obtains the current camera and supplies both capture/annotation structs.
2. Pilot APPLY-1 assumed GetNumMaterials included an empty fourth override. It returns
   the three mesh slots; override array length is verified separately. Restoring the
   original mesh exposed stale HISM bounds; failures and bounds diagnostics are retained.
3. Same-transform native batch updates refresh the spatial data. APPLY-2 then rejected
   floating point round-trip differences: positions exactly unchanged, quaternion maximum
   2.22e-16 and scale1.33e-15. The original822-tree verifier passed after restoration.
   The subsequent inspection correctly refused the now-unsaved map. APPLY-3 allows only
   that same-editor, verified recovery and checks round-trip error below1e-10; existing
   source/native placement and gameplay tolerances were not relaxed.
4. CHECK-1 found far-LOD leaves a few centimetres outside imported LOD0 bounds. BOUNDS-1
   saved measured positive/negative mesh extensions, then refreshed HISM instances.
   Native geometry/materials and Blender bytes stayed unchanged. The binding metadata
   amendment pins the corrected native package; pre-amendment metadata and native rollback
   are retained in the control folder. The earlier native package is also in commit815951b9.
   CHECK-2, SAVE-1, fresh AUDIT-1 and full native/source geometry verification then passed.

## Evidence and continuation

[raw.zip](raw.zip) contains411payloads plus a manifest;366708793bytes.
SHA256 `d09680e9f12f8d7ae64b1052fb76672282bffe3beb87a739b8fe0f93f8659715`.
Every payload hash and ZIP CRC was verified. Tracked Blender/map/mesh bytes are pinned in
the manifest rather than duplicated inside the archive. This archive retains failed runs. A source-code snapshot line-ending mismatch was caught
before commit and corrected; the earlier archive is retained in the source control folder
on D: as raw-pre-authoring-script-correction.zip. The scene assets were unaffected.

Continue from [GAME-STATE](../../../goals/GAME-STATE.md). Next address the conspicuous
vertical cliff-crown streaks and offshore seams; inspect source geometry/material slots
before choosing the correction. Main canopy expansion requires corrected spatial-bounds
performance controls. No final AAA, package, played or headset acceptance is claimed.
