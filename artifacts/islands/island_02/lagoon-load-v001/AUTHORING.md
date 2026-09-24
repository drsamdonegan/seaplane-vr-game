# Saved lagoon surface delivery

AAA94 continues the AAA93 study without changing the saved parent or either instance.
The canonical map now selects MI_LagoonSurface02. The 625 actors and every component
field except the declared sea material binding compare exactly with AAA92.

## Diagnosis

Read UE5.8 MaterialEditingLibrary.cpp: GetStatistics submits missing shader compile
jobs and calls FinishCompilation. Unlike RecompileMaterial/UpdateMaterialInstance,
this check does not call PostEditChange or resave the assets. In fresh editor8136,
the same water rendered flat before this call and correctly afterward. Fresh5752
repeated the readiness check before capture and showed the intended surface.
Asset bytes and graph remained exact throughout. This supersedes AAA93's suspected
saved-material defect; no shader-cache corruption or serialization defect was proved.

The fresh saved production map in7452 also passed the whole-world comparison and
actual waterline inspection after shader completion. Statistics:4240pixel instructions,
190vertex instructions,15samplers. These are not frame-time or headset acceptance.

## Scope and reproduction

Use serial official NewIslandTools.operate ART_ROCK_PATCH_LAGOON_LOAD1_* operations.
H94 native-pilot.py owns the guarded implementation; startup owner pointer is
gates/mcp/aaa94-lagoon-load-1/editor-process.json. Launch a unique fresh session
with launch-owned.ps1 only after the previous editor has fully exited.
OPEN_PRODUCTION -> FINISH_SHADER_COMPILATION -> VIEW_* -> inspect actual PNG -> CLOSE.
Do not replay setup/prepare/PROMOTE_IN_PLACE: files and rollback already exist.
Never use SaveAs on the canonical map. In-place save preserved BuiltData148e438f.
Production map82ca519f selects M_LagoonSurface01/MI02 from LagoonSurface_V1Trial.

Native motion26captures samples0/10/17/25 were inspected. The capture endpoint did
not reach the full callback endpoint, so do not call these a complete aircraft route.
The prepared packaged camera paths use the native pose log,180poses each, with
19sampled screenshots and1200frames of pose-verified telemetry per path.

Build run1 is a preserved preflight failure: editor7452 was still exiting, no build
process launched. Run2 begins after GPU owners are absent. Use pwsh for the owned
build wrapper; native editor launcher needs -ExecutionPolicy Bypass on this host.
The two launcher selectors update only after package/source/cook/hash, startup,
static and motion review gates. Keep the understorey archive as rollback.

## Remaining art work

This is a modest calmer-water improvement. NI-V56-BED-01 entrance contrast, cohesive
beach/shallow/light balance, larger canopy variation, played arrival/taxi/escape,
stereo performance and final user visual approval remain open. Preserve accepted
cliffs,15giant coastal rocks,18.5m rickety jetty and1757plants. Do not replay rejected
slope/water21/22/23,WET/HALF or CoherentShallows18 without a new causal hypothesis.
