# Final canopy trial — 8 September 2026

**Rejected for appearance. The saved partial forest is restored; this trial is parked at three of three cycles.**

The third trial assigned the prepared clustered pine to the same 64 trees through Unreal MCP. Close geometry remained unchanged; distant geometry used 2,352/1,262 triangles. A uniform scale correction of 1.007685420 preserved the trees' original heights. The final distant view broke foliage into detached dark patches and weakened the tree silhouettes. Its lower cost did not justify that degradation. There was no broad replacement or AAA acceptance.

Saved partial at 180 m:

![Saved partial forest](saved-partial-far.png)

Rejected candidate at 180 m:

![Rejected distant representation](rejected-far.png)

## Native evidence

Seven held-camera views and 48 native moving-camera samples cover the rim, shore, pier, aerial and exterior views. Captures use the ordinary Unreal MCP viewport path at 2038 × 788, FOV90, with the actual camera held during streaming/warmup. The moving path covers 30.417–180 m. Image sampling around 1.5 fps cannot establish continuous LOD smoothness, actual selected per-instance LOD or stereo appearance.

Three independent visible/hidden comparisons at 80 m measured GPU median differences of **1.070/1.101/1.082 ms** for this 64-tree group. The prior saved-partial measurements were **1.724/1.734/1.803 ms** under the same protocol. These are historical editor comparisons, not a paired same-session baseline. Whole-scene candidate GPU medians remained around 19.55 ms on the RTX3070, D3D11/SM5. No per-tree/full-island extrapolation or PSVR2/native90Hz acceptance follows.

Camera, Game View, temporary visibility, diagnostic CVars and throttle were restored. Cost/motion diagnostics preserved the preview world and its existing map dirtiness. Native checks restrict the preview to the one HISM's mesh, materials and height-adjusted instance transforms; all other observed scene fields remain unchanged. All 64 transformed candidate bounds clear the conservative dock/departure prisms. This is no actual flight clearance claim.

## Restored checkpoint

Unreal MCP restored the earlier fine-branch mesh and green leaf material, then explicitly saved the map. Roots and heights restore exactly; quaternion component error is at most 1.755e-8 and scale error 2.340e-7, within the existing float-instance tolerance. Editor 38416 then reopened the saved map and verified all 334 actor observations, zero dirty packages and no rejected-mesh referencers. Both owned editors exited normally.

All 1,219 non-map package bytes remain unchanged, including the five unassigned candidate assets. The map was reserialized after restoration to SHA256 `53383d973a6fa25e238084d533f26390f61ffef9ddf217f3ca59fddcedc19354`; total Content packages remain 1,220. Six unrelated tracked edits remain byte-identical. The guards close further trial mutations. No C++ changed; the asset trial does not justify repeating the unchanged runtime build/test suite.

The evidence archive retains **180 payloads / 192,014,088 bytes**, including executed helper snapshots, native calls, all captures, six CSVs, restoration, fresh audit and process exits. Every archived payload was hash-verified. [Preservation](preservation.json), [performance](performance.json), [motion](motion.json) and [inventory](index.json) retain the exact facts.

Next: the existing pier finishing item has used one of three visual cycles. Inspect its supports and fixed deck detail, preserve the walking surface and moving gangway contracts, then author the bounded second candidate through Blender MCP. Forest/cliff parked caps remain closed. Full AAA quality, current combined package, actual PSVR2 controls/journey and stereo performance remain open.
