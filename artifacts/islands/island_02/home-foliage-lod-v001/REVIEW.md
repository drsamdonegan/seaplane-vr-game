# AAA189 — actual foliage draws and packaged GPU material cost

**Pause the near-leaf rollout. Target the current distant wood/branch model next.**
Two actual packaged scene profiles show much more time in wood/root and distant-leaf
materials than in detailed near leaves. This diagnosis changes the next authoring
step; it does not ship a performance change or complete the AAA goal.

## Corrected counter interpretation

The H188 pilot showed no total-GPU gain. Its unchanged `RHI/PrimitivesDrawn` counter
does **not** show that near leaves were absent. In installed UE5.8.2 D3D11 source,
indirect draws increment only draw count; direct draws also increment primitive and
vertex counts. This limitation was already documented in AAA137 and must remain in
the active checkpoint. See `engine-findings.json` for exact files, hashes and lines.

Epic's `foliage.LogFoliageFrame` provides stronger LOD evidence. Native editor9616
captured five original H186 approach poses, a close B04 control, and two pilot controls.
The first two approach samples gathered mature LOD1 only; the three inner samples
gathered both LOD0 and LOD1, including shadow frusta. The pilot close-up gathered the
expected reduced near leaf sections. These are HISM batch counts **before final GPU
culling**; they are not unique plant counts or exact rasterized work. Do not sum
section instance counts as plant counts or equate these totals with RHI counters.

The log prefix uses game-frame counter modulo1000, not the captured render-frame
counter. The initial parser's one-prefix-frame assertion was corrected from engine
source. One diagnostic command selects one render frame, while worker logging can
span several game-frame prefixes. Raw logs are preserved.

## Packaged GPU evidence

Editor `ProfileGPU` caught UI-only frames, even with bounded viewport invalidation.
All four editor snapshots are explicitly excluded. The current H182 packaged game
then captured two real scene profiles with per-material events. The 600 CSV camera
samples verify the two actual positions/directions and1600x900 resolution. Profile
frames321/921 match the scheduled captures within their stable camera windows.

| Snapshot | Total GPU | Depth prepass | Shadow depth | Base pass | Velocity pass |
|---|---:|---:|---:|---:|---:|
| Home lagoon, pose719 |26.66ms|3.43ms|8.29ms|10.04ms|3.27ms|
| Inner approach, pose360 |35.33ms|5.55ms|11.62ms|11.63ms|5.16ms|

Approximate sums of terminal material-event timings over the four main passes:

| Material group | Lagoon | Inner approach |
|---|---:|---:|
| Wood and roots, all relevant tree detail levels |7.95ms|12.39ms|
| Mature distant leaves |6.87ms|9.21ms|
| Mature near leaves |no matching events in this snapshot|1.31ms|

These are two diagnostic snapshots with profiling overhead and0.01ms rounded events,
not repeatable optimization savings, exact additive budgets, continuous-route timing
or headset results. Names can be truncated. Near/far leaf classification comes from
the actual family material-slot inventory. Native editor and packaged view dimensions
differ; their LOD counts must not be treated as identical just because poses match.

The current held distant model has8,116triangles:1,637trunk +3,429twig/branch +3,050leaf.
Wood is62.42% of that geometry. AAA137 already replaced the heavier trunk with an
authored lighter one and measured a gain. The branch section is unchanged from that
stage. Combined with the current material timings, this makes a bounded distant
branch geometry prototype a better next test than expanding near-leaf tessellation.
It remains a hypothesis requiring measured improvement and visual review.

Reviewed both packaged PNGs. They retain the current turquoise lagoon, pale cliffs,
canopy, jetty and plane. No new visual change was introduced. This is not fresh user
approval or continuous-motion acceptance.

## Runtime lifecycle and preservation

Package22324 kept writing detailed profile output after the launcher's180second
watchdog expired. It was observed alive and progressing; it was not restarted or
killed. It finished before the follow-up acquired a process handle. The complete log
records requested exit status0, engine shutdown and log closure; the process is absent.
**The native OS exit code is unavailable.** This diagnostic therefore claims verified
artifacts and logged graceful shutdown, not a captured exit-code0 package test.

Native editor9616 freshly reopened all four saved near-leaf prototypes and verified
their full buffers/metadata. The original625-actor world and profiler settings were
restored before closing. Both owners are absent. Production map/builtdata, package,
two launchers,21originalmeshes,18originalsources,four unassigned prototypes and
19tracked/31external unrelated files retain their hashes. Raw logs, commands, owner
receipts and results are in verified archives. One automatic MCP resource-template
discovery request was unsupported at startup; all intended operations completed.

## Next action

Inspect AAA137's held-LOD assembly and corresponding original Blender sources, then
author **one separate distant branch/twig prototype** using Blender MCP. Preserve its
entire near model, distant leaves, already-light trunk, canopy density, wind/shadows,
materials, collision, original bounds and LOD thresholds. Establish a projected
silhouette/error budget at the actual approach distances before reducing geometry.
Compare native close/transition/approach motion and bracket relevant GPU timings.
Only expand variants if a meaningful gain survives that review. Do not revive forced
LOD, arbitrary bounds, thinning or shadow-removal trials. Keep H182 as playable until
a fully verified replacement is ready. Full AAA, played route and headset remain open.
