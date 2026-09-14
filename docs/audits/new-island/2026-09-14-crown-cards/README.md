# Natural canopy: corrected controls and leaf-card study

The compact island, cosy enclosed lagoon, navigable arch and floating jetty are retained.
The production map still uses twelve natural Crown V2 trees among810 coarse plants.
Crown V3 is a saved, unassigned experiment. It has fewer triangles and similar appearance,
but this comparison does **not** establish a total GPU improvement. NI-AAA remains active.

## Visual result

- [Retained close view](retained-close.png) and [card candidate](cards-close.png) are actual,
  matched Unreal1280x900 frames. The candidate keeps the natural silhouette and fullness;
  slight leaf/shading differences remain. Surrounding angular clumps are unchanged.
- [Retained aerial](retained-aerial.png) and [candidate aerial](cards-aerial.png) show only
  small differences for this twelve-tree pilot. The remaining coarse canopy and hard shadows,
  nearshore transitions, small bright water-edge lines and unfinished beach/jetty remain.
- [Source comparison](source-comparison.png) and [four source LODs](source-lods.png) support
  the native review. Enlarged distant leaves are inherited from V2; these stills do not
  establish motion/LOD shimmer or stereo quality.

Two complete native comparison runs each captured six views: close,65m distance and whole
island, both conditions. All822 plants remained visible. They restored their original
bindings, camera/settings and numeric poses, then reloaded the saved map cleanly.

## Source and asset changes

The retained V2 leaf outlines account for240077 of258676LOD0 triangles. V3 replaces complex
leaf faces with UV-fitted quadrilateral cards, preserving the existing triangle faces and
all wood/branch geometry, UVs and normals. It keeps the existing leaf population rather
than thinning branches. Positions and custom normals are fitted separately. Maximum
position fit residuals are1.823/2.361/3.175/4.721cm across LOD0..3; this is a source
approximation, not a claim of identical leaf geometry or shading. Median covered UV area
increases1.507x, so fewer triangles may increase masked overdraw.

| LOD | Retained V2 triangles | V3 card triangles |
|---|---:|---:|
| 0 | 258676 | 83502 |
| 1 | 130013 | 42430 |
| 2 | 67088 | 23294 |
| 3 | 29328 | 11834 |

V3 source SHA256`77ad5a54f5160ea2c1444bbb3e56bf29f00a71fa697fd64d0f01949add06d9c3`.
The Blender source was saved, reopened and checked clean. Source/export correspondence
and native readback pass for all four LODs: zero position discrepancy, UV correspondence,
no zero normals, maximum packed native normal difference0.381591degrees. Explicit native
bounds extensions contain all four LODs. Three island-only material copies compiled and
saved; source textures/material design were retained. No C++ or Blueprint definitions changed.
Native assets live in`/Game/SeaplaneVR/Islands/Island02/CrownPrototype_V3`.

## Corrected comparison and restoration

Historical mesh-only timings are provisional. The repaired harness refreshes the unchanged
instance transforms after each mesh assignment, then waits for editor ticks. It checks
aggregate native component bounds against independently transformed mesh boxes, plus six
small face-box probes per tree:72 spatial controls for every condition and restoration.
No timed CSV frames start before these checks pass. The analyzer verifies the actual mesh
for each condition, all controls, six complete CSVs, and the separate reload receipt.

First retained-close comparison completed all samples but failed the clean-map requirement:
same-pose HISM refresh marks the map dirty. Its original FAIL is preserved. Full scene
comparison then exposed serialized transform-hash differences from tiny numerical round
trips. Recovery checks every target pose numerically below1e-10 before normalizing only
that target's transform hash for the full scene comparison. No other actor property or
comparison tolerance is relaxed. The verified task-owned map change is discarded by
reloading the unchanged saved map; dirty flags are never blindly cleared.

Subsequent runs explicitly finish memory restoration, then perform a separate verified
reload. Their original/restored scene records and package snapshots are archived. The
first retained-close run predates the full package snapshot addition; its recovery verifies
the saved map, protected home packages, both pinned mesh/material sets and all packages
across reload. Do not misstate that exception as a complete start-to-end package snapshot.

## Desktop measurements

Every row below comprises six balanced240-frame CSV samples,230frames retained per sample
after trimming five at either end. RTX3070, D3D11 SM5 WindowsEditor, mono, automatic foliage
LODs, screen percentage100. These are editor diagnostics, not a package, played flight or
PSVR2/native90Hz acceptance. All figures compare only the same twelve placements.

| Comparison | View | Three candidate-minus-baseline GPU median differences |
|---|---|---|
| Retained natural V2 versus coarse originals | Close | +0.32465 / -0.55245 / -0.61070ms |
| Retained natural V2 versus coarse originals | Aerial | +0.02550 / +0.08670 / -0.14375ms |
| Card V3 versus retained natural V2 | Close | -0.13830 / +0.14075 / +0.70510ms |
| Card V3 versus retained natural V2 | Aerial | +0.05855 / +0.15420 / +0.09785ms |

Card V3 reduces aerial base-plus-prepass medians by0.18985/0.19670/0.19305ms, while shadow
medians increase0.04555/0.03945/0.02250ms. Total GPU medians are slightly higher in all three
aerial pairs. Close results vary substantially. Neither a net speed win nor a rollout
budget is established. Keep the full CSVs, not just triangle counts or selected passes.

## Saved state and continuation

Production map SHA256 remains
`06228492149f979a86462e02fd55dab974677d1a8be6a1b9c0aea9484193e886`.
TerrainV25, SurfaceV6, WaterV5, canopy-v013 and all822placements remain retained.
The new V3 prototype was never saved into the map. Unreal19496/20348 and Blender14472
exited; process/listener checks confirm no owner remains. Existing engine warnings and
the old public package remain; no new final delivery or device approval is claimed.

Next, resume AAA-05 from GAME-STATE. The corrected controls now allow a bounded broader
natural-canopy trial against the coarse trees. Target the79-tree broadleaf_a family
(12retained plus67coarse) with source-fitted variants and unchanged placements. Use retained
natural V2 as the art baseline; keep card V3 unassigned because it did not establish a net
performance improvement. Inspect whole-island/water-level views and measure the entire
candidate cohort before retention. Do not repeat the unchanged twelve-tree timing loop,
replace all822 at once, or restart the accepted compact island/arch construction.

[raw.zip](raw.zip) contains177payloads plus its manifest,71736861bytes.
SHA256`338d26433d87abba8371f065db926178006965c0029fc0d1702a032643cb7b67`.
All payload hashes and ZIP CRCs verified; exact source/native checkpoint files are pinned
in the manifest and archive-verification.json. Original failures, current helpers, executed
runtime snapshots, CSVs, source/native frames, startup and closure records are preserved.
All33checkpoint source/native/archive/image files match their working bytes, staged Git
blobs or LFS pointers, and local LFS objects. See checkpoint-verification.json.
