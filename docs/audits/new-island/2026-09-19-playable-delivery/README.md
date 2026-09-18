# Trees, beach and water in the current packaged game

2026-09-19. **Current build: new-island-cove-reflections-1.** Both existing local PSVR2
launcher selectors now choose this verified art review build. Prior archives remain intact.
The complete CoveIntegration01 scene is the production Journey map: fuller wooded rim,
detailed beach and ground, turquoise lagoon, warm local cove light, restrained camp and
weathered barrel jetty. Accepted cliffs and authored gameplay systems are unchanged.

![Current packaged island](reflection-whole_island.png)

![Current beach and floating jetty](reflection-camp_arrival.png)

![Current lagoon from the beach](reflection-beach_to_water.png)

Additional current views: [overhead lagoon](reflection-lagoon_overhead.png),
[offshore approach](reflection-offshore_approach.png), [arch passage](reflection-arch_passage.png),
[inner wall](reflection-inner_wall.png) and [canopy detail](reflection-canopy_detail.png).

The missing lagoon reflection build data has been repaired through the native Build
Reflection Captures action. All eight actual packaged images were inspected: the warning
is gone without hiding screen warnings. The arch and beach comparisons show deeper turquoise
water replacing the pale band across the far lagoon. See the original [arch](arch_passage.png)
and [beach](beach_to_water.png) images. This fixes the missing capture; it does not finish
water polish. The strong shadow boundary, sea/lagoon join at the arch and patterned ripples
remain visible. Stylized leaf cards and close barrel facets (INT-03) also remain.

The complete saved world and extra material, light, caustic and canopy fields matched after
a fresh editor reopen: 584 actors, 21 plant groups, 1,162 instances. Native build, nine-map
cook, source/stage/archive inventories, direct island dependencies and normal packaged
startup passed. The eight-view run exited zero and captured eight complete 600-frame CSVs;
actual native camera poses and 1600×900 resolution were verified. Only a separate debug
spectator moved. No player or aircraft pose was changed for the review.

| Packaged view, 600 frames each | Median GPU | GPU p95 | Median change from prior build |
|---|---:|---:|---:|
| Whole island | 10.3445 ms | 10.6465 ms | +0.1143 ms |
| Lagoon overhead | 11.2845 ms | 11.3950 ms | -0.0773 ms |
| Offshore approach | 8.1101 ms | 8.1767 ms | -0.0584 ms |
| Arch passage | 10.2343 ms | 10.3280 ms | -0.0118 ms |
| Inner wall | 8.0189 ms | 8.1060 ms | -0.0113 ms |
| Camp arrival | 7.2714 ms | 7.3575 ms | -0.0174 ms |
| Beach to water | 11.4381 ms | 11.9757 ms | -0.0241 ms |
| Canopy detail | 11.1821 ms | 11.2752 ms | -0.0133 ms |

Monoscopic D3D11/SM5 on RTX 3070. These matched diagnostics show no large GPU cost change
from rebuilding reflections, but do not establish a statistical speedup. Three median
views still exceed 11.1 ms. Beach basepass is 6.0723 ms; overhead shadow depth is 3.4151 ms.
Measure these before reducing the approved canopy or global quality. Earlier editor
timings use another viewport/workload and cannot establish a speedup here. This is not
90 Hz, headset, normal-control, flown-arrival or final visual acceptance.

Native repair recovery: map and BuiltData saved, then the first editor crashed on reload
because the Python helper retained a UPackage reference. The helper now saves and returns;
an independent fresh editor reopened and verified both files. That editor closed before
the new build. During reflection building, the engine CustomDepthWorldUnits debug-view
shader reported a D3D11 compiler error/fallback; its log is retained. No authored material
or Blueprint compile was changed or claimed to pass. Independent package build/log checks
and the rendered game passed.

Earlier failed capture attempts are retained in the first evidence archive: a macro path
without the engine-required Binaries substring, and an eight-view run cancelled while
excessive CSV display logging drained at shutdown. The working helper suppresses only
profiler display verbosity; camera receipts, CSV metrics and screen warnings stay available.

Current archive: D:/SeaplaneVR-Builds/new-island-cove-reflections-1/archive/Windows.
Map SHA256: bd49d0d86c0bfba43d16bb74433b0c79d0951189af368c38e21bd3fac45bd57f.
BuiltData SHA256: 148e438ff455bf0e38e27abe7cba44cdf4364ba0e2d22675b210fd6b03b11589.
Package receipt SHA256: 1dbc1cc4bb433a37ee21856b5f36d86686d2ebe18316da12b8f2c921bff31825.

[Current metrics](reflection-runtime-metrics.json), [matched comparison](reflection-comparison.json),
[startup](reflection-startup-contract.json), [cook dependencies](reflection-cook-verification.json),
[archive recheck](reflection-package-reverified.json), [native manifest](reflection-manifest.json),
[selector changes](launcher-reflection-selection.json), [launcher dry-run](launcher-reflection-dry-run.json)
and [reflection evidence](reflection-build-runtime-evidence.zip) retain current proof.
reflection-evidence-manifest.json verifies all retained archive entries and copied bytes.
The earlier native-build-runtime-evidence.zip/evidence-manifest.json and unprefixed images
retain the original integrated-1 review, not current reflection results.

261 protected files and all seven unrelated edits remain byte-exact. Two authorized local
launcher selectors changed only their packaged-build path; both transitions retain prior
bytes/hashes. The canonical map and reflection BuiltData are intentional changes. No editor,
game, Blender process or MCP listener remains. NI-AAA remains ACTIVE, classification PROGRESS.
Next: refine water at normal viewing angles, measure base/shadow costs, then verify the
normal flight, offshore landing, arch taxi and jetty arrival and obtain user visual review.
