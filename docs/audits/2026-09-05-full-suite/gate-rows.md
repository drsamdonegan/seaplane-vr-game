# All 106 gate rows — pre-correction archive

These are the original reported rows, preserved without truncation. The four numerical PERF rows are historical and not accepted for this attempt; see execution-semantics.json.

| # | Gate identity | Reported state | Value | Need | Note |
|---:|---|---|---|---|---|
| 1 | ENV.ue.editor | PASS | C:\Program Files\Epic Games\UE_5.8\Engine |  |  |
| 2 | ENV.ue.cmd | PASS |  |  |  |
| 3 | ENV.ue.version | PASS | 5.8.2 |  |  |
| 4 | ENV.project | PASS | C:\Users\User\Desktop\seaplane-vr-game\unreal\SeaplaneVR\SeaplaneVR.uproject |  |  |
| 5 | ENV.blender | PASS | C:\Program Files\Blender Foundation\Blender 5.2\blender.exe |  |  |
| 6 | ENV.seaplanes | PASS | C:\Users\User\Desktop\Seaplanes |  |  |
| 7 | ENV.python.numpy.pil | PASS | 3.12.10 |  |  |
| 8 | ENV.git.lfs | PASS | git-lfs/3.7.1 (GitHub; windows amd64; go 1.25.1; git b84b3384) |  |  |
| 9 | ENV.openxr.steamvr | PASS | C:\Program Files (x86)\Steam\steamapps\common\SteamVR\steamxr_win64.json |  |  |
| 10 | ENV.ue.no_other_editor | PASS | none |  |  |
| 11 | ENV.git.seaplane-vr-game | PASS | branch=main dirty=180 (dirty you did not make = another agent's work; log it, do not revert it) |  |  |
| 12 | ENV.git.Seaplanes | PASS | branch=main dirty=1 (dirty you did not make = another agent's work; log it, do not revert it) |  |  |
| 13 | BUILD.run | PASS | exit 0 | exit 0 | SeaplaneVREditor Win64 Development incremental build with current provenance |
| 14 | TEST.coverage | PASS | 13/13 named tests | 13/13 current | ten editor/common plus three exact client-context runs; product result FAIL |
| 15 | TEST.SeaplaneVR.Audit.UsedMaterialsBridge | PASS | Success | Success | editor/editor; current exact run; errors=0, warnings=0 |
| 16 | TEST.SeaplaneVR.Content.RequiredMaps | PASS | Success | Success | editor/editor; current exact run; errors=0, warnings=0 |
| 17 | TEST.SeaplaneVR.Diagnostics.NullModes.ConfigContract | PASS | Success | Success | editor/editor; current exact run; errors=0, warnings=0 |
| 18 | TEST.SeaplaneVR.Diagnostics.NullModes.HashContract | PASS | Success | Success | editor/editor; current exact run; errors=0, warnings=0 |
| 19 | TEST.SeaplaneVR.Diagnostics.NullModes.ScopeContract | PASS | Success | Success | editor/editor; current exact run; errors=0, warnings=0 |
| 20 | TEST.SeaplaneVR.Input.Pass0Contract | PASS | Success | Success | editor/editor; current exact run; errors=0, warnings=0 |
| 21 | TEST.SeaplaneVR.Smoke.ModuleLoad | PASS | Success | Success | editor/editor; current exact run; errors=0, warnings=0 |
| 22 | TEST.SeaplaneVR.Smoke.RendererBaseline | PASS | Success | Success | editor/editor; current exact run; errors=0, warnings=0 |
| 23 | TEST.SeaplaneVR.Smoke.XRPluginPolicy | PASS | Success | Success | editor/editor; current exact run; errors=0, warnings=0 |
| 24 | TEST.SeaplaneVR.Water.FlatProvider | PASS | Success | Success | editor/editor; current exact run; errors=0, warnings=0 |
| 25 | TEST.SeaplaneVR.Flight.Smoke | FAIL | Fail | Success | client/flight_smoke; current exact run; errors=3, warnings=0 |
| 26 | FLIGHT.smoke | FAIL | Fail | Success | exact source/content-bound client test; see gates\client_tests\flight_smoke.json |
| 27 | TEST.SeaplaneVR.Input.Pass0Replay | PASS | Success | Success | client/input_pass0_replay; current exact run; errors=0, warnings=0 |
| 28 | TEST.SeaplaneVR.Smoke.ChaosLifetime | PASS | Success | Success | client/smoke_chaos_lifetime; current exact run; errors=0, warnings=0 |
| 29 | LOOK.capture | PASS | exit 0 | exit 0 | capture_shots.ps1 ran |
| 30 | LOOK.manifest | PASS | 6C9601CB35E0F978CB8BCF9CE3EB7B0A3796BF778E0DE97B8B0C7529F4C8DCCB | current schema-2 manifest | all content inputs and output PNG hashes match |
| 31 | LOOK.shot_stats | PASS | 55/55 exact identities | complete current historical diagnostics | exact shot/metric inventory and Boolean results; does not establish G-VISUAL acceptance |
| 32 | LOOK.ue01-cove-from-water :: file was written | PASS |  |  | every PNG must exceed 20 KB |
| 33 | LOOK.ue01-cove-from-water :: no black frames | PASS |  |  | frame luma mean must be >= 8 and p95 >= 25; a black render passes every byte check |
| 34 | LOOK.ue01-cove-from-water :: no broken materials | PASS |  |  | zero magenta pixels |
| 35 | LOOK.ue01-cove-from-water :: no blown highlights | PASS |  |  | at most 0.2% of pixels may have all three channels >= 250 |
| 36 | LOOK.ue01-cove-from-water :: frame shows its subject | PASS |  |  | water is 47.9% of frame, must be 30.0-72.0% (ideal-02's own share) |
| 37 | LOOK.ue01-cove-from-water :: sunlight present, not blown [rule 4] | FAIL |  |  | 18.40% of frame above V0.90; needs 1.48-4.45% (0.5-1.5x ideal-02's own 2.97%) |
| 38 | LOOK.ue01-cove-from-water :: water ladder reaches green [rule 5] | FAIL |  |  | 1.79% of frame is water with G>B; needs >= 3.03% (half of ideal-02's own 6.06%) |
| 39 | LOOK.ue01-cove-from-water :: shade keeps its hue [rule 3] | PASS |  |  | median shaded-rock saturation 0.658 must be >= 0.08 (grey shade is the signature failure) |
| 40 | LOOK.ue01-cove-from-water :: sunlit rock is warm [rule 1] | PASS |  |  | median lit-rock R-G is 6.0; lit limestone must stay warm (>= 1.0, and never go blue). References measure 1.0 / 5.0 / 23.0 |
| 41 | LOOK.ue01-cove-from-water :: surfaces carry texture [rule 9] | PASS |  |  | median 18px-block luma std is 23.75; needs >= 7.8 (ideal-02 re-lit at a 2.0x light ratio) |
| 42 | LOOK.ue01-cove-from-water :: water carries texture [rule 9b] | PASS |  |  | water-region 16px-block te is 26.04; needs >= 7.0 (ideal-02 re-lit, water) |
| 43 | LOOK.ue01-cove-from-water :: rock carries texture [rule 9c] | PASS |  |  | rock-region 16px-block te is 29.83; needs >= 8.4 (ideal-02 re-lit, rock) |
| 44 | LOOK.ue01-cove-from-water :: saturation lives in the water [rule 5] | FAIL |  |  | only 1% of highly-saturated pixels are water; rock/sky must stay S<=0.25 |
| 45 | LOOK.ue01-cove-from-water :: wall pair: brighter face | PASS |  |  | brighter wall face luma 119.4 must be 88-147 (ideal-02's brighter face measures 117.4) |
| 46 | LOOK.ue01-cove-from-water :: wall pair: dimmer face | FAIL |  |  | dimmer wall face luma 102.6 must be 57-95 (ideal-02's dimmer face measures 75.8) |
| 47 | LOOK.ue01-cove-from-water :: rock carries a sunlit tail [rule 1b] | PASS |  |  | rock luma p90 is 219.5; needs >= 142.3 (0.75x ideal-02's own 189.7) -- some of the rock must actually be in sunlight |
| 48 | LOOK.ue01-cove-from-water :: wall pair: bright:dim ratio | FAIL |  |  | 1.16 must be 1.25-2.10 (one face modelled, not two clones; ideal-02 measures 1.55) |
| 49 | LOOK.ue01-cove-from-water :: not banded [wall_shade] | PASS |  |  | peak power share 0.2022 must be < 0.30 (period 38.3 px) |
| 50 | LOOK.ue01-cove-from-water :: not banded [wall_lit] | PASS |  |  | peak power share 0.1457 must be < 0.30 (period 43.2 px) |
| 51 | LOOK.ue01-cove-from-water :: tonal range matches its reference | PASS |  |  | contrast 6.48:1 must be 5.44-9.06 (ideal-02 measures its own) |
| 52 | LOOK.ue02-island-from-sea :: file was written | PASS |  |  | every PNG must exceed 20 KB |
| 53 | LOOK.ue02-island-from-sea :: no black frames | PASS |  |  | frame luma mean must be >= 8 and p95 >= 25; a black render passes every byte check |
| 54 | LOOK.ue02-island-from-sea :: no broken materials | PASS |  |  | zero magenta pixels |
| 55 | LOOK.ue02-island-from-sea :: no blown highlights | PASS |  |  | at most 0.2% of pixels may have all three channels >= 250 |
| 56 | LOOK.ue02-island-from-sea :: sunlight present, not blown [rule 4] | FAIL |  |  | 1.19% of frame above V0.90; needs 4.47-13.41% (0.5-1.5x ideal-01's own 8.94%) |
| 57 | LOOK.ue02-island-from-sea :: water ladder reaches green [rule 5] | PASS |  |  | 0.53% of frame is water with G>B; needs >= 0.36% (half of ideal-01's own 0.72%) |
| 58 | LOOK.ue02-island-from-sea :: shade keeps its hue [rule 3] | PASS |  |  | median shaded-rock saturation 0.644 must be >= 0.08 (grey shade is the signature failure) |
| 59 | LOOK.ue02-island-from-sea :: sunlit rock is warm [rule 1] | FAIL |  |  | median lit-rock R-G is -39.0; lit limestone must stay warm (>= 1.0, and never go blue). References measure 1.0 / 5.0 / 23.0 |
| 60 | LOOK.ue02-island-from-sea :: surfaces carry texture [rule 9] | FAIL |  |  | median 18px-block luma std is 3.34; needs >= 6.9 (ideal-01 re-lit at a 2.0x light ratio) |
| 61 | LOOK.ue02-island-from-sea :: water carries texture [rule 9b] | FAIL |  |  | water-region 16px-block te is 2.33; needs >= 6.5 (ideal-01 re-lit, water) |
| 62 | LOOK.ue02-island-from-sea :: rock carries texture [rule 9c] | PASS |  |  | rock-region 16px-block te is 29.86; needs >= 8.0 (ideal-01 re-lit, rock) |
| 63 | LOOK.ue02-island-from-sea :: saturation lives in the water [rule 5] | FAIL |  |  | only 0% of highly-saturated pixels are water; rock/sky must stay S<=0.25 |
| 64 | LOOK.ue02-island-from-sea :: rock carries a sunlit tail [rule 1b] | PASS |  |  | rock luma p90 is 205.3; needs >= 161.1 (0.75x ideal-01's own 214.8) -- some of the rock must actually be in sunlight |
| 65 | LOOK.ue02-island-from-sea :: tonal range matches its reference | FAIL |  |  | contrast 2.92:1 must be 7.37-12.29 (ideal-01 measures its own) |
| 66 | LOOK.ue03-aerial-into-cove :: file was written | PASS |  |  | every PNG must exceed 20 KB |
| 67 | LOOK.ue03-aerial-into-cove :: no black frames | PASS |  |  | frame luma mean must be >= 8 and p95 >= 25; a black render passes every byte check |
| 68 | LOOK.ue03-aerial-into-cove :: no broken materials | PASS |  |  | zero magenta pixels |
| 69 | LOOK.ue03-aerial-into-cove :: no blown highlights | PASS |  |  | at most 0.2% of pixels may have all three channels >= 250 |
| 70 | LOOK.ue03-aerial-into-cove :: frame shows its subject | PASS |  |  | water is 69.9% of frame, must be 48.5-80.9% (ideal-04's own share) |
| 71 | LOOK.ue03-aerial-into-cove :: sunlight present, not blown [rule 4] | FAIL |  |  | 8.76% of frame above V0.90; needs 2.42-7.25% (0.5-1.5x ideal-04's own 4.83%) |
| 72 | LOOK.ue03-aerial-into-cove :: water ladder reaches green [rule 5] | FAIL |  |  | 0.03% of frame is water with G>B; needs >= 9.40% (half of ideal-04's own 18.80%) |
| 73 | LOOK.ue03-aerial-into-cove :: shade keeps its hue [rule 3] | PASS |  |  | median shaded-rock saturation 0.204 must be >= 0.08 (grey shade is the signature failure) |
| 74 | LOOK.ue03-aerial-into-cove :: sunlit rock is warm [rule 1] | PASS |  |  | median lit-rock R-G is 15.0; lit limestone must stay warm (>= 1.0, and never go blue). References measure 1.0 / 5.0 / 23.0 |
| 75 | LOOK.ue03-aerial-into-cove :: surfaces carry texture [rule 9] | FAIL |  |  | median 18px-block luma std is 2.26; needs >= 9.2 (ideal-04 re-lit at a 2.0x light ratio) |
| 76 | LOOK.ue03-aerial-into-cove :: water carries texture [rule 9b] | FAIL |  |  | water-region 16px-block te is 2.38; needs >= 8.7 (ideal-04 re-lit, water) |
| 77 | LOOK.ue03-aerial-into-cove :: rock carries texture [rule 9c] | FAIL |  |  | rock-region 16px-block te is 1.43; needs >= 10.8 (ideal-04 re-lit, rock) |
| 78 | LOOK.ue03-aerial-into-cove :: channel is a sill, not a fjord [channel.md] | FAIL |  |  | 0% of channel water has G>=B (median G-B -22); needs >= 13% -- ideal-04's reach is teal #1ba29a over a shallow sill, ours renders navy when the slot is cut too deep |
| 79 | LOOK.ue03-aerial-into-cove :: saturation lives in the water [rule 5] | FAIL |  |  | only 1% of highly-saturated pixels are water; rock/sky must stay S<=0.25 |
| 80 | LOOK.ue03-aerial-into-cove :: wall pair: brighter face | FAIL |  |  | brighter wall face luma 197.9 must be 84-141 (ideal-04's brighter face measures 112.5) |
| 81 | LOOK.ue03-aerial-into-cove :: wall pair: dimmer face | FAIL |  |  | dimmer wall face luma 116.9 must be 59-98 (ideal-04's dimmer face measures 78.6) |
| 82 | LOOK.ue03-aerial-into-cove :: rock carries a sunlit tail [rule 1b] | PASS |  |  | rock luma p90 is 224.3; needs >= 156.8 (0.75x ideal-04's own 209.0) -- some of the rock must actually be in sunlight |
| 83 | LOOK.ue03-aerial-into-cove :: wall pair: bright:dim ratio | PASS |  |  | 1.69 must be 1.25-2.10 (one face modelled, not two clones; ideal-02 measures 1.55) |
| 84 | LOOK.ue03-aerial-into-cove :: not banded [wall_lit] | PASS |  |  | peak power share 0.1235 must be < 0.30 (period 12.3 px) |
| 85 | LOOK.ue03-aerial-into-cove :: not banded [wall_shade] | PASS |  |  | peak power share 0.0293 must be < 0.30 (period 25.2 px) |
| 86 | LOOK.ue03-aerial-into-cove :: tonal range matches its reference | FAIL |  |  | contrast 2.43:1 must be 5.06-8.43 (ideal-04 measures its own) |
| 87 | LOOK.capture_age | PASS | 2026-09-05T01:50:26.9500186Z | >= 2026-09-05T01:45:31.7923215Z | oldest bound PNG compared with newest current bound input; manifest hashes verified |
| 88 | PERF.run | FAIL | exit 3 | fresh PASS summary | REFUSED: background GPU utilisation median is 18% (>10%); close GPU/VR workloads and retry |
| 89 | PERF.game.median | PASS | 0.865 ms | <= 5.95 ms | p95 1.188 p99 1.464 (P0.A2 denominator run 2 of 2) |
| 90 | PERF.gpu.median | FAIL | 20.907 ms | <= 8.07 ms | p95 22.206 p99 22.364 (P0.A2 denominator run 2 of 2) |
| 91 | PERF.render.median | FAIL | 19.536 ms | <= 5.95 ms | p95 20.508 p99 38.738 (P0.A2 denominator run 2 of 2) |
| 92 | PERF.frame.p99 | FAIL | 22.595 ms | <= 9.44 ms | spec: p99 < 11.11 ms on device |
| 93 | INPUT.contract | PASS | 7 actions / 20 mappings | PASS | APPLY -> fresh no-op APPLY -> audit; seven actions, 20 mappings, eight current package hashes |
| 94 | INPUT.replay | PASS | Success | Success | exact current client-context replay; source/report/log hashes validated by TEST.coverage |
| 95 | VR.pair | FAIL | L=127.5 R=138.9 diff=46.81 | L/R > 10; diff > 2 | provenance project_module is missing/stale; provenance default_game is missing/stale |
| 96 | LOOP.packaged | FAIL | flat 22.90 s / default 22.61 s | < 60 s | stale/missing evidence: C:\Users\User\Desktop\seaplane-vr-game\gates\map_dependency_audit.json; stale/missing evidence: C:\Users\User\Desktop\seaplane-vr-game\unreal\SeaplaneVR\Config\DefaultGame.ini; stale/missing evidence: C:\Users\User\Desktop\seaplane-vr-game\scripts\game\launch.ps1; stale/missing bound artifact: C:\Users\User\Desktop\seaplane-vr-game\unreal\SeaplaneVR\Config\DefaultGame.ini; stale/missing bound artifact: C:\Users\User\Desktop\seaplane-vr-game\scripts\game\game_tunables.json; stale/missing bound artifact: C:\Users\User\Desktop\seaplane-vr-game\unreal\SeaplaneVR\Config\DefaultGame.ini; stale/missing bound artifact: C:\Users\User\Desktop\seaplane-vr-game\unreal\SeaplaneVR\Content\SeaplaneVR\Maps\L_Island.umap; stale/missing bound artifact: C:\Users\User\Desktop\seaplane-vr-game\unreal\SeaplaneVR\Source\SeaplaneVR\Private\Flight\SeaplaneAircraft.cpp; stale/missing bound artifact: C:\Users\User\Desktop\seaplane-vr-game\unreal\SeaplaneVR\Config\DefaultGame.ini; stale/missing bound artifact: C:\Users\User\Desktop\seaplane-vr-game\unreal\SeaplaneVR\Content\SeaplaneVR\Maps\L_Island.umap |
| 97 | BUILD.provenance | FAIL | FAIL | PASS | L_Island reaches all 50 cooked untracked source packages; five are direct hard dependencies. See map_dependency_audit.json. |
| 98 | WORLD.build | FAIL | 2026-09-04T20:31:57 | PASS | gates\world_build.json |
| 99 | WORLD.collision | SKIP |  |  | not produced yet: gates\world_collision.json |
| 100 | WATER.mpc | PASS | 2026-09-05T06:59:50 | PASS | schema-2 composite; topology, fresh-process no-op and current hashes verified |
| 101 | AIRCRAFT.import | FAIL | 2026-09-04T22:44:21 | PASS | gates\aircraft_import.json |
| 102 | LEVEL.audit | PASS | 162 actors / 35 materials | PASS | full UnrealEditor D3D11/SM5 audit; exact schema/checks and current content/harness hashes |
| 103 | SURFACE.audit | PASS | 35 interfaces / 201 slots | PASS | every effective interface has full-renderer instruction/sampler statistics; rock/sand/water/bark/leaves present |
| 104 | FOLIAGE.audit | PASS | 49 HISM / 8086 instances / 27 meshes | PASS | serialized effective usage flags, cull values and per-mesh LOD inventories verified |
| 105 | G-VISUAL | SKIP | UNVERIFIED | current route/stereo visual review and user acceptance | Formal current review pending; inspected historical diagnostics remain below target. See docs/audits/2026-09-05-execution-audit.md. |
| 106 | G-JOURNEY | SKIP | UNVERIFIED | three integrations plus current packaged PSVR2/Sense journey | Shore/boarding/physical Sense controls remain incomplete; no packaged headset journey is evidenced. See GAME-PLAN and runtime spec. |
