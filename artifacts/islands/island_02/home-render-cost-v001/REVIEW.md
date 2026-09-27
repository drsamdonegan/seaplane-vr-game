# AAA183 — home-island rendering cost

Production stays at H182 (`a96a6f5b5`): the softer flowing cliff light, refreshed home
island and sky seam correction remain in `new-island-sky-seam-1` on both launchers.
This pass identifies optimization targets; it does not ship a performance improvement.
All diagnostic switches and component changes were restored, the complete 625-actor
world was compared and reloaded, and the editor closed without saving scene changes.

## Packaged comparison

Existing H182 package, native 1600×900 captures, fixed home-water camera,
600 actual CSV frames per phase. Baseline pair drift: 0.334%.

| Diagnostic | Median GPU ms |
|---|---:|
| Baseline before | 26.320 |
| Force foliage LOD1 | 39.633 |
| Hide instanced scenery | 7.905 |
| Force global LOD1 | 27.272 |
| Hide dynamic shadows | 18.073 |
| Baseline restored | 26.408 |

Console logs verify the actual settings and their restoration. Missing shadow-pass
CSV columns in the shadow-off phase are recorded as null, not zero. The instance
switch covers 43 home components / 6,427 instances, not just trees.
See `comparison.json` and the runtime receipts in `native-evidence.zip`.

## Native component isolation

Editor 16452, serial Unreal MCP. Five phases per experiment: baseline / variant /
baseline / variant / baseline. Each phase warms for 8 seconds and records 600 CSV
frames, with exact start/end camera checks. The editor viewport has a different
resolution and framing from the packaged capture: compare within each experiment.

| Diagnostic | Bracket baseline ms | Variant ms | Difference ms | Bracket drift |
|---|---:|---:|---:|---:|
| Hide 21 canopy groups / 4,695 plants | 35.238 | 15.150 | 20.088 | 0.358% |
| Hide 22 other instance groups / 1,732 instances | 35.329 | 32.251 | 3.079 | 0.157% |
| Disable canopy world-position offset | 35.461 | 28.663 | 6.798 | 0.536% |
| Disable canopy shadow casting | 35.326 | 27.828 | 7.498 | 0.224% |

These are non-additive marginal diagnostic costs, not safe optimization savings.
The historical phase name `wind_disabled` disables **all** world-position offset
(WPO), including the root-fitting path. It is not a pure wind-only measurement.
Root custom-data defaults and values were not inspected in this pass, so the root
path must not be assumed inactive on the home island. Component WPO disable distance
is currently zero on all 21 groups. All inspected LOD/cull/shadow settings and mesh
triangle counts are in `native-inventory.json`.

Source evidence: UE5.8 `LocalVertexFactory.ush:1016–1027` supports a per-instance WPO
distance test outside GPU instance culling on feature levels above ES3.1;
`StaticMeshComponent.h:155–158,485–493` exposes the setting and setter. This establishes
an available mechanism, not a tested optimization or a guarantee of visual continuity.
No engine or rendering configuration was edited.

## Visual review and limits

Actually opened: packaged baseline before/after, instances hidden, forced foliage
LOD1 and shadows hidden; native restored home-water image 2. The restored scene
retains its limestone, turquoise water, canopy, beach, pier and aircraft. Removing
shadows visibly flattens the canopy lighting, so it is unsuitable as the final fix.
The global-LOD diagnostic image and every intermediate editor frame were not
visually reviewed. Still-image review does not establish wind continuity.

There were 3,600 packaged CSV frames and 6,000 editor CSV frames. Neither these mono
measurements nor the restored screenshot establish headset performance or route
acceptance. SDK session cleanup printed HTTP202/empty termination warnings after
successful native replies; complete native receipts and process exit are verified.

## Next bounded experiment

Focus on canopy vertex deformation and shadow work. First inspect the current
root-fitting graph defaults and actual per-instance custom data. Then prototype
home-only distance-aware wind/deformation, retaining root contact, near movement,
all plants, silhouettes, surface materials and shadows. If a native WPO cutoff is
used, prove the root path safe and review moving approaches across the transition.
Measure the candidate against bracketing baselines before any saved-map/package
change. Do not repeat broad visibility/LOD diagnostics or revive previously rejected
far-crown transitions (see foliage-edge-v001/AUTHORING.md).

No new package is needed for this diagnostic-only pass. The full AAA goal remains
active; final art feedback, played-route review and headset performance remain open.
