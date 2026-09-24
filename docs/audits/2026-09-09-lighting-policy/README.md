# Production foliage, water and bake coverage

Saved and fresh-verified through Unreal MCP on 2026-09-09. The fifteen `EF4_Coastal_*` trees and `GEN_Sea` now use Movable mobility. Their mesh/material assignments, transforms, collision responses, physics flags and shadow settings are unchanged. The trees will sample volumetric indirect lighting instead of requiring individual surface lightmaps. The translucent sea no longer participates as static geometry in the bake. This follows runbook P1.C and runtime contract 3.5.

The native unbuilt count falls from 92 to 77 after renderer state settles. The immediate APPLY dump still reports 92; SAVE and the fresh editor report 77. Do not count the delayed first dump as a failed or additional bake. No bake was initiated, and C-L1 still has one conservatively remaining attempt.

Five new, non-colliding, hidden, editor-only brush volumes define bake coverage. All 368 prior actor observations are otherwise preserved. The saved map now has 373 actors and 1,315 content packages. All 1,314 non-map packages are unchanged from the integrated pier baseline. Current map SHA-256: `52a700b634719de471e01cd6b940e77b8c94a823313881cd1e97130ed1fb9eb3`.

| Volume | Bounds in metres | Requested refinement |
|---|---|---|
| Importance: island and circuit | (-800,-1100,-64) to (4200,1500,600) | Coverage |
| Open water | Same bounds | Mips 2–3 |
| Island | (-650,-950,-55) to (650,650,160) | Mips 1–3 |
| Beach, pier and parked aircraft | (50,-215,-4) to (125,-135,16) | Mip 0 |
| Lagoon entrance | (-45,275,-4) to (45,350,30) | Mip 0 |

The existing 200 cm Detail Cell Size, 30 MB Maximum Brick Memory and volumetric lighting method remain unchanged. With the installed engine's three refinement levels, the requests correspond to 2 m, 8 m and 32 m cell sizes; overlapping volumes select the higher density. These are requested bake inputs, **not existing baked samples or accepted lighting quality**. The inlet/shore/cave transitions and complete current player/flight route still require review after baking. [Epic's volumetric-lightmap documentation](https://dev.epicgames.com/documentation/en-us/unreal-engine/volumetric-lightmaps-in-unreal-engine) describes the density/memory tradeoff and boundary clamping.

The earlier isolated `p3-mass-flight-c3` trace is contained both at its recorded origin and translated to the present aircraft origin. That trace completes airborne circulation but fails its eventual landing; it is used only to avoid an island-only coverage box that misses the observed 3.6 km flight extent. It does not establish a populated route or headset acceptance.

The installed UE 5.8.2 exporter computes a 40×21×6 top-level grid and a 640×336×96 RGBA8 indirection texture: **78.75 MiB**. Unrefined padded brick payload is approximately 19.827 MiB; the existing brick cap plus indirection is **108.75 MiB**. This excludes surface lightmaps, allocation overhead, other render resources and process memory. Adaptive refinement, discarded bricks and actual GPU allocation remain unmeasured. `gates/lighting-coverage/allocation.json` records the formula, engine source hashes, native bounds and trace containment. No density or memory gate has been weakened.

## Review and persistence

Three matched views—pier approach, cockpit and water toward beach—were captured before and after the mobility change, after volume placement and in fresh editor 47932. The rendered pixels preserve appearance apart from moving water. The cliff terraces, brick-like projection, broad dark recesses, uniformly pale beach and noisy water remain conspicuous. This work is integrated preparation for indirect lighting; it does not pass the AAA visual target.

Fresh audit verifies every package hash, all existing actor observations, the five native brush bounds/classes/mip ranges, no collision, unchanged Lightmass settings and a clean map. The fresh editor reports 77 unbuilt interactions, captures the matching views and closes normally. Both owned editors 48108 and 47932 are closed. Idle SteamVR was closed normally through its verified monitor after the controls task had released its reservation; no game/test process was terminated.

The continuation's combined C++ build and three focused tests passed before this map-only change and were not repeated. No Blueprint or C++ changed here. The current combined package, rendered boarding journey, post-bake shadow cost, moving stereo and physical PSVR2 performance/acceptance remain outstanding.

## Remaining work and the requested cap decision

The brief explicitly says “Respect recorded caps and parked approaches.” The structural cliff study is recorded as “parked at source 3/3, native 0/3,” and its third revision already replaced a connected wall patch. Calling another patch replacement a new approach would evade that cap. The current actual-game views still fail the required cliff outcome.

A specific request is pending in the environment task: permit up to **three further cliff source revisions and three Unreal reviews**, retaining all earlier failures and every other cap. General full authorisation was not silently treated as this exception. No additional cliff revision or reset has occurred. While awaiting that decision, the independently authorized mobility and coverage work above was completed and saved.

Cliff/shore UV validity, justified allocations and aggregate lighting memory remain unresolved. The provisional beach and 8192-base cliff pilots stay unbound. Do not spend the final bake on the current unresolved inputs. Do not claim that the policy inventory, numerical checks or these screenshots finish the environment.

## Reproduction

Use the repository's serial `Invoke-UnrealMcp.ps1` wrapper after discovering `seaplane_toolset.builders.SeaplaneBuilderTools`. Its `environment_lighting_finish` dispatches `SCENE_POLICY_*` to `scripts/game/lighting_scene_policy.py` and `COVERAGE_*` to `scripts/game/lighting_coverage.py`; the latter reads `lighting_coverage.json`.

The actual sequence was SCENE_POLICY_INSPECT/APPLY/SAVE, then COVERAGE_INSPECT/APPLY/SAVE/CLOSE, restart, COVERAGE_AUDIT, READ_CURRENT_LIGHTING_READINESS and COVERAGE_CLOSE. Each operation uses a fresh run ID and pins the predecessor state. Current fresh audits/close should use the coverage route; older pier/policy recipes deliberately reject the later five-volume world. `capture_environment_views.ps1` uses `gates/environment-continuation/pier-fresh-views.json` with a three-second settle and warmup capture. Raw receipts, world snapshots, profile, allocation calculation, matching images and closed-editor logs are retained in `evidence.zip`, indexed by `evidence-manifest.json`.
