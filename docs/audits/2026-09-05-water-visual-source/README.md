# Water visual source diagnosis — 2026-09-05

The production dock and seated images show pale blue-grey water. The exact cause is
not yet established from native material readback. A new surface-color value alone
would confound several different mechanisms. This is source preparation: no Unreal,
Blender, material, map or runtime change was performed, and no visual/physics gate passes.

`collect.py` records exact source/package/evidence hashes, two manually selected pixel
windows and small analytical consequences in `observations.json`. Run it with Python,
Pillow and NumPy from this isolated folder. It reads the active checkout but writes
only beside itself. The report binds UE 5.8.2 / CL 56702186 source, not a running shader.

## Observed evidence and limits

The two 2038×788 screenshots are `gates/production-dock-viewport-1.png` and
`gates/production-cockpit-seat-viewport-1.png`. Their visible-water windows have median
RGB8 (156,180,202) and (141,161,180), with median HSV saturation 0.230 and 0.208.
These numbers describe those windows; they are not a style score. The frames visibly
include the editor floor grid, icons and selection lines. The seated view also has
the old white windscreen. Obtain the same pose in Game View before comparing water
appearance; editor overlays and a changing glass/material pass would contaminate it.

The current native cockpit recovery receipt (`gates/mcp/cockpit-instance-recovery-1/
builder.json`, SHA 9a83cfb8…cbe0bd) verifies the flat provider at sea level 0 cm and
`MI_Sand_Island` on Beach, DeepSeabed, EntranceSeabed and OuterShelf. This is stronger
evidence than assuming the new terrain lost its old underwater-material assignment.
It does not read those materials' resolved parameter values or demonstrate their pixels.

The archived native/Python water inventory SHA
`54745fe9c55f6bf7f628ac541647e43a2f958ee85a36dd0c91c3c342293a6d27`
identifies surface component 146 (`GEN_Sea`, `MI_Water_Island`, Z=0) and deep backing
147 (`GEN_DeepOcean`, `MI_DeepOcean`, Z=-4500 cm). Legacy 48/50/51 are hidden and outside
the rendered scope. Its collection itself did not verify registration or native effect;
the later root-owned native exact-two diagnostic does. The production scene preserved
the two planes. The inventory's water/deep instance hashes still match the files read
by this collector: `486e5a8d…3e0b4` and `a02adb90…2f07`.

The style intent in `Seaplanes/docs/look/water-{shallow,pool,deep}.md` remains useful:
visible seabed in sage/jade/turquoise shallows, dark blue/teal deeper water, directional
sky reflections and fine irregular highlights. Their inferred metres, old image gates
and old Unity recipe paths are superseded by the user's style-only references and the
current Unreal source. Do not shrink or flatten the departure lane to imitate a picture.
The frozen navigation source has a 900 m lane, 30 m width and 7.231 m minimum measured
depth; source seabed bounds are included in the JSON. Those are geometry facts, not
physical water-color predictions.

## Source-supported mechanisms

1. **Opacity has no depth input.** `tools/unreal_art/build_water2.py:39–49` authors
   BaseColor from `WaterColor` and alpha from `Lerp(OpacityFlat,OpacityEdge,Fresnel)`.
   The Fresnel exponent is 4 and base reflect fraction .04. It cannot itself distinguish
   shallow sand from a deep basin. At grazing angles, a high edge opacity suppresses
   the already-colored backing. Historical output JSON and prose disagree on settings
   (.34/.56/.44 flat, several colors); none is a current native parameter snapshot.
2. **Depth tint belongs to the opaque ground graph.** `build_rock_ws.py:125–180`
   computes `saturate(-WorldZ / AbsorbDepth)`, multiplies the actual texture albedo by
   a white-to-absorption-color factor, then mixes toward DeepColor using
   `pow(saturate(-WorldZ / DeepDepth), DeepCurve)`. Values are in Unreal centimetres.
   Signed factors have unusual exact names such as `SandZSSandAbsorbDepth` and
   `SandZSSandDeepDepth`; use discovered names, not a guessed spelling. The default
   script has 7/28 m sand distances, while the later notes record 12.5/21 m tuning.
   Native resolved values and connected graph are needed. Above-water sand must remain
   untouched. Replacing textured albedo with a solid teal was already rejected as milky.
3. **DeepOcean is a backing plane, not a second water surface.** `add_deepplane.py`
   parents its MIC to `M_Sand_Island`, sets SandBrightness=.045, SandTint=(.30,.42,.60)
   and zero normal strength. Those are authoring instructions, not verified current
   values. Its purpose is a dark opaque background beyond terrain, avoiding a rectangle
   where translucent water otherwise sees sky. Do not assign the translucent surface
   material to it or change its height as a color experiment.
4. **The initial lighting mode was wrong, but current status is unknown.**
   `build_water2.py` leaves the default mode; old `probe_watermode.json` reports
   VolumetricNonDirectional. `fix_water_lighting.py` changes SurfaceForwardShading.
   Installed `EngineTypes.h:316–351` explicitly says the former ignores material normals
   and the latter supports surface specular lighting. Determine which saved graph is
   active before repeating that fix. A stale old receipt is not a reason to overwrite it.
5. **WaveStrength is an ineffective strength control in the shown graph.** The graph
   multiplies the entire sum of normal XYZ by a positive scalar. Installed
   `MaterialTemplate.ush:4353–4373` normalizes that vector. Thus positive scalar changes
   cancel (host error <1e-14). The old WaveStrength=9 no-change trial does not independently
   prove a lighting-mode defect. SparkleAmount does change relative layer weighting.
   A later real normal-strength control should scale tangent XY and retain/reconstruct Z;
   that is a separate microstructure experiment, not the current color test.
6. **Normal tiling is UV-based despite a world-space docstring.** The graph uses
   TextureCoordinate; both current BasicShapes planes span 20 km (`spawn_sea`, scale
   20000 on a 100 cm plane). The old comments assumed 6 km. With a unit UV span, 9000
   repetitions produce 2.222 m instead of .667 m; 34000 produce .588 m instead of .176 m.
   Confirm actual UV span/current tilings before any correction. Preserve wave geometry
   and physics; this accounts only for normal-texture period.
7. **SceneDepth's alleged forward prohibition is not a demonstrated engine fact.**
   The installed `HLSLMaterialTranslator.cpp:8125–8156` emits CalcSceneDepth. Its explicit
   restrictions there concern mobile vertex use and a translucent output-velocity
   conflict. This does not prove a particular new shader works, but the historical
   blanket “forward translucency cannot read depth” claim is insufficient. A future
   optical-depth graph needs actual forward shader compilation and pixels; no such
   graph or physical Gerstner/wave activation is part of this pass.

## Exact read-only collection requested from the next editor

Use the current production map and bind its current saved hash after the aircraft
material operation. Keep current execution module hashes separate from historical
geometry evidence. Inspect the two exact `gen:sea` actors, their world transform,
visible/hidden/main-pass flags, mesh, effective slot material and override array. Keep
the three excluded legacy consumers in the inventory. No arbitrary parameter writes.

For the effective surface MIC and its actual parent, collect native class/path,
base-property overrides, parent blend/shading/two-sided/translucency-lighting mode,
refraction method, translucency pass, tangent-space normal, depth-test/output-velocity
flags where exposed; explicitly report unavailable fields. Through the installed
MaterialEditingLibrary, enumerate expressions and parameter names, resolve scalar/vector/
texture values, and read source nodes for BaseColor, Normal, Opacity, Roughness, Specular
and WorldPositionOffset. The expected *source* parameter names are WaterColor,
OpacityFlat/Edge, WaterRough/Spec, WaveStrength, SparkleAmount and WaveA/B/CTiling.
Also inspect the normal texture's actual sampler/compression/sRGB setting and UV source.
Do not access hidden MaterialProperty members such as PixelDepthOffset.

For MI_Sand_Island and MI_DeepOcean, collect parent, scalar/vector names and resolved
brightness/tint/absorb/deep/sign/curve values, plus the BaseColor source chain. Confirm
that no fallback/default material is used after shader compilation. Preserve the actual
sky, light, fog, exposure and reflection settings; observe them with the existing full
world snapshot rather than tuning them in this experiment. Read the active provider,
sea-level sample and MPC WaveAmplitude=0; generated waves remain disabled.

## One bounded next visual experiment, pending that native preflight

If the native graph already has SurfaceForwardShading, the recorded Fresnel-only alpha
chain, a resolved edge opacity above .60 and unchanged neutral WPO, prepare **one new
MIC** `/Game/SeaplaneVR/Water/Look_V1/MI_Water_Grazing60`. Copy all resolved overrides
and the exact parent from the current surface MIC, change only `OpacityEdge` to .60,
and override only `GEN_Sea` slot 0 in the candidate production map. The value is an
explicit diagnostic proposal, not a claimed final optical constant. Do not edit the
original material, parent, deep backing, sand/rock, mesh, transform, lights, provider,
MPC, global grading or the five close-cockpit assignments. Preserve the exact map
checkpoint and complete before/after component state; verify saved/reopened assignment.

For the historical example flat=.44/edge=.90, this single change lowers alpha from
.765 to .553 at a 5° surface-view elevation, increasing the background weight by .212;
the host table includes other angles. That is an alpha-compositing consequence, **not**
a prediction of final lit UE RGB. At near-normal view the change is only .012 because
the Fresnel base fraction is .04. It therefore tests the pale grazing layer much more
than the overhead shallows.

Capture matched Game View dock, seated and elevated lagoon/deep-water frames with fixed
camera/exposure and settled shaders. Use manually fixed unobstructed water windows and
inspect the actual images: the proposed success signal is a stronger visible jade/teal
seabed transition at the dock while deep water remains dark and the horizon has no seam.
Reject the candidate if it reveals a brighter pale floor, flattens reflections, makes
the deep sea transparent, or produces no useful color separation. Keep the original
assignment and report that result; do not compound it with a color/brightness/tiling
sweep. If preflight instead finds the old volumetric lighting mode or a broken backing
graph, stop this opacity proposal and review a derivative correction for that measured
defect first. This source report performs neither branch.

A derivative slot identity no longer matches the current null-mode material scope.
Any later diagnostic must bind the new exact consumer/material evidence explicitly;
do not weaken counts, reuse the old scope receipt or promote these visual-control
frames to canonical LOOK/PERF. Native physics parity, visual quality, PSVR2 performance
and generated waves remain separate unpassed work.
