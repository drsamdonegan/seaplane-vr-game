# AAA176 — shallow beach blend delivery

The reviewed ShallowBlend01 material softens the artificially dark submerged strip immediately below the beach waterline. Its local irradiance correction fades into the existing deeper-water treatment. Sand detail, dry beach shading, 450cm depth tint, water and flowing cliff light remain unchanged. The separate deeper diagonal bank silhouette remains visible and is not claimed fixed.

## Timing decision

AAA175's short overhead comparison showed a candidate p95 increase. A longer original/candidate/candidate/original comparison now retains 900 frames per stage (3600 total). Original GPU medians are11.57045/11.6373ms and candidate11.56145/11.606ms. Original p95 is13.5055/13.687ms; candidate12.2539/13.5383ms. This does not reproduce a consistent shader-cost regression. No further shader edits were made.

Candidate stage2 row571 reports GPU188.8065ms while that row's frame is8.334ms and basepass1.6415ms. GPU counters can be delayed; these values do not locate the stall's cause. All rows, pass statistics and top-five GPU rows per stage are retained. This is permission to deliver the visual improvement with the pacing issue recorded, not a headset or90Hz performance pass.

## Exact scope and persistence

Only terrain actor Island02_Continuous69_Diagnostic material slots1/3 changed. The independent complete-world comparison passes all625actors, including every other field. No geometry/collision, mesh, water, cliff caustics, home island, plants, jetty or gameplay code changed. The original map is retained in JourneyBeforeShallowBlend.umap.rollback. The qualified graph is ba7b1487a139c3fb4264bd3776f3cfa9bfcde1f5b0dc6b3c8a099d0f69c2a6ec. All parameters, base overrides and explicit texture bindings match AAA175.

Native7408 saved and reopened the changed map; a separate fresh editor23756 verified the whole scene and candidate again. Four viewport images verify the actual camera position, rotation and FOV; the final fresh-shoreline.png was opened. The shallow transition remains softened, with sand and submerged stones readable. The deeper sloping bank is still evident. Both editors exited normally, as did timing owner7060. The clients' session-termination warnings followed successful native quit and are not evidence of an active editor.

The Development build completed successfully in384.34s with0errors and6warnings (flat-HMD warning, MCP licensing notice and four slow-cache warnings, retained in build-warning-review.json). All659 required scene/material/texture dependencies are present in the cook and IoStore response. Source/cook/stage/archive hashes were reverified after runtime.

The packaged shore_float, bank_left, bank_overhead and home_water originals were opened. All2400 CSV rows match the requested camera poses. Native player/aircraft/gangway/rival startup passes; the process exited normally. GPU medians: shore_float 6.93ms; bank_left 10.91ms; bank_overhead 9.68ms; home_water 12.64ms. Full frame statistics and visual limitations are retained in runtime-metrics.json and runtime-visual-review.json. This is a stationary monoscopic review, not actual played flight/taxi or headset acceptance.

Both launchers select D:\SeaplaneVR-Builds\new-island-shallow-blend-1\archive\Windows. The previous51payload archive remains intact, along with the prior map rollback, all19unrelated and31external files and prior/current selected assets. Six native folders were offloaded to verified byte-identical D junctions. All90 raw evidence members were retained and rehashed; all editor/build/runtime owners have exited.

The broader NI-AAA goal remains active. Final user visual review, played arrival/taxi/berth/escape, deep-bank appearance and stereo/pacing verification remain open. Do not restart the closed wetness/cavity/AO or fairing/foam sweeps.
