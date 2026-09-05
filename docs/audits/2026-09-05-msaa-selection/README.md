# Select the intended forward MSAA baseline

This patch changes one runtime setting: replace the unregistered `r.DefaultFeature.AntiAliasing=3` entry with `r.AntiAliasingMethod=3` in RendererSettings. Forward Shading, MSAA count 4, DX11/SM5, resolution policy, materials, geometry and budgets are unchanged. It corrects the intended renderer selection; it does not establish that the cockpit artifacts were caused by AA.

## Actual prerequisite evidence

Root's native MCP `SearchCVars` reads in PID 10408 found:

| Name | Native value |
|---|---:|
| `r.AntiAliasingMethod` | 4 |
| `r.ForwardShading` | 1 |
| `r.MSAACount` | 4 |
| `r.ScreenPercentage` | 0 |
| `r.DynamicRes.OperationMode` | 0 |
| `r.DefaultFeature.AntiAliasing` | not found |

The historical raw receipts are G `gates/current-native-aa-1.json` and `gates/current-native-r.<name>-1.json`. A zero ScreenPercentage CVar means no positive explicit percentage here; it is **not zero-sized rendering or proof of native-resolution rendering**. Editor viewport policy still needs observation.

Installed UE 5.8 source establishes applicability:

- `RendererSettings.h:862–866` maps the reflected renderer AA setting to `r.AntiAliasingMethod`.
- `SceneUtils.cpp:74–144` reads that CVar on desktop; MSAA requires forward shading and a positive sample count. TSR has its own support/fallback path, so the previous value 4 is a requested method, not proof the actual image used TSR.
- `SceneUtils.cpp:184–241` selects samples only for MSAA, clamps to platform support and can fall back to one sample. A samples CVar of 4 while method is 4 does not enable MSAA.
- `SceneView.cpp:1162–1204` applies additional showflag, realtime, platform and view-state restrictions. The CVar help explicitly warns that camera/postprocess/game policy may override selection; do not infer an exposed per-camera AA property without checking the actual API.

## One-change matched check for root

1. Finish the current foliage recovery and fresh saved-scene audit first. Before integrating this config patch, freeze that **current** map and Content hashes, compiled DLL hashes, engine/RHI/driver identity and loaded project. The earlier cockpit images predate later scene work and are context only; capture a new matched baseline. This task needs no C++ build or new automation identity.
2. Capture two new baseline PNGs, `seat-aa4.png` and `dock-aa4.png`, using the exact existing camera receipts `gates/aircraft-surfaces-after-seat-camera.json` and `gates/aircraft-surfaces-after-dock-camera.json`. Seat camera is `(8665.0001526,-15479.9996948,101.6669933)` cm, pitch -12°, yaw 90°, roll 0°, FOV 90°. Load the dock values from its receipt; do not reconstruct a guessed pose. Use the same actual viewport dimensions for both sides of each pair, GameView enabled, realtime enabled, identical exposure/lighting/show flags, no selection overlay, identical viewport screen-percentage policy. Record each camera readback and actual output dimensions. Let camera/history settle under the same procedure before each shot.
3. Read the five current CVars above, the obsolete-key lookup, active viewport rendering/showflag policy and any available effective-view evidence. Retain baseline settings and source/map/image hashes in a new no-overwrite evidence folder. Do not silently change screen percentage to make the comparison look better.
4. Close the owned editor cleanly; apply only the one-line config delta and restart the same project/map with the same arguments/RHI/window dimensions. Do not modify or resave assets/maps, reset preferences, change AA samples, or tune materials/geometry during this cycle. Re-read method=3, ForwardShading=1, MSAACount=4, unchanged resolution/dynamic-resolution policy and absence of the obsolete entry. If native startup fails, record the failure and restore the prior config for a separate recovery; do not substitute a different renderer silently.
5. Capture `seat-aa3.png` and `dock-aa3.png` at the same saved poses and settle procedure. Rehash map/Content/DLL inputs and compare actual camera, viewport and non-AA settings. If any unrelated input differs, label the pair unmatched and retain it as diagnostic only. Restart/time-dependent water motion prevents a perfect pixel-isolation claim even for a matched scene; assess the static panel, stitches, hull and dock edges directly.
6. Inspect both pairs at the same native size: lettering continuity/readability, instrument/rim edges, stitch contrast, aircraft silhouette, dock edges, foliage shimmer/aliasing if visible, water/specular changes and any new artifacts. Record improvement, regression or inconclusive for each. Do not infer a performance or PSVR2 pass from these editor stills. If selecting MSAA exposes artifacts, keep the measured result and queue one separate correction; do not spend the same cycle on typography/shadow/resolution changes.

## Effective AA: what is and is not currently accessible

`SearchCVars` and reflected `SystemLibrary` numeric getters can verify the **process request** now. No verified reflected Python/MCP getter for the actual rendered view method or its scene-target samples was found. Therefore the immediate comparison must retain `effective_view_aa: UNVERIFIED` unless root obtains actual native evidence; this does not prevent making or reviewing the requested config correction.

At a later already-needed native build, a narrowly scoped view observer can copy the actual `FSceneView::AntiAliasingMethod` (`SceneView.h:1878`) for the named viewport at `ISceneViewExtension::PreRenderView_RenderThread` (`SceneViewExtension.h:180`). Also record viewport identity, frame and view rectangles/showflags; do not retain world/view UObjects across reload. This sees the real view after `SetupAntiAliasingMethod`, unlike constructing a second synthetic view. Camera/postprocess/view extensions or later rendering changes still need consideration.

Actual 4× evidence additionally needs the **unresolved** scene-color/depth target descriptor's `NumSamples` after scene texture initialization. `SceneTexturesConfig.cpp:287` derives the supported count; `SceneTextures.cpp:497–538` allocates MSAA targets and distinct single-sample resolves. Reading the resolved texture/SRV and finding one sample cannot prove MSAA is disabled. This patch adds no such native observer and makes no target-allocation claim.

Host validation is limited to the intended config semantics and exact one-setting diff. No Unreal/MCP call, editor launch, build, capture, scene mutation or gate promotion occurred while preparing this patch.
