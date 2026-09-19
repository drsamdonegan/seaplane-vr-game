# Bounded planar water reflection pilot

Parent e601f39293f1c3ae2e674ce3fc5fd9660115a4a9. NI-AAA remains ACTIVE.
Result: diagnostic PROGRESS; **reject this live planar implementation for production**.
It improves the warm cliff reflection, but the distant arch strip remains partly smooth,
and its measured cost is too large. No production art, map, renderer or launcher change.

## Native setup and appearance

Serial official Unreal MCP, ART_ROCK_PATCH_WATER_PLANAR1_* via native-pilot.py.
Original scene: CrownLOD/LeafPolish584actors,1,162plants, ShoreFinish beach,
BeachProfile02 water/atlas and accepted cliffs. Original water graph signature is
5aadadf1d42fc79646973165f432daa522088a76f0f593a436c3a9b1809434b2.

The clip-plane shader permutation was enabled for editor15008 only, using
`-ini:Engine:[/Script/Engine.RendererSettings]:r.AllowGlobalClipPlane=True`.
DefaultEngine.ini was never changed. Process-local D-backed DDC/TEMP were used.
Fresh original editor24640 and final7556 both read clip-plane0, forward1, instanced-stereo1.
No stereo render was actually tested. Engine source shows separate mirrored stereo views
and preserved projections with ExtraFOV0; that is capability evidence, not VR acceptance.

WaterPlanar_V1Trial/M_WaterPlanar01 and MI_WaterPlanar01 duplicate the production pair,
changing only use_planar_forward_reflections=True and the instance's parent. Recompile
returned an empty error array; both packages saved explicitly, remain UNASSIGNED.
The pre-existing CustomDepthWorldUnits D3D11 debug-shader fallback appears again.

One temporary PlanarReflection actor at [243669.6,324892.8,0]cm, yaw-36.8698959,
scale[6,6.8,1], up[0,0,1]. Engine mesh half-extent2000cm means120m/136m half-widths.
The240m×272m horizontal region surrounds the destination lagoon. Normal distortion500,
prefilter.01, plane-height fade30–100cm, normal-angle fade25–45deg, two-sided rendering,
500m capture distance, reflection-only LODfactor2, ExtraFOV0, preview plane hidden.
GEN_Sea is excluded using SceneCaptureComponent.hide_component. Reflection resolution
50% then25%; main-view settings stay unchanged. No scene geometry or plant transform edits.

Corrected water and beach images show warm reflected limestone rippling across the water.
The earlier diagonal white strip was an invalid tilted setup, corrected before the
accepted measurements below. The existing arch-adjacent smooth band is only partly
improved; do not claim it resolved. No moving or stereo comparison was run for rejection.

## Measured cost

Native mono editor, same held water camera. Each phase600frames,4second warmup,
bounded180second watchdog; callbacks restore scene selection, camera and all changed
profiling/throttle settings. CSV headers, footers, frame counts and finite metrics checked.
These are editor observations, not packaged or90Hz headset measurements.

| Comparison | Baseline GPU medians ms | Candidate GPU medians ms | Paired delta ms |
|---|---|---|---|
| Horizontal planar50% |13.62005,13.68010|18.63440,18.60765|+5.01435,+4.92755|
| Horizontal planar25% |13.61320,13.71000|18.11470,18.16725|+4.50150,+4.45725|

Draws rise from886–887 to1204. At25%, basepass rises roughly1.7ms and shadow depths
roughly2.2ms. Lower resolution does not remove geometry/shadow cost. No global shadow,
tree-density or cliff-quality reductions were attempted to force a pass.
Separate original clip0 runs were12.89980/12.80410ms; clip1 without reflection was
13.67780/13.70980ms. The roughly.8ms difference is a cross-editor observation, weaker
than the paired on/off comparisons. The initial `abab50-perf` run was tilted and is invalid
for judging the horizontal pilot; retained only as failure evidence.

## Home comparison and recovery

Initial camera-jump home screenshots differed in aircraft/tree texture detail. That
comparison cannot isolate a planar effect. Repeated candidate/baseline/candidate images
at the held home camera show consistent static appearance. Aircraft ROI RGB mean absolute
error.166/.141 versus.131 for candidate repeat; tail/trunk/sand roughly.10–.11 with max1.
Aircraft ROI includes a small changing highlight/edge (max48/52), so no exact-image pass.
Animated water appears consistent; no numeric full-water equality claim.
Texture residency is a suspected initial confound, not separately instrumented. This
does not establish the cause of AAA-16's home difference; future recapture comparisons
must hold the camera and inspect loaded detail before attributing changes to reflections.

Setting HiddenActors via set_editor_property failed as a template edit. The partial
actor was inspected, all original actors compared exact, and recovered disabled; supported
hide_component was then used. Two dependent calls rejected the world inventory before
mutating anything. Rotator positional arguments created pitch rather than yaw; named
arguments corrected it, and the up vector was verified. HiddenComponents readback is not
exposed in Python. Every failure and executed helper version is retained in the audit ZIP.

Closing15008 restored the original water and removed the temporary actor, discarding
the unsaved map. Fresh7556 verified original584-actor world, root/custom data, light,
beach/HISM extra fields, graph signature, map/BuiltData and clip0; restored water image
inspected. It then closed cleanly.317protected files are byte-exact, including7unrelated
edits, DefaultEngine.ini, map/BuiltData, production materials/source and both selectors.
No C++/Blueprint/source/control/collision/package changes. Public archive remains
D:/SeaplaneVR-Builds/new-island-crown-lod-1/archive/Windows.

## Next implementation

Use a water-only baked local reflection: inspect SceneCaptureCube/TextureRenderTargetCube
and RenderingLibrary.render_target_create_static_texture_cube_editor_only. Capture the
actual destination with its current Movable lighting once, exclude the sea, save a
versioned cubemap and sample it only inside the existing destination-water mask with
appropriate local parallax correction/Fresnel. Preserve normal/depth/refraction/shore
logic and home water. This avoids per-frame scene rendering and shared reflection-capture
rebuilds. Inspect runtime APIs/material graph first; the bake is not implemented here.
Judge close/beach/overhead and motion, measure cost, then save/reopen/package only if useful.
Do not repeat the rejected live planar, no-parallax, broad-normal or shared recapture trials.

Primary local engine evidence: RendererSettings.h bGlobalClipPlane; ConfigCacheIni.cpp
command-line overrides; PlanarReflectionRendering.cpp mirrored/stereo rendering;
PlanarReflectionSceneProxy.h transform/bounds; PlanarReflectionShared.ush fade;
SceneCaptureComponent.h/.cpp properties/visibility; KismetRenderingLibrary.h static cube API.
