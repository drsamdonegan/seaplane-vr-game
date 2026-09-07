# Corrected forest: distance appearance and rendering cost

The saved 64-tree trial remains a partial improvement, unsuitable for broad replacement in its current form. The crowns look thin from 30–180 m and meet the old coarse forest at a conspicuous boundary. Three native visibility comparisons at 80 m measure an additional **1.72, 1.73 and 1.80 ms** of GPU time when those 64 trees are visible. This is a measured component visibility difference, not a per-tree cost or a prediction for the whole island.

No assets, instance poses, bindings, map or configuration were saved. The trial remains **2/3 visual cycles**. All 334 observed actors are restored, all 1,215 Content package hashes remain unchanged, and the six unrelated tracked files are preserved. Editor 39300 closed normally at 02:58:54 Sydney on 8 September; its exit code was unavailable, so normal shutdown is supported by the close request, process absence and native shutdown log.

## Native evidence

The production map was loaded through Unreal MCP with D3D11/SM5, NoHMD, an RTX 3070, driver 560.94 and a monoscopic 2038 × 788 viewport. Screen percentage was explicitly 100; automatic foliage LOD remained enabled. This is editor rendering evidence, excluding gameplay, physics, packaged runtime and PSVR2 stereo. CSV's 1920 × 1080 system-resolution metadata is not the viewport size.

Each static view received four seconds of warm-up and approximately six seconds of native CSV profiling. Five initial and final frames are excluded from the summaries to remove capture boundaries. The final CSV header includes columns first encountered during capture and is authoritative.

| Distance to fixed target | Native frames / retained | GPU median | GPU p95 |
|---|---:|---:|---:|
| 30 m | 320 / 310 | 18.47 ms | 20.73 ms |
| 80 m | 292 / 282 | 20.26 ms | 22.43 ms |
| 180 m | 302 / 292 | 19.58 ms | 21.55 ms |

Base pass, shadow depth and prepass account for much of the observed GPU work. A second experiment alternated only the trial HISM's visibility three times at the same 80 m camera, with the same warm-up and sampling periods. Visible medians were 20.25–20.27 ms; hidden medians were 18.45–18.54 ms. Visibility, camera, Game View, editor background throttling and CVars were read back after restoration; complete before/after world observations agree. These short editor samples cannot pass native 90 Hz or establish production performance scaling.

The camera sequence advances over 1,179 distinct native engine frames. Serial MCP captures retain 46 images from 30.39–180 m with native camera metadata, FOV 90 and no annotations. The roughly 1.5 fps image sampling documents distance appearance; it cannot establish continuous transition smoothness or stereo stability. Actual per-instance selected LOD was not exposed by the collected CSV stats. No whole-crown disappearance is apparent in the reviewed key frames, but fine foliage becomes increasingly fragmented and the shelf-like planting remains conspicuous.

![Near native view, approximately 30 m](near.png)
![Middle native view, approximately 79 m](middle.png)
![Far native view, 180 m](far.png)

## Retained failures and limits

- The first inspector incorrectly iterated the scene helper's tuple of dictionaries. It failed before mutation; the corrected native inspector passes.
- Two profiling preflights stopped before mutation on Unreal's unexported EditorPerformanceSettings Python class and property alias. Loading the installed class by path and using its native `bThrottleCPUWhenNotForeground` property resolved them.
- High-resolution capture calls synchronously prepare shaders and can pump Slate callbacks recursively. The first attempt produced 69 requests but one file; its restoration PASS is explicitly excluded as visual evidence. A reentry guard fixed the callback problem, but the second attempt still stalled about ten seconds per image and correctly failed completeness. Six D3D11 internal-compiler errors concern `FDebugViewModePS` during this screenshot preparation; no scene material was edited or saved. Serial native `CaptureViewport`, which does not perform that preparation, produced the accepted sequence.
- Saved source/import/material/persistence checks from earlier campaigns were not repeated. No C++ changed and no runtime test suite was run for this diagnostic.

## Next work

Keep the current 64-tree trial as the best saved partial result. Improve crown coverage and the cost of distant foliage before expanding it. Source preparation should use Blender MCP and retain the proven material roles, source UV/mask correspondence and original roots/heights. Evaluate an efficient distant canopy representation against the retained near/mid/far views; verify its source bounds and silhouette before native import. Any visual refinement of this trial consumes its remaining **third** cycle, with native pixels and a comparable cost control required before saving. EF3/EF4/EF10 remain parked at 3/3; no cap resets. Continue independent shore, pier and aircraft finishing if the canopy candidate cannot improve within that cap.

Raw native captures, CSVs, process logs, failed controls and exact helpers are in [evidence.zip](evidence.zip), indexed by [index.json](index.json). Read [performance.json](performance.json), [motion.json](motion.json) and [preservation.json](preservation.json) for machine-readable scope and checks. The full AAA environment, current combined package and actual PSVR2 journey remain open.
