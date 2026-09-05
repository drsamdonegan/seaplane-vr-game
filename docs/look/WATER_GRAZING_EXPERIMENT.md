# One measured grazing-opacity control

The native read-only probe completed in PID 26188 with no unavailable fields:
`gates/mcp/production-water-native-probe-1/builder.json`, SHA256
`9703f220ae766ee1350ab0f5e14487b45a72148f7ff7978af3265d46c6692219`.
It confirms the prerequisite for the earlier single-variable proposal; it does not
establish the cause of every pale pixel or certify a finished water material.

| Native observation | Consequence |
| --- | --- |
| SurfaceForwardShading, DefaultLit, translucent, correct normal compression and sRGB=false | The old volumetric-lighting repair is already present; do not repeat it. |
| Opacity=Lerp(Flat .44, Edge .94, Fresnel); exponent 4/base .04, no connected Fresnel inputs | High grazing opacity is a concrete independently controllable source of backing suppression. |
| WaterColor linear (.003,.016,.042), roughness .075, specular .22 | The saved color is dark blue, not a missing/pale constant. Keep these unchanged. |
| Sand absorption 1250 cm, deep crossover 2100 cm, curve 1.05; absorption (.05,.80,.70) | The later underwater tint survives. The original sand and ground graph remain protected. |
| Deep backing inherits separate 700/2800 cm defaults and DeepColor (.011,.052,.058) | It is not identical to the tuned sand instance; watch for a deep-water seam when transmission increases. |
| UV tilings 880/3300/14000 on the 20 km surface | With unit UV extent, repeat periods are 22.727/6.061/1.429 m. Normal style is coarse, but changing it would confound this color control. |
| WaveStrength 1.25 multiplies the whole normal vector | The cancellation identified in the source audit remains applicable. Do not tune it in this control. |
| Actual FlatWaterProvider Z0; all MPC amplitude/speed/steepness zero | The control can preserve neutral geometry/physics; generated waves remain disabled. |
| Process AA method 3, forward 1, MSAA count 4, ScreenPercentage 0, DynamicRes mode 0 | Preserve these values during comparison. Process values are not an effective sample-count measurement. |

Create exactly one new child MIC:
`/Game/SeaplaneVR/Water/Look_V1/MI_Water_Grazing60`. Its parent is the unchanged
`MI_Water_Island`, so all existing parameter values and graph settings are inherited.
The only authored override is `OpacityEdge=.60`. Assign it only to slot 0 of the exact
`GEN_Sea` component `StaticMeshActor_146.StaticMeshComponent0`. DeepOcean, sand, rock,
normal tilings, source parents, original materials, aircraft materials, lights,
exposure, maps other than the candidate, provider/MPC and every foliage instance stay
unchanged. No mesh/material-parent creation, global tint or second experiment is included.

At a representative 5° view elevation, the measured .44/.94 Fresnel graph has alpha
about .793; the .60 control gives .553. That raises the simple background-compositing
weight by .240. At a normal view it changes alpha only .0136. These are analytical
alpha consequences; reflection, lighting and texture variation prevent translating
them directly into final RGB predictions.

## Fixed MCP source contract

Register `water_grazing_experiment(mode, run_id, previous_run_id='', previous_sha256='')`
with the existing fixed `_run` wrapper and recipe `scripts/game/water_grazing_experiment.py`.
Environment keys are `SEAPLANE_WATER_GRAZING_MODE`, `_RUN_ID`, `_PREVIOUS_RUN_ID` and
`_PREVIOUS_SHA256`. No caller map, material path, scalar value, camera or arbitrary
script is accepted. Every receipt goes to `gates/mcp/<run_id>/builder.json`, once.

1. Complete foliage recovery/import audits, then resolve or explicitly park placement
   at its runbook cap. Placement is now PARKED3/3 with saved map39b unchanged; the
   experiment proceeds on that recorded forest-free baseline. Capture a **fresh**
   dock baseline from the clean reopened saved map. AUTHOR accepts the current clean production map; it does
   not require the native probe's historical pre-foliage map hash. It requires the
   pinned native probe's original material/texture/MPC bytes and rereads its exact
   current surface graph, source parameters, neutral water and five CVar values.
2. AUTHOR creates/saves the one child MIC, verifies its sole override, resolved values
   and completed shader statistics. It freezes the live map hash and complete world
   snapshot, including all current HISM transforms. No old actor-count guard is used.
   Expected result: `WATER_EDGE_MIC_SAVED`.
   The installed UE5.8 scalar setter applies the value and updates the instance but
   returns an unchanged false result (`MaterialEditingLibrary.cpp:1485–1494`). The
   recipe deliberately ignores that boolean and immediately verifies both the sole
   authored scalar record and the resolved value. A no-op setter fails regardless
   of its return value. No second UpdateMaterialInstance call is needed.
3. APPLY takes the exact successful AUTHOR receipt ID/hash. Every Content package
   except this new MIC and the candidate map is frozen. It backs up the exact current
   map, assigns the single slot, compares the complete world with only that slot's
   effective/override arrays excepted, saves, reloads and repeats the readback.
   Expected result: `WATER_EDGE_SLOT_SAVED`.
4. AUDIT takes the exact APPLY receipt from a fresh editor PID, changes no property,
   and verifies saved scope/complete world. Result: `WATER_EDGE_SLOT_FRESH_READBACK`.
5. ROLLBACK takes the exact successful APPLY or AUDIT receipt. It permits only the
   same slot assignment back to the original MIC, saves/reloads, and requires the
   full observed world to equal the AUTHOR baseline. Result: `WATER_EDGE_SLOT_RESTORED`.
   The new MIC is retained as evidence. Map serialization can produce different raw
   bytes; the exact pre-operation backups remain available. A failed/partial mutation
   requires inspection rather than blind replay or deletion.

All operations require `ok=true`, the exact result, preserved Content/source flags
and `acceptance_eligible=false`. None claims a pixel/LOOK/PERF/PSVR2 pass. The wrapper
must bind the currently executing sources/modules, separately from old geometry proofs.
The recipe compares hashes before/after a call, not every old source file against the
historical probe: unrelated compiled/source changes do not invalidate unchanged water.

## Matched visual decision and stop

Root's already observed dock camera is location (8500,-16200,350) cm, pitch -8°, yaw
76°, roll 0°, FOV 90. Capture fresh after foliage, then repeat these exact native
camera/FOV settings after APPLY with Game View enabled, no selection/grid/labels/UI,
the same resolution/exposure/light/fog settings and settled shaders. The recipe does
not alter the camera. Preserve actual capture arguments, PNG and map hash on both
sides. The earlier `water-look-before-dock.png` is useful diagnostic history, **not**
the post-foliage comparison baseline. Animated normal phase may vary; do not demand
pixel equality or score shifting automatic water masks as a quality gate.

Inspect the matched images and fixed water-only windows. A useful result shows more
jade/teal seabed separation around the dock while retaining a dark deep channel and
coherent reflection. Reject and ROLLBACK if it exposes a brighter pale floor, makes the
open sea transparent, creates a backing seam, visibly flattens reflections or offers
no useful improvement. The single-variable result must guide the next pass; do not
compound it with further color/roughness/tiling edits in this cycle.

The new material path does not match the old null-mode identity scope. Any diagnostic
capture must receive newly observed exact consumer/material bindings, retaining both
water consumers and all exclusions; never lower counts or reuse old scope proof.

Host controls: `python scripts/game/water_grazing_experiment_selftest.py` reads the
fixed completed native receipt from G without starting Unreal. It tests the actual
eligibility, wrong lighting/reversed Fresnel inputs/nonneutral water/unknown readback,
and rejects extra slots or masked-out collision/foliage changes. Engine authoring,
save/reload, rollback and actual pixels remain unexecuted by this source preparation.
Three further controls cover the actual false-return-with-application behavior and
reject both false and true returns when the scalar was not applied.
