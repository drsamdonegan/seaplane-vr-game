# PSVR2 PC Seaplane VR — implementation and verification plan

**Current visual priority — 2026-09-08:** The user expects little time among the trees. Keep the grove reasonable as background and direct art work to AAA beach and lagoon cliffs, judged from walking, pier and aircraft views. Further forest planting and close-grove/fade work are deferred; performance and the full Unreal/PSVR2 goal remain open.

**Beach gravel transitions saved — 2026-09-08:** [audit](audits/2026-09-08-beach-detail/README.md). Blender MCP reviews a measured 3 m coastal gravel source; Unreal MCP blends it around fifteen existing shore rocks. One beach material binding and five new assets are saved, source/native cycle 1/3. Five matched views improve close ground detail; three fresh views confirm persistence. Fresh editor 44988 verifies 344 actors, 1,295 package hashes, clean assets and all foliage policies. All 1,289 previous non-map packages and six unrelated edits remain unchanged. Added base-pass cost is 0.159–0.161 ms with no extra draw calls; this is a desktop measurement, not headset acceptance. The wider beach, cliff repetition/joins, water and aircraft still need substantial work. Next: inspect the main cliff material projection and source scale; both rock colour channels currently use the same generated limestone image, and both normal channels use the same normal. Use that evidence to define a backing-material correction, preserving routes and existing geometry while retaining all parked cladding/scan/heightfield caps. Do not repeat the completed beach comparisons or return to forest detailing.


**Low shrubs and ferns saved — 2026-09-08:** [audit](audits/2026-09-08-understory/README.md). Blender MCP prepares four shrub and four fern variants; Unreal MCP saves 24 shrubs and 56 ferns in eight groups across five patches. Source cycle 1/3, native cycle 1/3. Six matched views show improved close vegetation; two obstructed distant grove views are excluded. All 16 native mesh levels pass position/topology/UV/normal correspondence, both materials compile, and fresh editor 41964 verifies 344 actors and 1,290 packages clean. All 1,270 previous non-map packages, routes, tree/grass policies and six unrelated edits remain intact. Map SHA256: `493c1bd078e49e2cb244efc5d85371bdac55561f3193d1d8c5b36b38135764dc`. Twelve 240-frame visibility controls measure added grove GPU cost of 0.015/0.144/0.204 ms; shore +0.008/+0.226/-0.112 ms. Whole-scene GPU time is 18.803–18.863 ms in the grove and 8.326–8.610 ms at the shore on RTX 3070/D3D11 SM5/mono; native 90 Hz and stereo remain open. Original sources remain intact; both editors exit normally, last 09/08/26 14:26:20 Sydney. 233 payloads totaling 142,841,918 bytes are archived and hash-verified. Whole environment remains below AAA: broader forest, limestone, ground transitions, water motion and aircraft/cockpit still need work. Current combined package and full PSVR2 journey remain open. Next: improve the rock-to-sand ground transitions around the three shrub patches with a bounded native material/contact study. Inspect current surface bindings and root/contact views first; preserve existing plants, terrain, collision and walking/boarding routes. Then review moving plant readability and fade before wider planting. Keep understory source/native cycles at 1/3, floor cycles at 2/3 and all prior canopy/cliff caps; do not repeat passing import, timing or fresh checks unchanged.


Current environment state (2026-09-08): [forest floor/root-contact audit](audits/2026-09-08-forest-floor/README.md) saves six new material/texture assets and five material bindings, with336actors/1271packages and fresh persistence verified. Physical-scale leaf litter replaces the stretched ridge finish and blends the saved64-crown ground skirts. Geometry, collision, tree placement/LOD policy, lighting, physics, water provider, XR, input, flight, cockpit and boarding contracts below are unchanged. Two-camera monoscopic material cost is measured; this does not pass stereo/native90 or AAA. The [environment overview](audits/2026-09-07-environment-status.md) and shared GAME-STATE/RUNBOOK own current visual gaps, next work and closed trial caps. Current combined packaging and complete actualPSVR2/Sense journey remain open.

Historical environment experiment (2026-09-07): [EF10 pine derivative](audits/2026-09-07-pine-derivative/README.md) is PARKED3/3. The corrected foliage atlas removes stray white coverage, but close branch artifacts remain. The production canopy is restored to EF9; fresh43352 verifies all313 actors, with only editor-icon identity/Color-address normalization. Fourteen pine candidate assets remain unassigned. No physics, input, water or flight contract changes. Its earlier next-work queue is superseded by GAME-RUNBOOK. AAA, full journey, current packaging, actual PSVR2/Sense and native90 remain open.


Earlier environment checkpoint (2026-09-07): [EF9 canopy coverage](audits/2026-09-07-canopy-coverage/README.md). Varied scale across 18,367 existing trees improves forest coverage; median height is now 8.70 m. Roots, rotations, meshes, materials, culls and collision remain fixed. Fresh verification matches all 313 actors and native asset settings; only the map changes among 1,161 Content packages. Conservative canopy bounds avoid the existing dock/departure prisms, without a new flight or collision-query claim. Close tree geometry and increased rendering cost remain unresolved. AAA, current package, full journey, actual PSVR2/Sense and native 90 Hz remain open.

Earlier environment checkpoint (2026-09-07): [EF8 daylight](audits/2026-09-07-daylight/README.md). One global sun at bearing 225°, elevation 48° improves the lagoon wall and native water highlights. Fresh verification matches 313 observed actors; only the map changes among 1,161 Content packages. Physics, geometry and runtime contracts remain unchanged. Observed r.EyeAdaptationQuality=0 disables physical-camera exposure, so stored EV13.5 is not an active calibration claim. AAA, current package, complete journey, actual PSVR2/Sense and native 90 Hz remain open. Next fuller canopy and shoreline dressing.

Earlier environment checkpoint (2026-09-07): [EF7 lagoon reshape](audits/2026-09-07-lagoon-reshape/README.md). Unreal remains the only playable runtime; Blender authors assets through MCP. The production map now binds 38 coherent terrain/scanned derivatives in LagoonReshape_V1, including traversal-query and aircraft-safety geometry. The shoreline band at or below 3.2 m, actor/aircraft scale and all vertex heights remain fixed. 4,519 existing vegetation instances and 12 coastal trees follow their original ground triangles. Native static wall/route/33 root checks pass after a fresh reopen; all 313 observed actors and 1,161 Content packages are accounted for. This is neither flight nor headset acceptance. Water/provider, input, gangway and flight contracts below remain authoritative. Package/rendered diagnostic scopes need updating; AAA, moving stereo/Sense, complete journey and native 90 Hz remain open. Next environment work is lighting/sky/water highlights, then fuller canopy and shoreline dressing.

Earlier environment checkpoint (2026-09-07): [EF1](audits/2026-09-07-environment-finish/README.md). User priority is AAA environment finishing. Nine production render material slots use new depth-driven water, underwater sand tint and Blender-authored ground litter. Seven new material/texture assets and one map were saved and verified after restart. Physics geometry, provider/MPC, renderer profile and C++ remain unchanged. DepthFade is a view-ray artistic absorption approximation; it does not replace the physical water provider. New materials require updated rendered diagnostic scopes and stereo GPU measurement before acceptance. AAA, PSVR2/Sense and package gates remain open.

Latest gameplay checkpoint (2026-09-07): [dock-relative access](audits/2026-09-07-dock-route/README.md).
The approach and both exit floors now bind to the fixed gangway hinge in all three
affected levels. They retain their reviewed XY and the actual 120 cm deck top; approach
height derives from the player's capsule. Exit resolution requires the actual lowered
BOARD mechanism and exact CrossarmQuery support, an upright capsule, five sole rays,
water depth and the restored head sphere on Pawn and Camera channels. Revalidate under
fade before committing, then force the next CharacterMovement floor check. Never use
the aircraft's moving exit markers for a bound production gangway or silently accept a
missing/unreviewed gangway. Preserve the existing measured tracking floor and foot basis.
Focused cycle3 passes54 exits across27 real-mesh poses plus refusal/restoration controls.
The27-test broader suite passes with one unrelated connectivity warning. Saved/fresh
Unreal MCP and four live production queries pass. The latter supply synthetic head poses;
the player remains Suspended without tracking. This is geometry/query evidence only.
Physical Sense boarding/exit, dynamic mooring, recovery/full return, a current package,
AAA visual approval and native90Hz are still open. Prior attempt caps are unchanged.

Preceding checkpoint: [aircraft compound collision](audits/2026-09-07-aircraft-collision/README.md).
The saved production aircraft now uses the existing 26-part cooked convex mesh on
its single Chaos body. Blender/native source correspondence, full-volume berth and
wing-obstacle checks, actual impact, mass/lifecycle checks and all 27 editor tests pass.
Fresh-editor SIE records zero contacts with all dock collision enabled, compared with
35 for the old box. Roll settles near zero; pitch remains 4.893 degrees and the body
sleeps after 0.912 seconds. This resolves the observed false contact, not dynamic mooring.
Only the DataAsset collision reference changed; mass/forces/water/visuals/maps remain
unchanged. [Runtime collision contract](vr/AIRCRAFT_COLLISION_IMPLEMENTATION.md).
New convex derivation remains parked 3/3; its 2 cm fit gate did not pass. Existing-mesh
reuse does not promote that gate. Its raised exit floors are corrected by the later
dock-relative access checkpoint above; complete route/zone and compliant mooring/recovery remain open.
The package, three legacy clients and seven rendered campaigns require current
verification; full journey, AAA visuals, PSVR2/Sense and native 90 Hz are still open.

The preceding [package and full audit](audits/2026-09-07-pass3-checkpoint/README.md)
retains a successful build/cook, but legacy Flight.Smoke fails
in both packaged and editor-launched clients. All27 editor tests and two legacy
clients pass cleanly; seven separate rendered campaigns remain unverified against
current source. Six visual rows fail and actual PSVR2/Sense/native90Hz are open.
Source-matched packaging does not establish a playable journey or AAA acceptance.

GAME-PLAN D-G5's JSBSim air-model fallback is overdue. The
[pinned-source assessment](audits/2026-09-07-jsbsim-assessment/README.md) now builds
the upstream DLL and verifies a fixed-step force API fixture without a second pose
integrator. The stock UE wrapper is PARKED3/3 at UHT; attempt3 is our malformed
category patch, with a corrected but unbuilt candidate retained. No wrapper C++
compile/load/package pass exists. A separate native diagnostic confirms cached
control-filter dt is incompatible with changing executive dt. This assessment
does not implement or calibrate the S.21 air model. Preserve these
runtime contracts: one authoritative rigid-body/force integration, bounded POD
input and lifecycle barriers, no competing transform integrators, and retained
hydrodynamics/mass/controls. An upstream UE-version statement cannot replace local
build, units/axes, force ownership, flight-envelope and packaging verification.
The prospective resident air provider must export only aero forces/moments to
Chaos, retain one owner for hydro/powerplant/gravity and shift moments to the actual
COM exactly once. Initialize off the solver thread; prove allocation behavior,
actual variable-delta semantics, input freshness and retirement before promotion.
No fallback is installed in the current package. GAME-RUNBOOK/GAME-STATE own the
execution queue and all existing parked caps; no fourth unchanged attempt is allowed.

Status (2026-09-07): incomplete Unreal development build. The
[stateful powerplant audit](audits/2026-09-07-powerplant/README.md) records implemented
shaft-driven thrust, startup/coast, reaction/offset moments, completed RPM/phase and
freshness-aware propeller interlocks. Numerical and native component/impulse tests
support this candidate. The [tachometer audit](audits/2026-09-07-tachometer/README.md)
adds the sixth saved needle and native startup/coast coupling; production force-envelope
validation and complete flight/return remain open. Prior rendered flight evidence predates this
force-model revision and cannot accept it.

The [mass/balance implementation](vr/AIRCRAFT_MASS_PROPERTIES.md) now applies the
Blender-derived estimated operating mass, COM and full principal frame to the
shared journey DataAsset, with an explicit aerodynamic moment reference. Native
impulse/lifecycle tests and a fresh production observation pass; controlled flight
and water stability with this changed model remain required. Existing trim is
unchanged: the steady calculation fits50m/s, but slower speeds need stick input.

The earlier [current-mass flight audit](audits/2026-09-07-mass-flight/README.md) records
actual rendered failures on that saved model. Correcting both measured float volumes
through Unreal MCP prevents capsize (maximum roll4.85deg), but full-power takeoff remains
nose-down at about14.32m/s despite full elevator. Hull displacement and powered pitch
balance require correction before flight acceptance. See [hydrodynamics v2](vr/hydrodynamics-v2.json).
Those were attempts1 and2; the third now tests the v5 correction described below.

[Closed hull buoyancy](vr/HULL_BUOYANCY.md) is now implemented and saved through
Unreal MCP as [hydrodynamics v3](vr/hydrodynamics-v3.json). The447-vertex/882-triangle
boundary matches independently measured displacement/centres; native force ownership,
Chaos impulse and27 editor tests pass. Fresh MCP reload verifies only the shared
DataAsset changed; all3worlds and other1080 Content are preserved. No new flight attempt
was used. All7 selected rendered campaigns are now historical/unverified against the
new model. [Hydrodynamics v4](vr/hydrodynamics-v4.json) now corrects the measured15cm
pressure-panel datum error through MCP, retaining every other setting. A shallow-contact
native regression passes; stationary full-power running remains nose-down. The
[datum audit](audits/2026-09-07-panel-datum/README.md) records the next measured mismatch:
uniform pressure normals ignore the curved forebody keel. [Local keel pressure v5](vr/KEEL_PRESSURE.md)
now corrects that basis through measured symmetric longitudinal strip normals. Native
analytic/passivity checks and fresh MCP saved readback pass; the stationary force study
finds an accelerating low-pitch branch through35m/s. Rendered cycle3 now reaches40m/s
and100m in45.065s and completes its360-degree circuit at122.882s. Stable landing fails:
first returning wet sample169.986s leaves only0.014s before the170s deadline. No force
clamps/nonfinite state/engine limit intervention. The campaign is parked3/3; retain
takeoff/circuit progress, carry approach timing into the next work pass, and do not
extend deadlines or relabel a fourth attempt. Populated flight/return and AAA/PSVR2
acceptance remain open.

The [mooring/inertia checkpoint](audits/2026-09-07-mooring-primitives/README.md)
now disables and verifies native body inertia conditioning, including recreation.
Fresh Unreal MCP simulation confirms the actual production flag is false; all
three saved worlds and1,081 Content packages are unchanged. All27 broader editor
tests pass without warnings or errors. A separate two-body compliant tether and
full-tensor dissipative capture planner pass native mechanics tests, but the
production scene still uses a fully locked world fixture. Queued capture/release,
fade, settled berth clearance and compliant recovery remain unimplemented; follow
[the integration order](vr/MOORING_IMPLEMENTATION.md). Because native source has
changed, all seven selected rendered campaigns are historical/unverified against
this checkpoint. Retain their outcomes and caps; do not launch a fourth flight.

The later [mooring bridge audit](audits/2026-09-07-mooring-bridge/README.md) implements
the bounded POD semantic edge and explicit next-frame completion barrier in the
existing Chaos adapter. Native100 token completions plus cancellation, rejected
publication and retirement controls pass; broad27/27 are clean. This is adapter
protocol evidence. The flight component, player, zone, actual scene application
and compliant recovery are still to be connected; the saved rigid fixture remains.

Current production map is `11301bda…`. Recent canopy normals/palette/culling, dock
materials, gangway and instrument work are retained. The environment still falls
below the reference target. Neither mandatory milestone is accepted: there is no
verified current packaged PSVR2 shore-to-flight-and-return journey, nor approved
AAA visuals and measured native90Hz on the full route. The retained Development
package predates these changes. Unity is historical; Unreal is the only runtime and
Blender may author assets. Use their MCPs for scene/asset changes.

Live queue, ownership, evidence and parked caps belong to
[GAME-STATE](../../Seaplanes/docs/goals/GAME-STATE.md); exact execution belongs to
[GAME-RUNBOOK](../../Seaplanes/docs/goals/GAME-RUNBOOK.md). The
[execution audit](audits/2026-09-05-execution-audit.md) records the user's style/scale
clarification. The seven references are style/rough shape, never a scale constraint.

Runtime target candidate: Windows 11, Unreal Engine 5.8.2, SteamVR OpenXR, PlayStation VR2 on PC; the final engine pin is made only after the packaged headset smoke gate

Authoring source: Blender 5.2 LTS island pipeline in this repository

Primary experience: walk around the lagoon, board the seaplane, taxi to open water, take off, fly a realistic circuit around the island, land, return, and exit the aircraft

---

## 1. How to use this document

This is the **runtime contract**, not the current execution order. Authority is split:

- [GAME-PLAN](../../Seaplanes/docs/goals/GAME-PLAN.md): product outcome, eleven tracks, gates,
  pass exits and stop condition.
- [GAME-RUNBOOK](../../Seaplanes/docs/goals/GAME-RUNBOOK.md): exact order, commands,
  verification, cycle caps and fallbacks; supersedes this document's old phase order.
- [GAME-STATE](../../Seaplanes/docs/goals/GAME-STATE.md): live queue, ownership, best-known-good,
  parked work and blockers.
- This document: physics, water, XR, input, packaging and test behaviour. Numbered phases
  below group system requirements; read the sections needed by the active runbook item.

The 2026-09-05 user goal makes beach/pier locomotion, boarding, seated calibration and Sense
cockpit controls mandatory in P1.I/J. The aircraft-owned Pass 0 test rig must migrate to the
persistent explorer contract below. A seated diagnostic start cannot pass the user journey.
The [seven new references](reference/style-2026-09-05/README.md) are style/rough-shape
direction, not island-scale measurements. Change island/lagoon/exit dimensions for quality,
physical clearance and a measured lagoon departure; keep player/aircraft units consistent.
The user confirmed on 2026-09-05 that Unreal is the only playable runtime. Blender may be used
for assets; Unity is not required. Use Blender MCP and Unreal MCP for asset/scene changes,
with deterministic saved sources and the existing build/test contracts retained.

Optional features in this large spec remain subject to GAME-PLAN's product scope. Each system
section specifies:

- the outcome;
- exact implementation work;
- intended files/classes/assets;
- automated checks;
- headset checks;
- measurable exit criteria;
- evidence that must be recorded.

Maintain GAME-STATE during implementation; docs/vr/STATUS.md is an orientation pointer, not another queue. For every gate, record:

1. commit SHA;
2. Unreal version and build configuration;
3. PC CPU, GPU, RAM, GPU driver, SteamVR version, PlayStation VR2 App version, headset refresh rate, and SteamVR render-resolution percentage;
4. test command and report location;
5. measured values, screenshots, traces, or video;
6. `PASS`, `FAIL`, or `BLOCKED`, with no optimistic interpretation.

An automated desktop test cannot pass a headset gate. An editor test cannot pass a packaged-build gate. Reprojection or motion smoothing cannot be counted as native frame-rate success.

---

## 2. Executive outcome

The correct implementation is a new C++ Unreal project, kept alongside the existing Blender art pipeline, using OpenXR through SteamVR. The player remains one persistent VR character. On foot, that character uses continuous/teleport locomotion, snap/smooth turn, optional jump, wading, hand interaction, and comfort settings. When boarding, the same tracked rig follows the seat basis of a separately simulated seaplane actor without attaching the character root to the Chaos body; inputs and hands are routed to the cockpit without destroying or replacing the HMD rig.

The seaplane uses a custom Chaos rigid-body flight model rather than a wheeled-vehicle approximation. Aerodynamic forces, engine/propeller behavior, stalls, ground effect, wind, buoyancy, planing, water drag, hull slap, and landing impact are data-driven and evaluated in physics substeps. Visual water and hydrodynamics share the same wave sampler.

The production renderer starts with Forward Shading, MSAA, Instanced Stereo, baked/static indirect lighting, traditional LOD/HLOD, and no Lumen or Nanite. This is the safest 90 Hz PCVR baseline. A Deferred/Nanite experiment may be measured early, but it may replace the baseline only if it meets all visual and native-frame-time gates on the actual PSVR2 PC. Epic currently describes Nanite/Lumen XR support as experimental and unavailable in the Desktop XR Forward path.

The plan targets native 90 Hz first. PSVR2 has a 90/120 Hz display; 120 Hz is an optional later performance mode. Acceptance uses a warmed, deterministic circuit, records Game/Render/GPU time separately, and verifies compositor misses at the actual runtime-recommended per-eye render dimensions with SteamVR per-application resolution fixed rather than automatic. Section 6.5 defines the non-conflicting percentile, sustained-segment, hitch, and hardware criteria. A 120 Hz tier remains optional.

---

## 3. Historical pre-implementation audit (not current status)

The following observations describe the original starting point. The current .uproject,
modules, map, test assets and diagnostic build now exist. Use GAME-STATE and the dated audit
for current readiness; do not interpret §3.2's original absence list as today's inventory.

### 3.1 What exists

This repository is a sophisticated procedural Blender environment pipeline, not a game project.

- The canonical art source is generated from `scripts/lib/params.py`, `scripts/lib/island_field.py`, `scripts/lib/seabed.py`, and associated Blender scripts with deterministic seed `74219`.
- `blender/Island_Master.blend` contains the latest island, seabed, foliage placements, render-only water, validation cameras, and lagoon props.
- `scripts/10_unreal_export.py` can split island/seabed geometry into Unreal sectors, generate collision proxies, and write FBX/USD plus `exports/manifest.json`.
- `exports/textures/material_spec.json` contains useful runtime material parameters and vertex-color semantics.
- `assets/Seaplane_S21.blend` contains a useful exterior aircraft reference.
- The existing Blender validation and quality scripts are valuable upstream tests and should remain intact.

### 3.2 What does not exist

There is currently no:

- `.uproject`, Unreal module, config, map, GameMode, player pawn, input asset, or build target;
- OpenXR, SteamVR, PSVR2, HMD, motion-controller, locomotion, grab, or comfort implementation;
- vehicle-entry system, cockpit, flight model, engine, buoyancy, water physics, mission, recovery, save/settings, audio, VFX, or haptics;
- Unreal Automation/Functional test suite, packaged build, performance baseline, or verified Windows import;
- runtime water or current runtime foliage mesh package;
- verified license/provenance record for the supplied aircraft GLB.

### 3.3 The checked Unreal export is stale

Do not begin production against the current `exports/fbx/Island_Sectors.fbx`.

- The checked export and manifest are from an older island revision and report approximately 218.4 m × 187.39 m with a top elevation near 80.07 m.
- The current final base geometry in `blender/export/meta_final.json` is approximately 230.51 m × 274.31 m, from about -42.36 m to +62.66 m in Z.
- Current foliage placements, shore rocks, camera definitions, and props differ from the exported CSVs and reports.
- `scripts/39_rebuild.sh` does not refresh the Unreal FBX/manifest and does not export foliage CSVs.
- The critical island `.blend`/NPZ files and runtime FBX/USD outputs are ignored by Git, so a clean clone cannot receive the current world without an explicit artifact strategy. `assets/Seaplane_S21.blend` is tracked, but its raw source GLB currently exists only through an absolute path under the author's Downloads directory.

Phase 0 therefore freezes one authoritative world and regenerates every downstream runtime artifact from it.

### 3.4 Fixed-camera art tricks cannot enter VR

The Blender reference-matching path changes geometry variants, vegetation, plane visibility/scale, and some material gains according to the active camera. Those techniques are useful for matching still images but invalid for stereo, head-tracked VR. Gameplay must use:

- one base island geometry, not `Island_T3.blend` or camera-swapped geometry;
- one physically coherent foliage placement set;
- one full-scale aircraft;
- view-independent materials and lighting;
- no per-camera object visibility or palette changes.

### 3.5 The aircraft is a visual source, not a gameplay vehicle

The current aircraft is one joined static mesh with:

- 11.5 m wingspan, 8.03 m length, and 3.50 m height at full scale;
- about 220,504 vertices and 260,000 triangles;
- 22 material slots and 66 texture files;
- no rig, animation, named control surfaces, propeller pivot, cockpit controls, seat, sockets, hand poses, collision, LODs, or flight data;
- thousands of disconnected islands and extensive non-manifold topology, making automatic loose-part separation unsuitable for final control surfaces;
- no recorded distribution license or attribution.

The old reference aircraft was 11.5 m wide and sometimes rendered at scale 0.73. Accepted D-G6 now uses a scripted S.21 with a 10.5 m target span: validate 1050 uu against its source manifest/data asset at WorldToMeters=100. Do not apply the historical 1150 uu reference-mesh assertion to the replacement asset. The 2026-09-05 audit measured an invalid 10.5 uu import.

Create a non-destructive gameplay derivative. Never build final physics, interaction, or pivots around the joined render mesh.

### 3.6 The island is a hero location, not enough flying world by itself

At plausible seaplane speeds of 35–50 m/s, the aircraft crosses a roughly 230 m island in 5–7 seconds. The runtime world therefore needs several kilometres of ocean, cloud and horizon dressing, and an explicit recovery boundary. The detailed 500 m-class seabed stays around the island; distant ocean becomes an opaque/deep-water approximation.

The intended route is:

1. start on the lagoon beach/pier area;
2. walk or wade to the moored aircraft;
3. board and start it;
4. taxi through the arch/channel to open ocean;
5. take off outside the confined lagoon;
6. fly a circuit around the island;
7. land on open water;
8. taxi back through the entrance;
9. moor and exit.

The lagoon is not long enough for a believable takeoff run. Flying through the arch can be an optional expert challenge, not the normal takeoff route.

---

## 4. Supported hardware and runtime constraints

### 4.1 Supported path

Use this stack:

```text
SeaplaneVR-Win64-Shipping.exe
        │ OpenXR API
Unreal Engine OpenXR plugin
        │ active OpenXR runtime
SteamVR
        │ Sony PC driver/app
PlayStation VR2 App + PSVR2 PC adapter
        │
PSVR2 headset + two PSVR2 Sense controllers
```

Do not target Sony's PS5 SDK. Do not enable Unreal's deprecated legacy SteamVR plugin. SteamVR must still be installed and selected as the machine's active OpenXR runtime.

### 4.2 Features that may be used

- headset positional/orientation tracking;
- two tracked Sense controllers;
- sticks, face buttons, triggers, grips, controller poses, and basic vibration when exposed by the runtime;
- 2000 × 2040 panel resolution per eye and approximately 110-degree field of view;
- 90 Hz and 120 Hz headset modes;
- passthrough for system/runtime setup, not as a game dependency;
- fixed foveated or variable-rate shading only if exposed and measured on the target PC.

The panel dimensions are not a render-target constant. Use the projection views, FOV, IPD, recommended image dimensions, and sample count supplied by the active OpenXR runtime; SteamVR resolution scaling and distortion can make them differ from the physical panel.

### 4.3 Features that must not be required on the supported PC path

Sony's official PC support currently lists these as unavailable:

- HDR output;
- headset vibration/feedback;
- eye tracking;
- eye-tracked foveated rendering;
- Sense adaptive triggers;
- advanced Sense haptics beyond basic vibration.

Do not hide unsupported dependencies behind a settings toggle and call them complete. Community hacks, unofficial drivers, or controller-emulation utilities are out of scope for the supported build.

Sony also states that the PC play area does not automatically switch to see-through when the user steps outside it. The game must not rely on that PS5 behavior: keep the full loop available through stick/teleport locomotion and seated controls, show cable/play-area guidance, and safely hold the simulation on tracking/focus loss.

### 4.4 Controller-profile rule

Do not assume that SteamVR reports a unique PSVR2 OpenXR interaction profile. The Phase 2 device probe must log the active runtime, system name, supported OpenXR extensions, interaction profile for each hand, bound inputs, pose validity, and haptic result. Bind semantic actions to the profiles actually observed on the user's PC, plus the profiles Unreal's SteamVR OpenXR path officially supports. Keep keyboard/gamepad simulation for automated testing.

Epic's public supported-device list does not explicitly certify PSVR2 on PC. Compatibility is mediated by SteamVR OpenXR, so the real-device qualification gate is mandatory even though the user's headset already works with SteamVR titles.

---

## 5. Product definition

### 5.1 Minimum high-quality vertical slice

A first-time player can, without taking off the headset:

1. launch a packaged build from SteamVR;
2. calibrate standing or seated height and choose dominant hand/comfort preset;
3. look around a high-quality lagoon with consistent player/aircraft scale and an art-directed island layout;
4. walk, teleport, snap/smooth turn, optionally jump, and wade near shore;
5. see tracked hands and interact reliably with world objects;
6. approach the seaplane and understand how to board;
7. use a short fade-assisted climb/seat transition without world shift;
8. start the engine using cockpit controls or a clearly labeled quick-start option;
9. taxi, steer, feel waves and accelerate onto the step along the measured lagoon departure corridor;
10. take off, trim, bank, climb, stall and recover, and fly a circuit;
11. experience coherent engine, propeller, wind, water, stall, and impact audio/VFX;
12. land on water, slow, taxi back, moor, shut down, and exit;
13. recover safely after a crash, inversion, lost plane, deep-water fall, or tracking interruption;
14. maintain native frame rate without visible one-eye artifacts, camera shake, or tracking-origin drift.

### 5.2 Control modes

Ship all three through one semantic input router:

1. **Physical cockpit** — right hand grabs the stick/yoke, left hand controls throttle and switches, pedals/rudder use a stick axis or optional hardware.
2. **Virtual controls** — right thumbstick pitch/roll, left thumbstick yaw/throttle, buttons for trim/engine; intended for accessibility and tracking failure.
3. **Desktop/gamepad/HOTAS test mode** — used for automation, tuning, spectator demos, and optional player preference.

Physical and virtual modes must produce the same normalized control-command structure. Flight physics must never read device keys directly.

### 5.3 Flight modes

- **Authentic**: full stall, torque, water handling, trim, turbulence, no auto-level; default target for the requested realistic experience.
- **Comfort**: reduced turbulence and roll-rate gain, stronger damping, optional dynamic vignette, and a more forgiving binary crash/recovery threshold.
- **Assisted**: optional coordinated-turn help, pitch/roll damping, quick start, and stall warning/protection; never silently enabled in Authentic.

### 5.4 Explicitly out of first-release scope

- PS5/console packaging;
- multiplayer;
- combat;
- full-body avatar or networked IK;
- dynamic weather or day/night cycle;
- fuel planning, mixture, carburetor icing, component wear, gradual damage, detailed engine failures, breakable parts, or full study-level systems;
- arbitrary global swimming/climbing systems;
- unofficial PSVR2 eye tracking, adaptive triggers, or headset haptics;
- a large archipelago or procedural mission world.

These exclusions protect the core loop. Data structures may leave room for later expansion.

---

## 6. Definition of done

The project is complete only when all conditions below pass in a clean Win64 Shipping build on the user's PSVR2 PC.

### 6.1 Functional acceptance

- [ ] Build launches into VR through SteamVR/OpenXR with no command-line workaround.
- [ ] Both Sense controllers track, bind, and vibrate at a basic level.
- [ ] HMD position/orientation is never overridden by gameplay code.
- [ ] On-foot movement, turn, jump toggle, teleport, recenter, height calibration, and wading work.
- [ ] Player can board, sit, recenter, release controls, exit, and repeat at least 25 times without drift or invalid state.
- [ ] Plane can start, idle, taxi, steer, take off, fly, stall/recover, land, stop, and shut down.
- [ ] One uninterrupted beach-to-flight-to-beach loop succeeds.
- [ ] Crash, inversion, out-of-bounds, abandoned plane, and player-in-deep-water recovery all work.
- [ ] Menus and prompts are usable from both hands and do not require a desktop monitor.
- [ ] Settings persist across restart.

### 6.2 Simulation acceptance

The implementation must first freeze the aircraft engineering specification described in Phase 6.7. Final target values live in versioned simulation Data Assets and are traceable to that specification. The initial bands below are deliberately plausible rather than falsely historical:

- takeoff indicated airspeed: 18–24 m/s (35–47 kt), depending on load/wave state;
- aerodynamic stall onset: 16–21 m/s (31–41 kt) at neutral configuration;
- cruise: 40–55 m/s (78–107 kt) at a sustainable throttle setting;
- initial climb: 2.5–5.0 m/s near best-climb speed;
- power-off glide ratio: 7:1–11:1;
- coordinated 30-degree bank turn does not gain energy;
- controls retain authority near takeoff without arcade-like instantaneous rotation;
- aircraft settles upright at the authored waterline with engine off;
- calm-water rest does not drift, oscillate, or gain energy materially over 10 minutes;
- takeoff/landing outcomes stay within 5% when render rate is 60, 90, or 120 FPS and physics configuration is unchanged;
- no NaN/Inf transform, velocity, coefficient, force, or telemetry value during a 30-minute stress run.
- substep callbacks never read a `UObject`, `UWorld`, Data Asset, controller, or subsystem; thread-boundary instrumentation reports zero violations;
- a normal contact below the configured threshold produces feedback but no hidden health loss, while a threshold-crossing impact produces exactly one binary `Crashed` transition and a recovery route.

These bands are tuning goals. If aircraft provenance yields reliable real specifications, replace the goals with sourced values and document the change.

### 6.3 Comfort acceptance

- no code-driven head bob, camera shake, FOV change, cinematic camera takeover, or forced head rotation;
- snap turn default 30 degrees; smooth turn and continuous motion are opt-in or selected through presets;
- teleport remains available on foot;
- seat/exit/reset transitions use blink/fade, not camera interpolation;
- optional vignette responds to artificial locomotion and aircraft angular velocity but never obscures instruments completely;
- cockpit frame remains visible as a stable visual reference;
- five testers complete a 20-minute circuit; discomfort ratings and chosen settings are recorded, and no severe issue is left unexplained.

### 6.4 Visual acceptance

- real-world scale is correct at `WorldToMeters = 100`;
- latest canonical island, not the stale export, is present;
- no one-eye material, water, shadow, particle, or stereo-layer artifact;
- no camera-dependent mesh/material swaps;
- rock, beach, water, and vegetation preserve the approved art direction while remaining view-independent;
- water visual height matches physics wave height within 3 cm in calm conditions and 8 cm in rough conditions at buoyancy probes;
- plane has a believable near-field cockpit, correct control pivots, spinning/blurred propeller states, control-surface animation, shadows, and LOD transitions;
- foliage has no dominant visible popping during the prescribed circuit;
- sector seams do not show gaps, normal discontinuities, or collision ridges.

### 6.5 Performance acceptance

Performance is hardware-bound. Phase 2 records the user's actual target PC; Phase 16 must additionally nominate and test a **minimum** and **recommended** PC before publishing either hardware statement. A gate may say “passes on target PC” before that matrix exists, but it may not claim broad minimum-spec support.

Authoritative 90 Hz acceptance uses a Win64 Shipping package, current stable SteamVR, Motion Smoothing off, and SteamVR **per-application resolution set to a fixed 100% with Auto resolution disabled**. Record both SteamVR's percentage and the actual OpenXR-recommended/rendered width and height for each eye; do not infer render size from the physical panel specification. Record background processes and target CPU/GPU/driver.

Use a matched build pair from the same commit/cooked content: (A) Shipping for SteamVR application/compositor timing, dropped/reprojected frames, manual headset behavior, and user-visible hitches; (B) an instrumented Test or Development package with stats/tracing enabled for Unreal Game/Render/RHI/GPU breakdown, draw calls, and profiles. Hash and compare cooked asset registry, renderer config/CVars, scalability, RHI, map, route, resolution, and PSO cache; the only allowed differences are instrumentation/logging/test code. Run identical routes back-to-back. If median SteamVR application CPU/GPU timing differs by more than 3% between A and B, investigate and re-establish equivalence before using B to diagnose A. Do not assume console `stat` commands or full GPU profiling exist in Shipping.

Use two separate measurements:

1. **Cold/first-use run** — record process-to-first-interactive time, shader/PSO compilation, asset streaming, and the largest hitch. A cold result is reported but is not mixed into warm-route percentiles.
2. **Warm acceptance route** — complete one priming loop, wait for stable streaming, reset counters, then capture three consecutive prescribed circuits plus each 60-second worst-view hold.

For the combined warm sample:

- median Game Thread < 7.0 ms;
- median Render Thread < 7.0 ms;
- median GPU < 9.5 ms;
- p95 Game, Render, and GPU each < 10.0 ms;
- p99 Game, Render, and GPU each < 11.11 ms;
- every designated 60-second worst-view hold has a 1-second rolling p95 GPU < 10.0 ms;
- fewer than 0.1% compositor-reported dropped/missed application frames, and zero sustained reprojection intervals;
- no individual Game/Render/GPU sample above 25 ms after the priming loop; such a sample is a hitch failure even if p99 passes;
- no unbounded growth in UObject count, Niagara components, audio voices, memory, or physics bodies during a 45-minute soak.

These criteria are intentionally different: percentiles describe the whole route, the rolling value catches sustained expensive views, and the 25 ms ceiling catches isolated warm hitches. Shipping SteamVR timing/compositor counters are authoritative for native-frame success and hitches; the matched instrumented build is authoritative for the named Game/Render/RHI breakdown and bottleneck attribution. Native success may not rely on motion smoothing/reprojection. Record SteamVR Frame Timing, actual per-eye dimensions, and—in the matched instrumented package—Unreal Insights, `stat unit`, `stat gpu`, `stat RHI`, and representative GPU profiles. Profile packaged builds, not only VR Preview. A 120 Hz tier, if shipped, repeats the same methodology with p95 < 7.5 ms and p99 < 8.33 ms; it is not required for release.

---

## 7. Non-negotiable engineering decisions

### 7.1 Engine and project

- Treat Unreal Engine **5.8.2** as the candidate, not an irreversible pin: it was newly hotfixed when this plan was written. First package and run the untouched VR Template on the actual PSVR2 PC. In parallel, identify the latest available stable UE 5.7.x installer/source revision as the rollback candidate and run the same smoke if 5.8.2 shows an engine-level regression.
- Freeze the exact engine association only at `G2_PSVR2_OPENXR`, record the selected build plus the identified rollback version/source, and do not migrate production content before that decision. The rollback requires a separate scratch-template hardware smoke only if 5.8.2 has a reproducible engine-level failure; do not spend the normal passing path qualifying two production engines. Never attempt to downgrade a content-rich project in place.
- Create a **C++** project from the selected engine's VR Template, then replace template logic deliberately rather than deleting its known-good OpenXR smoke path immediately.
- Project name: `SeaplaneVR`.
- Project location: `unreal/SeaplaneVR/`.
- Build target: Win64 Development and Shipping.
- Plugins enabled initially: OpenXR, XRBase/HeadMountedDisplay dependencies, Enhanced Input, Functional Testing, Python Editor Script Plugin for import tooling, Niagara, Audio/MetaSounds as needed.
- Disable legacy SteamVR, Oculus, Windows Mixed Reality, OpenXREyeTracker, and unused vendor plugins unless a measured requirement emerges.

### 7.2 Rendering baseline

- Forward Shading;
- MSAA, selected in UE 5.8 by `r.AntiAliasingMethod=3`, starting with `r.MSAACount=4` and allowing 2× as a separately measured scalability option; the obsolete `r.DefaultFeature.AntiAliasing` key must not be used;
- Instanced Stereo;
- DX12 unless the actual device spike proves a blocking driver issue;
- static/baked indirect lighting, Stationary/Movable key light only as measured;
- no Lumen, hardware ray tracing, Virtual Shadow Maps, depth of field, motion blur, lens flare, chromatic aberration, or cinematic camera effects;
- traditional LOD/HLOD and HISM foliage;
- no Nanite in the Forward production profile;
- fixed/dynamic VRS only after visual and hardware support checks; no eye-tracked foveation.

**AA evidence correction, 2026-09-05:** actual native process reads found method 4 (TSR), Forward Shading 1 and MSAA count 4: the old key had not selected MSAA. A fresh process must read back method 3 after the config correction. Process CVars establish requested selection, not the effective rendered view: camera/postprocess/view-extension policy, show flags, platform support and sample-count fallback must be accounted for. Effective proof requires the actual rendered `FSceneView::AntiAliasingMethod` plus unresolved scene-color/depth target sample counts; no reflected Python shortcut is currently verified. Do not promote visual, timing or headset gates from this config edit or a single still. See the [matched cockpit/dock check](audits/2026-09-05-msaa-selection/README.md).

### 7.3 Simulation

- One Chaos rigid body for the aircraft physics root.
- Render mesh hierarchy is separate from collision/physics primitives.
- Force-and-moment flight model in C++, data-driven through Unreal Data Assets.
- Production simulation uses synchronous Chaos substepping (`bTickPhysicsAsync = false`) with a verified integration-substep callback. **Engine-source correction, 2026-09-05:** installed UE 5.8.2 invokes `AddCustomPhysics` immediately with the scene frame delta; it does not provide the previously claimed per-substep callback. P1.H must measure and select the engine adapter before tuning. `TSimCallbackObject` with `PreIntegrate` is a source-supported candidate, not an accepted implementation. See [execution-path audit](audits/2026-09-05-chaos-execution-path.md).
- The custom-physics delegate consumes immutable POD snapshots only and never dereferences a `UObject`, Data Asset, controller, world subsystem, or mutable game-thread container. Section 9.4 defines the buffers, tick groups, edge queue, output handoff, and hitch policy.
- Shared `IWaterSurfaceProvider` for material/wave parameters and hydrodynamics.
- SI units inside solver math; convert to/from Unreal centimetres only at boundaries.
- Aggregate all distributed forces and `r × F` moments in SI about the COM, then submit exactly one total force and one total torque per substep. Do not also call force-at-position for those same loads.
- No Tick-time allocations in flight, hydrodynamic, input, audio, or telemetry hot paths.

### 7.4 Player/XR

- One persistent possessed `AVRExplorerCharacter` owns the camera and controllers.
- Boarding never attaches the `ACharacter`, capsule, `VROrigin`, camera, or controllers to the simulated aircraft. A PostPhysics seat-follow calculation positions the disabled character root and tracking-space basis from the final aircraft transform; section 10.2 defines the exact composition.
- HMD and controllers use tracking-space transforms composed under `VROrigin`; never write camera rotation from plane or stick input.
- Cockpit controls output semantic normalized commands to `UFlightInputRouterComponent`.
- Keyboard/gamepad/HOTAS adapters feed the same commands.

### 7.5 Source assets

- Preserve all current Blender sources and user changes.
- Add generated-runtime and hand-authored-runtime folders separately so regeneration cannot overwrite cockpit art, maps, or tuning.
- Store large authoritative artifacts through Git LFS or a versioned artifact bundle with SHA-256 hashes. Do not leave the only usable FBX/GLB in a local Downloads folder.
- Establish aircraft license/provenance before any distributable build.

---

## 8. Target repository layout

```text
docs/
  PSVR2_UNREAL_IMPLEMENTATION_PLAN.md
  vr/
    STATUS.md
    DECISIONS.md
    DEVICE_MATRIX.md
    TEST_MATRIX.md
    PERFORMANCE_BASELINES.md
    AIRCRAFT_PROVENANCE.md
    TUNING_LOG.md

artifacts/
  island/<build-id>/              # or external versioned artifact store
    Island_Sectors.fbx
    manifest.json
    material_spec.json
    foliage/*.csv
    foliage_meshes/*
    props/*
    SHA256SUMS
  aircraft/<build-id>/
    Seaplane_Gameplay.fbx
    manifest.json
    textures/*
    SHA256SUMS

assets/
  Seaplane_S21.blend              # preserved visual source
  Seaplane_Gameplay.blend         # new non-destructive game derivative

unreal/SeaplaneVR/
  SeaplaneVR.uproject
  Config/
    DefaultEngine.ini
    DefaultGame.ini
    DefaultInput.ini
    DefaultScalability.ini
  Content/
    SeaplaneVR/
      Core/
      XR/
      Input/
      Interaction/
      Aircraft/
      Environment/
      Water/
      Audio/
      VFX/
      UI/
      Maps/
      Tests/
    Generated/Island/             # safe to regenerate
    Generated/Aircraft/           # safe to regenerate
  Source/
    SeaplaneVR/
      Core/
      XR/
      Interaction/
      Flight/
      Water/
      Objectives/
      Recovery/
    SeaplaneVRTests/
  BuildScripts/
    ImportLatestIsland.py
    ValidateGeneratedAssets.py
    RunTests.ps1
    PackageWin64.ps1
    CapturePerformance.ps1
```

Do not put generated island content beside hand-authored cockpit, map, or tuning assets. The import tool may delete/rebuild only `/Game/Generated/Island` after confirming its exact target.

---

## 9. Runtime architecture

```text
AVRExplorerCharacter (always possessed)
├─ Capsule / CharacterMovement
├─ VROrigin
│  ├─ HMD Camera
│  ├─ Left Motion Controller → Left Hand
│  └─ Right Motion Controller → Right Hand
├─ UVRLocomotionComponent
├─ UVRInteractionComponent
├─ UVRComfortComponent
└─ UVRVehicleTransitionComponent
                  │ PostPhysics seat basis / route input
                  ▼
ASeaplaneAircraft (AActor; never possessed)
├─ PhysicsRoot (simple convex bodies, Chaos simulation)
├─ VisualRoot (fuselage, cockpit, control surfaces, propeller)
├─ SeatAnchor / Entry / Exit / Hand poses
├─ USeaplaneEngineComponent
├─ USeaplaneFlightModelComponent
├─ USeaplaneHydrodynamicsComponent
├─ FSeaplanePhysicsBridgeState (non-UObject, lifetime-fenced substep state)
├─ UFlightInputRouterComponent
├─ UFlightAssistComponent
├─ UVRCockpitInteractionComponent
├─ UMooringComponent
├─ UAircraftImpactSafetyComponent
├─ USeaplaneAudioComponent
└─ USeaplaneVFXComponent
          │ samples
          ▼
UWaterWorldSubsystem : IWaterSurfaceProvider
├─ wave height/normal/velocity
├─ lagoon/ocean exposure zones
└─ material parameter synchronization

UObjectiveWorldSubsystem ── tutorial/free-flight/checkpoint state
URecoveryWorldSubsystem ─── player/plane/crash/out-of-bounds recovery
UWindWorldSubsystem ─────── mean wind, gusts, turbulence samples
UTelemetryGameInstanceSubsystem ─ flight/performance/test recording
```

### 9.1 Core gameplay classes

#### `ASeaplaneVRGameMode`

- selects `AVRExplorerCharacter` and `ASeaplaneVRPlayerController`;
- initializes free-flight/tutorial mode;
- owns no device-specific keys;
- exposes deterministic test boot options.

#### `AVRExplorerCharacter`

- owns HMD, controllers, hands, capsule, and `VROrigin`;
- implements HMD-to-capsule reconciliation so room-scale movement cannot leave the capsule behind;
- switches between `OnFoot`, `Wading`, `Boarding`, `Seated`, `Exiting`, and `Recovering` states;
- stays possessed while seated;
- fades on discontinuous translations;
- uses a head-proximity fade instead of pushing the camera out of geometry.

#### `ASeaplaneAircraft`

- derives from `AActor`, not `APawn`, because `AVRExplorerCharacter` remains possessed at all times;
- is independently simulated even when unoccupied;
- exposes a narrow control-command API;
- contains no OpenXR key knowledge;
- supports deterministic desktop/autopilot tests;
- publishes flight state and telemetry;
- has explicit `Moored`, `EngineOff`, `Starting`, `Taxi`, `Planing`, `Airborne`, `Landing`, `Crashed`, and `Recovering` state flags derived from simulation, not arbitrary animations.

#### `USeaplaneFlightModelComponent`

- validates/copies authored data on the game thread and owns presentation/debug integration; its `UObject` is never the custom-physics delegate target;
- evaluates local airflow per lifting/control surface;
- calculates lift, induced/parasitic drag, side force, force application point, and pitching/rolling/yawing moments;
- includes stall/post-stall coefficient curves, damping derivatives, ground effect, and wind;
- applies forces inside physics substeps;
- is testable without HMD or art assets.

#### `USeaplaneEngineComponent`

- is the game-thread configuration/presentation facade; live substep state resides only in `FSeaplanePhysicsBridgeState`;
- state machine: `Off → Primed → Cranking → Running → Stopping`; a binary aircraft crash can force `Off` but v1 has no independent engine-failure simulation;
- throttle command, RPM spool/inertia, prop thrust, torque reaction, start/stop, overspeed limit;
- supports quick start by driving the same state transitions rapidly, not bypassing state;
- exposes normalized parameters for animation, audio, VFX, and haptics.

#### `USeaplaneHydrodynamicsComponent`

- validates/copies authored probe/hull data on the game thread; the substep evaluator operates on bridge POD only;
- samples shared water at authored float/hull probes;
- calculates buoyancy, normal damping, longitudinal/lateral drag, planing lift, step/wetted-area change, slamming, water-rudder force, and spray intensity;
- never collides against the visual water mesh;
- continuously blends water and aerodynamic effects rather than switching on one frame.

#### `UFlightInputRouterComponent`

Separates continuously sampled controls from one-shot commands. The game thread publishes the latest continuous frame to a snapshot buffer:

```cpp
struct FContinuousFlightControls
{
    uint64 Sequence;
    double SampleTimeSeconds;
    float Pitch;       // -1..1
    float Roll;        // -1..1
    float Yaw;         // -1..1
    float Throttle;    //  0..1
    float PitchTrim;   // -1..1 or rate command
};

enum class EFlightEdgeCommand : uint8
{
    StartEngine,
    StopEngine,
    QuickStart,
    ToggleMooring,
    Reset
};

struct FFlightEdgeEvent
{
    uint64 Sequence;
    double EventTimeSeconds;
    EFlightEdgeCommand Command;
};
```

It arbitrates physical cockpit, VR fallback, gamepad/HOTAS, autopilot/test driver, and pause state through explicit priority. It logs source changes and applies calibrated dead zones/rate limits. Edge events enter a bounded monotonic single-producer/single-consumer queue and are acknowledged/consumed exactly once; they are never represented as substep-sampled booleans. Focus loss publishes a new input epoch and neutral continuous frame, invalidating older events without concurrently clearing consumer-owned storage; indices reset only through the section 9.4 barrier handshake. Queue overflow is a test failure, never silent loss.

#### `UVRCockpitInteractionComponent`

- constrained 2-axis stick/yoke, 1-axis throttle, switches/buttons, trim control;
- grab/release rules, hand pose, range clamping, two-hand conflict resolution, and tracking-loss fallback;
- control visuals follow validated mechanical pivots;
- physics reads commands, never raw hand transforms.

#### `UVRVehicleTransitionComponent`

- validates approach side, plane speed, attitude, water state, engine/propeller safety, and exit clearance;
- runs fade-assisted boarding and seat alignment;
- captures/restores on-foot transform and tracking-origin calibration;
- computes the character/tracking basis from the plane seat in PostPhysics without a scene-component attachment;
- prevents duplicate entry, double transform, and stale input contexts;
- chooses a safe authored exit point or recovery fallback.

#### `UMooringComponent`

- owns `Unmoored`, `CaptureEligible`, `Moored`, and `Releasing` state plus the active dock anchor;
- validates low relative speed, range, heading, engine state, and clear geometry before capture;
- creates/releases the deliberately simple compliant dock constraint described in Phase 9.7;
- emits idempotent moor/release events for objectives, audio, recovery, and tests.

#### `UAircraftImpactSafetyComponent`

- owns the intentionally minimal `Operational` or `Crashed` safety state; there is no health bar, wear, part damage, or cascading failure model;
- evaluates collision impulse/relative-normal-speed and hard-water-contact energy against versioned mode-specific thresholds;
- emits continuous `ImpactSeverity01` for feedback below the threshold and exactly one `Crashed` edge above it;
- disables flight commands after a crash and hands control to recovery without forcing camera motion.

#### `UWaterWorldSubsystem` and `IWaterSurfaceProvider`

One CPU wave definition is authoritative. A query returns:

```cpp
struct FWaterSurfaceSample
{
    double HeightMeters;
    FVector3d Normal;
    FVector3d SurfaceVelocityMetersPerSecond;
    double Exposure01;       // sheltered lagoon to open sea
    double Foam01;
    bool bValid;
};
```

Material parameters use the same amplitudes, wavelengths, directions, phase speeds, time origin, and zone blend. Keep the wave sum small and deterministic enough for multiple probes at physics rate.

`UWaterWorldSubsystem` is the game-thread owner of wave Data Assets, zones, and material updates. Its physics-facing operation is `BuildPhysicsSnapshot(...)`, which copies validated fixed-capacity POD coefficients into `FWaterWaveSnapshot`. The substep callback calls only `FWaterWaveSnapshot::Evaluate(PositionMeters, SimulationTimeSeconds)`; it never invokes the subsystem/interface or material objects. CPU validation tools may call the same pure evaluator directly.

### 9.2 Data assets

Create versioned assets, with units in property tooltips:

- `DA_SeaplaneDesignSpec`
- `DA_SeaplaneMassProperties`
- `DA_SeaplaneAerodynamics`
- `DA_SeaplaneEngine`
- `DA_SeaplaneHydrodynamics`
- `DA_SeaplaneAssists`
- `DA_SeaplaneSafety`
- `DA_WaveProfile_CalmLagoon`
- `DA_WaveProfile_OpenOcean`
- `DA_WindProfile_Default`
- `DA_VRComfortPresets`
- `DA_InputCalibration_Default`
- `DA_TutorialSequence`
- `DA_RecoveryRules`

Each simulation data asset has a schema version and validation method. Startup must fail loudly in Development if required curves/areas/masses are invalid.

### 9.3 State ownership

Avoid one giant Blueprint state machine. Ownership is:

| State | Owner | Examples |
|---|---|---|
| Player location mode | `UVRVehicleTransitionComponent` | OnFoot, Boarding, Seated, Exiting |
| Locomotion | `UVRLocomotionComponent` | Smooth, Teleport, Wading, Disabled |
| Live engine solver | `FSeaplanePhysicsBridgeState`; `USeaplaneEngineComponent` is GT facade/config | Off, Cranking, Running |
| Live contact regime | `FSeaplanePhysicsBridgeState`; flight/hydrodynamic components are GT facades/config | Displaced, Taxi, Planing, Airborne |
| Mooring | `UMooringComponent` | Unmoored, CaptureEligible, Moored, Releasing |
| Impact safety | `UAircraftImpactSafetyComponent` | Operational, Crashed |
| Tutorial/free flight | `UObjectiveWorldSubsystem` | Board, Start, Taxi, Takeoff, Circuit, Land |
| Recovery | `URecoveryWorldSubsystem` | Warning, FadeOut, Reset, FadeIn |
| UI/input | Player Controller | Gameplay, Menu, Calibration |

State changes are event-driven and logged. Do not infer tutorial progress from UI animations.

### 9.4 Physics execution and data-flow contract

Use the synchronous Chaos integration-substep path selected by the measured section 7.3 spike.
Do not use `AddCustomPhysics` registration count as substep evidence: installed UE 5.8.2 calls
it immediately with `MDeltaTime`. `OnPreSimulate_Internal` alone is also not a guaranteed
integration-substep boundary. Measure the `PreIntegrate` candidate against actual solver
integration count and delta at 60/90/120 Hz and under a hitch; freeze the adapter only after
that regression passes. See the [source audit](audits/2026-09-05-chaos-execution-path.md).

`USeaplaneFlightModelComponent` lifetime-manages one non-`UObject`
`FSeaplanePhysicsBridgeState`; a narrow engine adapter owns registration and body-generation
handles. The invoked target consumes only the plain bridge, never `BindUObject`, a component
member callback or a lambda that dereferences the component. The game thread publishes inputs
in `TG_PrePhysics`; the selected solver hook owns integration-boundary execution. Solver-owned
callback allocation/retirement must use its documented register/unregister protocol. A raw
pointer returned by the solver must not be deleted by the component.

`FSeaplanePhysicsBridgeState` owns all persistent mutable solver state used between substeps: engine mode/RPM/spool, trim and rate-limited deflections, stall/filter hysteresis, contact regime, integrator/filter history, simulation time, input epoch/last consumed edge, fixed-capacity contact data, and diagnostic counters. Only the custom-physics callback mutates that state while simulation is active. The game thread observes copies in output records and requests reset through an edge; it never reaches into live solver state. The bridge contains no `UObject`, reflected pointer, world reference, dynamic delegate, or storage that reallocates in the callback.

Project physics uses `bTickPhysicsAsync = false`, substepping on, initial `MaxSubstepDeltaTime = 1/180 s`, and initial `MaxSubsteps = 4`; this is a maximum variable substep duration, not a promise of a fixed 180 Hz step. Phase 8 records actual callback deltas at 60/90/120 Hz and under hitches, then freezes the settings. Do not implement the production solver in `AsyncPhysicsTickComponent`: UE 5.8's documented behavior can impose a game/physics-thread synchronization point. A future true-async migration is a separate measured work package, not an invisible implementation change.

Teardown is fenced. `EndPlay`, body recreation, map unload and recovery stop input publication,
deactivate through the selected synchronized engine path, unregister the callback through its
owner, and wait for completion/retirement acknowledgement plus zero in-flight callbacks before
destroying bridge/body/component. Release scene write locks before waiting for scene tasks.
An empty `ExecuteWrite` and an atomic flag alone do not prove queued callback retirement.
Spike and lock the exact UE API in P1.H; repeatedly stress teardown and body recreation under
substep load. Never free a callback target while the solver can still invoke it.

Data flow is explicit:

```text
Enhanced Input / controls / Data Assets / World subsystems (Game Thread)
      │ TG_PrePhysics: validate + copy, no references retained
      ▼
FSeaplanePhysicsInputSnapshot[2] (immutable POD, published sequence/epoch)
      │ FCalculateCustomPhysics, once per Chaos substep
      ▼
pure SI flight + engine + water + hydrodynamic calculation
      │ aggregate force/torque, apply to PhysicsRoot
      ▼
FSeaplaneSubstepOutput[2] (pre-integration forces/derived state, POD)
      │ Chaos integrates/collides; physics completion barrier
      ▼
TG_PostPhysics reads final PhysicsRoot pose/linear/angular velocity
      │ combines with latest substep output
      ▼
FSeaplanePresentationSnapshot → telemetry / animation / audio / VFX
final PhysicsRoot pose directly → seat-follow (Game Thread)
```

The input snapshot contains continuous controls, frozen validated tuning coefficients/curve samples, mass/inertia, current wind and wave coefficients/time origin, water-zone blend data, safety limits, and the render-frame/sample sequence. It contains values and fixed-capacity arrays only—no `UObject*`, weak pointer, delegate, allocator-owning container, or subsystem callback. Data Assets and subsystems are read only while creating the snapshot on the game thread. Curve assets are baked into bounded lookup tables when the design/tuning version loads.

One-shot `FFlightEdgeEvent` records use a preallocated bounded SPSC queue with monotonic sequence and input epoch. At the start of each substep, the physics consumer drains all unconsumed events through that substep's simulation time and records the last acknowledged sequence. Engine edges change only POD solver state. Reset and mooring edges produce an acknowledged `RequestedGameThreadTransition` in the substep output; `TG_PostPhysics` revalidates it and schedules any `UObject`/constraint/recovery work for the next safe game-thread boundary. Repeated substeps cannot retrigger events.

Focus loss/reset never concurrently clears queue storage or rewinds an index owned by the other side. The producer increments/publishes a new epoch and a neutral continuous frame; the consumer ignores events from older epochs, publishes an epoch acknowledgement, and reaches the PostPhysics barrier. Only at the following PrePhysics point, with no callback in flight and both sides acknowledging the epoch, may the indices be normalized/reset. Queue overflow, sequence regression, missing acknowledgement, or more than one consume is a failing diagnostic. Inject focus loss during a four-substep frame and during full-queue wraparound in automation.

`FSeaplaneSubstepOutput` contains total/per-system forces and moments, derived flight/water regimes, persistent solver/engine state, impact severity/crash edge, consumed input sequence, actual substep delta/count, and finite/bounds flags. It explicitly does **not** claim the post-integration rigid-body pose. Publish it with a double buffer and atomic sequence. After the physics completion barrier, `TG_PostPhysics` reads the final `PhysicsRoot` transform plus linear/angular velocities from the completed body and combines those values with the latest complete substep output in `FSeaplanePresentationSnapshot`. Telemetry/UI may interpolate display values between complete presentation snapshots but never feed interpolated data back to physics.

Tick prerequisites are mandatory: input router/wind-water snapshot builder in `TG_PrePhysics` → custom physics delegate/Chaos integration → final-body read and aircraft presentation in `TG_PostPhysics` → `UVRVehicleTransitionComponent` seat-follow using that same final pose → normal OpenXR late update on render. The camera/controller pose is never cached in the physics snapshot. Add an impulse test proving presentation and seat-follow see the just-integrated pose rather than the previous-frame or pre-integration pose.

On a render hitch, Chaos may execute at most the configured four catch-up substeps. Record every actual delta. If the selected engine clamps/deferes time or produces a callback delta above the validated maximum because its substep budget is exhausted, emit `PhysicsCatchupClamped`/`PhysicsDeltaExceeded` with the affected time; numerical bounds must keep forces finite, and the warm performance/handling gate fails. Do not call the configuration a fixed timestep or assume how Unreal distributes the remaining frame time without measuring the selected patch.

Thread Sanitizer-equivalent debug assertions cannot prove all UE threading behavior, so add explicit `IsInGameThread()` guards around snapshot construction/presentation, a callback guard that asserts no forbidden accessor is called, bridge lifetime/in-flight assertions, and teardown/body-recreation stress tests. A deterministic replay test feeds recorded snapshots/edges directly to the pure solver state and compares state/telemetry hashes within defined floating-point tolerances.

---

## 10. Input and interaction specification

### 10.1 Enhanced Input contexts

- `IMC_VR_Global`: pause, recenter, menu, screenshot/debug in non-Shipping;
- `IMC_VR_OnFoot`: move, turn, teleport, jump, crouch/height reset, interact/grab;
- `IMC_VR_Cockpit`: grab, interact, fallback flight axes, trim, quick start, exit;
- `IMC_DesktopFlight`: keyboard/gamepad/HOTAS/test controls;
- `IMC_UI`: pointer, click, back, tab/navigation;
- `IMC_Debug`: telemetry, reset, flight-condition presets; Development only.

Only the state owner adds/removes contexts. Assert that mutually exclusive contexts are not active together.

### 10.2 Semantic actions

Minimum set: 20 separate Input Action assets (left/right and up/down entries expanded).

```text
IA_Move                 Axis2D
IA_Turn                 Axis2D
IA_TeleportAim          Axis2D
IA_TeleportCommit       Boolean
IA_Jump                 Boolean
IA_GrabLeft             Axis1D
IA_GrabRight            Axis1D
IA_UseLeft              Axis1D
IA_UseRight             Axis1D
IA_Menu                 Boolean
IA_Recenter             Boolean
IA_FlightPitchRoll      Axis2D
IA_FlightYaw            Axis1D
IA_Throttle             Axis1D
IA_TrimUp               Boolean
IA_TrimDown             Boolean
IA_QuickStart           Boolean
IA_MoorToggle           Boolean
IA_ExitVehicle          Boolean
IA_Reset                Hold Boolean
```

Each Input Action asset has exactly the listed value type. Analog grip/trigger sources bind directly to Axis1D; digital sources use a 0/1 modifier, and pressed/released behavior comes from explicit threshold/hysteresis triggers rather than changing the action type. `IA_TeleportAim` carries stick direction while the controller Aim pose supplies the arc transform; `IA_TeleportCommit` is a separate press/release confirmation. `IA_Reset` is a Boolean asset with a Hold trigger, not a distinct value type. Never bind gameplay to PS button/system-reserved paths. Add observed PSVR2 mappings only after the device probe, and test value, actuation threshold, release, and focus-clear for every observed profile.

### 10.3 Recommended Sense layout

Final binding depends on the Phase 2 probe, but target semantics are:

| Context | Left hand | Right hand |
|---|---|---|
| On foot | stick move; grip grab; trigger use/teleport confirm | stick turn/teleport aim; grip grab; trigger use |
| Physical cockpit | grip throttle/switch hand; stick yaw fallback | grip control stick; stick pitch/roll fallback |
| Menu | ray/poke + trigger select | ray/poke + trigger select |
| Safety | menu/pause accessible from either documented button | hold reset/recenter via non-system action |

Provide left-handed swaps and avoid requiring simultaneous face buttons that are difficult while gripping a control.

### 10.4 Cockpit ergonomics

- Put primary interactables 0.35–0.75 m from the seated eye point.
- Validate at short/tall seated eye offsets and with both dominant hands.
- Control stick/yoke: limit pitch/roll mechanical angles; maintain a hand-relative grab offset to prevent snapping.
- Throttle: constrained axis with tactile/visual idle and full-power stops.
- Buttons: generous invisible interaction volumes; require deliberate press depth or trigger action.
- If controller pose becomes invalid while holding a primary control, freeze the last valid value briefly, then blend safely toward neutral; never inject a large spike.
- Releasing the control lets its visual return according to the modeled mechanism while trim remains separate.
- Basic vibration pulses indicate contact, detent, engine ignition, stall buffet, and impact within comfort limits.

### 10.5 Pitch trim runtime contract (6 September implementation)

`TrimUp` / `TrimDown` supply a normalized rate through the sole aircraft input router
and validated POD command. Both held buttons cancel. The Chaos callback owns
`FControlState.PitchTrim` for one body generation and advances it using each real solver
delta. Data Asset candidates are `MaxPitchTrim=0.25` and `PitchTrimPerSecond=0.05` in
normalized elevator units; these are game tuning candidates, not measured S.21 hardware.
The neutral elevator receives that bias, blended as `stick + trim*(1-abs(stick))` so both
full-stick endpoints keep full authority. Trim does not change the camera or set attitude.
This control-bias approximation follows the purpose of relieving sustained pitch-control
pressure described in the [FAA Airplane Flying Handbook, chapter 3](https://www.faa.gov/sites/faa.gov/files/regulations_policies/handbooks_manuals/aviation/airplane_handbook/04_afh_ch3.pdf).

Release, expiry, menu, loss of focus and control ownership changes stop the rate and
retain the mechanical setting. Resume requires actual key/button release before a new
trim press. Body recreation starts at zero; a future explicit aircraft recovery must
define and test its trim reset too. Completed physics outputs publish the setting and
effective elevator to telemetry; the cockpit text reports that applied setting as a
percentage of normalized elevator travel. Desktop keys are PageUp/PageDown; the current
VR recipe maps right B/left Y, pending actual PSVR2 interaction-profile proof. The old
immediate diagnostic path is outside this production trim implementation.

Verify rate versus completed time at multiple frame intervals, both stops, neutral hold,
full-stick override, malformed/expired commands, retained trim across neutral reset and
zero on body recreation. The rendered ClientBoarding scenario additionally exercises
mapped up/down, simultaneous cancellation, release, menu with trim held, resume with
that key still held, and a fresh release/press. These checks do not replace cruise-trim
stability, physical Sense input or headset readability acceptance.

---

## 11. AI-agent execution rules

1. Start every phase by reading the current `docs/vr/STATUS.md`, `git status`, and relevant upstream artifact manifest.
2. Preserve unrelated and pre-existing user changes. The current worktree is dirty.
3. Do not rewrite the Blender art pipeline while creating the Unreal project unless the current phase explicitly requires an export fix.
4. Use one focused commit per passed gate. A failed experimental spike may be committed only on a clearly named experimental branch or reverted without destructive commands.
5. Never mark a physical headset, comfort, art, or audio gate passed from an automated test.
6. Write automated tests with the production code, not in a final cleanup phase.
7. Keep physics and controller tuning in data assets/config, not hard-coded magic values.
8. Record every tuning change with before/after telemetry in `docs/vr/TUNING_LOG.md`.
9. Keep a desktop fallback so simulation and state transitions are testable without wearing the headset.
10. Treat compile warnings, Blueprint errors, asset-validation warnings, NaNs, ensure failures, and log spam as gate failures.
11. Run the smallest relevant test after each code change, the phase suite before committing, and the full smoke suite after merging.
12. Do not optimize from intuition. Capture a trace/profile, identify the measured bottleneck, change one category, and re-measure.
13. Do not use reprojection as a substitute for optimization.
14. Do not invent missing aircraft license terms or historical specifications.
15. If high-quality cockpit art or legally usable audio is unavailable, clearly mark the asset gate blocked; do not disguise placeholders as final.

---

## 12. Phase-by-phase implementation

## Phase 0 — freeze one authoritative runtime world

### Outcome

The latest approved base island, seabed, foliage, shore rocks, lagoon props, and scale rules produce one self-consistent, reproducible runtime artifact bundle. No camera-specific geometry, visibility, scale, lighting, or material behavior is included.

### 0.1 Preserve and fingerprint the current state

1. Record `git status --short --branch` in `docs/vr/STATUS.md`; do not discard any existing modifications or untracked art.
2. Record Blender version, Python version, NumPy/SciPy/scikit-image/Pillow versions, OS, seed, and full command line used for the rebuild.
3. SHA-256 hash:
   - `scripts/lib/params.py` and all geometry/scatter source modules;
   - `blender/Island_Master.blend`;
   - `blender/export/island_final.npz` and `seabed_final.npz`;
   - the raw aircraft GLB and `assets/Seaplane_S21.blend`;
   - every generated runtime artifact.
4. Copy or version the raw aircraft GLB into the chosen LFS/artifact system. Do not alter the external Downloads copy.
5. Create `docs/vr/AIRCRAFT_PROVENANCE.md` with source, creator/store link if known, date obtained, license text/link, permitted uses, attribution, and hash. Distribution remains blocked until this is complete.

### 0.2 Choose the physical island

1. Use the current **base** `P` geometry as the gameplay candidate.
2. Exclude `t3_variant_params()`, `Island_T3.blend`, T4 foreground forest, camera-specific material gains, and `render_camera()` visibility/scale changes from runtime export.
3. Render all six validation viewpoints from the same base geometry and view-independent grade. Name the sheet `runtime_single_world_<build-id>.png`.
4. Inspect the continuous route: beach → lagoon → channel/arch → open sea. Confirm no alternate camera mesh is needed for physical continuity.
5. If the base choice is visually unacceptable, change the shared physical parameters and rebuild all views. Do not add another camera conditional.

### 0.3 Make runtime export explicit

Add a runtime-export entry point, preferably `scripts/40_runtime_export.sh`, that stops on the first failure and emits explicit markers. It must:

1. rebuild `final` geometry when requested;
2. assemble the base master only;
3. run materials, base vegetation, shoreline, lagoon props, and lighting without camera variants;
4. export current vegetation placement CSVs with `--export`;
5. export or package optimized source meshes for every foliage/shore-rock/prop type referenced by a placement file;
6. run `scripts/10_unreal_export.py --quality final` with a chosen and recorded decimation ratio;
7. run `scripts/15_quality.py` on the resulting `Island_Export.blend`;
8. write a manifest and hashes;
9. fail if any source or manifest count disagrees.

Do not silently pipe a critical command into a filter. Capture its log, check the process exit code, then check a unique success marker.

### 0.4 Extend the runtime manifest

The manifest must include at minimum:

```json
{
  "schema_version": 1,
  "build_id": "UTC timestamp or content hash",
  "git_commit": "...",
  "dirty_worktree": true,
  "seed": 74219,
  "blender_version": "5.2.x",
  "units": "metres",
  "up_axis": "Z",
  "island_entrance_direction": "-Y",
  "sea_level_m": 0.0,
  "bounds_m": [[0,0,0],[0,0,0]],
  "render_sector_count": 0,
  "render_triangle_count": 0,
  "collision_triangle_count": 0,
  "foliage_counts": {},
  "prop_counts": {},
  "source_hashes": {},
  "artifact_hashes": {},
  "camera_specific_content": false
}
```

Also include per-sector bounding boxes, material slots, vertex-color channel semantics, collision object, recommended LOD settings, and whether the asset is walk/query collision or broad vehicle collision.

### 0.5 Export foliage and props correctly

1. Reconcile the current base placement set with `exports/foliage/manifest.json`; remove stale species and include new species such as `broadleaf_rim` if they remain in the approved world.
2. Fix or replace the shoreline-rock source path; a placement set with no source mesh is a hard failure.
3. Export one clean source mesh hierarchy per species/group, not evaluated tens of thousands of instances.
4. Add LOD candidates or enough source information to generate them later.
5. Export the pier, mooring/boarding step, tent, umbrella, and any desired props separately. Add simplified collision naming; do not bake props into the island sectors.
6. Mark optional decorative props separately from required gameplay props.

### 0.6 Collision deliverables

Produce two intentional static collision layers:

- **Traversal/query collision**, exported as `COLQ_<SectorName>` and declared as `collision_layer: "TraversalQuery"` in the manifest: accurate enough for player capsule, teleport arcs, hand traces, beach, cave, arch, and shoreline.
- **Vehicle safety collision**, exported as `COLV_<VolumeName>` and declared as `collision_layer: "AircraftSafety"`: broader and smoother low-detail volumes for wings/floats/fuselage impacts, avoiding small rock ledges and sector-seam snags.

Every collision record includes source mesh, bounds, transform, triangle/primitive count, target Unreal collision profile, and responses. Reject legacy ambiguous `COL_*` names during a production export. Keep water out of collision; hydrodynamics samples the water provider.

### Automated checks

- manifest JSON-schema validation;
- SHA-256 verification;
- all referenced files exist and no unreferenced required output is missing;
- final geometry, manifest, quality report, placement counts, and contact sheet use the same build ID;
- island bounds match final NPZ within 1 cm;
- sea level exactly 0 m;
- scale proxy is 1 m; player proxy 1.8 m; plane proxy 11.5 m;
- normals outward, no loose vertices, zero-area faces eliminated, expected sector boundaries documented;
- no object or parameter in the runtime bundle has a camera-specific tag/branch;
- foliage CSV row counts equal manifest counts and all finite values;
- same-machine clean rebuild reproduces counts/bounds and stable source/artifact hashes, or documented non-bit-exact fields stay within defined tolerances.

### Manual checks

- inspect all validation views and a free orbit;
- inspect arch/channel, beach, plateau, lagoon floor, and sector joins;
- inspect foliage sources and current placement, especially the rim and shoreline;
- confirm pier/boarding route has collision and safe clearance;
- confirm no plane proxy is embedded in the world export.

### Exit gate `G0_SOURCE_TRUTH`

Pass only when one artifact directory contains current, hashed, self-consistent runtime inputs and the single-world contact sheet is approved. Record current physical island bounds and arch/channel clearances from the generated geometry, not a stale report. A fresh Windows agent must be able to obtain the artifact bundle without accessing the original author's Downloads folder.

---

## Phase 1 — create the candidate Unreal project and packaged-test shell

### Outcome

A clean UE 5.8.2-candidate C++ project builds on Windows, runs editor and packaged Development automation from the command line, packages a blank Win64 build, and contains an untouched VR Template smoke map plus empty game architecture. The permanent engine pin waits for the real PSVR2 gate in Phase 2.

### 1.1 Workstation prerequisites

On the Windows PSVR2 machine, record and verify:

- Unreal Engine 5.8.2 installed through Epic Games Launcher or a reproducible source build as the candidate;
- latest available stable UE 5.7.x installer/source revision identified as the rollback candidate, with its exact version and availability recorded before content authoring;
- Visual Studio 2022 with Desktop development with C++, Game development with C++, Windows SDK, MSVC toolchain, and Unreal integration components;
- current stable GPU driver or a documented known-good rollback;
- Steam, stable SteamVR, and PlayStation VR2 App installed;
- SteamVR selected as the active OpenXR runtime;
- headset/Sense firmware current;
- Direct Mode enabled;
- no unofficial VR drivers injected into the supported test configuration.

### 1.2 Create the project

1. Create `unreal/SeaplaneVR/SeaplaneVR.uproject` from the UE 5.8.2 VR Template as C++ without adding production content before the headset smoke.
2. Preserve the original template map as `L_VRTemplateBaseline`; do not immediately refactor it.
3. Add runtime module `SeaplaneVR`, early runtime module `SeaplaneVROpenXRDiagnostics` with `.uproject` loading phase `PostConfigInit` (or an earlier phase required by the selected OpenXR plugin), and `DeveloperTool` module `SeaplaneVRTests`. The early module must register its `IOpenXRExtensionPlugin` modular feature before OpenXRHMD discovery. Build tests only for Win64 Development/Test targets with developer tools; wrap them in `#if WITH_DEV_AUTOMATION_TESTS` so no test implementation enters Shipping.
4. Add maps:
   - `L_Boot`;
   - `L_VRDiagnostics`;
   - `L_IslandTraversal`;
   - `L_FlightTest`;
   - `L_WaterTest`;
   - `L_IntegratedTest`;
   - `L_Island`.
5. Add the folder structure from section 8.
6. Enable only the plugins named in section 7.1, plus dependencies UE requires.
7. Disable unused vendor XR plugins and confirm the plugin list in source control.
8. Add Unreal-specific ignore rules for `Binaries`, `DerivedDataCache`, `Intermediate`, and transient `Saved` output while retaining required config/content.
9. Establish `.gitattributes`/Git LFS policy for `.uasset`, `.umap`, `.blend`, `.fbx`, `.glb`, large textures, and uncompressed audio before they proliferate. Verify existing tracked binaries are not accidentally rewritten or dropped.
10. Add a small `SeaplaneVRGauntlet` test plugin/controller for runtime orchestration, enabled in packaged Development only. Mark `L_VRDiagnostics`, `L_FlightTest`, `L_WaterTest`, and `L_IntegratedTest` plus their primary assets for cooking through explicit packaging settings/asset labels; never rely on editor references accidentally pulling test maps into the package.

### 1.3 Initial configuration

Set and source-control:

- `Start in VR = true` for packaged builds;
- `WorldToMeters = 100` in relevant maps;
- Forward Shading, MSAA, Instanced Stereo baseline;
- motion blur, depth of field, lens flare, chromatic aberration, auto exposure surprises, and ray tracing disabled;
- application name/version and Win64 packaging settings;
- fixed default maps/GameMode;
- Enhanced Input default classes;
- logging categories for XR, input, player, flight, hydrodynamics, water, import, objectives, recovery, telemetry, and performance.

Do not lock final quality values until Phase 3, but make the baseline deterministic.

### 1.4 Build and test scripts

Create PowerShell wrappers that discover/validate an explicit engine path without repurposing system environment variables:

```powershell
BuildScripts/BuildEditor.ps1
BuildScripts/RunTests.ps1
BuildScripts/RunPackagedTests.ps1
BuildScripts/PackageWin64.ps1
BuildScripts/LaunchVRDiagnostics.ps1
```

Representative underlying commands:

```text
Engine\Build\BatchFiles\Build.bat SeaplaneVREditor Win64 Development <uproject> -WaitMutex

UnrealEditor-Cmd.exe <uproject> -unattended -nop4 -NullRHI \
  -ExecCmds="Automation RunTest SeaplaneVR;Quit" \
  -ReportExportPath=<absolute report dir>

Engine\Build\BatchFiles\RunUAT.bat BuildCookRun \
  -project=<uproject> -platform=Win64 -clientconfig=Development \
  -build -cook -stage -pak -archive -archivedirectory=<absolute output>
```

The wrappers must propagate non-zero exit codes and print the report/build location.

`RunPackagedTests.ps1` must invoke Gauntlet `UE.TargetAutomation` against the already cooked Win64 Development build, for example:

```text
RunUAT.bat RunUnreal -project=<uproject> -platform=Win64 \
  -configuration=Development -build=<absolute packaged build> \
  -test=UE.TargetAutomation -runtest=SeaplaneVR.Smoke
```

Use `UE.BootTest`/a project Gauntlet controller for process boot, maps, telemetry export, timeouts, and multi-step soaks. Development packages are authoritative for Automation/Functional tests because `WITH_DEV_AUTOMATION_TESTS` is present. Shipping packages are authoritative only for launch/exit, log scan, manual PSVR2 checks, and performance/soak behavior; never claim that a Shipping binary contains development automation tests.

### 1.5 Test shell

Add initial tests:

- project/module load smoke;
- required maps and primary assets exist;
- forbidden/conflicting XR plugins disabled;
- `WorldToMeters` is 100;
- baseline render settings match decision file;
- all required input actions/contexts eventually referenced;
- packaged executable exists and starts in non-VR desktop smoke mode.
- the cooked Development package discovers and completes `SeaplaneVR.Smoke` through `UE.TargetAutomation`;
- the Shipping package contains none of the test module/controller or development-only maps not explicitly required for manual diagnostics.
- a one-body Chaos API spike proves the selected integration-substep callback's actual frequency/delta and lifetime fencing, plus the exact scene-write/readback path for explicit mass, COM, principal-axis inertia, inertia-conditioning disable, and a pre-created constraint activate/break cycle; keep this spike as a regression test. `AddCustomPhysics` is only the rejected frequency baseline on UE 5.8.2.

### Exit gate `G1_PROJECT_BASELINE`

- clean Editor and game modules build without warnings introduced by the project;
- all `SeaplaneVR.Smoke` tests pass from command line;
- blank Development package launches and exits cleanly;
- `docs/vr/DECISIONS.md` records UE 5.8.2 as the candidate, the exact rollback candidate, renderer candidate settings, coordinate conventions, and artifact build ID;
- no island/gameplay content is required to pass this gate.

---

## Phase 2 — qualify PSVR2 through SteamVR/OpenXR

### Outcome

The packaged UE VR Template and a diagnostic map prove the actual headset/controller/runtime path before project-specific gameplay is built.

### 2.1 Baseline hardware smoke

1. Launch `L_VRTemplateBaseline` as a packaged Development build through SteamVR.
2. Confirm stereo, correct FOV, head position/orientation, floor height, both controller poses, grab, teleport, turn, menu, and spectator output.
3. Test with a fresh/default SteamVR controller binding, not a community binding.
4. Open/close SteamVR dashboard and regain focus.
5. Disconnect/reconnect each controller separately.
6. briefly cover tracking cameras or remove headset, then recover.

If the unmodified baseline fails, stop. Diagnose runtime, driver, Bluetooth, plugin, or UE integration before touching game code.

### 2.2 Build `L_VRDiagnostics`

Display in-headset and write structured JSON/log data for:

- application and build ID;
- Unreal/OpenXR plugin versions;
- OpenXR runtime name/version/API version;
- HMD system name and enabled extensions;
- per-eye runtime-recommended image dimensions and sample count;
- tracking origin/reference space and pose-validity flags;
- session/focus state;
- current left/right interaction-profile paths queried after profile-change events;
- Grip and Aim poses drawn as differently colored axes;
- every semantic action value and bound/unbound status;
- controller connectivity and any exposed battery data;
- haptic send success/failure;
- refresh rate if reliably exposed;
- SteamVR resolution and motion-smoothing state when obtainable; otherwise require manual recording.

Use Grip poses for hands/held objects and Aim poses for pointers. Do not use XRScribe in Shipping; it may be enabled temporarily to inspect OpenXR calls.

Normal gameplay XR APIs may not expose every enabled-extension string or current interaction-profile transition. Add a narrow native diagnostics adapter, `FSeaplaneOpenXRExtension`, implementing `IOpenXRExtensionPlugin` (or the selected engine's documented equivalent) in the `PostConfigInit` early module defined in Phase 1. It must register before OpenXRHMD discovery. It may observe instance/session creation, enabled extensions, reference-space/session events, and interaction-profile-change events, then copy plain diagnostic records to the game thread. It must not create an unofficial device path, alter runtime poses, require a vendor extension, or become a gameplay dependency.

Use only callbacks that UE 5.8 actually exposes; `IOpenXRExtensionPlugin` has no `OnDestroyInstance`. `PostCreateInstance` and `PostGetSystem` may copy immediate diagnostic values but must not retain a callable instance/system pair. `OnCreateSession(InInstance, InSystem)` stores the instance/system and resolves `PFN_xrGetCurrentInteractionProfile` through `xrGetInstanceProcAddr`; `PostCreateSession` marks the returned session valid. `OnEvent` records a profile-change request, and `PostSyncActions(InSession)` performs `xrGetCurrentInteractionProfile` on its documented game-thread callback only when the stored session matches and all handles/function pointers are valid. It then copies paths/status into owned POD records for display—never into a later arbitrary Actor Tick call.

`OnDestroySession(InSession)` first invalidates the callable flag, then clears the matching session, instance, system ID, function pointer, pending events, and session-derived paths before returning. Bind and document the selected OpenXRHMD/module teardown notification as a second idempotent invalidation path; do not invent an `OnDestroyInstance` override. In `ShutdownModule()`, invalidate state, call `UnregisterOpenXRExtensionModularFeature()` **before** destroying the adapter, and assert no OpenXR callback is in flight. Test ten cold packaged launches/exits, map restart, SteamVR/HMD restart, module shutdown, focus/session loss, and profile-change events with handle-lifetime assertions. Compile verbose extension/function capture and XRScribe support out of Shipping; retain only a safe runtime/version summary needed for support logs.

### 2.3 Create complete bindings

1. Observe the real interaction-profile paths on the user's PSVR2 PC.
2. Bind all required semantic actions for every observed supported profile; avoid partial profile bindings that break runtime emulation.
3. Do not bind the PS/system button.
4. Verify face buttons, stick axes/clicks, trigger values/clicks/touch if exposed, grip values/clicks, pose, and basic vibration.
5. Verify no action stays stuck after focus or connectivity loss.
6. Store a human-readable device map in `docs/vr/DEVICE_MATRIX.md`.

### 2.4 Hardware matrix

At minimum run:

- 90 Hz, 100% per-application SteamVR resolution, Motion Smoothing off;
- 120 Hz diagnostic run;
- stable SteamVR channel;
- Development and Shipping package launch;
- both left- and right-handed menu interaction;
- controller reconnect, headset removal/resume, dashboard focus loss.

Beta SteamVR is diagnostic only and cannot be the sole passing environment.

### Exit gate `G2_PSVR2_OPENXR`

Pass when the packaged build launches without editor involvement, both controllers and all required semantic actions work from a clean binding, Grip/Aim poses are correct, basic vibration is verified, focus/tracking loss recovers, and the diagnostic JSON captures actual interaction profiles. Attach one short proof video and logs. Do not proceed on an assumed controller mapping.

This gate makes the engine decision. If 5.8.2 passes, set the exact `.uproject` association/toolchain and record the identified 5.7.x rollback source as **not invoked**. If a reproducible engine-level 5.8.2 regression blocks the untouched template, create a separate untouched 5.7.x scratch VR Template, run the same packaged hardware smoke, and record that result. If the scratch rollback passes, recreate the early shell/modules/maps on that version and pin it instead; do not try to open the 5.8 project in the older editor. If neither passes, stop rather than building gameplay on an unqualified XR stack.

---

## Phase 3 — choose the production renderer by evidence

### Outcome

Forward and experimental Deferred candidates are measured on the same PSVR2 PC and deterministic representative scene. The decision is locked before production asset optimization.

### 3.1 Candidate A: supported production baseline

- DX12;
- Forward Shading;
- 2× and 4× MSAA variants;
- Instanced Stereo;
- baked/static indirect lighting;
- reflection captures;
- conventional LOD/HLOD;
- Nanite/Lumen/VSM/ray tracing off;
- no planar reflection in the baseline.

### 3.2 Candidate B: experimental comparison only

- DX12 + SM6 Deferred;
- same camera path, content, resolution, lights, and quality intent;
- measured Nanite/VSM and, only if justified, Lumen variants;
- document every visual difference and experimental feature.

### 3.3 Representative test scene

Use a temporary import of the authoritative island plus proxy:

- dense cliff and canopy in view;
- near translucent water;
- cockpit-like foreground frame;
- one dynamic aircraft shadow proxy;
- shoreline foam/spray proxy;
- predetermined 90-second camera route, identical between builds.

Warm shaders and streaming before measurement. Run packaged builds at 90 Hz, 100% SteamVR resolution, Motion Smoothing off. Capture SteamVR Frame Timing, Unreal Insights, GPU profile, and screenshots.

### 3.4 Decision rule

Candidate B may replace A only if it:

- meets the 90 Hz performance gate with equal or greater headroom in all worst views;
- has no unacceptable temporal smearing, water/propeller artifacts, stereo issues, or hitches;
- materially improves the approved visual target;
- is stable in packaged builds across three cold launches;
- has a documented fallback.

Otherwise choose Candidate A. On current evidence, Candidate A is the expected result.

### 3.5 Authoritative baked-lighting contract

If the expected Forward baseline wins, lock the following before production import:

- enable project-level **Allow Static Lighting** and restart/rebuild shaders after the setting change;
- use **CPU Lightmass** for the reproducible release/CI bake because GPU Lightmass is Beta in UE 5.8; GPU Lightmass may be used for artist previews only until it independently reproduces an accepted bake and automation is proven;
- add one non-overlapping, non-wrapping lightmap UV channel for every Static/Stationary-lit static mesh. Prefer UV1, set `LightmapCoordinateIndex = 1`, keep UV0 for material/source use, and generate/repack UV1 at import only when validation proves the source charts are suitable;
- begin at 256–512 per island sector, 128–256 for the pier/large hero props, and 32–128 for small props. Raise a mesh above 512 only from Lightmap Density/Lighting Build evidence; cap at 1024 without a recorded exception. The movable aircraft and movable foliage do not receive unique static lightmaps;
- author a Lightmass Importance Volume around the island/cockpit/normal flight-near-island region, reflection captures, and static/stationary light mobility explicitly; the distant ocean/horizon does not justify dense baked texels;
- enable Volumetric Lightmap sampling for movable actors. Cover the complete normal taxi/takeoff/landing/circuit envelope at a measured base voxel density, use Volumetric Lightmap Density Volumes only where the moving aircraft/player needs higher fidelity (pier, cockpit-at-rest, arch/cave, shoreline approach), and budget its bake memory; the aircraft itself remains Movable and has no static lightmap;
- add `BuildScripts/BuildLighting.ps1`, which invokes the selected engine's validated commandlet/automation path for the named production maps at Production quality, saves built data, propagates non-zero status, and archives Map Check/lighting logs. Confirm the exact 5.8 command on the smoke map before relying on it;
- run `BuildLighting.ps1` after generated geometry/light/level changes and before packaging the candidate. Never ship a map showing “lighting needs to be rebuilt.”

Start the wrapper spike from this representative command, then lock the exact accepted syntax/output for the selected engine:

```text
UnrealEditor-Cmd.exe <uproject> -run=ResavePackages -BuildLighting \
  -Quality=Production -MapsOnly -ProjectOnly -AllowCommandletRendering \
  -Map=/Game/SeaplaneVR/Maps/L_Island -unattended -nop4
```

If that command path is changed by the selected patch, replace it with a tested AutomationTool/editor-automation equivalent; do not silently fall back to an interactive manual bake.

The importer and asset validator must fail on a missing lightmap channel/index, overlap/wrapping warning, insufficient chart padding at the assigned resolution, invalid lightmap resolution, or a Static/Stationary-lit mesh that cannot bake. The lighting gate fails on any unbuilt-light interaction, Map Check lighting error, black seam/light leak visible in Lighting Only, undocumented bake-data change, or a movable-aircraft Volumetric Lightmap sample that becomes black/discontinuous. Archive Lightmap Density, Volumetric Lightmap visualization, and Lighting Only captures for beach, arch, pier, cockpit-at-rest, cliff sectors, the full circuit boundary, and the worst atlas/VLM-memory view.

### Exit gate `G3_RENDERER_LOCK`

Record raw traces, comparison screenshots, exact CVars/settings, chosen static-lighting/Lightmass path, and the signed decision in `docs/vr/DECISIONS.md`. Update the import rule: if Forward is selected, all island Nanite flags are ignored/disabled, the lightmap contract above is mandatory, and LOD/HLOD work becomes mandatory.

---

## Phase 4 — build the idempotent island import and collision pipeline

### Outcome

The authoritative runtime bundle imports into `/Game/Generated/Island`, assembles a saved traversal map at correct scale/orientation, applies intended materials/collision/render settings, and can be regenerated without damaging hand-authored content.

### 4.1 Rewrite the importer for the engine selected at G2

Treat `exports/import_island_unreal.py` as a starting reference, not proven production code.

The new `BuildScripts/ImportLatestIsland.py` must:

1. accept explicit artifact directory and build ID;
2. validate manifest schema and hashes before mutation;
3. refuse to delete or write outside `/Game/Generated/Island`;
4. create a backup/report of replaced generated assets;
5. use current UE editor subsystems rather than deprecated helpers where possible;
6. import sectors separately, vertex colors as replacement, authored normals/tangents, and the chosen scale conversion exactly once;
7. apply renderer-specific Nanite/LOD rules;
8. map `COLQ_*` only to the `IslandTraversalQuery` profile and `COLV_*` only to the `IslandAircraftSafety` profile; reject an object that matches neither or both;
9. import validation camera transforms and scale proxies;
10. import props separately and spawn only approved ones;
11. save a generated assembly actor/data asset and a map, rather than spawning into an arbitrary open level;
12. write an Unreal-side import report with bounds, counts, materials, collision, and source hashes;
13. be safe to run twice with semantically identical normalized results.

“Idempotent” does not mean byte-identical `.uasset` packages, whose save metadata/order may change. After each import, emit canonical UTF-8 JSON with sorted asset paths/keys, normalized slashes, source hashes, package class, build ID, material/collision/LOD settings, counts, and bounds/transforms quantized to documented tolerances. A second import passes only if those reports are equal after excluding an explicit allowlist containing timestamps and engine-generated package identifiers, asset-registry comparison shows no duplicate assets or redirectors, and hand-authored packages are untouched.

Collision proxies remain separate from render sectors; merely assigning a profile is insufficient. Assemble them under a generated `BP_IslandCollisionAssembly`/C++ actor as follows:

- every `COLQ_*` becomes a Static, hidden `UStaticMeshComponent`, `RenderInMainPass=false`, no shadow/decal/reflection contribution, `QueryOnly`, profile `IslandTraversalQuery`, with its validated static complex-as-simple traversal mesh;
- every `COLV_*` becomes a Static, hidden `UStaticMeshComponent`, no render/shadow contribution, `QueryAndPhysics`, profile `IslandAircraftSafety`, using the authored broad simple primitives or validated low-detail static complex-as-simple proxy declared by the manifest;
- render-sector components use `NoCollision` unless the manifest explicitly defines a third approved role, preventing duplicate/contradictory collision;
- all proxy Static Mesh assets, BodySetups/cooked collision, components, transforms, and the generated assembly actor are explicitly referenced by and cooked with the saved map.

The importer asserts a one-to-one mapping from manifest collision record to saved component: matching name/layer/source hash, transform/bounds, mobility, collision complexity, enabled mode/profile/responses, body/cooked shapes, hidden/render flags, and no unexpected proxy component. An editor viewport hidden flag alone does not pass because it can differ in a package.

### 4.2 Scale and orientation probes

The map must contain temporary labeled probes:

- 1 m cube = 100 uu;
- 1.8 m capsule = 180 uu;
- full plane proxy wingspan = 1150 uu;
- sea level = world Z 0;
- island entrance faces world direction derived from the manifest;
- aircraft convention later becomes local +X forward, +Y right, +Z up.

Do not trust the old written arch dimensions. Measure the current imported opening with collision sweeps and record the actual minimum safe width/height.

### 4.3 Collision validation

Add automated/editor functional tests that:

- sweep a 34–40 cm radius, 180 cm player capsule across a grid of beach/plateau samples;
- trace/sweep through the arch and channel without invisible blockage;
- sample all sector boundary lines for gaps or raised ridges;
- confirm cliff faces block the player;
- confirm valid teleport surfaces have sane normals/slopes;
- sweep simplified aircraft wing/fuselage volumes along the taxi route;
- verify no water collision plane blocks the player/aircraft;
- verify collision proxies never render.
- load the saved cooked-style assembly and assert every manifest `COLQ_*`/`COLV_*` has one live physics/query body with the expected shape count and response, while render sectors contribute no duplicate body;

Complex-as-simple query collision may remain for static traversal, but use smooth vehicle volumes for high-speed plane contacts.

### 4.4 Generated-content validation command

`ValidateGeneratedAssets.py` must check:

- exact sector/source count;
- imported bounds within 1 cm of manifest after unit conversion;
- vertex color channel present;
- expected material slot count;
- renderer/Nanite policy;
- for every statically lit mesh, a unique in-range lightmap UV channel, correct `LightmapCoordinateIndex`, assigned resolution within the Phase 3 policy, and no overlap/wrapping warning;
- collision assignment and response channels;
- no missing source mesh for placements;
- asset registry contains the build ID metadata;
- no redirectors or Blueprint compile errors.

### Exit gate `G4_ISLAND_IMPORT`

Pass when a clean generated folder can be produced twice with equal canonical normalized reports and no unexpected package/asset-registry diff, the map saves/loads after editor restart, scale/orientation probes pass, current dimensions match Phase 0, the player/plane collision sweep suite passes, and manual desktop traversal finds no seam, cave, arch, or shoreline blocker.

---

## Phase 5 — implement the persistent VR explorer and locomotion

### Outcome

The player can explore the graybox island comfortably and robustly on PSVR2, with a persistent tracked rig suitable for the later PostPhysics vehicle-follow mode.

### 5.1 Character hierarchy

Implement `AVRExplorerCharacter` with:

```text
CapsuleComponent (root)
└─ VROrigin
   ├─ Camera (HMD lock enabled)
   ├─ MotionController_Left (Grip pose)
   │  └─ Hand_Left
   ├─ MotionController_Right (Grip pose)
   │  └─ Hand_Right
   ├─ Aim_Left / UI pointer
   └─ Aim_Right / UI pointer
```

Add components from section 9. Do not put plane logic in the character.

`VROrigin` is the sole world-from-tracking basis. On foot it is reconciled under the capsule; when seated its relative transform is produced by the section 10.2 equation in `TG_PostPhysics`. The HMD Camera and Motion Controllers keep their normal OpenXR lock/late-update behavior in both modes. No second “vehicle camera,” child actor, or possessed aircraft is permitted.

### 5.2 Room-scale capsule reconciliation

Each update:

1. find tracked HMD horizontal offset from the capsule center in tracking space;
2. sweep/move the capsule by the safe portion of that offset;
3. counter-offset `VROrigin` so the rendered head does not jump;
4. preserve real HMD vertical motion without altering world scale;
5. use a proximity fade when the head enters blocked geometry;
6. never rotate the camera from character yaw code—rotate the locomotion root/capsule only.

Test room-scale walking near walls and while seated later.

### 5.3 Locomotion modes

Implement and expose settings for:

- smooth movement relative to head or controller direction;
- teleport with nav/valid-surface arc and fade;
- snap turn (default 30 degrees, configurable 15/30/45);
- smooth turn with configurable rate;
- optional artificial jump with predictable arc and comfort vignette option;
- physical crouch; no forced camera crouch;
- shallow-water wading slowdown/audio state;
- deep-water safety recovery rather than a full swimming system for v1.

The player must be able to reach the plane without leaving the physical PSVR2 play area.

Current implementation (2026-09-06): `USeaplaneTeleportComponent` on the persistent
`AVRExplorerCharacter` traces a bounded ballistic arc from the tracked right Aim pose (HMD
direction in explicit flat development mode). It queries actual Pawn blockers, then admits
only `IslandTraversalQuery` surfaces that are static or the gangway's verified BOARD pose.
The acceptance checks include native walkable slope, range/height, water depth, capsule and
head clearance, and five sole support samples. This is the valid-surface implementation of
the contract; the originally proposed `TeleportSurface` trace channel remains unconfigured.
Using the existing obstacle channel ensures unapproved blockers cannot disappear from the arc.

Aim shows a real owner-visible teal/orange arc and landing marker. Confirm fades out,
rechecks the destination and surface pose, moves the capsule, and reconstructs the origin
from the tracked floor/head offset before fading in. It never writes the tracked camera pose.
Held controls require actual release before another transfer; menu, focus or tracking loss
cancels aim. Smooth movement/turn and boarding are suppressed while teleport is engaged.
Default limits live in `FSeaplaneTeleportSettings` as editable properties: 7m range,
1.2m rise, 2m drop, 10cm wading depth, 32 arc segments; the existing comfort fade applies.
Desktop: hold T to aim, Enter to confirm, release T to cancel. Gamepad: left/right shoulder.
Existing Touch emulation candidate: right stick forward/click. These saved candidates do not
establish PSVR2/Sense compatibility; observe and verify the actual device profile first.

Focused automation adds `Journey.TeleportCollision` and `Journey.TeleportTracking`.
`Journey.ClientTeleport` separately exercises the rendered production shore, mapped keys,
live obstruction refusal, fade/transfer, release/menu barriers and real window-focus loss.
Its software input proof cannot replace physical Sense, route, stereo or 90Hz acceptance.

### 5.4 Hands and generic interaction

- simple tracked hand/controller visual with open/grip/use poses;
- `IVRInteractable` interface with focus, grab, release, use, disabled reason;
- near-hand overlap plus explicit grip action;
- Aim-pose ray for UI and distant interaction;
- collision layers separating hand, UI, player, plane controls, and world;
- no heavy physical hand solver in the first slice;
- basic vibration through an abstract haptic service that degrades safely when unavailable.

### 5.5 Calibration and focus handling

- standing and seated calibration flow;
- dominant-hand selection;
- height and fore/aft reset;
- recenter action that resets the intended root, not arbitrary world orientation;
- on OpenXR focus/pose loss: stop accepting gameplay controls, pause or safely hold single-player simulation, show a resume/calibration prompt after validity returns;
- headset removal does not leave movement/inputs latched.

### 5.6 Tests

Automated:

- input context ownership and state transitions;
- capsule/HMD reconciliation math with simulated poses;
- teleport validity and slope filtering;
- jump enable/disable behavior;
- wading/deep-water state thresholds;
- focus loss clears actions;
- no camera transform writes outside the XR system/proximity fade logic.

In headset:

- stand, crouch, physically move 0.5–1.0 m, and return without capsule drift;
- smooth move/turn, teleport, snap turn, optional jump;
- walk entire beach/pier/entrance route and touch representative interactables;
- deliberately put head near cliff/prop and verify fade rather than camera shove;
- dashboard/focus loss and controller reconnect in each locomotion mode;
- 15-minute exploration comfort check.

### Exit gate `G5_VR_EXPLORER`

Pass when PSVR2 exploration is stable at real scale, the player can reach the aircraft location using at least smooth and teleport locomotion, room-scale movement cannot escape the capsule, head motion is never overridden, calibration/recenter/focus recovery works, and the graybox scene holds the native 90 Hz target.

---

## Phase 6 — create a gameplay-ready aircraft assembly

### Outcome

A full-scale, correctly oriented, optimized seaplane with a believable VR cockpit, controllable parts, physics primitives, sockets, LODs, materials, and a reproducible manifest is available in Unreal. The original source remains untouched.

### 6.1 Asset audit and legal branch

1. Complete `AIRCRAFT_PROVENANCE.md` if possible.
2. If distribution rights are unresolved, label builds `LOCAL DEVELOPMENT ONLY` and keep the release gate blocked.
3. If rights forbid modification/distribution or cannot be resolved for release, replace the source with a legally usable aircraft before final art work. The flight code remains reusable because it binds to named sockets/data, not topology.
4. Inspect the raw GLB's 22 original objects visually and identify what can be reused. Generic `part_N` names are not a deliverable.
5. Inspect whether a true cockpit interior exists. If it does not, model one; do not expose an exterior shell from the seated viewpoint.

### 6.2 Non-destructive Blender derivative

Create `assets/Seaplane_Gameplay.blend` with linked/reference source where practical. Author to:

- units: metres;
- local +X: nose/forward;
- local +Y: right/starboard;
- local +Z: up;
- origin: chosen center-of-mass datum, documented relative to float keels;
- scale 1.0: 11.5 m wingspan.

Do not use “separate by loose parts” as an automated final solution. The current joined mesh contains thousands of disconnected islands and non-manifold areas.

### 6.3 Required visual hierarchy

Minimum named objects/bones/components:

```text
SM_Seaplane_FuselageExterior
SM_Seaplane_CockpitInterior
SM_Seaplane_Float_L
SM_Seaplane_Float_R
SM_Seaplane_Propeller
SM_Seaplane_PropellerDisc
SM_Seaplane_Aileron_L
SM_Seaplane_Aileron_R
SM_Seaplane_Elevator
SM_Seaplane_Rudder
SM_Seaplane_ControlStickOrYoke
SM_Seaplane_Throttle
SM_Seaplane_RudderPedals         # visual even if no foot tracking
SM_Seaplane_InstrumentNeedles    # grouped or individual as needed
```

If the aircraft genuinely lacks a separate flap or water rudder, do not invent a visible historical component solely for code. Record the design and map physics appropriately.

### 6.4 Required pivots and sockets

Pivots must be physically located and axes documented:

- propeller axis;
- left/right aileron hinges;
- elevator hinge;
- rudder hinge;
- stick/yoke pitch/roll pivot(s);
- throttle lever pivot/axis;
- optional trim control;
- instrument pivots.

Sockets/markers:

```text
SOCKET_SeatEyeReference
SOCKET_SeatBase
SOCKET_BoardApproach_L / _R
SOCKET_BoardStep_L / _R
SOCKET_Exit_L / _R
SOCKET_MooringBow
SOCKET_HandPose_Stick_R / _L
SOCKET_HandPose_Throttle_L / _R
SOCKET_PropellerHub
SOCKET_EngineAudio
SOCKET_Exhaust
SOCKET_Spray_L / _R
SOCKET_Wake_L / _R
SOCKET_WingTip_L / _R
SOCKET_Tail
SOCKET_CameraSpectator
```

### 6.5 Cockpit requirements

Current instrument derivative (2026-09-07): `scripts/game/instruments/panel.json` owns the
first five dial ranges; `tachometer.json` owns the 0–3,000 RPM face and 2,100 RPM warning arc. An opt-in `USeaplaneInstrumentComponent` reads validated
contact-solved telemetry in PostUpdateWork and moves only separate NoCollision needle meshes.
The first five channels are speed in knots (currently still-air world-speed magnitude),
CG altitude in feet above the world's sea-zero datum, climb in ft/min from solved vertical
velocity, wrapped world heading (+X north/+Y east), and body-velocity beta in degrees as the
simple sideslip equivalent. Do not claim pitot/static, magnetic compass or acceleration-ball
simulation. A future wind model must supply true air-relative speed and beta before those
readings remain valid in wind. Needle angles stop at the printed scale endpoints.

The component requires scene-completed generation/epoch/sequence/time consistency and finite
readings. Disarmed controls still allow instruments; paused worlds hold their last display,
sleeping bodies may hold a completed sample, and an awake producer with no fresh sample for
0.5 seconds becomes invalid. Invalid data hides the needles and reveals a DATA INOP placard;
only a new valid completion restores readings. The sixth needle reads completed shaft
EngineRpm directly, including startup/coast and disarmed controls; negative or nonfinite
RPM invalidates data. It never consumes throttle/thrust reconstruction or a visual spool. The full cockpit requirements below remain open until native runtime,
seated eye/control clearances, actual PSVR2 readability and visual quality are verified.

The instrument meshes share their owning Panel's culling bounds at BeginPlay. First verify
that the full360-degree envelope of every needle and the static DATA placard are contained
in the Panel's own mesh bounds; reject an invalid enclosure. Then update the seven child
bounds/render transforms. This fixes observed D3D11 hardware-query over-culling of thin
needles by nearby cockpit parts. Global occlusion culling stays enabled. The check does not
replace depth testing, mesh placement, moving-range tests or actual stereo visibility.
See `docs/audits/2026-09-06-instrument-culling/README.md` for restored negative controls and
native close/seat-eye/angled captures. That culling checkpoint used map1124ae75; GAME-STATE owns the current map.

The subsequent lettering derivative is controlled by `scripts/game/instruments/lettering.json`.
It replaces only Panel with larger Arial Bold legends/numbers and shorter unit strings,
retaining the exact dial ranges, needle pivots, material roles and culling enclosure.
The lettering checkpoint used map494413d3; see `docs/audits/2026-09-06-instrument-lettering/README.md`.
Its native matched-eye improvement does not pass actual stereo readability or resolve the
remaining Panel tangent warnings. These product requirements remain open.

Actual component motion verification (2026-09-06): the existing native PresentationMath
identity now loads the production DataAsset and actual Panel/needle/DATA meshes at the
local poses obtained by read-only Unreal MCP `audit_instrument_binding`. In a dry,
zero-gravity native Chaos fixture, normal router commands drive1,080 completed frames
at alternating60/90/120Hz. Independent units/scale angles and actual mesh world transforms,
visibility and nonphysical state are checked on every frame. A real producer stall must
hide needles/show DATA without altering controls or body state; a fresh neutral reset
must restore valid readings before controls rearm. Focused and all9 Journey tests pass.
This manually sequenced fixture does not verify world tick scheduling, moving pixels,
full flight, physical controls or PSVR2 legibility. No real RPM claim. Retained bindings,
failed build and native reports: `docs/audits/2026-09-06-instrument-motion/README.md`.

Tachometer checkpoint (2026-09-07): Blender MCP preserves84 source objects and12,874
Panel polygons while replacing the old RPM lettering and adding a separate needle.
Unreal MCP imports two Tachometer_V1 meshes and migrates production, gangway and recovery
maps; fresh full-world audits and all1,081 Content hashes pass. Build1 PASS15.08s;
PresentationMath now checks six actual needles through1,080 physics observations and
180 engine-off coast observations (1,547.524185 to585.107522RPM). All27 editor tests pass.
Native production simulation shows six visible needles/valid completed RPM at rest;
its nominal-eye image is a stationary diagnostic view. Moving rendered/stereo, cockpit
finish and aircraft calibration remain open. See `docs/audits/2026-09-07-tachometer/README.md`.

- complete surfaces visible within normal head movement, including footwell and panel backs;
- no holes or backface exposure at seated eye/IPD extremes;
- readable essential instruments: airspeed, altitude, vertical speed, RPM, heading/compass, slip indicator or simple equivalent;
- real-world readable scale, avoiding tiny text;
- primary controls within ergonomic range defined in section 10.4;
- stable cockpit frame around the player as a comfort reference;
- no collision on the camera itself; head-proximity fade handles clipping;
- visual harness/seat optional, but never forcibly constrains head position.

### 6.6 Physics body

Create simple independent primitives/convex hulls:

- central fuselage/hull;
- left/right floats;
- wing left/right;
- tail;
- optional propeller hazard disc as a safety query only, not a high-speed physical blade collider.

The physics body must be closed, stable, and low complexity. Set center of mass and inertia through `DA_SeaplaneMassProperties`; do not derive final inertia from the dirty render topology. Author named aerodynamic and buoyancy/debug markers rather than depending on vertices.

Use one explicit Chaos mass-property path, spiked against the selected engine before solver work. Offline, diagonalize the approved SI inertia tensor and store principal moments plus principal-axis rotation. On body creation, execute a physics-scene write (`FPhysicsCommand::ExecuteWrite` around the `PhysicsRoot` handle) and call `FChaosEngineInterface::SetMass_AssumesLocked`, `SetComLocalPose_AssumesLocked` (COM translation in cm plus principal-axis rotation), and `SetMassSpaceInertiaTensor_AssumesLocked` (principal kg·m² values multiplied by 10,000). Disable body inertia conditioning with `SetInertiaConditioningEnabled_AssumesLocked(false)`. For the mooring constraint, disable constraint mass/inertia conditioning with the selected engine's `SetMassConditioningEnabled_AssumesLocked(false)` equivalent; tune the compliant tether itself instead of silently changing aircraft dynamics.

After the write barrier, read back mass, COM/mass-space pose, and `FBodyInstance::GetBodyInertiaTensor` under the documented read path and compare against the design asset. Also apply known torque impulses on each free principal axis and verify `Δω = I⁻¹J` within tolerance. Run the readback/impulse suite before mooring, while moored on the intentionally free heave/roll/pitch axes, and after release; the stored mass/COM/inertia must not change. If the exact public interface or conditioning behavior differs in the selected engine, stop at the Phase 1 spike and adapt the wrapper/test—do not fall back to an unverified `InertiaTensorScale` or accept an engine-conditioned effective tensor silently.

### 6.7 Aircraft engineering design freeze

Before implementing the solver, approve a versioned `DA_SeaplaneDesignSpec` and matching human-readable `docs/vr/AIRCRAFT_DESIGN_SPEC.md`. The source mesh name “S21” is not evidence of a real type. Choose and label one basis: a sourced real aircraft, a documented hybrid inspired by the asset, or a fictional aircraft with plausible engineering. Every scalar/curve includes units, source/citation or derivation, confidence (`Measured`, `Published`, `Estimated`, or `Tuned`), author/date, and allowed tuning range.

The frozen specification contains at minimum:

| Group | Required fields |
|---|---|
| Configuration | dimensions, datum, axes, standard operating load/fuel assumption, design version |
| Mass | operating mass kg, COM metres from datum, full inertia tensor/principal moments in kg·m², principal-axis orientation |
| Wing/tail | wing and tail area, span, mean chord, aspect ratio, aerodynamic-centre/station transforms, incidence, dihedral, control-surface area |
| Aerodynamics | zero-lift angle, lift slope, positive/negative stall, `CL/CD/CM` curves or derivation, induced-drag efficiency, damping derivatives, propwash influence |
| Powerplant | idle/takeoff/continuous power or torque, RPM curve, idle/redline RPM, spool inertia/time, propeller blade count, diameter, pitch/advance model, prop inertia |
| Controls | elevator/aileron/rudder/trim limits in degrees, sign, maximum deflection rate, cockpit mechanical travel |
| Water geometry | hull/float reference waterline, step location, displaced-volume-versus-draft data, max usable displaced volume, buoyancy/probe allocation, wetted/planing reference areas |
| Safety/performance | intended takeoff/stall/cruise/climb/glide bands, approved wind/wave envelope, impact/crash thresholds and rationale |

Build a small calculation notebook/script checked into `BuildScripts/Engineering/` that validates dimensional consistency, estimates inertia/displacement where source data is absent, and emits the Data Asset source JSON. Two independent checks must agree that standard-load displaced water mass balances aircraft mass at the authored waterline within 2% before hydrodynamic tuning. Any later change to mass, COM, inertia, major surface station/area, power, propeller, or float displacement increments the design version, invalidates accepted trim/hydrodynamic baselines, and reruns `G6`–`G9` as applicable.

### 6.8 Materials, textures, and LOD budgets

Targets, subject to measured quality:

- combine 22 exterior slots into no more than 4–6 exterior/cockpit sections, absolute maximum 8 at LOD0;
- resize/atlas textures deliberately, preserve high detail where hands/eyes approach;
- correct color-space and packed roughness/metalness/normal import;
- texture streaming/mips enabled; no 66-file unreviewed runtime set;
- LOD0 cockpit/exterior detail appropriate at arm's length;
- LOD1 approximately 40–60% of LOD0 triangles;
- LOD2 approximately 10–20%;
- LOD3/impostor or very low mesh for distant circuit views;
- no material section that disappears incorrectly from either eye;
- separate propeller blades at low RPM and a translucent/masked disc at high RPM, crossfaded without strobing.

The current 260k-triangle exterior may be a temporary LOD0, but only if GPU/draw-call profiling passes; it is not exempt from optimization.

### 6.9 Aircraft export manifest

Include:

- coordinate convention and dimensions;
- component names, pivots, sockets, and transforms;
- LOD triangle/material-section counts;
- texture sizes/formats;
- collision primitives and mass-property reference;
- frozen `DA_SeaplaneDesignSpec` version/hash and source-confidence summary;
- control-surface deflection directions/limits;
- cockpit eye range;
- source and artifact hashes;
- license/provenance status.

### 6.10 Unreal assembly

Import into `/Game/Generated/Aircraft` and assemble `ASeaplaneAircraft`/`BP_Seaplane`:

- `PhysicsRoot` simulates;
- visual components attach with collision disabled unless explicitly needed;
- control surfaces/controls animate from normalized commands/state;
- propeller transforms are visual only; thrust comes from the engine component;
- sockets and physics markers are validated at startup;
- debug display can show local axes, COM, inertia, aerodynamic surfaces, buoyancy probes, seat/entry/exit markers, and collision.

### Tests

Automated asset validation:

- wingspan 1150 ± 1 uu; other dimensions within manifest tolerance;
- local axes correct;
- all required named parts/markers exist once;
- no negative/non-uniform runtime scale;
- pivot rotations move the intended surface in the correct direction;
- LODs and material-section limits;
- collision primitive count/complexity limits;
- COM lies in a plausible documented volume;
- no missing textures/materials and no invalid tangents;
- seated eye clearance and exit points do not overlap collision at rest.

Manual desktop/headset:

- view from all exterior angles and seated cockpit;
- move head to tracked-space extremes without seeing holes;
- reach stick, throttle, switches, and menu with short/tall calibration offsets;
- inspect LOD/propeller transitions and shadows;
- verify full-scale plane fits the lagoon mooring and can taxi through the current arch using swept debug volume.

### Exit gate `G6_AIRCRAFT_ASSET`

Pass when the manifest/asset tests pass, the engineering specification is approved and dimensionally validated, all named pivots/sockets are usable, a seated PSVR2 player fits and reaches controls, the plane is exactly full scale, and the optimized assembly meets the Phase 6 draw-call/LOD budget. A placeholder may pass an explicitly labeled prototype sub-gate, but final release remains blocked until cockpit quality and provenance pass.

---

## Phase 7 — implement one shared visual/physical ocean

### Outcome

The lagoon and several-kilometre ocean render coherently in VR, while CPU wave queries provide deterministic height, normal, and surface velocity matching the visual surface.

### 7.1 Water model

Implement `UWaterWorldSubsystem : IWaterSurfaceProvider` using a small deterministic Gerstner/spectral-style wave sum. Each component specifies:

- normalized direction;
- amplitude in metres;
- wavelength in metres;
- phase speed/angular frequency;
- steepness;
- phase offset;
- exposure response.

Keep a calm sheltered lagoon profile and open-ocean profile. Blend by a continuous exposure field near the channel, not a binary trigger. Use double precision/world origin values in CPU evaluation where appropriate.

### 7.2 Synchronization contract

- One time origin and parameter set drives CPU and material.
- Store the authored wave schema in one JSON/source Data Asset and generate both `Water/WaveEval.generated.h` for the pure CPU evaluator and `Shaders/Private/WaveEval.generated.ush` for an Unreal material Custom node. The generator emits coefficients/order/version/hash; CI regenerates and fails on a diff. CPU and GPU use the same equation order, coordinate convention, time origin, units, wave count, and exposure blend—not two hand-maintained “equivalent” implementations.
- GPU material parameters receive the exact generated wave list and current time/exposure values; log the schema hash in every water test.
- Mesh recentering follows player/plane position only at the geometry level; wave phase remains world-space so water never slides.
- Pausing, time dilation, focus loss, and recovery use a defined water-time policy.
- Physics queries return surface velocity, not only height.

### 7.3 Water rendering

Build an ocean mesh/clipmap/ring system with:

- high tessellation only near camera/aircraft;
- progressively coarser rings to a several-kilometre horizon;
- no visible square edge or world-origin swimming;
- view-independent world-space wave normals;
- depth/bathymetry color near the island using the shallow/lagoon/shelf/deep values in `material_spec.json` as starting art targets;
- opaque/deep fade beyond the detailed seabed;
- shoreline foam/depth band with noise and temporal stability;
- reflection captures/cubemap/specular appropriate to Forward Shading;
- underwater view only if later needed; it is not a first-slice requirement;
- no expensive planar reflection in the default profile unless a measured exception passes.

Account for Forward renderer limitations instead of trying to recreate unsupported screen-space reflection behavior.

For the current sparse 20 km translucent plane, enable `bComputeFogPerPixel` on
`M_Water_Island`. Vertex fog interpolates values from distant corners across nearby lagoon
water and washes out the depth colours. `scripts/game/water_fog.json` owns this setting;
`repair_water_fog_mcp.ps1` applies, recompiles and saves it through Unreal MCP. The 6 September
comparison and fresh-editor verification are in `docs/audits/2026-09-06-water-fog`.
This fixes a rendering artifact; the square boundary, shallow-water colour, waves/parity and
PSVR2 GPU cost still require their own acceptance. Epic documents the same
[low-tessellation fog artifact](https://dev.epicgames.com/documentation/unreal-engine/volumetric-fog-in-unreal-engine).

The later [boundary diagnosis](audits/2026-09-06-water-boundary/README.md) projects the visible
square onto the 2.4 km rendered seabed patch. Hiding and restoring that one render component
removes and reproduces the square while the near-pier grey shallows persist. No permanent
water change is accepted. Material response versus sparse opaque-backing fog remains to be
isolated; do not enlarge the 20 km sea plane based on that nearer colour break.

### 7.4 Water query API tests

Low-level tests:

- zero-amplitude profile returns sea level Z=0, up normal, zero velocity;
- periodicity and analytic/finite-difference normals agree within tolerance;
- CPU query is deterministic for position/time;
- lagoon/open-ocean blend is continuous in height, normal, and velocity;
- no NaN/Inf for boundary or large positions;
- query cost meets the budget for at least 16 probes × physics substeps.

Visual/physics correlation test:

1. place visible probe spheres at sampled surface heights/normals across lagoon, channel, and ocean;
2. keep a formula-unit pass: render `M_WaterFormulaValidation` on a world-aligned plane into an `RTF_RGBA32f` target whose red channel is signed GPU height in metres. Disable exposure, tonemapping, color transforms, and pre-exposure (or explicitly divide it out), record the capture/pixel-to-world transforms, render fence, and compare fixed pixels to the pure CPU evaluator;
3. separately validate the **production ocean geometry**, because formula agreement does not prove its WPO/vertex interpolation. Use the real production clipmap/ring mesh, current material-instance wave/time parameters, forced representative LODs, and a Development-only opaque/depth-writing validation permutation that preserves the exact production vertex/WPO path. An orthographic `SceneCapture2D` with SceneDepth/linear-float capture, show-only production water, no post process/exposure/tonemapping, and a signed-float reconstruction records actual post-WPO world Z;
4. reconstruct world positions from the recorded view/projection and depth, then compare actual rasterized surface Z against CPU height. Sample every ring, every forced LOD, both sides of ring/LOD seams, the near/far transition, lagoon/channel exposure blend, and after geometry recenter/world-origin movement. A debug material may also output `AbsoluteWorldPositionIncludingMaterialShaderOffsets.z / 100` to float color as a cross-check, but it cannot replace depth reconstruction;
5. repeat both passes for at least eight phase times. After an explicit render fence, write per-probe, max, and RMS error plus mesh LOD/ring, schema, time, capture, and material-instance hashes to JSON. No readback occurs in normal gameplay or Shipping;
6. capture both eyes and desktop spectator with the visible intersection spheres/normals as a separate stereo/visual sanity check;
7. require numerical error within 3 cm calm / 8 cm rough at gameplay probes—including production ring/LOD seams—continuous normal/velocity behavior on CPU, and no visible detachment.

### 7.5 VR tests

- eye-level shoreline, inside lagoon, channel, open ocean, low flight, altitude view;
- rapid head turns and banking view reveal no one-eye/reflection artifacts;
- no near-plane shimmer, temporal smear, obvious repeating ring, or horizon edge;
- no propeller/water motion-smoothing artifact in the native baseline;
- 90 Hz baseline still passes before final foliage/material polish.

### Exit gate `G7_SHARED_WATER`

Pass when the CPU/GPU wave match is evidenced, the detailed-to-deep-water transition is hidden, visual water is stereo-correct in all prescribed views, and the representative water scene meets frame budget with profiling attached.

---

## Phase 8 — build and validate the air-only flight model

### Outcome

The seaplane flies credibly in a simple test sky under desktop/gamepad/autopilot control, independent of water and VR cockpit interaction. Solver behavior is repeatable across render frame rates.

### 8.1 Coordinate and unit discipline

Inside flight math:

- metres, seconds, kilograms, newtons, pascals, radians;
- body +X forward, +Y right, +Z up;
- define positive pitch/roll/yaw command and moment directions in `DECISIONS.md` and tests;
- convert Unreal positions/lever arms and linear velocities from centimetres to metres at the snapshot boundary; angular values remain radians/radians per second for APIs explicitly documented in radians;
- use local airflow at each surface: rigid-body linear velocity + angular velocity cross lever arm, minus wind and optional propwash;
- avoid float precision loss in repeated world/body conversions.

Unreal's default length unit is centimetres while Chaos mass remains kilograms. Centralize these boundary conversions in `FlightUnits.h` and unit-test every one:

| SI quantity | Unreal/Chaos quantity | Conversion into Unreal |
|---|---|---|
| position/lever arm, m | cm | multiply by 100 |
| linear velocity, m/s | cm/s | multiply by 100; divide Unreal velocity by 100 when entering SI |
| force, N = kg·m/s² | kg·cm/s² | multiply by 100 |
| torque, N·m | kg·cm²/s² | multiply by 10,000 |
| inertia, kg·m² | kg·cm² | multiply by 10,000 |

Do not hide these factors in tuning data. At each substep, calculate every aerodynamic, propulsive, buoyant, planing, drag, and slam force in SI with its centre relative to the COM in metres. Accumulate `F_total = ΣF_i` and `τ_total = Σ(r_i × F_i + τ_i,explicit)` about the COM, then convert and submit one `AddForce` and one `AddTorqueInRadians`. Do **not** also call `AddForceAtPosition` for an accumulated load; that would apply `r × F` twice. Explicit `τ_i` is limited to coefficient/engine moments not already implied by force position. Add a pure test comparing this aggregate method with an analytic force-at-position case.

### 8.2 Surface model

Represent each lifting/control surface as data:

- name and local transform;
- area, span/aspect ratio, chord;
- lift-axis/drag-axis/normal conventions;
- zero-lift angle;
- lift-curve slope;
- positive/negative stall angle;
- pre/post-stall `CL`, `CD`, and optionally `CM` curves;
- induced-drag factor/Oswald efficiency;
- control effectiveness and maximum deflection;
- center of pressure;
- ground-effect eligibility;
- propwash influence.

At every substep for each surface:

```text
q  = 0.5 * rho * |Vlocal|^2
L  = q * S * CL(alpha, control, stall state)
D  = q * S * (CD0 + k*CL^2 + CDstall)
M  = r × (Lift + Drag + SideForce) + optional pitching moment
```

Use smooth coefficient curves through stall. Never abruptly flip a force at one angle. The formula above describes accumulation only; do not submit both the per-surface position force and its accumulated moment.

### 8.3 Mass and inertia

- load mass/COM/inertia only from the approved Phase 6.7 engineering specification; a documented estimate is valid only when labeled `Estimated` there, not invented during solver tuning;
- convert inertia from kg·m² to kg·cm² exactly once, set Chaos mass/inertia explicitly, and validate read-back runtime values against the design version;
- use an editor debug tool to visualize COM and principal axes;
- test empty/standard configurations only in v1 unless load variation adds clear value.

### 8.4 Engine and propeller

Implementation candidate: [stateful powerplant migration](vr/POWERPLANT_IMPLEMENTATION.md)
and [estimated version1 design](vr/powerplant-v1.json). Solver-owned start/run/stop,
RPM/inertia, torque/power, blade-element thrust/load, physical thrust station and
reaction/gyro moments are implemented. The actual production DataAsset readback
matches the new reflected defaults. Native component and free-axis impulse evidence
does not replace production mass/inertia, water, trim and full flight validation.
Neutral epochs cut drive while retaining coast/windmill loads; boarding/gangway/mooring
must use fresh completed shaft state. Spatial recovery alone initializes a new shaft
with the new body generation. Completed RPM/phase drives the hub. The Tachometer_V1 mesh now reads real shaft RPM,
with native component startup/coast and stationary production rendering verified;
moving rendered/stereo acceptance remains required.
Preserve required force-baseline revalidation and all existing campaign caps.
Implement:

- off/prime/crank/run/stop state;
- RPM inertia/spool and idle/full-power limits;
- throttle-to-torque/power curve;
- prop thrust varying with RPM, forward airspeed, and air density;
- torque reaction and optional mild P-factor/spiral effects in Authentic mode;
- propwash on tail/control surfaces where useful;
- overspeed warning plus explicit numerical safety bounds that never produce NaN/explosive forces; no gradual overspeed-damage system in v1;
- quick-start path that executes valid state changes.

No audio/VFX is required to pass this phase, but expose continuous normalized parameters.

### 8.5 Atmosphere, wind, and ground effect

- constant sea-level density is acceptable initially; optional simple altitude density curve later;
- `UWindWorldSubsystem` returns mean wind + bounded gust/turbulence in SI units;
- deterministic seed for tests;
- ground effect reduces induced drag/increases effective lift smoothly near water/ground based on span-height ratio;
- no turbulence-induced camera shake; motion comes only from aircraft physics.

### 8.6 Controls and assists

- convert `FContinuousFlightControls` to rate-limited physical deflections and consume each `FFlightEdgeEvent` exactly once;
- trim changes neutral elevator/control bias, not camera angle;
- aerodynamic damping derivatives prevent numerical twitch without auto-leveling Authentic mode;
- optional coordinated-turn/pitch/roll assist lives in `UFlightAssistComponent` and is fully disabled in Authentic;
- clamp commands, not final forces, except explicit numerical safety bounds logged as warnings.

### 8.7 Physics stepping

- use the measured integration-substep adapter and POD data-flow contract from section 9.4, initially 1/180 s and four maximum substeps, then record the measured/frozen values;
- calculate and apply forces only in that substep callback;
- do not multiply already integrated impulses by rendered-frame delta;
- read/present only complete PostPhysics output snapshots and interpolate presentation values only as needed;
- record actual substep count and catch-up clamps in telemetry.

### 8.8 Automated tests

Low-level coefficient/math:

- zero airspeed produces no aerodynamic force;
- symmetric surface/input cases produce symmetric forces/moments;
- lift direction and drag opposition are correct in body/world frames;
- coefficient continuity at stall boundaries;
- induced drag nonnegative; no energy creation from drag;
- wind subtraction and angular lever-arm velocity correct;
- control sign conventions correct;
- all output finite over a grid of speeds, angles, rates, controls, and density.
- explicit mass/COM/principal inertia API readback and torque-impulse response match the frozen design;
- callback target survives forced body recreate/map teardown safely, has zero `UObject` access, and destroys only after the physics barrier;
- a known force impulse proves the PostPhysics presentation/seat pose uses the newly integrated body state;

Simulation functional profiles, run from `L_FlightTest` with deterministic test driver:

1. **Trim**: converge/hold target cruise for 60 seconds within speed, pitch, and altitude bands.
2. **Stall**: decelerate, identify onset, show sink/nose response, recover with documented altitude loss.
3. **Glide**: engine off from fixed state; measure glide ratio and speed.
4. **Climb**: full/defined power; measure rate and speed.
5. **Turn**: 30-degree bank coordinated turn; measure radius, altitude, and energy.
6. **Control steps**: pitch/roll/yaw step response, overshoot, settling, rate.
7. **Wind**: head/crosswind produces expected ground-track changes without altering indicated airspeed incorrectly.
8. **Render-rate invariance**: repeat at 60/90/120 render FPS, record every actual variable substep delta/count/clamp, and keep outcomes within 5%.
9. **Stress**: extreme but bounded state grid, collision/reset, 30-minute run, zero NaN.

Write telemetry CSV/JSON with state, air-relative velocity, AoA/sideslip, forces, moments, coefficients, controls, RPM/thrust, energy, substeps, and test result.

### Manual tuning tests

Desktop/gamepad first, then a short seated headset test with physical controls not yet required. Validate:

- stable but not arcade auto-level flight;
- progressive stall warning and recovery;
- plausible control lag/authority;
- no render-frame-rate dependence;
- no camera code or VR motion compensation inside the solver.

### Exit gate `G8_AIR_MODEL`

Pass when all deterministic flight profiles fall within section 6.2 bands or documented approved replacements, frame-rate invariance passes, no NaNs occur, Authentic has no hidden auto-level, and telemetry makes every force/moment explainable.

---

## Phase 9 — add seaplane hydrodynamics, taxi, takeoff, and landing

### Outcome

The aircraft floats at the authored waterline, taxis and steers, accelerates onto the step, takes off, lands, and reacts credibly to waves without jitter or energy gain.

### 9.1 Buoyancy probes

Author 6–12 probes or volume approximations per float/hull, distributed fore/aft and laterally. Each probe has:

- local position;
- effective displaced volume/area;
- depth/force curve;
- normal damping;
- maximum safe depth/force;
- planing eligibility;
- inward longitudinal keel normal for dynamic pressure (symmetric whole-strip body Y=0);
- spray/wake marker relation.

For each substep, evaluate height, normal, and surface velocity with the pure wave coefficients/exposure snapshot copied under section 9.4; never call `UWaterWorldSubsystem` from the callback. Use relative velocity against moving water. Buoyant force must grow smoothly with submersion and be capped with diagnostics to survive deep teleport/reset states.

### 9.2 Displacement and damping

- tune total displacement to aircraft mass at the desired float waterline;
- include vertical/normal damping without overdamped magnetic behavior;
- preserve believable roll/pitch response to asymmetric waves/weight;
- prevent point-sample chatter through smooth curves/filtering that does not add lag large enough to mismatch the visual surface;
- detect grounded/beached contact separately from water.

### 9.3 Hydrodynamic forces

Decompose velocity into water-surface normal, hull longitudinal, and lateral components. Model:

- longitudinal skin/form drag at low speed;
- strong lateral resistance for water tracking;
- speed-dependent planing lift;
- decreasing wetted area/drag once on the step;
- trim/angle dependence;
- water rudder or low-speed steering force driven by yaw command/propwash as appropriate;

- hull slamming impulse/force from downward relative velocity and newly immersed area;
- bounded suction/drag during takeoff release;
- continuous air/water blend as probes leave the surface.

Current water-force ownership (2026-09-07): [closed hull buoyancy](vr/HULL_BUOYANCY.md)
uses submerged geometry once about the live COM. Version4 maps dynamic stations into
the body datum. [Version5](vr/KEEL_PRESSURE.md) uses each strip's measured inward normal
and longitudinal tangent for pressure direction and incidence. Only incoming forward
water-relative flow produces planing pressure; its work must be nonpositive. The
existing contact curve, vertical damping and skin/form/lateral drag remain separate.
Normals are validated before snapshot publication; no UObject access occurs in the
solver callback. These implementation tests do not replace taxi/takeoff/landing tests.

The shared SI flight kernel also adds a rudder-only
pressure increment `RudderPropwashFraction * thrust_N / (pi * PropDiameterM^2 / 4)` to its
existing yaw-control moment. This follows the ideal actuator-disc far-wake relation in
[NASA's propeller thrust derivation](https://www.grc.nasa.gov/WWW/K-12/BGP/propth.html).
The existing authored disc is 2.4 m diameter. Effective coverage 0.7 is a design estimate from
the rudder/contracted-wake overlap, not a measured aircraft coefficient. Both values are
validated DataAsset fields copied into the immutable solver snapshot. Zero engine/thrust,
neutral yaw or explicitly disabled coverage adds no moment. The term works at rest and
rotates with the aircraft; it does not alter water drag, bypass the force owner, or move a
pose. Existing free-stream stability/damping terms are retained. This effective moment
approximation still needs flight/taxi calibration and is not a distributed tail-force
model. The separate version1 stateful powerplant now supplies shaft-driven thrust,
completed RPM/phase, startup/coast and mount moments; its own flight acceptance remains open.

Do not fake takeoff by toggling buoyancy off at a speed. The force balance should naturally release the floats.

### 9.4 Regime telemetry

Derive and log continuous/regime state:

- submersion fraction;
- displaced volume;
- wetted-area proxy;
- water-relative speed;
- planing factor;
- buoyancy, drag, planing, slam, and rudder force totals;
- `Displaced`, `Taxi`, `Planing`, `Airborne`, `Touchdown`, `Grounded/Beached` events.

Events drive later audio/VFX but never substitute for force calculations.

### 9.5 Hydrodynamic tests

`L_WaterTest` deterministic profiles:

1. **Static settle**: drop gently into calm water; reach target waterline/attitude with bounded overshoot.
2. **Rest stability**: engine off for 10 minutes; no material drift, energy gain, or growing oscillation.
3. **Asymmetric load/wave**: correct roll response and recovery.
4. **Taxi straight**: defined throttle holds heading within band in calm water.
5. **Taxi turn**: rudder command yields bounded turn radius and no unrealistic pivot.
6. **Step transition**: smooth pitch/drag change without force spike.
7. **Takeoff**: speed/run/time in plausible documented range and continuous water-contact reduction.
8. **Landing**: shallow flare at several descent rates; stable skip/settle below the threshold or one binary `Crashed` transition at excessive normal-impact energy.
9. **Crosswind/wave**: controllable within stated conditions.
10. **Deep/reset spawn**: forces stay finite and recovery handles invalid state.
11. **Render-rate invariance**: 60/90/120 render rates within 5% outcomes, with actual substep delta/count recorded.
12. **Wave match**: probes align with Phase 7 visual error limits.

### 9.6 Minimal impact/crash contract

`UAircraftImpactSafetyComponent` deliberately implements no accumulating health. Physics/contact callbacks copy only impulse, contact normal, relative velocity, body IDs, and sequence into a preallocated POD ring; the pure hydrodynamic solver puts slam energy in its output snapshot. `TG_PostPhysics` drains those complete records, calculates a documented effective normal-impact energy, and compares it with the already-snapshotted `DA_SeaplaneSafety` thresholds. Below threshold it publishes bounded `ImpactSeverity01` for audio/VFX/haptics and leaves the aircraft fully operational. Crossing the active mode threshold atomically emits one `Crashed` event, stops/locks new engine and control commands in the next published input snapshot, and requests recovery; subsequent contacts cannot emit duplicate crash events. Comfort may use a higher threshold than Authentic, but both values and rationale live in the Phase 6.7 design specification.

Test immediately below/at/above each threshold, glancing versus normal impacts, calm and rough touchdown, multiple collision callbacks in one frame, crash-reset-crash, and extreme impulses. Results must be invariant within tolerance across the 60/90/120 render-rate profiles while recording each actual Chaos substep delta, and always finite. Remove any UI/audio wording that implies gradual damage, component failure, wear, or repair.

### 9.7 Mooring contract

Implementation checkpoint,7 September: adapter and mechanical primitives pass.
The flight-component candidate is parked3/3 after its first world-ticked capture
fails an exact-zero force/trim assertion; active native source is restored to
`e07d37b9`,27/27 broad tests clean. The candidate100-pair/lifecycle sequence remains
unverified. Independent Unreal MCP observation releases only the transient fixture:
bodyZ+9.304cm, bowZ+42.725cm, pitch4.919degrees after20 solved seconds. Existing berth
collision remains active; sleep/contact state and boarding clearance are unverified.
All saved worlds/data remain unchanged. See [the audit](audits/2026-09-07-mooring-component/README.md).
These findings do not change the contract below or pass compliant production mooring.

Add `AMooringZone` at the pier with `UBoxComponent` approach/clearance volumes, an allowed heading cone, a `SOCKET_DockAnchor` transform marker, and a hidden movable `USphereComponent DockConstraintBody`. That primitive is kinematic (`SimulatePhysics=false`), PhysicsOnly, ignores every collision response, is hidden/not rendered, and exists solely as the second Chaos constraint body; a socket alone is not a body. Add `SOCKET_MooringBow` to the aircraft and `UMooringComponent` to `ASeaplaneAircraft`. `IA_MoorToggle`, the cockpit release control, tutorial, autopilot, and recovery all emit the same queued `ToggleMooring` semantic edge.

Capture is accepted only while the bow point is within 0.5 m, heading error is at most 15 degrees, water-relative speed is below 0.5 m/s, engine is off/idle, and the aircraft/exit sweep is clear. Pre-create one disabled `UPhysicsConstraintComponent` on the game thread when the zone/aircraft pair initializes; never create/destroy it for each toggle and never touch it in the custom-physics callback.

After the physics consumer acknowledges a capture request, `TG_PostPhysics` revalidates it and schedules the next `TG_PrePhysics` game-thread/scene-write operation. Under a short comfort fade, apply this exact dissipative capture policy through the selected engine's documented `FPhysicsCommand::ExecuteWrite`/constraint command path: preserve world Z, roll, and pitch; correct horizontal translation by at most 0.5 m so the bow XY matches the dock anchor; correct yaw by at most 15 degrees to the allowed dock heading using `TeleportPhysics`; set horizontal linear velocity and yaw angular velocity to the kinematic dock body's values (zero for the static pier); preserve vertical velocity and roll/pitch angular velocity; then activate the preconfigured compliant limited tether between `PhysicsRoot` and `DockConstraintBody`. The tether permits heave/roll/pitch and small horizontal movement but prevents drift. It may remove bounded capture energy but may never add energy. Do not simulate rope segments.

Release is likewise requested/acknowledged through POD, then broken/deactivated through the game-thread physics-scene write path before the next solve. It does not teleport or modify any linear/angular velocity. The constraint component remains inactive for reuse and is destroyed only with the actors after the physics completion/lifetime fence. Reset-to-mooring uses the same capture policy after the body is stabilized. Neither the callback nor its edge consumer dereferences the zone, socket, primitive, or constraint.

Automate: invalid capture reasons; at/inside/outside every tolerance; 10-minute bob without drift or energy growth; 100 capture/release cycles with one constraint and one event each; release under bounded tension with no velocity spike; crash/recovery and save/reload cleanup; autopilot unmoor/moor; and takeoff impossible while still constrained. Manually validate the prompt, fade, bobbing, cable/hand reach, taxi departure, and return in PSVR2.

### 9.8 Manual tests

- taxi through the actual channel/arch using full plane swept volume;
- turn around/moor near pier without invisible collision snag;
- accelerate on open water, take off, circle, and land;
- test calm and a bounded rough-water preset;
- validate no VR camera shake is added on hull impacts;
- verify physics remains stable with dashboard focus pause/resume.

### Exit gate `G9_SEAPLANE_DYNAMICS`

Pass when static, taxi, planing, takeoff, landing, rough-water, binary-crash, mooring, invariance, and stress profiles pass with recorded telemetry; 100 moor/release cycles leak no state or energy; the real aircraft can use the physical route; and no water/visual mismatch or hidden regime toggle is visible.

---

## Phase 10 — implement boarding, seated calibration, and physical cockpit controls

### Outcome

The player can safely approach, board, calibrate, operate the aircraft, release controls, exit, and repeat without tracking/world shift.

### 10.1 Boarding affordance

- visible physical route from beach/pier through a boarding step/float to cockpit;
- near-field prompt only at valid approach marker;
- interaction explains why unavailable: moving too fast, unsafe attitude, propeller hazard, blocked seat, invalid tracking, or exit side obstructed;
- optional “vault into seat” on grip/use with 0.15–0.30 s blink/fade;
- do not require real-world room-scale climbing or jumping;
- optional artificial jump remains independent on foot.

### 10.2 Transition algorithm

Use only the Phase 5 hierarchy: `CapsuleComponent` root → `VROrigin` → HMD/controllers. There is no vehicle-anchor component and no scene attachment to the aircraft. Define transforms with column-vector composition:

```text
T_WP       aircraft PhysicsRoot pose in world after Chaos
T_PBase    SOCKET_SeatBase relative to PhysicsRoot
T_PEye     SOCKET_SeatEyeReference relative to PhysicsRoot
T_TH0      HMD tracking pose captured at seated calibration
T_TH       latest HMD tracking pose supplied by OpenXR

T_WC       = T_WP * T_PBase                         # disabled capsule/root basis
T_WT       = T_WP * T_PEye * inverse(T_TH0)         # world-from-tracking basis
T_CVRO     = inverse(T_WC) * T_WT                    # VROrigin relative transform
T_WHead    = T_WT * T_TH                             # result; OpenXR computes/late-updates this
T_WCtrl    = T_WT * T_TC                             # same basis for either controller
```

The bounded user seat adjustment is composed into `T_PEye` before `inverse(T_TH0)`. Calibration captures the user's comfortable forward-facing tracked head pose; therefore at capture `T_WHead` equals the desired seat-eye reference, while subsequent physical head motion remains fully relative. Do not extract/reapply HMD yaw, zero its pose, write Camera world rotation, or multiply `T_TH` anywhere else.

Boarding:

1. atomically enter `Boarding`; reject duplicate requests;
2. release world grabs, publish neutral movement plus a new input epoch (no concurrent queue clear), and validate plane/seat/approach/mooring state again;
3. fade out and capture on-foot movement mode, collision profile, capsule transform, input epoch, and `T_TH0` only after a valid pose;
4. call `CharacterMovement->DisableMovement()`, stop its tick/physics interaction, and set the capsule to `NoCollision`; do not attach any component to the plane;
5. in `TG_PostPhysics`, after `PhysicsRoot` completes, teleport the capsule/root without sweep to `T_WC` and set `VROrigin` relative transform to `T_CVRO`;
6. switch Enhanced Input contexts exactly once and filter interaction to cockpit controls;
7. fade in and enter `Seated`; log all equation inputs/results and assert `CameraWorld` matches the expected composition within tolerance.

While seated, step 5 runs every `TG_PostPhysics` update and has an explicit tick prerequisite on the aircraft presentation/physics completion. Establish the explorer-input and seat-follow prerequisites when selecting the approach aircraft, before the boarding frame's tick graph is queued; retain them across exit/reboarding and remove them on aircraft replacement or EndPlay. Adding a prerequisite from inside the transition's PrePhysics Tick cannot reorder tasks already queued for that frame. The follower still requires the current frame's valid completed aircraft pose and suspends on a missing pose. Aircraft visual/control animation also consumes the completed PostPhysics output. OpenXR's normal render late update then applies the newest HMD/controller tracking poses below `VROrigin`; no custom late-update or physics interpolation may apply them a second time.

Exiting under fade performs a swept choice of `SOCKET_Exit_L/_R`, moves the capsule to the chosen unblocked world pose, reconstructs the normal on-foot `VROrigin` offset so the tracked head does not jump, clears seated calibration from the live basis, increments input epoch, restores the saved capsule collision and CharacterMovement mode/tick exactly once, then switches contexts. Restoration occurs before fade-in and is validated with a capsule sweep. If both exits are blocked, keep the player seated and explain; an explicit recovery action may fade to the nearest safe point. Crash/recovery uses the same teardown path and may never leave a hidden attachment, disabled capsule, or stale input epoch.

### 10.3 Seated calibration

- boarding while standing enters `SeatedCalibrating`, not final `Seated`: keep the fade/neutral calibration view active, tell the user to sit, manage the cable, face comfortably, wait for a stable valid pose, then confirm. Only confirmation captures the final `T_TH0`; never use the standing boarding pose as the seated neutral pose;
- explicit user calibrate/recenter under fade captures `T_TH0_new = T_TH_current` and intentionally maps the current physical head to the adjusted `T_WP * T_PEye`. In airborne state, safely hold/pause the single-player simulation through fade and resume only after pose validity;
- height plus fore/aft/left-right micro-adjust is composed into `T_PEye` and bounded to prevent clipping;
- dominant hand/control layout;
- save only bounded `T_PEye` adjustment/handedness preferences with easy reset; `T_TH0` is session/tracking-space state and is never persisted across launches;
- calibration changes the seat anchor offset, never FOV, IPD, world scale, or HMD transform.

Treat a SteamVR/OpenXR recenter, play-area/reference-space reset, tracking-origin change, or focus-regain pose discontinuity differently from an explicit user calibration. Cache the last valid `T_WHead_old = T_WT_old * T_TH_old`. When the new stable tracking pose `T_TH_new` is available, fade and preserve the world head pose:

```text
T_WT_new  = T_WHead_old * inverse(T_TH_new)
T_TH0_new = inverse(T_WT_new) * (T_WP * T_PEye)
```

Then resume the normal section 10.2 equation. This rebases tracking without a world jump even while the aircraft is translated/banked. Detect the change from the OpenXR reference-space/session event where exposed and also guard against a discontinuity exceeding a documented pose threshold while aircraft motion is smooth. Never treat normal quick head motion as a rebase. On focus regain, require several consecutive valid/stable poses, retain the last world basis under fade, perform the rebase, clear the input epoch through its barrier handshake, and require deliberate resume.

### 10.4 Physical controls

Implement:

- grab stick/yoke with one hand; validated 2-axis mechanical constraint;
- throttle lever with one-dimensional constraint and detents;
- starter/ignition/quick-start control;
- trim input and visual feedback;
- rudder via thumbstick/HOTAS fallback; pedals animate from command;
- optional buttons for modes/settings, kept separate from core flight axis.

Control mapping:

- raw hand movement → mechanical visual angle/value;
- mechanical value → normalized semantic command;
- input router applies calibration/dead zone/rate limit;
- flight model consumes normalized command;
- flight state returns instrument/control animation and haptics.

Do not directly apply controller orientation to the aircraft.

The retained throttle's acquisition target must follow its current rail position.
The Pass3.G correction shares `SeaplaneCockpitControls::ThrottlePose` between input
and presentation, and projects hand displacement along the authored rail. This
repairs the idle-anchor mismatch:18cm travel exceeds the12cm acquisition radius.
Re-grabbing without moving keeps the retained setting; a9cm pull from full power
gives half throttle. Existing release/hysteresis, clearance and the60cm hard limit
from the reviewed idle anchor remain in place. Native PresentationMath and all nine
editor Journey tests pass; fresh MCP20212 verifies the actual mesh/grip/travel
bindings and all1,079 unchanged Content files. These are source/math/binding
results, not tracked-hand or moving-flight acceptance. See
`docs/audits/2026-09-06-throttle-regrab/README.md`. Detents, Sense re-grab during taxi
and flight, realistic engine/RPM behaviour and full cockpit acceptance remain open.

### 10.5 Tracking/focus safety

- invalid held-controller pose: brief last-valid hold, then safe blend toward neutral/defined trim behavior;
- input focus loss: clear latched buttons, set throttle/control policy, pause or safely hold simulation in single player;
- reconnect requires deliberate re-grab, not an implicit jump to a new pose;
- HMD invalid: pause/fade and resume only after valid pose/calibration confirmation;
- no exit while plane is airborne or dangerously moving unless emergency recovery is explicitly chosen.

### 10.6 Automated tests

The physical gangway requires its separate rendered `SeaplaneVR.Journey.ClientGangway`
campaign. The dedicated populated `L_JourneyGangwayFixture` changes only the copied
PlayerStart; it cannot stand in for the production shore walk. Verify the real mapped
UseLeft release/press, inserted obstruction refusal, all six scene/four native collision
poses, and actual focus-loss stop. Unknown raw Axis1D sources do not prove release;
test setup must send a public release event before the first press. Full STOW, mooring
release/capture and departure/return remain additional required behaviour.

The [clearance audit](audits/2026-09-06-gangway-clearance/README.md) records the saved
underside-only4cm correction. All three step roles use the coherent
`/Game/SeaplaneVR/Island/GangwayClearance_V1` set, while crossarm assets stay in
`NavRuntime_V1`. The walking surface, anchors and matching render/query/vehicle geometry
are preserved. The aircraft, world and occupants remain included in collision checks.
Client3 moves0.475872degrees then faults on native pose comparison; its campaign remains
PARKED3/3. Retained native poses expose quaternion normalization precision in AngularDistance.
The Pass3 repair normalizes rotations only after finite/rigid validation, retaining the
original0.02cm/0.0001rad limits. The same normalization applies to the native client
pose comparisons. GangwayMath now covers the retained scene/Chaos pair, actual float
conversion across91 orientations, opposite quaternion signs, real angular/position
errors on both sides of the unchanged limits, and invalid nonunit/scaled transforms.
Editor build247.60seconds/8actions and native GangwayMath pass. A provenance-only
up-to-date build1.01seconds binds the unchanged binaries to current sources. Fresh Unreal
MCP18424 verifies both complete saved maps and1079 unchanged Content files, with a clear
supported fixture start. Pass3 ClientGangway1 PID36748 passes9.7658seconds/native0/zero
test warnings: actual mapped obstruction refusal/removal,15.1505degree raise of all
six scene/four native poses, real minimization and198 distinct stopped frames. The
mooring remains engaged; full STOW, unmoor, focus restoration and journey stay unverified.
Evidence: `docs/audits/2026-09-06-gangway-pose/README.md`. Do not repeat this passing
partial-raise/focus campaign; use a separate bounded full-STOW/unmoor sub-item.

`SeaplaneVR.Journey.ClientUnmoor` now owns that separate rendered fixture contract:
mapped boarding/calibration, a complete 90-degree raise, all six scene and four native
collision poses, actual clearance, a held raise without retrigger, then a fresh mapped M
press that releases the fixed-world constraint. Held/released M must not recapture it;
the same body generation must publish fresh completed physics with a new acknowledged
neutral-reset epoch. Engine, throttle, flight axes and trim rate stay neutral. This is
the sixth required rendered campaign (36 total identities:27 editor/common,3 legacy
clients,6 campaigns). It does not accept section9.7's compliant mooring, taxi, shore route,
return/capture/exit, physical Sense, graphics or headset performance.

The first Unmoor attempt reached the near-vertical conversion fault: the installed
`FQuat::Rotator` pole branch snaps a pitch near90 to90, and SceneComponent derives its
stored transform from that Euler value. The single-axis hinge now supplies its known
pitch through the public `FRotationConversionCache` and ordinary scene move. The
existing angular, positional, rigid-pose and collision limits remain unchanged.
GangwayMath exercises an actual transient registered hierarchy: the ordinary move at
89.95degrees reproduces the fault, and2,001 corrected moves across89..90..89degrees
pass in both directions. Native collision and unmoor consequences remain the separate
rendered campaign's responsibility.

ClientUnmoor2 now passes11.545367seconds/native0/zero test warnings. Full STOW is
observed while moored, mapped M releases the actual fixture, reset epoch2→3 is
acknowledged, and255 distinct completed frames remain neutral without held/released-key
recapture. Fresh serial MCP9556 verifies the unchanged worlds/all1,079 Content packages;
rendered client20044 exits with unchanged bound inputs. The first failed client9156 is
retained. See `docs/audits/2026-09-06-gangway-unmoor/README.md`. This closes the bounded
full-STOW/fixed-fixture-release scope only; leave populated departure and all broader
journey, compliant mooring, graphics, packaging and PSVR2 gates open.

- every player transition edge and invalid rejection;
- `SeaplaneVR.Journey.ClientTaxi` is a separate rendered populated-fixture contract:
  mapped board/calibrate, full physical STOW, actual unmoor/reset acknowledgement,
  mapped I/Up/Down/Q/E engine/throttle/rudder operation through the berth-to-runway
  turns, completed-pose whole-aircraft collision checks, and an aligned engine-off
  water stop. The native route uses two35m-radius quarter turns and a connecting
  segment; it never writes aircraft transforms, forces, velocities or router values.
  Bound150s native/210s wrapper watchdogs, wet/stable speed<=8m/s, cross-track<=10m,
  final lateral<=2m/heading<=5degrees/speed<0.5m/s and2s neutral idle apply. A pass
  requires actual>=100m travel and native completed samples, not waypoint commands.
  This is the seventh required rendered campaign (37 total identities); the27+3
  automatic inventory remains intact. It does not prove takeoff, return, shore
  traversal, physical Sense, instrument pixels, visual quality or device timing.
- 100 repeated board/exit cycles with simulated tracking offsets, no transform drift above 1 mm/0.05 degrees at reference point;
- equation tests over translated/rotated/banked aircraft and non-zero calibration poses prove `T_WHead = T_WP * T_PEye * inverse(T_TH0) * T_TH`, including controller composition and one—not two—applications of the tracked pose;
- simulated OpenXR reference-space changes rebase `T_TH0` with the section 10.3 equation and preserve world head/controller pose; inject during moored, taxi, banked-airborne, focus-loss, and standing-board→sit→confirm cases;
- tick-prerequisite test proves the seat basis consumes the completed PostPhysics aircraft transform before XR late update; a forced render hitch cannot expose the previous-frame seat pose as a second transform;
- input context count/ownership;
- no double seat-follow activation or duplicate event subscription;
- safe exit sweep chooses correct side/fallback;
- control constraint mapping, sign, clamping, release, tracking-loss blend;
- physical and fallback controls produce identical normalized command for equivalent input;
- state cleanup on crash/reset/focus loss.

### 10.7 PSVR2 tests

- 25 manual entry/exit cycles from both sides and different physical seat heights;
- board while standing then sit/calibrate; start seated and board;
- verify horizon/world does not jump except intentional fade;
- reach and operate all primary controls with both handed configurations;
- release/re-grab controls while taxiing and flying;
- controller disconnect while holding stick/throttle;
- dashboard open/close in cockpit;
- perform explicit `IA_Recenter`, SteamVR recenter/play-area reset where supported, and focus-loss/reacquire while moored, taxiing, and banked/airborne; every case fades/rebases/resumes without horizon jump or stale controls;
- board while standing, sit only after boarding, confirm calibration, and compare with boarding already seated;
- reject exit while airborne; safe exit at mooring;
- no cockpit clipping during normal head movement.

### Exit gate `G10_VR_COCKPIT`

Pass when automated drift is under tolerance, all manual cycles succeed, physical/fallback controls are consistent, tracking/focus loss is safe, seat calibration persists, and no code-driven camera motion occurs.

---

## Phase 11 — complete the graybox end-to-end flight slice

### Outcome

Before final art, audio, or missions, one packaged PSVR2 loop works from beach to flight and back with recovery.

### 11.1 Assemble `L_IntegratedTest`

Include:

- authoritative island collision/gray materials;
- pier/mooring and full aircraft;
- one `AMooringZone`, validated dock anchor, aircraft `UMooringComponent`, and physical/release interaction;
- shared water and simple sky/horizon;
- VR explorer and cockpit;
- engine/air/water simulation;
- simple debug prompts/telemetry;
- fixed test wind/wave profile;
- recovery markers at beach, mooring, open water, and safe altitude.

### 11.2 Required loop

1. spawn on beach at correct floor height;
2. locomote to pier/plane;
3. board and calibrate;
4. quick-start or perform minimal startup;
5. unmoor;
6. taxi through channel/arch;
7. align into wind on open water;
8. accelerate, plane, rotate, take off;
9. climb and fly one full island circuit;
10. descend and land outside;
11. taxi back through entrance;
12. stop, shut down, moor;
13. exit and walk on beach.

### 11.3 Recovery cases

Add `URecoveryWorldSubsystem` support for:

- player enters deep water;
- aircraft inverted or submerged beyond limits;
- aircraft stuck on shore/collision;
- plane abandoned/unreachable;
- crash/high-energy impact;
- out-of-bounds distance/altitude;
- tracking/focus interruption;
- objective/test timeout.

Recovery uses fade, clears forces/velocities/commands, resets simulation state, chooses an explicit spawn, waits for physics stabilization, restores input contexts, and never leaves duplicate actors. Prefer reset-to-mooring and reset-to-safe-air presets.

6 September physics dependency: `ResetRigidStateForRecovery` now performs the managed
body's retirement/recreation at the game-thread boundary, preserves actor/components and
collision/mass settings, clears native forces/velocities and starts a fresh neutral input
generation. It refuses invalid destinations or any still-live constraint, including one
owned by another actor. Completion requires later completed physics and a neutral resume;
the return value alone is not recovery acceptance. `Physics.FlightComponent` passes twelve
resets across 60/90/120 Hz scene steps with queued force/torque, held engine/trim commands,
constraint refusal and retired-callback checks. Evidence: `docs/audits/2026-09-06-recovery-core`.
The manual shore/berth flow is now implemented in `URecoveryWorldSubsystem`, advanced by
the existing explorer's PrePhysics tick. Open the menu and hold Reset for1.5 seconds
(desktop Escape then R; existing gamepad top-button/Touch B candidates are not Sense proof).
The explicit native TargetPoint tagged `seaplane-recovery:shore` stores a standing capsule
centre. Runtime rechecks approved static floor, five sole samples, water depth, body/head
clearance, original berth and live external constraints before and under full fade. Berth
queries use the body's actual object type and response table: its overridden profile is
`Custom`, which is not a registered query profile.

Common seat/input teardown retains the capsule, VROrigin, HMD, aircraft, components and
single dock fixture. Under fade it rebuilds the standing origin from the saved on-foot
basis/current measured floor, clears seat calibration, retires/recreates aircraft physics,
restores its original berth and verifies the actual gangway BOARD pose after physics.
Controls resume only after a fresh completed neutral generation, no pending retirements,
at least three completed samples spanning0.5 simulation seconds, and current clear footing.
Focus/tracking interruption holds recovery under fade until an explicit confirmation;
a failed transaction remains held for a fresh released/held Reset retry.

Rendered `SeaplaneVR.Journey.ClientRecovery` cycle2 passes34.416 seconds with zero warnings:
actual mapped boarding/engine/trim, real shore and berth obstruction/refusal/removal,
an injected displaced/inverted moving aircraft, three returns (body generations2/3/4),
unchanged rig/head pose, neutral thrust/trim, retained mooring, held Reset across contexts
and real own-window minimization before spatial commit. Cycle1's ten Custom-profile
warnings are preserved; its clearance result is superseded. See
`docs/audits/2026-09-06-recovery/README.md` for native reports, screenshots and hashes.

This manual recovery still uses the existing fixed-world berth fixture, not the Phase9.7
compliant mooring. Automatic deep-water/crash/inversion/bounds/time-out detection, the
safe-air preset, actual focus restoration, physical Sense/comfort and complete packaged
journey acceptance remain open. Pass3 repairs the gangway quaternion precision check and
verifies a partial raise/focus stop; recovery to BOARD and that scoped result do not
establish full STOW or departure.

### 11.4 End-to-end automation

Use a non-HMD test driver/autopilot to execute:

- spawn → board state → engine start → taxi waypoint route → takeoff conditions → circuit waypoints → approach/land → taxi → exit state;
- recovery injection at each major state;
- three full loops without world reload;
- each loop consumes one release and one capture event, ends with exactly one live dock constraint, and proves takeoff is rejected while constrained;
- no NaN/ensure/Blueprint error/log-spam threshold breach;
- bounded actor/component/audio/Niagara counts even before final effects;
- save a telemetry summary and final state.

The autopilot validates system integration, not VR comfort or control feel.

### 11.5 PSVR2 acceptance run

- complete one unbroken loop with physical cockpit controls;
- repeat with fallback thumbstick flight controls;
- perform one stall/recovery and one rejected unsafe exit;
- invoke crash recovery and return to a controllable state;
- capture performance along the exact route;
- record discomfort notes, control reach issues, scale issues, collision snags, and any frame drops.

### Exit gate `G11_VERTICAL_SLICE`

Pass only when one packaged build completes the full loop on PSVR2 without desktop intervention, the automated loop/recovery suite passes three times, every required state can recover, and the graybox content stays within the 90 Hz frame budget. This is the first milestone that may be called “playable.”

---

## Phase 12 — rebuild the island art for a coherent VR runtime

### Outcome

The graybox becomes a visually rich, view-independent tropical island and surrounding ocean without regressing scale, collision, gameplay readability, stereo correctness, or frame budget.

### 12.1 Rock and sand master materials

Build reusable functions rather than one monolithic material:

```text
MF_WorldAlignedProjection
MF_LimestoneBeds
MF_FractureMacroVariation
MF_VertexMaskBlend
MF_WetnessWaterline
MF_SandWetDryBlend
MF_DistanceDetailFade
MF_VRMaterialQualitySwitch
M_Island_Limestone
M_Island_SandSeabed
```

Use the current manifest/material spec as source data:

- vertex R: geological/alternate bed blend;
- vertex G: moss/plant hold;
- vertex B: wetness/waterline influence;
- vertex A: sand/sediment accumulation;
- triplanar/world-aligned projection; UV0 remains available for source/material data and validated non-overlapping UV1 is the lightmap channel;
- starting bed period/dip/warp/fracture/roughness/color values from the **current** generated spec, not stale prose;
- scale parameters stored in metres and converted consistently to Unreal world position.

The exported PNG swatches are visual references, not seamless tiling textures. Create or source legal, truly tiling detail maps and verify their texel density.

### 12.2 Lighting and sky

Target the approved high-key tropical direction while respecting VR:

- keep `Allow Static Lighting` enabled and CPU Lightmass as the authoritative release bake unless `G3` explicitly selected and qualified a different path;
- one primary Directional Light, with mobility chosen from the Phase 3 renderer decision;
- baked/static indirect lighting and skylight where possible;
- reflection captures placed for lagoon, arch/cave, and open sea;
- high-quality static sky or low-cost sky atmosphere/cloud solution;
- no full dynamic day/night cycle;
- avoid high-contrast OLED smearing traps while retaining cave depth;
- exposure behavior deterministic; do not let rapid head turns cause distracting adaptation;
- no view-specific grade, object visibility, or material gain.

Validate the cockpit interior remains readable against bright water/sky without a head-locked light.

For every static sector/prop, validate non-overlapping in-range UV1, `LightmapCoordinateIndex = 1`, padding appropriate to the Phase 3 resolution, and approved resolution before baking. Use `BuildScripts/BuildLighting.ps1` for a Production CPU Lightmass bake of every shipped map, save BuiltData, run Map Check, and archive Lighting Only/Lightmap Density captures. The gate requires zero overlapping/wrapping lightmap warnings, zero unbuilt light interactions, no black seams/leaks at sector joins, and no undocumented resolution above 512 (absolute 1024 exception ceiling). Re-bake after any generated mesh, transform, static/stationary light, material-emissive, or level change that invalidates lighting.

Validate dynamic lighting/indirect sampling separately: place the Movable final aircraft/player at the mooring, bright lagoon, arch interior, just outside the cave, takeoff lane, landing approach, and cardinal points/altitudes around the several-kilometre circuit. Record Volumetric Lightmap sample/brick visualization, cockpit/exterior luminance/color, Stationary light/skylight contribution, reflection capture choice, and VLM memory. Fly a deterministic path through every transition and reject black/unlit surfaces, bright voxel jumps, cave-boundary popping, stale capture changes, or a cockpit that becomes unreadable. Repeat after mooring constraint activation because the aircraft remains Movable. If the full circuit VLM volume is too expensive, redesign density/lighting coverage and remeasure; do not hide the problem with a head-locked or camera-dependent light.

### 12.3 Foliage runtime

1. Import only Phase 0-approved source meshes and placements.
2. Use HISM/Foliage/PCG batches; never one Actor per CSV row.
3. Keep exact hero palm/rim transforms where silhouette matters; procedural regrouping is acceptable only if visually approved.
4. Create per-species LODs and cull distances based on role:
   - near cockpit/beach canopy: full mesh/branch silhouettes;
   - mid-distance: simplified canopy;
   - flight distance: cards/impostor/merged clusters;
   - understory: short cull distances and no flight-distance cost.
5. Reduce masked overdraw; prefer compact leaf cards or appropriate geometry.
6. Use low-cost world-space wind, stable in stereo and independent of camera.
7. Disable collision on groundcover/fern/moss/vine; enable simplified trunk collision only where the player/plane can meaningfully contact it.
8. Disable dynamic shadows by distance/species when they no longer contribute.
9. Make foliage quality scalable independently from island geometry.

For authored-normal derivatives, compare effective corner directions in the saved/reopened
Blender source, serialized FBX, native MeshDescription and completed render buffers at every
LOD. A custom-normal flag alone is insufficient. Preserve per-triangle material roles,
geometry, instance poses, palette, bounds and collision; inspect matched Game Views before
accepting a shading change. Source/normal correspondence does not pass the moving LOD,
stereo, overdraw, visual-quality or device-budget contracts. The current saved overlay and
its evidence are named by `scripts/game/canopy_normals.json`; historical import recipes stay
bound to their historical source versions.

### 12.4 Shoreline and props

- repair/replace shore-rock sources and place as instances;
- pier and boarding path receive deliberate player collision, hand interaction surfaces, and plane mooring markers;
- tent/umbrella/landmarks are optimized and collidable only where needed;
- keep the Phase 9 mooring component/constraint and release control mandatory; a rendered/grabbable rope is optional and must never replace it with fragile rope-segment physics;
- verify props cannot trap the player or catch aircraft wings invisibly.

### 12.5 Distant flying world

- ocean surface extends several kilometres with hidden boundary;
- add subtle distant cloud banks/island silhouettes/haze for speed and scale;
- define a soft gameplay boundary large enough for a satisfying circuit;
- warn, then fade/recover outside bounds rather than using an invisible wall;
- no high-detail terrain beyond what the flight loop can reach;
- flight navigation cues remain diegetic/readable without a dense HUD.

### 12.6 Visual validation suite

Create fixed Unreal cameras corresponding to the current canonical validation set plus runtime views:

- beach standing;
- cockpit moored;
- taxi under arch;
- takeoff spray;
- 30 m shoreline pass;
- island circuit altitude;
- landing approach;
- lagoon return.

Automated screenshot comparisons are regression tools, not permission to reintroduce camera hacks. Also perform free-orbit and stereo inspection.

### 12.7 Art-performance budgets

Starting budgets to refine with evidence:

- island sectors: conventional LOD/HLOD; no forced always-LOD0 at flight distance;
- aircraft: ≤ 8 material sections LOD0, target 4–6;
- foliage: HISM/clustered; no tens of thousands of Actors;
- shadow-casting dynamic lights: one major exterior light; cockpit lights non-shadowed unless measured;
- water: a small fixed number of primary draw passes; no default planar-reflection capture;
- Niagara/transparent effects excluded from idle frame;
- visible draw calls and triangles tracked per acceptance view, with no arbitrary pass if frame time fails;
- High-tier VRAM target ≤ 6 GiB after warm-up; Medium target ≤ 4 GiB, adjusted only with documented target-hardware evidence.

### Tests

- generated assets retain Phase 0 build ID and Phase 4 bounds/collision;
- material vertex channels and world scale verified on test meshes;
- no camera-position/elevation parameter changes visual content;
- all foliage placement/source references valid;
- HISM/foliage actor/component counts bounded;
- lightmap/material/shader compile warnings zero;
- production lighting command completes for all shipped maps, BuiltData is current, and unbuilt-light/UV-overlap counts are zero;
- movable aircraft/player VLM and Stationary-light validation passes across mooring, cave/arch, approach, and full circuit with no visible sample discontinuity;
- screenshot baseline comparisons reviewed;
- stereo/LOD/pop/overdraw manual checks in prescribed views;
- performance trace before/after each major art layer.

### Exit gate `G12_RUNTIME_ART`

Pass when the coherent world is approved in free head movement and validation views, no camera-dependent behavior remains, scale/collision/gameplay gates still pass, and the fully dressed worst-case scene remains within the 90 Hz performance budget with documented headroom.

---

## Phase 13 — add spatial audio, VFX, and supported haptics

### Outcome

Physics state has high-quality, continuous, spatial feedback that communicates speed, load, stall, water contact, and environment without camera manipulation.

### 13.1 Audio source gate

No audio assets currently exist. For every recording/library asset, record:

- source and creator;
- license and attribution;
- original file/hash;
- edit/loop processing notes;
- allowed distribution/platforms.

Use clearly labeled temporary sounds during development. Final acceptance requires legally distributable, non-placeholder audio.

### 13.2 Engine/propeller MetaSound

Inputs:

- engine state;
- normalized RPM and RPM derivative;
- throttle;
- estimated engine load/prop advance ratio;
- cockpit/exterior listener state;
- binary crash state and continuous impact severity.

Layers:

- starter/cranking;
- ignition catch;
- idle/low/mid/high RPM loops or granular source;
- propeller blade/air component;
- mechanical vibration/rattle;
- shutdown/overrun;
- optional exhaust character.

Crossfades must be smooth, phase/level controlled, and free of obvious stepping or duplicated loop energy.

### 13.3 Air and cockpit audio

- wind intensity from air-relative speed, not ground speed;
- angle/load/stall buffet layer from AoA/stall margin;
- control-surface/airframe creak only when justified;
- cockpit occlusion/filter and exterior mix transition derived from seated state;
- instrument/switch/stick/throttle mechanical feedback;
- no head-locked stereo loop pretending to be the engine.

### 13.4 Water/environment audio

- float lap at rest;
- taxi wash/wake by water-relative speed and immersion;
- planing hiss/roar;
- hull slap/landing impact by slam energy;
- splash/crash;
- spatial surf at shoreline/arch;
- tropical ambience and cave/arch reverb zones kept subtle;
- ambience voice/culling strategy for performance.

### 13.5 VFX

Niagara/material effects driven by normalized physics parameters:

- propeller low-RPM blades and high-RPM disc/blur;
- exhaust/heat effect only if stereo-safe and inexpensive;
- bow spray from each float;
- wake ribbons/foam from water contacts;
- touchdown splash scaled by energy;
- prop wash on water where valuable;
- stall condensation/buffet dust only if physically/art-direction appropriate;
- crash splash/debris with strict count/lifetime limits.

Effects must use pooled/bounded systems, clean themselves up, and sample the same water height. They must not spawn every render frame without rate limits.

### 13.6 Basic haptics only

Route through `UVRHapticService`:

- cockpit button/detent pulse;
- engine catch/idle texture at restrained amplitude;
- stall buffet pulse driven by stall margin;
- hull slap/landing impact pulse by energy;
- collision/crash pulse with safety clamp.

Use standard OpenXR basic vibration only. No adaptive-trigger, advanced Sense, or headset feedback assumption. Provide global strength/off setting.

### Tests

Automated:

- normalized parameters bounded/finite;
- engine state emits one correct transition event;
- audio voice/component and Niagara counts do not grow over repeated loops/resets;
- effects deactivate on reset/pooling;
- water effects stay within height tolerance;
- haptic requests clamp duration/amplitude and fail safely when unavailable.

Manual PSVR2:

- idle → taxi → planing → takeoff → cruise → stall → landing → shutdown has continuous, distinguishable feedback;
- cockpit/exterior spatialization and occlusion are plausible during head turns;
- no loop clicks, phasing, RPM stepping, detached wake, one-eye effect, or uncomfortable constant rumble;
- dashboard/pause/resume does not duplicate voices/effects;
- full effects view retains 90 Hz.

### Exit gate `G13_FEEDBACK`

Pass when all final assets have documented licenses, audio/VFX continuously track physics without leaks or stepping, basic haptics work on actual Sense controllers, stereo artifacts are absent, and worst-case takeoff/landing effects meet frame budget.

---

## Phase 14 — add onboarding, free flight, objectives, and robust recovery

### Outcome

A first-time player understands locomotion, boarding, engine start, taxi, takeoff, circuit, landing, return, and exit, while an experienced player can choose immediate free flight.

### 14.1 Modes

- **Tutorial**: guided complete loop.
- **Free Flight — Moored**: spawn on beach with plane moored.
- **Free Flight — Airborne**: spawn in a stable trimmed circuit state after seated calibration.
- **Practice presets**: taxi, takeoff run, approach/landing, stall recovery; available from menu after initial onboarding.

All presets use the same production systems and explicit recovery initialization.

### 14.2 Tutorial sequence

Data-drive `DA_TutorialSequence`:

1. calibrate/choose comfort preset;
2. look at/move hands;
3. smooth or teleport to marker;
4. optional jump demonstration only if enabled;
5. approach plane/board;
6. grip/release primary controls;
7. start engine or choose quick start;
8. release mooring;
9. taxi/rudder practice in lagoon;
10. pass safely through entrance;
11. align to wind and apply takeoff power;
12. rotate/climb;
13. follow a wide island circuit;
14. optional gentle bank/trim instruction;
15. approach, flare, land;
16. slow, taxi back, moor;
17. shut down and exit.

Do not force the camera or take control to demonstrate. Use spatial prompts, voice/subtitles, instrument highlights, controller/hand cues, and world-space gates.

### 14.3 Objective design

`UObjectiveWorldSubsystem` tracks explicit events and tolerances:

- enter area;
- perform semantic action;
- hold flight condition for time;
- pass oriented gate in correct direction;
- reach speed/altitude/heading band;
- touchdown/settle safely;
- moor/shutdown/exit.

Objectives subscribe to gameplay events; they do not poll UI animations or raw device keys. Each objective defines retry, skip, timeout, and recovery behavior.

### 14.4 UI

- minimal world-space UI at comfortable distance/size;
- wrist/menu or diegetic panel plus cockpit hints;
- Aim-pose ray and near poke/select;
- clear controller-neutral action wording, with verified PSVR2 glyphs only where useful;
- subtitles/captions for instruction and important sound cues;
- optional instrument tooltips;
- no essential information at screen edges or in a head-locked HUD during bank;
- menu works seated and standing without monitor.

### 14.5 Recovery polish

For every objective/state, test:

- crash;
- inverted/submerged plane;
- missed gate;
- wrong-way gate;
- player exits/tries to exit;
- plane abandoned;
- tracking/focus loss;
- out of bounds;
- menu restart/skip;
- save/load/relaunch.

Recovery explains what happened, uses a comfortable fade, initializes a deterministic valid state, and resumes at the current or previous safe tutorial step.

### Tests

- objective graph/schema validation: no unreachable nodes, missing event, circular no-exit path, or absent recovery;
- automated test driver completes/skips/retries every objective;
- inject each recovery condition at every compatible step;
- three tutorial loops and three free-flight loops without reload/leak;
- save/settings/objective progress version migration;
- first-time PSVR2 usability test with no verbal coaching from developer;
- experienced-player time-to-free-flight check;
- no prompt blocks instruments or requires uncomfortable head pose.

### Exit gate `G14_GAME_LOOP`

Pass when a first-time tester completes the tutorial from launch to exit without external explanation, free-flight presets initialize safely, every sequence can recover, and all objectives/UI remain comfortable and performant in packaged VR.

---

## Phase 15 — comfort, accessibility, settings, and spectator polish

### Outcome

The experience supports different bodies, hands, control preferences, motion tolerance, audio needs, and local spectators without changing physical scale or flight correctness.

### 15.1 Comfort presets

Create data-driven presets, editable afterward:

| Setting | Comfortable | Balanced | Authentic |
|---|---|---|---|
| On-foot locomotion | teleport + snap | smooth + snap | smooth + smooth/choice |
| Snap angle | 30° | 30° | user choice |
| Vignette | stronger | moderate | off by default |
| Jump | off | optional | optional |
| Turbulence | low | medium | full profile |
| Roll response | reduced assist | mild damping | authentic |
| Quick start | offered | offered | optional |
| Stall protection | on/optional | optional | off |

Do not alter HMD FOV. Vignette is an overlay/mask designed for stereo and instrument readability.

### 15.2 Calibration/accessibility settings

- standing/seated mode;
- seat height, fore/aft, lateral micro-offset reset;
- dominant hand and swapped cockpit interactions where feasible;
- smooth move direction (head/hand), speed, turn rate, snap angle;
- teleport and jump enable;
- physical vs virtual controls;
- axis dead zones, sensitivity, inversion only for fallback controls;
- trim behavior;
- haptic strength/off;
- master/engine/environment/voice/UI volume;
- subtitles, text size, contrast mode, color-independent objective cues;
- quick start and assist level;
- recenter and reset available from menu.

Validate bounds so settings cannot move the head outside cockpit geometry or make controls unreachable.

### 15.3 Spectator view

- separate desktop spectator camera or stabilized composition derived from aircraft/player;
- spectator smoothing affects only monitor output, never HMD pose or flight input;
- options for first-person mirror and chase/island view;
- no second expensive full-resolution render by default if it breaks budget;
- clear privacy choice before recording/streaming.

### 15.4 Comfort/user testing protocol

For at least five testers, record:

- VR experience level;
- physical standing/seated setup;
- preset/settings;
- session duration;
- discomfort 0–10 before, after 5/10/20 minutes, and after removal;
- troublesome event: turn, taxi, takeoff, bank, turbulence, stall, landing, UI;
- reach/readability issues;
- whether they completed the loop.

Stop a test on significant discomfort. Use results to change defaults/presets; do not simply average away severe cases.

### Exit gate `G15_COMFORT_ACCESSIBILITY`

Pass when settings persist/version correctly, both handed modes and seated calibrations work, spectator output cannot affect HMD, all UI is usable without color/audio alone, and the comfort test has no unresolved severe issue.

---

## Phase 16 — optimize, build scalability tiers, and remove hitches

### Outcome

The fully dressed integrated route meets native 90 Hz with margin, has an optional 120 Hz/high-end path where feasible, and scales gracefully without changing simulation.

### 16.1 Deterministic performance route

Create `L_PerformanceRoute`/test driver with timed segments:

1. beach facing dense foliage/water;
2. seated cockpit idle;
3. taxi under arch/cave shadow;
4. full-spray takeoff along cliff;
5. low shoreline pass with canopy;
6. island overview at altitude;
7. bank with water horizon and cockpit foreground;
8. landing splash;
9. return through channel;
10. reset and repeat.

Capture cold/first-use launch separately. Then complete one priming loop, verify streaming/PSO activity has settled, reset all timing/compositor counters, and capture three warm circuits plus the designated 60-second holds exactly as section 6.5 defines.

### 16.2 Capture package

For each tier/configuration record:

- matched Shipping plus instrumented Test/Development packaged builds from one commit/cook/config, with equivalence hashes and the section 6.5 ≤3% timing check;
- CPU/GPU/driver and system load;
- UE/SteamVR/PSVR2 versions;
- renderer/RHI/MSAA/VRS;
- refresh rate, SteamVR per-application percentage, explicit Auto-resolution off/on state, Motion Smoothing state, and actual left/right OpenXR recommended/rendered image dimensions;
- Shipping SteamVR frame timing/compositor counters and external capture;
- instrumented-package Unreal Insights trace and GPU profile in each worst segment;
- instrumented-package `stat unit`, `stat gpu`, `stat RHI`, draw calls, triangles, shadow primitives; never require those commands from Shipping;
- VRAM/RAM, streaming pool, audio voices, Niagara count, physics time;
- separate Game/Render/GPU median/p95/p99/max, rolling 1-second p95, compositor application dropped/missed/reprojected counters, and cold-start/hitch results.

### 16.3 Optimization order

Always address the measured dominant cost:

1. shader compilation/streaming hitches and runtime allocation;
2. draw calls/material sections;
3. foliage masked overdraw/shadows/LOD/cull;
4. water translucency/reflection/foam;
5. shadow cascades/distance/resolution;
6. pixel cost/MSAA/render resolution/VRS;
7. aircraft cockpit/material detail;
8. Niagara transparency/count;
9. game/physics thread hot paths and substep count;
10. audio/Blueprint/UI overhead.

Capture before and after each change. Do not lower unrelated quality to hide an unidentified spike.

### 16.4 Scalability tiers

Create `VR_Low`, `VR_Medium`, `VR_High`, optionally `VR_120Hz`:

- simulation timestep, physics coefficients, world scale, collision, and objectives remain identical;
- adjust foliage density/cull/LOD, shadows, water reflection/normal detail, MSAA, effects, cloud/horizon detail, texture pool, and optional VRS;
- never silently change SteamVR global resolution; clearly state recommendations;
- automatic recommendation can use a benchmark but must allow user override;
- changing tier in VR uses a safe menu and warns if restart/shader change is required.

First optimize and pass on the user's recorded target PC. Then select one lower **minimum candidate** and one **recommended candidate** with exact CPU/GPU/RAM/driver, test the same fixed-resolution route on physical machines (or transparently label unavailable evidence), and publish a tier only when it passes its stated resolution/quality. A GPU-only label is insufficient when Game/Render/physics time can bind. Do not extrapolate a minimum specification from a percentage faster/slower card or editor benchmark alone.

### 16.5 Hitch and soak work

- precompile/package shaders; no in-flight shader compilation;
- preload critical cockpit/aircraft/audio/VFX assets before loop;
- pool effects and reusable objects;
- remove Tick from actors/components that can be event-driven or batched;
- eliminate per-substep allocations and log spam;
- verify texture/mesh streaming transitions do not hitch low flight;
- 45-minute soak with repeated reset/circuit/landing;
- monitor UObject/Actor/component counts, allocations, audio voices, Niagara systems, VRAM/RAM.

### Exit gate `G16_PERFORMANCE`

Pass when section 6.5 is met on the user's documented target configuration over the full route, worst segments have margin, the 45-minute soak has no monotonic growth or serious hitch, and Medium/Low tiers recover performance on lower hardware without gameplay divergence. Treat 120 Hz as optional and label it accurately.

---

## Phase 17 — full regression, clean-machine package, and release handoff

### Outcome

A reproducible packaged build and evidence bundle prove the requested experience on PSVR2 PC, with known limitations stated honestly.

### 17.1 Automated release suite

Run from a clean workspace/artifact fetch:

- source/artifact hash and manifest checks;
- C++ build and zero Blueprint compile errors;
- asset validation;
- unit/automation tests for flight, water, input, transitions, objectives, recovery, settings;
- functional collision/traversal tests;
- automated flight/hydrodynamic profiles;
- three integrated autopilot loops;
- screenshot regressions;
- package Development and Shipping;
- run cooked-map suites in the Development package through Gauntlet `UE.TargetAutomation` and archive the Gauntlet report;
- Shipping boot/exit through `UE.BootTest` or the external harness, log scan, manual headset matrix, and authoritative performance capture;
- 45-minute soak.

Archive HTML/JSON reports with build ID.

### 17.2 PSVR2 release matrix

At minimum:

- current stable SteamVR, clean default game binding;
- 90 Hz at 100% per-application SteamVR resolution, Motion Smoothing off;
- 90 Hz Motion Smoothing on only for artifact inspection;
- 120 Hz diagnostic/high-end tier if exposed;
- Development and Shipping packages;
- standing exploration → seated flight and seated-from-start;
- left/right dominant hand;
- physical and fallback cockpit controls;
- full tutorial and free-flight loop;
- controller disconnect/reconnect left and right;
- dashboard focus loss in on-foot/taxi/airborne/menu states;
- headset removal/tracking loss/recenter;
- crash, deep water, inverted, abandoned plane, out of bounds;
- repeated entry/exit and reset;
- cold start after PC reboot.

Record Bluetooth adapter/driver and physical placement because Sense controller stability depends on it.

### 17.3 Clean-machine test

On a Windows user account/machine without Unreal Editor or development files:

1. install/verify Steam, SteamVR, PlayStation VR2 App and hardware only;
2. copy/install packaged build;
3. launch through the intended user flow;
4. complete calibration and a short flight;
5. verify no missing redistributable, asset, binding, config, shader, or local absolute path;
6. uninstall/remove build cleanly.

### 17.4 Final documentation

Deliver:

- installation/launch guide;
- PSVR2/SteamVR troubleshooting checklist;
- controls and comfort/settings guide;
- minimum/recommended/measured hardware statement;
- known limitations, including unsupported PSVR2 PC features;
- source/artifact rebuild guide;
- test report and performance baselines;
- license/attribution list;
- flight/hydrodynamic tuning documentation;
- recovery/debug guide;
- exact build/package command;
- clean Git commit/tag and build ID.

### Final gate `G17_RELEASE`

Pass only when every earlier gate remains passed against the same source/artifact/build IDs, a clean machine runs the Shipping package, the complete PSVR2 loop succeeds, release performance targets pass, all distributed assets are licensed, and known limitations are documented. At that point the project satisfies the requested goal.

---

## 13. Concrete implementation file map

Names may change once to follow project conventions, but the ownership boundaries should not.

### 13.1 C++ production code

| File | Responsibility |
|---|---|
| `Core/SeaplaneVRGameMode.*` | Default modes, deterministic test boot |
| `Core/SeaplaneVRPlayerController.*` | Input-mode/UI ownership, pause/focus coordination |
| `Core/SeaplaneVRGameInstance.*` | Startup/version/settings subsystem initialization |
| `Core/SeaplaneVRLog.h` | Named log categories |
| `SeaplaneVROpenXRDiagnostics.Build.cs` | `PostConfigInit` early module dependencies/registration |
| `XR/VRExplorerCharacter.*` | Persistent capsule/VROrigin/HMD/controllers |
| `XR/VRLocomotionComponent.*` | Smooth, teleport, turn, jump, wading |
| `XR/VRRootReconciliationComponent.*` | Room-scale HMD/capsule reconciliation |
| `XR/VRComfortComponent.*` | Fade, vignette, head proximity |
| `XR/VRDeviceDiagnosticsComponent.*` | Development-only runtime/profile/action diagnostics |
| `XR/SeaplaneOpenXRExtension.*` | Early-module `IOpenXRExtensionPlugin`, valid-handle/function lifetime, POD diagnostics bridge |
| `XR/VRHapticService.*` | Standard vibration abstraction |
| `Interaction/VRInteractable.h` | World/cockpit semantic interface |
| `Interaction/VRInteractionComponent.*` | Focus, grab, use, release, UI ray |
| `Interaction/VRVehicleTransitionComponent.*` | Boarding/seat/exit/calibration transitions |
| `Flight/SeaplaneAircraft.*` | Non-possessed physics/visual assembly and state publication |
| `Flight/SeaplanePhysicsBridge.*` | PrePhysics POD snapshot, custom-substep delegate, PostPhysics output handoff |
| `Flight/SeaplaneFlightModelComponent.*` | Aerodynamic forces/moments |
| `Flight/SeaplaneEngineComponent.*` | Engine/prop state and thrust/torque |
| `Flight/SeaplaneHydrodynamicsComponent.*` | Buoyancy, drag, planing, slam, steering |
| `Flight/FlightInputRouterComponent.*` | Semantic control arbitration |
| `Flight/FlightAssistComponent.*` | Optional assist modes |
| `Flight/MooringComponent.*` | Dock eligibility, compliant constraint, release/reset lifecycle |
| `Flight/AircraftImpactSafetyComponent.*` | Impact severity and binary crash transition |
| `Flight/VRCockpitInteractionComponent.*` | Mechanical cockpit control mapping |
| `Flight/SeaplaneAnimationComponent.*` | Control surfaces, prop, instruments |
| `Flight/SeaplaneAudioComponent.*` | Audio parameter/event bridge |
| `Flight/SeaplaneVFXComponent.*` | Niagara/material parameter bridge |
| `Flight/FlightTypes.h` | Commands, state, telemetry, surface structs |
| `Flight/FlightMath.*` | Pure SI coefficient/transform math |
| `Flight/FlightUnits.h` | Explicit SI ↔ Unreal cm force/torque/inertia conversion |
| `Water/WaterSurfaceProvider.h` | Shared water query interface |
| `Water/WaterWorldSubsystem.*` | Waves/zones/material sync |
| `Water/WaterTypes.h` | Wave and sample structures |
| `World/WindWorldSubsystem.*` | Mean wind/gust/turbulence sampling |
| `Objectives/ObjectiveWorldSubsystem.*` | Tutorial/free-flight objective graph |
| `Recovery/RecoveryWorldSubsystem.*` | Player/plane reset and bounds recovery |
| `Telemetry/FlightTelemetrySubsystem.*` | Development/test recording and summaries |
| `Settings/SeaplaneVRSettingsSave.*` | Versioned user settings/calibration |

### 13.2 Automation code

| Test file/group | Required coverage |
|---|---|
| `FlightMathTests.cpp` | axes, AoA, coefficients, forces, finite grid |
| `FlightModelTests.cpp` | trim/stall/glide/climb/turn/invariance |
| `EngineTests.cpp` | start/stop/spool/thrust/overspeed |
| `PhysicsBridgeTests.cpp` | POD/thread contract, edge sequencing, buffers, catch-up, deterministic replay |
| `MassPropertiesTests.cpp` | write-lock API, COM/principal inertia readback and impulse response before/during/after mooring |
| `HydrodynamicsTests.cpp` | settle/rest/taxi/planing/takeoff/landing |
| `WaterSurfaceTests.cpp` | height/normal/velocity/blend/determinism |
| `InputRouterTests.cpp` | priority, clamping, equivalence, focus clear |
| `VRTransitionTests.cpp` | entry/exit/drift/context/invalid paths |
| `MooringTests.cpp` | eligibility, 100 release/capture cycles, constraint cleanup/energy |
| `ImpactSafetyTests.cpp` | below/at/above thresholds, duplicate callbacks, reset |
| `LocomotionMathTests.cpp` | HMD/capsule reconciliation and teleport rules |
| `ObjectiveGraphTests.cpp` | reachability, recovery, save migration |
| `RecoveryTests.cpp` | every reset source and cleanup |
| `GeneratedAssetTests.cpp` | build ID, bounds, collision, names, LOD/material budgets |
| `EndToEndFlightTests.cpp` | automated complete circuit and repeated loops |

### 13.3 Blueprint/content assets

Use Blueprints for assembly, authoring, UI, and tuning—not hidden core solver logic.

```text
/Game/SeaplaneVR/Core/BP_SeaplaneVRGameMode
/Game/SeaplaneVR/XR/BP_VRExplorerCharacter
/Game/SeaplaneVR/Aircraft/BP_Seaplane
/Game/SeaplaneVR/Environment/BP_IslandAssembly
/Game/SeaplaneVR/Water/BP_OceanSurface
/Game/SeaplaneVR/UI/WBP_VRMainMenu
/Game/SeaplaneVR/UI/WBP_VRCalibration
/Game/SeaplaneVR/UI/WBP_VRDiagnostics
/Game/SeaplaneVR/UI/WBP_TutorialPrompt
/Game/SeaplaneVR/Audio/MS_SeaplaneEngine
/Game/SeaplaneVR/Audio/MS_SeaplaneWater
/Game/SeaplaneVR/VFX/NS_FloatSpray
/Game/SeaplaneVR/VFX/NS_SeaplaneWake
/Game/SeaplaneVR/VFX/NS_LandingSplash
```

Run “Compile All Blueprints”/asset validation in automation and treat any error as failure.

### 13.4 Config and collision channels

Define named channels once in project config. Suggested intent:

| Channel | Type | Key responses |
|---|---|---|
| `VRInteractable` | object/query | hands/interaction traces overlap/block as designed |
| `VRHand` | object | ignores player capsule; queries interactables/controls |
| `TeleportSurface` | proposed trace, not configured | current teleport queries Pawn obstacles then explicitly filters approved `IslandTraversalQuery` surfaces; see locomotion section 5.3 |
| `IslandTraversalQuery` | static profile/object | assigned only to `COLQ_*`; player/teleport/hand queries use the documented response matrix |
| `IslandAircraftSafety` | static profile/object | assigned only to smooth `COLV_*`; blocks `AircraftBody`, ignored by player hand/UI |
| `AircraftBody` | object | blocks world/vehicle-safety collision; ignores water visual |
| `AircraftSafetyTrace` | trace | queries broad cliff/shore volumes for warnings/recovery |
| `CockpitControl` | object | interactable by hands only; does not physically push plane |
| `WaterZone` | query/volume | reports zones; never provides solid collision |

Maintain a response-matrix test. Default-channel edits made casually in Blueprints are prohibited because they make collision failures non-reproducible.

---

## 14. Test catalog and evidence standard

### 14.1 Test hierarchy

Use predictable names so phase suites run independently:

```text
SeaplaneVR.Smoke.*
SeaplaneVR.Assets.*
SeaplaneVR.XR.Math.*
SeaplaneVR.Input.*
SeaplaneVR.Flight.Math.*
SeaplaneVR.Flight.Profiles.*
SeaplaneVR.Water.Math.*
SeaplaneVR.Hydrodynamics.Profiles.*
SeaplaneVR.Transitions.*
SeaplaneVR.Objectives.*
SeaplaneVR.Recovery.*
SeaplaneVR.Integration.*
SeaplaneVR.Performance.*
```

Smoke tests should remain fast. Profile/end-to-end tests must not be mislabeled Smoke.

### 14.2 Standard command-line suites

Exact executable path is workstation-specific and must be supplied explicitly.

```text
UnrealEditor-Cmd.exe SeaplaneVR.uproject -unattended -nop4 -NullRHI \
  -ExecCmds="Automation RunTest SeaplaneVR.Smoke+SeaplaneVR.Flight.Math+SeaplaneVR.Water.Math;Quit" \
  -ReportExportPath=<absolute report path>

UnrealEditor-Cmd.exe SeaplaneVR.uproject L_FlightTest -game -unattended -nop4 \
  -ExecCmds="Automation RunTest SeaplaneVR.Flight.Profiles;Quit" \
  -ReportExportPath=<absolute report path>

RunUAT.bat RunUnreal -project=SeaplaneVR.uproject -platform=Win64 \
  -configuration=Development -build=<absolute packaged Development build> \
  -test=UE.TargetAutomation -runtest=SeaplaneVR.Integration
```

The `SeaplaneVRTests` DeveloperTool module and `SeaplaneVRGauntlet` controller compile only with developer tools/`WITH_DEV_AUTOMATION_TESTS`; all test maps/assets needed by `UE.TargetAutomation` are explicitly cooked. Confirm actual selected-engine command behavior when implementing; wrappers must expose raw output and non-zero failures. Shipping runs use `UE.BootTest` or an external process/log harness plus manual/performance scripts, not missing Development automation symbols.

### 14.3 Log failure policy

The automation wrapper fails on:

- test failure/error;
- crash or non-zero process exit;
- new `Fatal`, `Ensure condition failed`, `Assertion failed`, Blueprint runtime error, access violation, NaN/Inf diagnostic, missing asset, or shader compile failure;
- repeated warnings above an approved allowlist threshold;
- missing report or incomplete test run;
- timeout.

Keep a narrow documented allowlist; never suppress a category to make a gate green.

### 14.4 Headset evidence packet

Each HMD gate packet includes:

- build ID/commit/artifact hashes;
- Windows/GPU/driver/SteamVR/PSVR2 App/firmware/Bluetooth information;
- runtime/profile diagnostic JSON;
- refresh rate, SteamVR resolution, motion-smoothing state;
- tester and comfort settings;
- checklist results;
- short video showing the gate's important interaction;
- SteamVR frame-timing capture where performance is relevant;
- issue IDs for every observed defect.

### 14.5 Simulation evidence packet

Each tuning/profile run includes:

- data-asset hashes/schema versions;
- initial state and wind/wave seed;
- physics settings/substep data;
- time-series telemetry CSV;
- summarized targets/actual/error;
- comparison against previous accepted baseline;
- plot for speed, altitude, attitude/rates, controls, forces, RPM, and relevant water values;
- pass/fail reason.

Never tune only from feel. Never accept only from telemetry; both are required at later gates.

### 14.6 Mandatory manual matrix by system

| System | Desktop | Editor VR Preview | Packaged PSVR2 | Human comfort |
|---|:---:|:---:|:---:|:---:|
| Pure flight/water math | required | optional | regression | feel only |
| Import/scale/collision | required | required | required | scale check |
| Controller profiles/bindings | no | preliminary | required | reach/use |
| Locomotion/boarding | automation support | required | required | required |
| Flight handling | required | preliminary | required | required |
| Water visual/physics | required | required | required | required |
| Audio/VFX/haptics | partial | required | required | required |
| Performance | diagnostic | diagnostic | authoritative | comfort correlation |
| Release | no | no | authoritative | complete loop |

---

## 15. Work packages, dependencies, and safe parallelism

The numbered phase order is the critical path. Work packages below let an agent or team parallelize without violating gates.

| Package | Work | Depends on | Unlocks |
|---|---|---|---|
| WP-001 | Current-state hashes/provenance records | none | WP-002, WP-010 |
| WP-002 | Single-world base island decision | WP-001 | WP-003 |
| WP-003 | Runtime export + manifest + foliage/props | WP-002 | WP-020 |
| WP-004 | Artifact/LFS/reproducibility strategy | WP-001 | release pipeline |
| WP-010 | UE 5.8.2-candidate project/build/packaged-test shell + rollback record | none | WP-011, WP-020 |
| WP-011 | PSVR2 baseline and diagnostics | WP-010 | WP-012, WP-030 |
| WP-012 | Real interaction-profile bindings | WP-011 | WP-030, WP-060 |
| WP-013 | Renderer A/B evidence | WP-003, WP-011 | WP-020, art optimization |
| WP-020 | UE island importer/map assembly | WP-003, WP-010, WP-013 | WP-021, WP-030 |
| WP-021 | Traversal and vehicle collision suite | WP-020 | WP-030, WP-070 |
| WP-030 | Persistent VR explorer/locomotion | WP-012, WP-021 | WP-060 |
| WP-040 | Gameplay aircraft/cockpit/LODs | WP-001, WP-010 | WP-050, WP-060 |
| WP-041 | Aircraft license resolution | WP-001 | release |
| WP-042 | Frozen aircraft engineering specification/mass/float data | WP-040 dimensions/markers | WP-050, WP-052 |
| WP-050 | Physics snapshot bridge, unit layer, air-only solver and profiles | WP-010, WP-042 | WP-052, WP-060 |
| WP-051 | Shared visual/physical water | WP-013, WP-020 | WP-052 |
| WP-052 | Hydrodynamics/taxi/takeoff/landing + impact safety + mooring | WP-042, WP-050, WP-051 | WP-070 |
| WP-060 | Boarding/seated/cockpit controls | WP-030, WP-040, WP-050 | WP-070 |
| WP-070 | Graybox end-to-end slice/recovery | WP-021, WP-052, WP-060 | final production |
| WP-080 | Runtime materials/lighting | WP-013, WP-020 | WP-090 |
| WP-081 | Foliage/props/distant world | WP-003, WP-013, WP-020 | WP-090 |
| WP-082 | Audio asset/licensing and MetaSounds | WP-041 can run independently | WP-090 |
| WP-083 | VFX/haptics | WP-051, WP-052, WP-012 | WP-090 |
| WP-090 | Tutorial/free flight/UI/settings | WP-070 | WP-100 |
| WP-100 | Full art/feedback integration | WP-080–WP-090 | WP-110 |
| WP-110 | Optimization/scalability/soak | WP-100 | WP-120 |
| WP-120 | Clean-machine release QA | all | release |

Safe early parallel tracks after the initial audit:

- Unreal project/headset qualification;
- canonical island export tooling;
- aircraft provenance and gameplay-asset preparation;
- legal audio sourcing.

Do not parallel-tune hydrodynamics before the shared water provider, or cockpit input before control pivots and normalized input semantics.

---

## 16. Risk register and stop conditions

| Risk | Trigger/evidence | Mitigation | Stop condition |
|---|---|---|---|
| PSVR2 has no standardized OpenXR interaction profile | diagnostics reports unexpected/emulated path or missing actions | query hardware, complete observed profile bindings, keep semantic actions | baseline template cannot obtain stable poses/actions/basic vibration |
| UE 5.8.2 hotfix regresses PSVR2/OpenXR | untouched packaged template fails only on candidate | test before content; recreate empty project on recorded passing 5.7.x rollback | neither candidate nor tested rollback passes baseline |
| Bluetooth controller instability | pose/action dropout or reconnect failures | follow Sony placement/driver guidance, record adapter, test clean RF conditions | input loss remains frequent enough to make flight unsafe/unplayable |
| Existing Unreal export is stale | bounds/count/build IDs disagree | Phase 0 authoritative rebuild and hashes | no single physical island can be approved |
| Camera-specific Blender art fails in free VR | visual changes with view/variant seams | single-world runtime export, view-independent materials | acceptable art requires per-camera geometry/material swaps |
| UE importer API/script is invalid | import errors, wrong scale, unsaved arbitrary level | rewrite/idempotent validation in the exact engine selected at G2 | current artifacts cannot import without data loss/corruption |
| Forward path lacks desired visual feature | water/reflection/lighting gap | design within supported feature set; measured Deferred spike | only experimental Deferred meets minimum visuals but misses performance/stability |
| Nanite guidance conflicts with Forward | Nanite disabled/unavailable | traditional LOD/HLOD; lock renderer early | content cannot be optimized conventionally within frame budget |
| Aircraft license unknown | no source/license record | resolve or replace before release | distribution rights remain unresolved at release gate |
| Aircraft topology/cockpit inadequate | holes, bad pivots, too many sections, no interior | non-destructive derivative/retopology/modeling | no suitable cockpit/game asset can be created or acquired |
| Physical controls are ergonomically poor | reach problems, tracking spikes, hand conflict | calibration, generous volumes, fallback controls, user tests | primary controls cannot be safely used across target users |
| Seated basis jitters/double-composes tracking | horizon judder, one-frame lag, head pose applied twice | no attachment; exact PostPhysics transform equations/tick prerequisites/late-update tests | banked-flight seat-follow cannot remain stable without camera override |
| Motion sickness | severe tester discomfort during taxi/bank/turbulence | comfort presets, no camera effects, reduce default turbulence/roll, vignette | severe unresolved discomfort in normal loop |
| Water render and physics diverge | float intersection/hover beyond tolerance | one provider/time/wave set, probe visualization | shared mathematical representation cannot meet tolerance/performance |
| Point buoyancy jitters or gains energy | rest oscillation/drift, force spikes | volume/probe redistribution, damping curves, substeps, bounds | 10-minute rest and frame-invariance tests cannot pass |
| Island is too small for satisfying flight | circuit completes in seconds | several-km ocean/horizon/boundary, plausible speed, wide circuit | acceptable loop requires unrealistically slow aircraft |
| Complex collision snags player/plane | sector seam catches/sweep failures | dual collision layers and automated sweeps | safe taxi/boarding route cannot be authored |
| Foliage/water overdraw misses 90 Hz | GPU profiles dominated by masked/translucent passes | HISM/LOD/cull, material simplification, tiering | fully dressed required view cannot meet native 90 Hz on target hardware |
| Physics substeps exceed CPU budget | Game/physics thread spikes in worst conditions | optimize math/query batching, adjust validated substep configuration | fidelity/stability and 90 Hz cannot coexist on target CPU |
| Solver crosses thread boundary unsafely | callback touches UObject/subsystem or input edge repeats/drops | POD snapshots, fixed queues, double-buffer output, guards/replay tests | thread/data contract cannot be proven under stress |
| Static-lighting pipeline is not reproducible | overlap warnings, stale BuiltData, unbuilt interactions, commandlet drift | CPU Lightmass release bake, UV1 validation, explicit build wrapper/archive | shipped maps cannot produce a clean repeatable bake |
| Mooring leaks constraints/adds energy | duplicate dock constraint/event, release velocity spike | bounded capture, compliant tether, 100-cycle and soak tests | end-to-end return loop cannot repeatedly release/capture safely |
| Runtime artifacts unavailable to clean clone | ignored local binary is sole copy | LFS/versioned artifact bundle + hashes | clean Windows agent cannot reproduce/import source |
| Audio assets unavailable/unlicensed | final build uses placeholders/no license | source/record legal audio early | final feedback quality or distribution legality fails |
| Unreal unavailable in current environment | only Blender/Mac checks possible | execute Unreal/headset gates on Windows PSVR2 PC | never claim Unreal/PSVR2 gate from this workspace alone |
| “Realistic” lacks trustworthy historical data | contradictory/fictional aircraft specs | tune to documented plausible performance bands; label clearly | team insists on historical claims without sources |

When a stop condition is reached, record the evidence and ask for the missing asset/hardware/decision. Do not continue downstream and bury the blocker.

---

## 17. Official technical references

These links support platform/engine constraints. Re-check them when implementation begins because runtime and engine documentation can change.

### PlayStation/Sony

- [Prepare PSVR2 for PC: hardware, adapter, DisplayPort, USB, SteamVR and app requirements](https://www.playstation.com/en-au/support/hardware/pc-prepare-ps-vr2/)
- [Official PlayStation VR2 App on Steam](https://store.steampowered.com/app/2580190/PlayStationVR2_App/)
- [PSVR2 support and PC feature differences](https://www.playstation.com/en-us/support/hardware/psvr2/)
- [Explicit PS5 versus PC feature comparison](https://www.playstation.com/en-us/support/hardware/ps-vr2-console-pc-difference/)
- [PSVR2 technical specifications: per-eye panel, field of view, 90/120 Hz](https://www.playstation.com/en-au/ps-vr2/ps-vr2-tech-specs/)
- [PSVR2 PC troubleshooting](https://www.playstation.com/en-gb/support/hardware/pc-ps-vr2-troubleshoot/)
- [Sony Bluetooth adapter guidance](https://www.playstation.com/en-th/support/hardware/pc-ps-vr2-bluetooth/)

### Unreal Engine/Epic

- [Unreal Engine 5.8 release](https://www.unrealengine.com/news/unreal-engine-5-8-is-now-available)
- [Unreal Engine 5.8.2 hotfix announcement](https://forums.unrealengine.com/t/5-8-2-hotfix-released/2746335)
- [UE 5.8 release notes/OpenXR SDK notes](https://dev.epicgames.com/documentation/unreal-engine/unreal-engine-5-8-release-notes)
- [OpenXR prerequisites and plugin/runtime setup](https://dev.epicgames.com/documentation/en-us/unreal-engine/openxr-prerequisites-in-unreal-engine)
- [Developing for SteamVR through OpenXR](https://dev.epicgames.com/documentation/unreal-engine/developing-for-steamvr-in-unreal-engine)
- [VR Template](https://dev.epicgames.com/documentation/unreal-engine/vr-template-in-unreal-engine)
- [OpenXR input and interaction-profile binding guidance](https://dev.epicgames.com/documentation/unreal-engine/openxr-input-in-unreal-engine)
- [`IOpenXRExtensionPlugin` lifecycle and modular-feature registration API](https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Plugins/OpenXRHMD/IOpenXRExtensionPlugin)
- [XR best practices](https://dev.epicgames.com/documentation/en-us/unreal-engine/xr-best-practices-in-unreal-engine)
- [Forward Shading renderer and MSAA tradeoffs](https://dev.epicgames.com/documentation/en-us/unreal-engine/forward-shading-renderer-in-unreal-engine)
- [Desktop/Desktop XR rendering feature matrix](https://dev.epicgames.com/documentation/unreal-engine/supported-features-by-rendering-path-for-desktop-with-unreal-engine)
- [Experimental Nanite and Lumen for XR](https://dev.epicgames.com/documentation/unreal-engine/nanite-and-lumen-for-xr-in-unreal-engine)
- [XR performance features](https://dev.epicgames.com/documentation/en-us/unreal-engine/xr-performance-features-in-unreal-engine)
- [VR performance testing](https://dev.epicgames.com/documentation/unreal-engine/vr-performance-testing-in-unreal-engine)
- [Unreal Insights](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-insights-in-unreal-engine)
- [Physics substepping](https://dev.epicgames.com/documentation/en-us/unreal-engine/physics-sub-stepping-in-unreal-engine)
- [`FBodyInstance::AddCustomPhysics` API reference](https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Runtime/Engine/FBodyInstance/AddCustomPhysics) — installed UE 5.8.2 source audit rejects this as the required integration-substep hook.
- [`FChaosEngineInterface` mass/COM/inertia/conditioning operations](https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Runtime/PhysicsCore/FChaosEngineInterface)
- [`FBodyInstance::GetBodyInertiaTensor` and body API](https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Runtime/Engine/FBodyInstance)
- [Physics Constraint Component guide](https://dev.epicgames.com/documentation/en-us/unreal-engine/physics-constraint-component-user-guide-in-unreal-engine)
- [`SetAsyncPhysicsTickEnabled` synchronization warning](https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/Engine/UActorComponent/SetAsyncPhysicsTickEnabled)
- [Understanding lightmaps, unique UVs, coordinate index, and validation](https://dev.epicgames.com/documentation/en-us/unreal-engine/understanding-lightmapping-in-unreal-engine)
- [CPU Lightmass](https://dev.epicgames.com/documentation/en-us/unreal-engine/cpu-lightmass-global-illumination-in-unreal-engine)
- [GPU Lightmass Beta status](https://dev.epicgames.com/documentation/unreal-engine/API/PluginIndex/GPULightmass)
- [Automation Test Framework](https://dev.epicgames.com/documentation/en-us/unreal-engine/automation-test-framework-in-unreal-engine)
- [Run automation tests from the command line](https://dev.epicgames.com/documentation/unreal-engine/run-automation-tests-in-unreal-engine)
- [Run packaged automation with Gauntlet `UE.TargetAutomation`](https://dev.epicgames.com/documentation/unreal-engine/running-gauntlet-tests-in-unreal-engine)

### OpenXR/Khronos and SteamVR

- [OpenXR 1.1 specification](https://registry.khronos.org/OpenXR/specs/1.1-khr/pdf/xrspec.pdf)
- [Current OpenXR registry](https://registry.khronos.org/OpenXR/)
- [SteamVR official announcements/stable runtime channel](https://steamcommunity.com/app/250820/announcements/)

### Repository-local source references

- `HANDOFF.md` — current Blender art state and known camera/render traps;
- `scripts/39_rebuild.sh` — canonical art rebuild, currently not a runtime export;
- `scripts/10_unreal_export.py` — current sector/collision exporter;
- `exports/import_island_unreal.py` — unvalidated legacy Unreal import starting point;
- `exports/manifest.json` — stale runtime export manifest, not source of current world truth;
- `exports/textures/material_spec.json` — runtime material starting parameters;
- `blender/export/meta_final.json` — current final base-geometry dimensions/counts;
- `scripts/18_seaplane_asset.py` and `assets/Seaplane_S21.blend` — current visual aircraft source;
- `reports/UNREAL_IMPORT_GUIDE.md` — useful conventions mixed with stale dimensions/renderer guidance;
- `reports/QUALITY_REPORT.md` — quality report for the older export; regenerate in Phase 0.
