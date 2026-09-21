**AAA105 — fine shrub foliage delivered; NI-AAA ACTIVE / PROGRESS.**
Previous goal turn PROGRESS: AAA104 checkpointf356db26 authored/reviewed fine shrubLOD2.
H105=artifacts/islands/island_02/shrub-detail-delivery-v001. Threemesh references now use the
three saved ShrubDetail_V1Trial assets across420small understorey plants. Fine small sprays replace coarse
large bough cards at intermediate distances; originalLOD0/1/3 andLOD2wood remain exact.
Source ShrubSprays01.blend ac04d9f5 unchanged. No geometry/source reauthoring or C++/BP edits; versioned V2 screen-size trial rejected.

The589larger shrubs keep their original meshes. Initial1009plant V1 integration increased
matched packaged aerialGPU from11.21080 to12.18245ms and was not delivered. FarLOD3 .03
trial V2 did not recover cost consistently. Renderlogs showed480fineLOD2 instances still
rendered. Targeted selection removes2,495,756main-viewLOD2triangles versusV1. NativeABAB
13.931/14.02525/14.001/13.95655ms shows no consistentaddedcost. V2 assets remain a versioned
rejected experiment, unreferenced by production. Full NI-AAA scope remains active.

Production mapd2bb0df84ba21f827cf52886e80a777f1ee8e5e1f41d4d9678e21e98f4124a79; BuiltData148e438f exact.
Native25072 saved/reloaded; fresh25304 verifies full625actor world and source/native assets,
with actual close view inspected. Independent whole-world comparison confirms only the
threemesh references changed. All instance transforms/custom data/material overrides and
other observed fields exact; LODscales/forcedlevels/noncolliding states explicitly checked.
Rollback JourneyBeforeShrubDetail.umap.rollback preserves530337ad; JourneyBeforeTargetedShrubs.umap.rollback preservesV1ca59a6c4. Both editors closed.

Current build new-island-shrub-detail-4 source/cook/archive and647integrated dependencies
verified after runtime. Attempt1 failed before native launch because EngineRoot pointed
one level too deep; failedreceipt retained. Correct root=C:/Program Files/Epic Games/UE_5.8.
Attempt3 failed before native launch underPowerShell5.1 (IsPathFullyQualified unavailable).
Attempt4 uses defaultPowerShell7.6.5. Attempt2 remains the rejectedV1 archive.
Four packaged views actually reviewed in order:shrub_close,whole_island,inner_wall,home_water;
600native-pose-verified frames each. Matched prior build baseline close/aerial reviewed.
GPUmedians: shrub_close 11.973ms, whole_island 11.252ms, inner_wall 10.194ms, home_water 12.719ms. Deltas against matched-old-2: shrub_close -0.005ms, whole_island 0.041ms.
runtime-comparison.json retains both old captures and both V1 captures against current.
Not statistical or90Hz performance acceptance. Native targetedABAB frame maxima18.373/17.713/17.659/18.575ms. Rejected range test retains
first-phase2188.789ms frame spike; do not erase it or claim pacing solved.
Native motion38frames:004/020/036 actually
inspected; lastsample shows righttreeLODdither. Fulltemporal/stereoquality remains open.
Packaged motion1200verifiedframes visits150distinct poses;000/090/179 images
actually inspected among19. Motion maxFrameTime213.8475ms/GPU171.6596ms.
Raw tails retained. All diagnostic renders are1600x900D3D11SM5 mono with screenshot/DEFER
overhead; not playedarrival/taxi, stereo or continuous temporal acceptance. Normal
player/aircraft/lowered-gangway and airborne rival startup pass. No hashing overlapped timing.

Both launchers select new-island-shrub-detail-4/archive/Windows; priorcliffside-growth-1
archive retained. Accepted cliffs/caustics, water, home,1855beach stones,15coastal rocks,
23smaller ledge trees and18.5m rickety jetty remain intact. Prior work/unrelated combat
files preserved; editor/build/runtime owners released. Do not repeat this delivery.

Next substantive art: improve coherent cliffside/shore vegetation grouping using actual
near and broad views against compact references. Fine leaf scale is improved, but repeated
isolated tree silhouettes and sparse repetitive beach grass still fall short. Inspect
current planting pockets/source contact before a distinct composition change. Avoid more
uniform scaling, repeated tuft thickening(AAA43) or blind understoreyfill(AAA91/92).
Preserve accepted cliffs and gameplay. NI-V56-BED-01 entrancecontrast, initialstreaming,
playedarrival/taxi/escape, stereo budgets and final user review remain open. FullAAA01..08
goal stays ACTIVE. Read H105/AUTHORING.md and docs/audits/new-island/2026-09-22-shrub-delivery/.
