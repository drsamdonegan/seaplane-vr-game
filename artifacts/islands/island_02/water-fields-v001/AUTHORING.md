# Water fields and reflection attribution

Parent de2c8214. NI-AAA remains ACTIVE. This is diagnostic progress; no production
water, map, BuiltData, light, source or public-build change is retained.

The six compact-arch reference photo6 was reviewed against the native water-level view.
The complete CrownLOD/LeafPolish584-actor world was verified before work. The accepted
cliffs, ShoreFinish beach, BeachProfile depth atlas,1,162plants and playable package stay
unchanged. All scene/material work used serial official Unreal MCP.

## Observed results

1. M_Normal displays the actual final water-normal shader output as unlit emission:
   `(N.x*3+.5,N.y*3+.5,.5)`. It keeps the production normal/depth dependencies and WPO,
   fixes opacity1/refraction1 and uses Unlit. Fine normal variation fades strongly towards
   the horizon. This is a rendered shader-field visualization, not a CPU estimate or GBuffer.
2. M_Depth displays `(effective vertical/1500,raw vertical/1500,effective ray/15000)`
   clamped to0..1, same unlit method. The raw/effective depth fields differ sharply under
   the opening. Displayed values are tonemapped; do not treat PNG RGB as linear depth.
3. Black lit full-opacity M_Reflection is explicitly **not capture-only by itself**.
   With ShowFlag.ReflectionEnvironment0 the cliffs' capture influence disappears and a
   broad sky reflection remains. With both ReflectionEnvironment0 and SkyLighting0 the
   water becomes black. Additional Specular0 makes no material change in this view.
   With ReflectionEnvironment2/SkyLighting0, the local capture is visible without the
   bright arch patch. These positive pixel controls show the patch depends on sky light
   compositing through the capture's opening. Direct specular was not programmatically
   removed in that last control; the all-reflections-off black image bounds its observed
   contribution at this camera. Animation times are not synchronized.
4. M_NoParallax disables HQ forward reflections in an otherwise unchanged copy of the
   production material. The band persists. Rejected; no global fallback-quality change.
5. The Sun is Movable. Local UE5.8 source LightSceneInfo.cpp IsInDesiredSceneSubset filters
   movable lights from static-scene captures. A bounded trial temporarily changed only
   Sun.LightComponent0 to Stationary, invoked the native Build > Build Reflection Captures
   action (no Lightmass), then restored Movable before images. Warm limestone reflections
   visibly improve, but the smooth arch strip remains. Two independent editor trials
   reproduce the brighter lagoon. Neither map nor BuiltData was saved.

## Home control and correction

Do not turn a diagnostic switch into a false before/after claim. The first comparison
used capture-enabled versus globally disabled reflection flags; it showed an aircraft
shading difference but could not attribute that difference to the recapture. An older
WaterPolish screenshot was also not a matched current-world baseline. Commentary was
corrected and a fresh editor comparison was performed.

PID7696 loaded original saved BuiltData and captured restored-home before any edits.
With all normal flags unchanged, the Stationary-build-Movable sequence produced
rebuilt-home. Aircraft interior ROI has mean absolute RGBA error5.49/255, maximum87;
tree ROI mean2.84; control sand mean.119. The visible aircraft/tree change means this
shared capture rebuild is not accepted as an isolated destination-water improvement.
Exact low-level binding cause remains unproven. RendererScene.cpp FindClosestReflectionCapture
contains an influence-radius check; do NOT claim that code simply ignores radius. The
separate forward single-capture fallback/sky-update path needs investigation if revisited.
The conclusion is rejection pending isolation, not proof that every home object changed.

## Persistence and reproduction

native-pilot.py routes through ART_ROCK_PATCH_WATER_FIELDS1_* and saves8 diagnostic
assets under WaterFields_V1Trial: Normal,Depth,Reflection,NoParallax material/instance
pairs. All returned compile-error arrays were empty. Engine CustomDepthWorldUnits still
logs its pre-existing debug shader fallback; no claim of a completely clean engine log.
These assets remain UNASSIGNED. Do not select them as production water.

Each native call retains executed-helper.py and result.json in D:/SeaplaneVR-Authoring/
new-island/art-native/aaa16-fields-*. Two temporary reflection builds were discarded by
closing their editors. The final fresh restoration receipt verifies the original world,
root data, extra light/beach/HISM fields, original water graph, flags, map and BuiltData.
No C++, Blueprint, Blender source, controls, collision, package or launcher changes.
No performance, moving arrival, flight/taxi, stereo or native90Hz pass is claimed.

Next: a **distinct bounded local planar-reflection pilot**, with versioned water copy,
baseline/home controls and measured forward-renderer cost. Inspect required clip-plane
permutation and stereo path first; use a preview map/config rollback. Preserve existing
water outside the destination and the public build. If the planar path cannot meet cost
or locality, use a water-only baked-reflection alternative. Do not repeat the field,
show-flag, no-parallax or Stationary recapture controls expecting a new art outcome.
The near-horizon filtering remains part of WP-01; leaf-card lighting/noise remains WP-03.
