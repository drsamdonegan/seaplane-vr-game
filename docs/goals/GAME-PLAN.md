# The cove, flown — master plan for the PSVR2 seaplane game

<!-- NEW-ISLAND-PLAN-ENTRY -->
**NI-D15, 24 September:** the user requests environment art on BOTH islands and no
further flight testing. Match the reference landscapes and bring the larger island's
water, cliffs and planting up to the smaller island's quality. This takes precedence
over the historical route and home-preservation work orders below.

**New island AAA goal — 2026-09-13:** The user accepts the new island and floating barrel
jetty as intact. [NEW-ISLAND-AAA-GOAL](NEW-ISLAND-AAA-GOAL.md) now owns the goal and ordered
art progression: make the existing second island and lagoon a AAA game-quality environment
mirroring all seven supplied references as closely as possible. References are NOT TO SCALE.
The top NEW-ISLAND block in GAME-STATE is the live queue; resume with
[NEW-ISLAND-PROMPT](NEW-ISLAND-PROMPT.md). Preserve home, controls, flight/taxi usability and
the working jetty. Former construction checks remain honest evidence/regression context,
not a prerequisite loop before art. Final visual, performance and delivery outcomes remain
open under the new goal. Historical home-cliff priorities below do not replace this scope.
<!-- /NEW-ISLAND-PLAN-ENTRY -->

**Repository consolidation — 2026-09-10:** This file is now authoritative in `seaplane-vr-game/docs/goals`. The user authorized retirement of the sibling Unity repository. Its original Git history, files and unsaved planning state are preserved in the verified retirement ZIP. Old cross-repository paths and `G/` references below are historical; `G/` means this main repository. Continue with Blender MCP / Unreal MCP and `scripts/game`.


**Current visual priority — 2026-09-08:** The user expects little time among the trees. Keep the grove reasonable as background and direct art work to AAA beach and lagoon cliffs, judged from walking, pier and aircraft views. Further forest planting and close-grove/fade work are deferred; performance and the full Unreal/PSVR2 goal remain open.

**Beach gravel transitions saved — 2026-09-08:** [audit](../../../seaplane-vr-game/docs/audits/2026-09-08-beach-detail/README.md). Blender MCP reviews a measured 3 m coastal gravel source; Unreal MCP blends it around fifteen existing shore rocks. One beach material binding and five new assets are saved, source/native cycle 1/3. Five matched views improve close ground detail; three fresh views confirm persistence. Fresh editor 44988 verifies 344 actors, 1,295 package hashes, clean assets and all foliage policies. All 1,289 previous non-map packages and six unrelated edits remain unchanged. Added base-pass cost is 0.159–0.161 ms with no extra draw calls; this is a desktop measurement, not headset acceptance. The wider beach, cliff repetition/joins, water and aircraft still need substantial work. Next: inspect the main cliff material projection and source scale; both rock colour channels currently use the same generated limestone image, and both normal channels use the same normal. Use that evidence to define a backing-material correction, preserving routes and existing geometry while retaining all parked cladding/scan/heightfield caps. Do not repeat the completed beach comparisons or return to forest detailing.


**Low shrubs and ferns saved — 2026-09-08:** [audit](../../../seaplane-vr-game/docs/audits/2026-09-08-understory/README.md). Blender MCP prepares four shrub and four fern variants; Unreal MCP saves 24 shrubs and 56 ferns in eight groups across five patches. Source cycle 1/3, native cycle 1/3. Six matched views show improved close vegetation; two obstructed distant grove views are excluded. All 16 native mesh levels pass position/topology/UV/normal correspondence, both materials compile, and fresh editor 41964 verifies 344 actors and 1,290 packages clean. All 1,270 previous non-map packages, routes, tree/grass policies and six unrelated edits remain intact. Map SHA256: `493c1bd078e49e2cb244efc5d85371bdac55561f3193d1d8c5b36b38135764dc`. Twelve 240-frame visibility controls measure added grove GPU cost of 0.015/0.144/0.204 ms; shore +0.008/+0.226/-0.112 ms. Whole-scene GPU time is 18.803–18.863 ms in the grove and 8.326–8.610 ms at the shore on RTX 3070/D3D11 SM5/mono; native 90 Hz and stereo remain open. Original sources remain intact; both editors exit normally, last 09/08/26 14:26:20 Sydney. 233 payloads totaling 142,841,918 bytes are archived and hash-verified. Whole environment remains below AAA: broader forest, limestone, ground transitions, water motion and aircraft/cockpit still need work. Current combined package and full PSVR2 journey remain open. Next: improve the rock-to-sand ground transitions around the three shrub patches with a bounded native material/contact study. Inspect current surface bindings and root/contact views first; preserve existing plants, terrain, collision and walking/boarding routes. Then review moving plant readability and fade before wider planting. Keep understory source/native cycles at 1/3, floor cycles at 2/3 and all prior canopy/cliff caps; do not repeat passing import, timing or fresh checks unchanged.


**Forest floor and root contacts saved — 2026-09-08:** [audit](../../../seaplane-vr-game/docs/audits/2026-09-08-forest-floor/README.md). Blender MCP identifies the grove's untreated RearRidge surface, previews a 2.3m scanned leaf-litter tile, and blends the existing crown's pale ground skirt below local12cm. Unreal MCP prepares six assets and changes only four terrain material slots plus the existing64-crown trunk slot. Source2/3, native2/3; first native preview is too pale because the16-bit sRGB PNG is imported as RGBA16 linear. Explicit8-bit sRGB conversion preserves decoded source colour within max0.002517/mean0.000328; second native preview improves detail and root contacts across eight held views. Two preparation API failures are retained and corrected before scene mutation. Twelve240-frame material A/B captures give added close-grove GPU medians0.1725/0.2959/0.14085ms; plateau +0.26525/-0.08090/+0.07830ms. Whole candidate17.344–17.488ms grove,8.182–8.465ms plateau, RTX3070/D3D11SM5/mono; no native90/stereo claim. Saved map a60cdfbe50a5a20456764d0e1a635f068260d0aac8f80992ee48c90faecd7d4a,336actors/1271packages; all1264previous non-map bytes, geometry/collision/routes, tree poses/LODs/foliage shading and six unrelated edits remain intact. Fresh25876 verifies the saved world, materials, texture settings and all bytes clean. Checkpoint committed in G as 5c47d505; 229 archived payloads are hash-verified, and the final editor exits normally at 13:34:17 Sydney. Original terrain/crown sources unchanged. Coarse forest, limestone joins, undergrowth, lighting/water motion, aircraft/cockpit and AAA/current combined package/fullPSVR2journey remain open. Next independent environment item: varied low understory and natural ground transitions in the shore-to-pier/rim views, using a reviewed licensed small shrub/ground plant source before native placement; preserve routes and measure added cost. Prior canopy and cliff caps remain closed; no unchanged floor retune, fourth canopy render, broad crown rollout or repeated passing audit.


**Distant canopy trial closed — 2026-09-08:** [audit](../../../seaplane-vr-game/docs/audits/2026-09-08-crown-far/README.md). Blender source cycle 2/3 rejects five intersecting projection cards (848 triangles). Unreal native cycle 3/3 uses the installed hemisphere baker on copied materials/mesh, preserving exact render buffers for four near levels and appending an eight-triangle far level. Three matched distant baselines and eight candidate views expose pale/washed-out crowns at 250/500m and overhead; reject without cost/motion acceptance. The output-path repair and retained empty LOD sections are recorded. MCP restores the saved grove/scale0.2 and all 336 observations; nine generated assets are byte-archived, checked for external referencers and removed. All 1,265 production packages, renderer configuration, six unrelated edits and 136 installed plugin files remain unchanged. No fourth native canopy trial or cap reset. Next independent environment item: forest-floor material scale/variation and trunk contacts on the existing terrain; inspect bindings and Blender UV/geometry, preserve roots/collision/routes, then a bounded material/ground-cover study with player/wide review and cost only if visually improved. Broader forest replacement, cliffs, AAA, current combined packaging and complete PSVR2 journey remain open.

*Revised 2026-09-08: environment source/native audit; preserves the user's style/scale and shore-to-flight clarification.
Audit: [execution audit](../../../seaplane-vr-game/docs/audits/2026-09-05-execution-audit.md).
This file owns the product outcome, eleven tracks, gates, pass exits and stop condition.*

Current user priority (2026-09-07): finish the AAA environment before remaining gameplay implementation. [EF1](../../../seaplane-vr-game/docs/audits/2026-09-07-environment-finish/README.md) saves improved water/shore colour and plateau ground; [EF3](../../../seaplane-vr-game/docs/audits/2026-09-07-scanned-cliffs/README.md) adds scanned lagoon rock detail. [EF4](../../../seaplane-vr-game/docs/audits/2026-09-07-coastal-vegetation/README.md) adds coastal trees; [EF5](../../../seaplane-vr-game/docs/audits/2026-09-07-beach-surface/README.md) and [EF6](../../../seaplane-vr-game/docs/audits/2026-09-07-pier-finish/README.md) improve beach and pier surfaces. [EF7](../../../seaplane-vr-game/docs/audits/2026-09-07-lagoon-reshape/README.md) steepens the lagoon walls with matching terrain/collision and vegetation migration. [EF8](../../../seaplane-vr-game/docs/audits/2026-09-07-daylight/README.md) saves a global daylight direction that illuminates the lagoon wall. [EF9](../../../seaplane-vr-game/docs/audits/2026-09-07-canopy-coverage/README.md) makes the forest canopy fuller through varied tree scale. The visual gate remains open. Natural limestone variation, dense varied canopy, finished shore/pier/aircraft, moving stereo review and native 90 Hz are still required. The seven photos remain style/rough-shape references with flexible island scale. Runbook/State own the exact next work. The [EF10 pine pilot](../../../seaplane-vr-game/docs/audits/2026-09-07-pine-derivative/README.md) is PARKED after three visual cycles: its atlas fault was corrected, but branch artifacts remain, so the accepted EF9 canopy was restored. This does not advance the vegetation visual gate.

The [current environment review](../../../seaplane-vr-game/docs/audits/2026-09-07-environment-status.md) includes saved pier construction, red paint, aircraft fittings and [Shore continuity audit](../../../seaplane-vr-game/docs/audits/2026-09-08-shore-continuity/README.md). The preceding shore checkpoint had 335 actors / 1,251 packages; the latest canopy checkpoint above is current. Four shared sand bindings remove the angular lagoon colour border without changing water, geometry or gameplay. Forest, cliff joins, water motion/shore contact and aircraft silhouette/cockpit remain below the visual target. These partial improvements do not pass the AAA gate. Moving stereo, native 90 Hz and a current combined PSVR2 journey are still required. Runbook/State own exact next actions and caps. The [shore cost audit](../../../seaplane-vr-game/docs/audits/2026-09-08-shore-cost/README.md) keeps the corrected shore and identifies boarding shadows as a larger cost. These desktop measurements and sparse camera images leave all headset and AAA gates open.

[EF11](../../../seaplane-vr-game/docs/audits/2026-09-07-shore-rocks/README.md) saves and fresh-verifies fifteen scanned shoreline rocks through Blender/Unreal MCP. [EF12](../../../seaplane-vr-game/docs/audits/2026-09-07-groundcover/README.md) now saves581grass clumps in five groups, adding fine close-range detail. One visual cycle per item was accepted as a partial improvement; grass fresh persistence now passes, while distance readability and moving/stereo appearance remain pending. The broader cliff/canopy/pier/aircraft quality gaps and full visual gate remain open; Runbook/State retain exact next actions.

| authority | owns |
|---|---|
| GAME-PLAN.md | product outcome, eleven tracks, gates, pass exits, stop condition |
| GAME-RUNBOOK.md | exact execution order, commands, verification, cycle caps, fallbacks |
| GAME-STATE.md | live queue, ownership, best-known-good evidence, parked work, blockers |
| ../../../seaplane-vr-game/docs/PSVR2_UNREAL_IMPLEMENTATION_PLAN.md | runtime physics, water, XR, input, packaging and test contracts; its phase order is superseded by GAME-RUNBOOK |

The look bible and old ideal-frame gauges are supporting art evidence. The
[2026-09-05 style brief](../../../seaplane-vr-game/docs/reference/style-2026-09-05/README.md)
records the seven user references and the current visual review rubric.
NEXT-SESSION-PROMPT.md mirrors the runbook's continuation prompt.

---

## 0. The goal, stated so it can be graded

A person puts on PSVR2 connected to this PC, launches a current packaged build, and:

1. Starts on the lagoon beach/pier, looks around a convincing high-quality limestone island,
   and moves to the red seaplane using VR locomotion.
2. Boards through a clear, reachable entry, calibrates a comfortable seated view, and uses
   Sense controllers to operate the stick, throttle, rudder, pitch trim and engine controls.
3. Unmoors, taxis and takes off along a proved lagoon/departure corridor, flies clear of the
   island, completes a circuit, lands, returns, moors and exits. Flight and water behaviour
   follow the runtime spec; desktop/gamepad tests remain useful development paths.
4. Sees pale irregular limestone, a varied green canopy, clear turquoise shallows/deep blue
   water, a detailed shore/jetty/camp and a finished red aircraft/cockpit throughout that route.
5. Meets the runtime spec's native 90 Hz acceptance on the target PC/PSVR2 configuration,
   including actual eye dimensions, compositor timing and the complete worst-case route.

**The seven supplied photographs are STYLE and rough-shape references, not measurements.**
Prioritize graphic quality, presence, lighting/material coherence and a flyable/boardable
layout. Island perimeter, size, cliff height, lagoon proportions and exit may change.
Do not require the same camera composition, time-of-day pixels, an exact silhouette, or metres
inferred from an image. Aircraft scale, collision, hand reach and seat calibration remain
physically consistent at 100 uu/metre.

High visual quality requires the seven-row style review at beach, pier, cockpit, taxi,
departure, exterior and aerial views, plus moving stereo and user visual approval.
Numerical colour/texture diagnostics support this judgement; a similarity percentage cannot
certify an AAA-quality game.

**Latest visual audit, 8 September:** The scene remains below AAA. The [shadow policy](../../../seaplane-vr-game/docs/audits/2026-09-08-shadow-policy/README.md) preserves close/wide shadows while reducing boarding editor GPU time by about 23%. All335 actors/1251 native Content packages remain unchanged; one config line persists after restart. This creates room for better art but does not repair repetitive limestone, coarse forest or simplified aircraft/cockpit. Runbook/State now prioritize coherent limestone source art and then forest, with previous failed caps preserved. Moving stereo, native90 and both mandatory product milestones remain open.

**Two mandatory product milestones:** (a) a current packaged shore-to-flight-and-return
journey completed on PSVR2; (b) the same playable scene at the approved visual target and
device performance. Neither is met by the current Pass 0 tag.

**Out of scope for v1:** missions, multiplayer, a weather/day cycle, other aircraft, exploration
beyond the beach/boarding route, accumulating damage, and other target platforms.
**Engine scope, confirmed by the user 2026-09-05:** Unreal is the only playable runtime.
Blender may create assets as needed; the accepted Blender world bundle remains the source.
Unity is historical tooling, with no playable build or runtime dependency required.
Use Blender MCP and Unreal MCP for asset/scene changes, preserving reproducible source scripts
and explicit saves. The runbook defines execution and verification.

---

## 1. Where we are

As of 2026-09-07, this is an incomplete Unreal development build. The latest
Development archive predates the berth diagnostic revision; neither mandatory product milestone is accepted.
The full PSVR2 journey and the user's AAA visual target remain open. Pass 3 is
closing inherited gaps; its number is not a completion percentage. GAME-STATE
owns the live queue and all attempt caps.

| Capability | Evidence now available | Still required |
|---|---|---|
| Island and lagoon | Populated limestone island, water, shore, dock, canopy and red aircraft; saved normals/palette/culling/wood improvements | Convincing water/shallows and ocean continuity, natural cliffs/ground/canopy, finished dock/aircraft, moving stereo and user visual approval |
| Shore and boarding | Mapped desktop boarding/calibration, teleport and manual recovery; actual gangway stow/fixed-fixture unmoor; saved dock-relative approach/exits with actual floor/body/head queries; separate native compliant-tether mechanics | Connect the compliant zone, acknowledged capture/release, fade and recovery; complete shore/return/exit with physical Sense |
| Cockpit | Six instruments follow solved motion including shaft RPM startup/coast; trim and throttle acquisition corrections; physics-derived propeller interlocks | Moving rendered/stereo legibility, tracked grip/release and finished cockpit |
| Production-model flight | Saved mass/COM/inertia, stateful powerplant, closed hull buoyancy and v5 keel pressure; historical rendered takeoff to40m/s/100m in45.065s and360-degree circuit at122.882s | Stable landing fails by170s; taxi stop, complete return and populated route remain open. That campaign is parked3/3 and predates the current native inertia/adapter source. Execute the overdue D-G5 fallback before more custom-air-model tuning. |
| Delivery | Retained build/cook/archive passed: nine maps,27 input packages, three teleport dependencies;51 files/1,647,743,140bytes | Rebuild/verify against the current native and Python revision. Historical packaged Flight.Smoke failed; input/lifetime passed with warnings. Clean launch/full journey, reproduction and delivery acceptance remain open. |
| PSVR2 and performance | OpenXR/input implementation and scoped native tests | Actual tracked Sense journey, comfortable moving stereo, approved visuals and measured native90Hz on the full route/soak |

The [preceding package and audit](../../../seaplane-vr-game/docs/audits/2026-09-07-pass3-checkpoint/README.md)
retains its historical full131-row report: **45 PASS / 15 FAIL / 71 SKIP**. All27 editor tests
and two legacy client tests pass cleanly. Legacy Flight.Smoke fails its climb and
water-return assertions in both editor-launched client and packaged contexts.
Coverage of30 exact identities is complete; this is **29 successful identities,
not30 passing tests**. Seven additional rendered campaign receipts are historical/
unverified against current sources, for37 total required identities. No all37,
whole-game, full-flight, visual, performance or headset pass is claimed.

Latest archive: `G/gates/journey-package/build-p3-berth-checkpoint-1/archive/Windows`.
It was source-matched at its checkpoint and is now stale against the contact recorder,
compound-body support, dock-relative access, saved levels/collision binding and Content-Python tools. No new packaged
shore startup was attempted.

The [berth-clearance audit](../../../seaplane-vr-game/docs/audits/2026-09-07-berth-clearance/README.md)
adds a clean27/27 editor run,35 real boarding-step impacts and an explicit zero-hit
step-collision null. The collision explains a0.69degree roll bias, while the bow
still rises about43cm. Both bodies sleep within1.12s: a flat20-second trace cannot
accept buoyant mooring. Blender's visible Hull has at least7.06cm sampled clearance
where Unreal's broad box proxy reaches the step. Collision geometry, actual
boarding/exit floors, dynamic bob and semantic mooring remain unfinished.
That diagnosis alone added no saved asset or full-route/product acceptance.

The subsequent [compound-collision audit](../../../seaplane-vr-game/docs/audits/2026-09-07-aircraft-collision/README.md)
reuses the existing 26-part cooked mesh on the production aircraft's single Chaos body.
One DataAsset reference changed; 1080 other Content packages and mass/forces/water/visuals
are unchanged. Native full-step clearance, wing-obstacle blocking, actual impacts,
mass/recreation and all 27 editor tests pass. Fresh-editor production SIE observes zero
hits with all dock collision enabled, roll -0.001792 degrees and bow Z 59.273504 cm.
First sleep at 0.911607 seconds leaves dynamic bob unverified. Its exit floors were
154.558/158.826 cm versus the 120 cm dock top. The new convex generator is parked 3/3; existing-mesh reuse does not pass
its failed 2 cm fit gate. No full flight, current package, AAA, Sense or 90 Hz acceptance.

The later [dock-access audit](../../../seaplane-vr-game/docs/audits/2026-09-07-dock-route/README.md)
corrects those markers: four fields on each of three saved gangways bind approach/exits
to the fixed deck. Both exits pass54 actual-mesh queries across27 aircraft poses and
refuse missing/disabled/obstructed support or headroom. All27 broader tests pass with one
unrelated connectivity warning. Fresh-editor native queries also pass in the complete
production world. Supplied head poses and a Suspended player are not physical Sense
acceptance. Complete locomotion/boarding/fade/return, the mooring zone and recovery remain
open; no earlier cap or product requirement changes.

Key supporting evidence remains linked instead of restating obsolete live statuses:

- [Local keel pressure](../../../seaplane-vr-game/docs/audits/2026-09-07-keel-pressure/README.md): measured symmetric pressure normals, analytic/passivity checks, saved readback and the third rendered flight's takeoff/circuit plus failed stable landing. First returning wet sample169.986s leaves only0.014s before the170s deadline. No force clamps/nonfinite state/engine intervention observed. Preserve3/3; no extended deadline or renamed fourth attempt.
- [Mooring primitives](../../../seaplane-vr-game/docs/audits/2026-09-07-mooring-primitives/README.md) and [adapter bridge](../../../seaplane-vr-game/docs/audits/2026-09-07-mooring-bridge/README.md): native inertia conditioning disabled and verified; compliant mechanical reuse, full-tensor capture policy and semantic acknowledgement barrier pass their isolated tests. Production still uses a fully locked world fixture.
- [Component/berth checkpoint](../../../seaplane-vr-game/docs/audits/2026-09-07-mooring-component/README.md): candidate parked3/3 at an exact-zero force/trim assertion after first actual world-ticked capture. Verified native source restored. Independent MCP observation records bodyZ+9.304cm/bowZ+42.725cm and4.919degree nose-up with existing collision active. No saved pose correction, sleep/contact proof, buoyancy soak or boarding clearance acceptance.
- [Powerplant](../../../seaplane-vr-game/docs/audits/2026-09-07-powerplant/README.md), [mass properties](../../../seaplane-vr-game/docs/vr/AIRCRAFT_MASS_PROPERTIES.md) and [tachometer](../../../seaplane-vr-game/docs/audits/2026-09-07-tachometer/README.md): estimated design with native force/mass/instrument checks; engineering implementation is not a calibrated flight envelope or moving VR acceptance.
- [Powered taxi](../../../seaplane-vr-game/docs/audits/2026-09-06-powered-taxi/README.md) and [departure survey](../../../seaplane-vr-game/docs/audits/2026-09-06-departure-clearance/README.md): stop fails after turns/162m route progress;30/111 depth rays remain unresolved beyond20m. Both campaigns parked3/3. Keep their independent causes and limits.

The current saved baseline remains the keel-pressure audit:1,081 Content packages,
shared aircraft DataAsset8256bc40 and unchanged production/gangway/recovery maps.
Water, foliage-detail, old startup/gangway and current component/flight/taxi caps
remain recorded. No parked campaign is silently restarted by this audit.

---

## 2. Decisions that shape everything

Each has a default so the agent is never blocked. The user can veto any of them by editing the
BLOCKED section of `GAME-STATE.md`; until then the default stands. **D-G2 and D-G6 are the two
the user should read before the first session.**

**D-G1 — Platform.** PSVR2 through Sony's PC adapter, SteamVR as the OpenXR runtime, Unreal's
native OpenXR plugin. Forward shading, MSAA 4× (2× is the first fallback), instanced stereo,
fixed foveation via VRS if needed (`vr.VRS.HMDFixedFoveationLevel` — eye tracking does not
exist on PC). D3D11 until the NVIDIA driver is updated past 560.94 (which rejected six UE 5.8
DX12 pipeline states); D3D12 needed only for a GPU Lightmass bake, which is editor-time.
90 Hz. *Why:* this is Epic's documented PC-VR path, it is what the project already has, and
every alternative (Nanite, Lumen, VSM) is documented as unsupported in forward or in VR
(research audit B). Existing spec decisions D-007/D-009 stand.

**D-G2 — One world: the Blender island is the world source; the level is an output of it.**
`blender/Island_Master.blend` plus `scripts/00–49` regenerate the island; `40_runtime_export.sh`
produces a hashed bundle; a new idempotent importer (`scripts/game/rebuild_world.ps1`) builds
`L_Island` from that bundle and nothing else. Render geometry is the T3-quality mesh with its
cavity channel, exported **with 3–4 LODs**; collision (`COLQ_*` query, `COLV_*` vehicle) is
derived **from the same geometry in the same export**, never from a sibling mesh. The Unity
generator is retired from world duty; its instruments transfer — `shot_stats.py`, the look bible,
`gen_textures.py`, the bedding LUT idea, `sun_math.py`/`MPC_Sun`, TRAPS. *Why:* the Blender
pipeline is weeks ahead on everything a runtime needs (collision roles, sectors, HISM
instancing, VR settings, a passed packaged build) and is also script-generated, so the
"scene is an output" doctrine is preserved; the Unity export would need collision, LOD, UV1 and
splitting work before it could even start. The cove overhang from the film frames is
deliberately not required (DECISIONS 2026-08-30: ideal frames are canon for look, references
are references). **Veto window: before Pass 0 item B1 starts.** If the user prefers the Unity
world, Pass 0 track B becomes "add LOD/collision/UV1 to `ExportBuilder`" and the rest of the
plan is unchanged.

**D-G3 — One sun, fixed time of day, baked indirect light.** One stationary directional light,
one skylight, exposure fixed (manual, one value), no day cycle. The sun is chosen for the cove
interior at water level — where the player spends most of the game — recorded in
`scripts/game/game_tunables.json`, and **never moved per framing again**. `per_shot_sun`,
`BounceFill`, `CoveFill`, the emissive pool bounce and per-shot grades are deleted. Indirect
light comes from a Lightmass bake on the island sectors (which carry a UV1 channel; the one
failed bake was on a 15 k-triangle proxy with auto UVs). *Why:* a forward renderer honours one
directional light and has no GI; the cove's filled shadows in the references can only come from
a bake, and Epic's own VR guidance is static lights + lightmaps. The aerial framing's gates
will lose their key light; those get re-paired against the reference under the chosen sun via a
`DECISIONS.md` entry, never by editing thresholds to pass.

**D-G4 — Water is ours, not the Water plugin's.** One wave function (a seeded Gerstner sum,
small amplitude) implemented once in C++ behind `IWaterSurfaceProvider` and mirrored in the
material through a parameter collection; the aircraft's buoyancy probes query the C++ side.
Visual model: the existing `L_Island` absorption-in-the-seabed approach (cheap, no R32F LUT)
at L1, then the bible's depth ladder, sparkle, foam and wet-sand band on top. *Why:* Single
Layer Water under forward/VR has unresolved breakage reports in 5.4–5.6 and no fix on record;
the plugin's buoyancy component is hydrostatic only (no planing, no hull step) and the plan
needs both; and a shared function keeps the picture and the physics from ever disagreeing.

**D-G5 — Flight model: custom, force-based, in C++ on Chaos, per the existing spec §9.**
Per-surface lift/drag from angle-of-attack curves, one total force and torque per substep,
synchronous substepping with maximum delta 1/180 s and at most four substeps (already configured).
The synchronous Chaos adapter is now implemented and tested for completed substeps,
bounded POD commands, generation/epoch barriers and retirement. The earlier engine spike
found that UE 5.8.2 `AddCustomPhysics` executes immediately at frame delta; that path is
not the production substep adapter. These engineering passes do not establish the full
flight envelope or the user's realistic-control acceptance.

**Required fallback:** if the realism gates in §5.H are not met after Pass 2, switch to
the official JSBSim Unreal plugin for the air model and keep our hydrodynamics. The
2026-09-07 audit finds this trigger overdue: the full envelope is still unverified, and
no recorded waiver or fallback implementation exists. Execute a bounded, pinned-source
integration assessment before further custom-air-model tuning. Preserve the current
package, existing hydrodynamics and one authoritative rigid-body/force integration;
do not combine two independent pose integrators or silently lower acceptance gates.

Primary-source check, 2026-09-07: the [upstream Unreal README](https://github.com/JSBSim-Team/jsbsim/blob/master/UnrealEngine/README.md)
states UE 5.5–5.8 compatibility. The [plugin descriptor](https://github.com/JSBSim-Team/jsbsim/blob/master/UnrealEngine/Plugins/JSBSimFlightDynamicsModel/JSBSimFlightDynamicsModel.uplugin)
declares runtime/editor modules and GeoReferencing. The Unreal wrapper has an
[MIT license](https://github.com/JSBSim-Team/jsbsim/blob/master/UnrealEngine/LICENSE.txt);
the library includes [LGPL 2.1](https://github.com/JSBSim-Team/jsbsim/blob/master/COPYING).
The [local pinned-source assessment](../../../seaplane-vr-game/docs/audits/2026-09-07-jsbsim-assessment/README.md)
now records revision506773ad, DLL build native0/18.494s with warnings and matching
135 headers/416 staged resources. Stock UE5.8.2 wrapper builds fail at UHT: name
collision, missing categories, then our malformed category patch. Wrapper PARKED3/3;
the corrected candidate is unbuilt. The fixed1/180s public-model arithmetic probe
passes two independent10800-step instances with no JSBSim pose advance, but changing
executive dt does not update its cached control-filter dt. This is an integration
gap, not S.21 flight acceptance. No fallback is installed. One Chaos integrator,
retained hydro/powerplant, exact COM moment handling, solver lifetime/allocation,
authored model calibration and package compatibility still require proof. The
upstream version statement is not a local acceptance result. All prior caps remain.

**D-G6 — The aircraft is built by us, by script, from reference.** The Tripo model is reference
only. A Blender script in `scripts/aircraft/` builds a game-ready S.21: hull, parasol wing on
struts, pusher V12 nacelle above the wing, two wingtip floats, tail, a **propeller hub** as a
separate node, **ailerons, elevator, rudder as separate hinged nodes**, an **open cockpit** with
seat, panel, stick, throttle and windscreen — each a named node with a socket. Dimensions from
the licensed kits: span ≈ 10.5 m, length ≈ 8.2 m; design mass 1,400 kg; 600–720 hp lore.
Deterministic, so it regenerates; ours, so it is distributable. A hero model can replace it
later — it is a user option, not a blocker. *Why:* every gameplay phase needs named pivots
and a cockpit the Tripo asset cannot provide, and its licence blocks any build leaving this
machine. **Veto window: before Pass 0 item G1.**

**D-G7 — Scope v1** as in §0. "Realistic controls" means a physics flight model with a
measurable envelope (§5.H), stick/throttle/rudder on Sense controllers with a gamepad fallback,
trim, and water behaviour (displacement, hump, planing) — not a study-level systems sim.

**D-G8 — One agent per working tree.** Concurrent sessions in one checkout already produced
interleaved commits and a rejected push. Before starting a pass, an agent writes its session
name and start time to the ACTIVE line of `GAME-STATE.md` and checks nobody else is there;
a second agent uses `git worktree add` on a branch, or waits. The user is asked to run one
agent on this plan at a time.

**D-G10 — The aircraft-owned VR pawn is a Pass 0 diagnostic scaffold.**
The user's 2026-09-05 goal requires shore traversal and boarding. P1.I migrates to the spec's
one persistent possessed AVRExplorerCharacter (capsule → VROrigin → camera/controllers).
The separately simulated aircraft supplies the completed seat basis; input routes to it
without replacing the tracked rig or attaching the character root to the Chaos body.
Implement Phase 5/10 runtime contracts in P1.I; polish them in P2/P3. Seated launch may remain
an optional practice/diagnostic mode, but cannot replace the default beach journey.

---

**D-G9 — Generated content is versioned at pass boundaries.** `L_Island` and everything the
rebuild script produces is an output, but the packaged build must be reproducible, so the
rebuilt content is committed through LFS and tagged `pass-N` when a pass exits — not every
cycle. `rebuild_world.ps1` remains the source of truth; a gate rebuilds and diffs against the
committed content.

---

## 3. The method — how an agent works this plan without getting lost

### 3.1 Tracks × levels × passes

The work is **eleven tracks** (§5), each with a **ladder of four levels**:

| level | meaning |
|---|---|
| **L0 — present** | exists in the packaged build in crude form; correct position, scale, wiring; nothing missing, black, floating or intersecting |
| **L1 — works** | correct behaviour and correct base read; every gate for the level passes; no single tell that screams placeholder |
| **L2 — good** | the reference read: secondary features, variation, integration; region gates within band |
| **L3 — finished** | final visual review, runtime and device gates, comfort, and user approval; no required journey is parked |

Work proceeds in **passes**. A pass raises **every** track by one level (or parks it with a
reason). **Never raise one track above the current pass target while another sits below it.**
That prime directive is the whole reason this plan exists; it is what the previous method proved
(`breadth-first-plan.md`) and what both pipelines violated when they spent weeks on art before a
plane could fly.

- **Pass 0** — the walking skeleton: every track at L0; a packaged VR build the user can sit in
  and fly a box-plane around a crude island at a measured frame rate. §6 is its exact item list.
- **Pass 1** — everything works (L1). The game loop is playable end to end and honest.
- **Pass 2** — everything reads (L2). The references are recognisable in the captures.
- **Pass 3** — everything finished (L3). Polish, performance headroom, comfort, packaging.

### 3.2 The loop (execute exactly this)

1. **Read** `CLAUDE.md` (both repos), `docs/TRAPS.md` (the bold rules, then the last twenty
   entries), this file, `GAME-STATE.md`. For the element or system you are about to touch, read
   its `docs/look/*.md` file and the matching section of
   `PSVR2_UNREAL_IMPLEMENTATION_PLAN.md`. Do not re-derive what an audit already measured.
2. **Claim** the session on the ACTIVE line of `GAME-STATE.md` (D-G8).
3. **Take the next item**: the current pass's queue, lowest-level track first, leftmost open
   item. Tracks are worked in the order listed in §5 within a pass; that order is a dependency
   order.
4. **Work it for at most three cycles.** A cycle is one change → one rebuild/capture/test →
   one measurement → one look. One change per cycle. Verify by **rendered or measured
   consequence** (pixels, a test result, a profile number) — never by a value that echoes back,
   a result JSON, or a log line saying it worked.
5. **Record**: tick, park (with a one-line reason and the measured numbers), or revert. Update
   `GAME-STATE.md` and append a dated log line **before** starting the next item. Commit per
   item; the commit carries the gate that would have caught the defect it fixes.
6. **Next item.** When every track has reached the pass target or is parked, run the full gate
   suite (§8), tag `pass-N` in both repos, deliver the three captures + the packaged build path +
   the headset checklist (§9) to the user, raise the pass target in the state file, and continue.

### 3.3 Anti-stuck rules (all paid for; TRAPS has the receipts)

1. **Three-cycle cap per item per pass.** Then park. Parking preserves progress and the failed evidence; it is not product acceptance. A parked item comes back next pass with a fresh cap.
2. **One change per cycle.** Two changes in one render cost this project days of mis-attributed
   causality, twice in the last week alone.
3. **Null test at theory two.** After the second failed explanation of a defect, stop theorising
   and remove a whole subsystem for one cycle (flat water, unlit material, no foliage, no
   physics) so the frame tells you which half of the world the cause lives in. The rule said
   "two" before and the agent went to four, twice; the null test was one render both times.
4. **Compare across all framings and tests before bisecting.** The decisive clue for the last
   month's worst rabbit hole ("the same pool is green from above and blue from the side") was in
   captures that already existed.
5. **If a number will not move, the number is the suspect.** Measure the gate against the
   reference frames or a known-good state before touching content. A threshold change is a
   `DECISIONS.md` entry carrying the reference measurements; never a tweak to pass.
6. **Keep the best-known-good.** Each track's state row records its best configuration and the
   numbers. If a change plus its retune leaves the gates or the picture clearly worse, revert
   before moving on. Reverting is one edit; chasing a regression is a lost afternoon.
7. **Read the whole gate list, never a `tail`.** Check capture mtimes against your edit before
   measuring. Both cost cycles last week.
8. **Blocked on the user? Write it in BLOCKED and take the next item.** Never wait. Never
   assume an answer. The plan has enough independent work that no single decision stalls a pass.
9. **Bookkeeping is the compaction lifeline.** The state file, not the conversation, is the
   memory. A compacted or fresh agent re-enters at §3.2 step 1 and loses nothing.
10. **Every tunable goes through config** (`game_tunables.json`, `IslandConfig`, the Blender
    parameter JSONs, aircraft data assets built from JSON). No literals in builders. No
    hand-edited `.umap`/`.uasset`/`.unity`/`.prefab`. Deterministic seeds only. No
    `random`, no timestamps, in anything that builds.
11. **The picture is the deliverable; the gates are aids.** Open every capture and look. The
    gates have been wrong seven times; each time the fix was to run the gate on the references
    before touching art. In a headset, comfort and scale are things only the user can grade
    (§9) — the agent never marks them PASS.

### 3.4 What "verified" means per kind of work

| kind of change | verified by |
|---|---|
| look / material / light | a `-game` capture at the graded framing, measured by `shot_stats.py`, and looked at |
| world geometry / collision | `G-WORLD` (render-vs-collision raycast agreement, floaters, seams) + a capture |
| flight / hydro | `G-FLIGHT` functional tests (scripted takeoff–circuit–landing with envelope assertions) |
| VR pawn / input / comfort | `-emulatestereo` stereo-pair capture + input replay test; final truth only in the headset (§9) |
| performance | `G-PERF` on the packaged build in emulated stereo; calibrated once against the device |
| build / packaging | `G-BUILD`: package succeeds, launches, smoke tests pass, no untracked content referenced |

---

## 4. Reading map — which document is authoritative for what

| question | authority |
|---|---|
| what to do next | `docs/goals/GAME-STATE.md` |
| product, tracks, pass exits and stop condition | this file |
| exact work order, commands, verification, caps and fallbacks | GAME-RUNBOOK.md |
| what each runtime system must do (pawn, input actions, flight contract, water provider, perf budgets, test catalogue) | `../seaplane-vr-game/docs/PSVR2_UNREAL_IMPLEMENTATION_PLAN.md` §5–§10, §13–§14 — the spec. Its phase ORDER is superseded by GAME-RUNBOOK.md |
| what each element must look like (hex, coordinate, sampling method) | `docs/look/LOOK-BIBLE.md` and `docs/look/<element>.md` |
| whether it looks right | current seven-reference style review plus moving stereo and user approval; shot_stats/compare_to_ideal are supporting historical diagnostics |
| what has already been paid for | `docs/TRAPS.md` (this repo), `../seaplane-vr-game/docs/ART_MATCH_GOAL.md` (engine facts for `L_Island`), the audits |
| why a criterion or plan changed | `DECISIONS.md` (this repo), `../seaplane-vr-game/docs/vr/DECISIONS.md` |
| the machine and the headset | `../seaplane-vr-game/docs/vr/DEVICE_MATRIX.md` |
| the look queue inherited from the stills work | `docs/goals/breadth-first-state.md` — now the **backlog** for tracks D, E, F, folded into `GAME-STATE.md` per pass; not worked on its own |

---

## 5. The tracks and their ladders

Track order is listed here for orientation; GAME-RUNBOOK owns exact execution order. Each row is "done when" and
names its gate. Items are pulled from these ladders, the spec, and the bible into the state
file's queue at the start of each pass.

### A. Harness — build, capture, measure (the agent's senses)

| | done when | gate |
|---|---|---|
| L0 | `scripts/game/` exists with `rebuild_world.ps1`, `capture_shots.ps1` (`-game` captures of the three framings from `shots.json` poses), `perf_probe.ps1` (`-emulatestereo` scripted flight → CSV → summary JSON), `run_gates.ps1` (everything → `gates/latest.json` + full printed list). Packaging via the existing `BuildScripts/`. `shot_stats.py --dir ..\seaplane-vr-game\renders\game` runs on the new captures | G-BUILD, G-LOOK run end to end |
| L1 | one command runs the whole suite in under 30 min and the report is diffable; stale-capture detection built in; a `null` mode exists for each subsystem (flat water, unlit rock, no foliage, no physics) | harness negative/positive controls pass; the complete report truthfully separates product PASS, FAIL, STALE and UNVERIFIED |
| L2 | headset-day script: connect, probe (`ProbePSVR2Host.ps1 -RequireHmd`), launch, record OpenXR diagnostics + device perf CSV, compute emulation-to-device ratio and store it | G-VR device evidence archived |
| L3 | packaged build from a clean clone on this machine reproduces the tagged gate report bit-for-bit where deterministic | G-DET on a fresh clone |

### B. World — one island, a level that is an output

| | done when | gate |
|---|---|---|
| L0 | Blender pipeline runs on this Windows host (`SEAPLANE_BLENDER_BIN` set, `40_runtime_export.sh` produces a bundle with a build ID); `rebuild_world.ps1` builds `L_Island` from that bundle idempotently (run twice → identical level); render mesh and collision come from the same geometry; a sea plane to the horizon; the G0 sectors are no longer in the level as invisible ghosts; `GameDefaultMap` = the boot map that loads `L_Island` | G-WORLD: collision-vs-render agreement ≤ 0.25 m at 2,000 sampled points; no seam at the seabed edge |
| L1 | render sectors carry ≥ 3 LODs with measured screen-size switch points; cove, channel and beach are navigable by the aircraft (channel floor depth ≥ 6 m where used; measured departure length, width, turning/abort and climb-clearance margins recorded, without assuming the existing 360 m inlet suffices); mooring, jetty end and beach spawn are exported as transforms, not scalars | G-WORLD + triangle count in each graded framing ≤ budget (K) |
| L2 | landform reads: weathered blocky limestone at the macro scale (the rim, the sea cliffs, talus at the foot), rubble under the walls, the shelf and surf collar sized to the real shoreline; the cliffs meet the sea as walls (steepening now part of the source, not a post-process) | rule-1/9 rock gates on all three framings; `compare_to_ideal` landform crops |
| L3 | HLOD / distance culling tuned; no visible pop in a 90 s flythrough at 90 fps; distant horizon treatment (haze band, no hard sea edge) | K's flythrough gate with zero LOD pops flagged by a frame-diff |

### C. Light & atmosphere — one sun, filled shadows

| | done when | gate |
|---|---|---|
| L0 | one stationary sun + one skylight, values in `game_tunables.json`; manual exposure, one value; `BounceFill`/`CoveFill`/emissive bounce/per-shot suns removed; sky dome present | G-LOOK runs; a `DECISIONS.md` entry records the sun and the expected gate regressions |
| L1 | Lightmass bake on the island sectors succeeds (editor closed; DX12 for the bake if GPU Lightmass; CPU Lightmass otherwise) and the cove's shaded wall reads mid-tone, not black; foliage receives via volumetric lightmap; shadow cascades ≤ 3 at ≤ 2048, distance sized to the island | wall-pair and contrast gates on the cove framing; frame contrast 4:1–9:1 |
| L2 | sky per the bible: blue constant top to horizon, cumulus with mass, haze that does not wash the island; sun disc tracks the light; reflection captures inside the cove so the water mirrors rock, not sky | sky/cloud gates; channel gate (water between walls is not sky-coloured) |
| L3 | fixed exposure verified comfortable in the headset (§9); no light leaks; bake artefact sweep (seams, splotches) at LOD switches | user checklist item; G-LOOK clean on all three |

### D. Surfaces — limestone, sand, seabed, props (the bible under budget)

| | done when | gate |
|---|---|---|
| L0 | the existing `MI_Rock/Sand/Water/Bark/Leaves_Island` instances are present after the rebuild; every material's instruction count and sampler count is recorded (`run_gates` prints them) | material budget table exists |
| L1 | limestone: bedding courses 0.5–3 m with hard tonal steps, warm-cream lit / grey shade, cavity-driven contact shadow; sand: dry/wet bands; seabed: mottled rock + seagrass through the shallows; jetty and tent with real materials, merged meshes | rule-1 warmth, rule-9 texture (as re-paired), banding gate; props readable at the cove framing |
| L2 | bible sections for cliffs, sand, boulders, jetty, tent implemented; world-space triplanar so bedding stays horizontal on every face; ledge stains and talus tone | region gates within band on `wall_lit`/`wall_shade`/`beach` crops |
| L3 | close-range detail for the cockpit view at the mooring (the wall 30 m away, the sand 10 m away): micro-normal, roughness variation, no tiling tell at 2 m | user checklist item "nothing looks tiled from the seat"; K budget held |

### E. Water — one surface for eyes and physics

| | done when | gate |
|---|---|---|
| L0 | `IWaterSurfaceProvider` in C++ returning height/normal/velocity (flat, z = 0) with a unit test; the visual plane uses it via a parameter collection; the aircraft floats on it | G-FLIGHT float test (aircraft at rest sinks < 0.6 m and settles) |
| L1 | seeded Gerstner sum (small, cove-calm inside, a metre of swell outside) identical in C++ and material — asserted by a test that samples both; depth read: turquoise over sand, dark over depth, the bible's three-stage ladder with a green middle; foam collar on the real shoreline | rule-5 green water, shelf gates; `G-WATER-PARITY` (C++ vs material height at 100 points ≤ 2 cm) |
| L2 | sun sparkle from the one sun (analytic lobe, capped exponent), wet-sand band, caustic hint in the shallows, wake and spray from the hull at speed (Niagara, budgeted), the channel reads teal between walls | glitter corridor gate, channel gate, clip gate ≤ reference |
| L3 | planing spray, prop wash on the surface, translucency cost within budget in stereo (opaque-with-depth-fake if translucency cannot hold 90) | K budget with water on vs null |

### F. Vegetation — pines, ledge plants, undergrowth

| | done when | gate |
|---|---|---|
| L0 | the bundle's foliage CSVs place as HISM with `bUsedWithInstancedStaticMeshes` verified on every material; instance count recorded; collision policy explicit (no collision on plants) | G-WORLD floaters = 0; instance count in state file |
| L1 | umbrella-pine silhouettes (crowns, trunks visible), olive lit tops, near-black wedges; per-species cull distances and 3 LODs + billboard; shadows cast only within 60 m of the camera; rim canopy edge ramps over ≥ 10 m | canopy gates; K foliage cost ≤ budget |
| L2 | ledge colonies on real bed treads (clumped, two palettes), scrub in gullies, bare rock between groups as the references show; undergrowth on the plateau within the flight view | ledge/canopy region gates; "stickers" tell gone by inspection |
| L3 | wind sway (vertex animation, budgeted), LOD transitions invisible in the flythrough | K flythrough; user checklist |

### G. Aircraft asset — a vehicle, not a picture

| | done when | gate |
|---|---|---|
| L0 | `scripts/aircraft/build_s21.py` (Blender, deterministic) produces a boxy S.21 with correct dimensions and mass properties, named nodes for hull/wing/floats/tail/prop hub/aileron L+R/elevator/rudder/seat/panel/stick/throttle, sockets exported; imported with collision primitives; red | G-AIRCRAFT: node names and sockets asserted on import; mass/inertia within 5% of the data asset |
| L1 | recognisable S.21 read: monocoque hull, parasol wing on six struts, pusher V12 nacelle, wingtip floats, open cockpit with windscreen; propeller spins; control surfaces deflect from input; one paint per the bible (`#fff7f1`→`#0f0202` gloss 0.3) with a shared atlas ≤ 4 materials | rule on the cove framing: the plane reads red and lit; ≤ 6 draw calls |
| L2 | cockpit interior at VR fidelity: seat, panel with airspeed/altimeter/RPM/compass that read real values, stick and throttle that the hands hold, rigging wires, exhaust stacks, "GHIBLI" stamp lore optional | user checklist: gauges legible at seat distance; instruments assert values |
| L3 | hero materials (wear, rivets, varnish), spinning-prop blur disc, damage-free but weathered; provenance file says "ours, distributable" | G-BUILD provenance gate |

### H. Flight & hydrodynamics — realistic controls

| | done when | gate |
|---|---|---|
| L0 | `ASeaplaneAircraft` (C++) with a simple force model (thrust, lift ∝ v², drag, rate-limited pitch/roll/yaw from input) and 4-point spring buoyancy on the provider; gamepad flies it in PIE and in the packaged build; no NaN, no fall-through, reset key | G-FLIGHT-0: scripted throttle-up reaches 40 m/s and 100 m altitude within 60 s; returns to water; no NaN |
| L1 | per-surface aero (wing, tail, fin, fuselage) from AoA/sideslip curves, one force + one torque per substep; engine/prop model (RPM, torque, thrust vs airspeed); hull hydrodynamics: displacement → hump → planing with a step, water drag, yaw stability on the water; the S.21 takes off from the inlet lane and lands on open sea under a scripted pilot | G-FLIGHT-1 envelope: stall 28–34 m/s, Vmax 80–95 m/s at sea level, climb ≥ 4 m/s at 50 m/s, roll rate 45–90°/s, takeoff run ≤ 450 m, landing without bounce > 1 m; all in an automated circuit |
| L2 | trim, adverse yaw, prop torque and P-factor, ground effect over water, gust response; porpoising avoided by design; control feel through software response curves and supported basic rumble; a reference "feels like a 1920s flying boat" description in the state file is met by the user (§9) | G-FLIGHT-2: the circuit passes with ±10% envelope and a hands-off trimmed 30 s segment holds altitude ±15 m |
| L3 | tuned against the fallback: if JSBSim (D-G5) would have been used, the custom model matches its trends on the same inputs within 15%; no numeric fragility under the spec's measured synchronous substeps over a 20-minute soak | soak test; user checklist |

### I. VR player — shore, boarding and cockpit

| | done when | gate |
|---|---|---|
| L0 | seated pawn at the seat socket, head tracking, world scale 100 uu/m asserted, `bStartInVR`, `-emulatestereo` renders two eyes, gamepad input mapped through Enhanced Input contexts (`IMC_*` from spec §10) | G-VR-0: stereo pair differs L/R; input replay drives the aircraft |
| L1 | persistent AVRExplorerCharacter; beach/pier locomotion and collision; reachable boarding; stand-to-sit confirmation, recenter and safe exit; Sense stick/throttle/rudder/engine/menu through the 20 expanded spec actions; focus/tracking recovery | G-JOURNEY plus G-VR-1: automated state/pose/input replay, then the user completes the shore-to-flight/return loop with Sense in a current package |
| L2 | comfort: fixed-horizon option, vignette on high angular rate, no exposure pumping, cockpit frame always visible, snap-to-seat; spectator view on the monitor | user checklist items; `stat unit` on device within budget |
| L3 | polished entry/exit affordances and seated/standing accessibility; repeated boarding, control use and recovery without drift or desktop intervention | final packaged G-JOURNEY and headset checklist |

### J. Game loop, feedback, packaging

| | done when | gate |
|---|---|---|
| L0 | start moored in the cove; reset to mooring; packaged Win64 build launches into `L_Island` in VR; a `launch.ps1` | G-BUILD |
| L1 | default beach start → approach → board/calibrate → engine/unmoor → lagoon departure → circuit → land → return/moor → exit; recovery never strands the player; engine/wind audio and prop/spray VFX | G-LOOP aircraft circuit twice, plus G-JOURNEY integration three times and current packaged PSVR2 acceptance |
| L2 | onboarding text in the cockpit, controller rumble on touchdown and engine, spatial audio for surf and wind, a settings menu (MSAA, resolution scale, comfort); scalability tiers | package passes on a clean launch; user checklist |
| L3 | release handoff per spec Phase 17: clean-machine package, README for the player, all provenance resolved | G-BUILD on a fresh clone |

### K. Performance — the budget that everything else obeys

Runtime spec §6.5 is authoritative: median Game/Render <7.0 ms, GPU <9.5 ms;
p95 Game/Render/GPU each <10.0 ms and p99 each <11.11 ms; designated 60-second holds,
<0.1% compositor misses with no sustained reprojection, no warmed sample >25 ms, and a
45-minute growth/soak check. Use a matched Shipping/instrumented package pair, actual
OpenXR eye dimensions, fixed SteamVR resolution and the full route. A mirror stat reading
alone cannot pass the device gate. Shorter track soaks below are prechecks, not replacements.
Until calibrated, emulated 2 x 2000 x 2040 uses 85% proxy limits; preserve its historical
frame statistics as diagnostics. Calibrate material-domain instruction caps against a
minimal same-renderer baseline and a valid GPU trace before enforcing them as art budgets.

| | done when | gate |
|---|---|---|
| L0 | `perf_probe.ps1` produces numbers for the current level on a scripted 60 s flight; the numbers are in the state file — the denominator exists | G-PERF runs |
| L1 | under the proxy budget on the scripted flight with everything at L1; the top three costs identified with evidence (Insights trace); material instruction/sampler table under its caps (rock ≤ 150 instr / 5 samplers, water ≤ 200 / 4, foliage ≤ 80 / 2) | G-PERF proxy green |
| L2 | under budget on the device (§9 checkpoint), including the cockpit + water + foliage worst-case view from the mooring; scalability tiers proven (MSAA 2× and resolution scale as escape valves) | G-PERF device green |
| L3 | 10% headroom; no hitches > 20 ms in a 10-minute soak; shader precompile at boot | soak gate |

---

## 6. Pass 0 — the walking skeleton, itemised

The purpose of Pass 0 is a packaged build the user can put on within a few sessions, and a set
of true numbers. Nothing here is polish. Each item is ≤ 3 cycles; park and move on.

| id | track | item | verified by |
|---|---|---|---|
| P0.A1 | A | Create `scripts/game/` with `run_gates.ps1` that runs what exists today (automation smoke tests, `shot_stats.py` on whatever captures exist) and prints the whole list. Make it the one command | it runs; report file written |
| P0.A2 | A | `perf_probe.ps1`: launch the packaged (or `-game`) build with `-emulatestereo` at 4000×2040, fly the existing `spec_fly.json` path (or a fixed camera path if no aircraft yet), capture CSV, summarise medians/p95/p99 → `perf/latest.json`. **Record the current `L_Island` numbers in the state file — the denominator** | numbers exist; two runs agree within 10% |
| P0.A3 | A | `capture_shots.ps1`: `-game` captures at the three framings using ART_MATCH_GOAL's REF_A/REF_C/REF_E poses (they are the same three images as ideal-01/02/04 — verified by hash), into `renders/game/`. Point `shot_stats.py` at it. **Record the gate list on honest captures in DECISIONS as the new baseline** | captures exist, mtimes fresh, gate list printed whole |
| P0.B1 | B | Run the Blender pipeline on this host: set `SEAPLANE_BLENDER_BIN`, run `40_runtime_export.sh` (Git Bash), get a bundle with a build ID. If it does not run, the item's three cycles go to making it run; park with the exact failure if not | bundle dir + `manifest.json` + build ID in the state file |
| P0.B2 | B | `rebuild_world.ps1`: fresh `L_Island` from the bundle — render sectors (T3-quality mesh, LOD0 only for now), `COLQ`/`COLV` from the same geometry, foliage CSVs as HISM, sea plane to the horizon, boot map loads it. Idempotent: run twice, diff the level's actor list | G-WORLD-0 raycast agreement; run-twice diff empty |
| P0.C1 | C | One sun + skylight + manual exposure from `game_tunables.json`; delete `per_shot_sun`, `BounceFill`, `CoveFill`, the emissive bounce term in whatever material carries it. Choose the sun for the cove interior; write the DECISIONS entry | G-LOOK on the three captures (expect regressions; record them) |
| P0.E1 | E | `IWaterSurfaceProvider` (C++), flat, with a unit test; visual sea plane uses `MI_Water_Island` | test green |
| P0.G1 | G | `scripts/aircraft/build_s21.py`: boxy S.21 at true dimensions, named nodes + sockets, red, collision primitives; import script | G-AIRCRAFT node/socket assert |
| P0.H1 | H | `ASeaplaneAircraft`: simple force model + 4-point buoyancy; gamepad flies it in PIE and packaged; reset key; the plane starts at the mooring transform | G-FLIGHT-0 |
| P0.I1 | I | Seated VR pawn at the seat socket; `IMC_Gamepad` + core `IA_*`; `-emulatestereo` stereo pair captured; `bStartInVR` packaged launch | G-VR-0 |
| P0.J1 | J | `launch.ps1`; package Win64; boot into `L_Island` moored | G-BUILD |
| P0.K1 | K | Re-run `perf_probe.ps1` on the packaged build with the box-plane flying a scripted 60 s loop; record; name the top offender from the trace as Pass 1 K's first item | numbers in the state file |
| P0.D1 / P0.F1 | D, F | Confirm surfaces and foliage survived the rebuild (materials assigned, `bUsedWithInstancedStaticMeshes` true, instance count recorded); no art work | material table + instance count in the state file |

**Pass 0 exit:** tag `pass-0` in both repos; deliver to the user the three captures, the
packaged build path, the perf numbers, and the headset checklist (§9). Then raise the target to
L1 and refill the queue from §5's L1 rows, the spec's phases 5–11, and the look backlog.

---

## 7. Passes 1–3 — exit criteria

| pass | exits when | delivered |
|---|---|---|
| 1 | every track addressed; functional acceptance requires G-JOURNEY, flight/loop, current package and device checkpoint; unresolved tracks may be parked for the next sweep but do not pass these gates | captures, source-matched build, full report and checklist; state explicitly whether playable acceptance passed |
| 2 | every track addressed; seven-row visual review at least ACCEPTABLE with each TARGET gap named; device performance and flight envelope ±10%; exact image similarity is diagnostic | current seven-view review, historical gauge results, build and moving stereo route |
| 3 | all required L3 runtime, G-JOURNEY, G-VISUAL, device and reproducibility gates pass; user approves visuals and completed headset journey; only explicitly excluded optional work may remain parked | release handoff; plan complete only if these product conditions hold |

A pass may not exit with a track untouched. A pass may exit with tracks parked; the parking
reasons are the next pass's first items. Tagging/advancing a work pass is bookkeeping, not a declaration that its product milestone passed.

---

## 8. Gate catalogue

Target catalogue: implementation coverage is audited in GAME-STATE. The runner must eventually emit every required gate, including missing/unverified ones; do not assume a listed gate exists. `scripts/game/run_gates.ps1` prints its current inventory and writes
`gates/latest.json`. Thresholds live in the scripts, derived from the references or the spec,
and change only with a `DECISIONS.md` entry.

| gate | what it runs | passes when |
|---|---|---|
| G-BUILD | `BuildScripts/Build*.ps1`, package Win64, launch to the boot map, the explicit required test identities in their editor/client/packaged contexts, provenance file check, "no untracked content referenced by the level" | all green |
| G-LOOK | capture_shots then shot_stats and compare_to_ideal | fresh source/content-bound captures; retain historical raw look diagnostics, separately from G-VISUAL |
| G-WORLD | raycast 2,000 points: render hit vs collision hit ≤ 0.25 m; foliage floaters/submerged = 0; sea/seabed seam absent in the aerial capture; LOD count per sector ≥ 3 (L1+) | thresholds as stated |
| G-WATER-PARITY | sample the C++ provider and the material's height (via a debug material writing height to colour) at 100 points | ≤ 2 cm |
| G-AIRCRAFT | import assert: node names, sockets, mass/inertia vs data asset, ≤ N materials | as stated per level |
| G-FLIGHT-0/1/2 | Automation functional tests in `L_FlightTest`/`L_Island`: scripted pilot flies the circuit; envelope assertions; NaN/penetration/soak | per §5.H |
| G-VR-0/1 | `-emulatestereo` pair differs; input replay; OpenXR diagnostics captured (device, §9) | as stated |
| G-PERF | `perf_probe.ps1` proxy on the scripted flight; device run at checkpoints | §5.K budgets |
| G-LOOP | functional test moor → fly → land → moor twice; reset from capsized/beached/out-of-bounds | green |
| G-VISUAL (new review gate) | seven-view style rubric, moving stereo, no per-camera scene tricks | all seven review rows TARGET; no placeholders/floating objects/stereo defects; user approval and device budget |
| G-JOURNEY (new integration gate) | beach → approach → board/calibrate → cockpit controls → engine/unmoor → lagoon takeoff/departure → circuit → land/moor → exit, plus recoveries | three automated integrations and one complete current packaged PSVR2/Sense run, without desktop intervention |
| G-DET | bundle build ID stable across two exports; `rebuild_world` twice → identical actor list; scatter hashes stable | stable |

Commands the agent will run most (from `..\seaplane-vr-game` unless stated):

```bash
powershell -ExecutionPolicy Bypass -File scripts\game\run_gates.ps1
```

```bash
powershell -ExecutionPolicy Bypass -File scripts\game\rebuild_world.ps1
```

```bash
powershell -ExecutionPolicy Bypass -File scripts\game\capture_shots.ps1
```

```bash
powershell -ExecutionPolicy Bypass -File scripts\game\perf_probe.ps1
```

(From `Seaplanes`:)

```bash
python tools\shot_stats.py --dir ..\seaplane-vr-game\renders\game
```

Automation contexts are separate: BuildScripts/RunTests.ps1 covers editor/common tests;
scripts/game/run_flight_test.ps1 -Filter SeaplaneVR.Flight.Smoke covers the client flight test;
RunPackagedTests.ps1 covers an explicitly named test inventory in a current Development/Test
archive. Read every report and require the expected names; the editor report cannot substitute
for client flight. Follow the runbook's commands and spec §14. **Never `-NullRHI`
for anything that renders or times.** Never trust an exit code; read the report.

---

## 9. What only the user can do, and how the agent asks

The agent cannot wear the headset, plug in hardware, or grant licences. These are the only
things it needs, batched so they are rare:

**Before the first session (one-time):**
- Read D-G2 and D-G6 in §2; veto by writing in BLOCKED if you disagree. Silence = default.
- Run one agent on this plan at a time (D-G8).
- Update the NVIDIA driver past 560.94 when convenient (needed for DX12 / GPU Lightmass; the
  runtime stays D3D11 until then). Record the version in `DEVICE_MATRIX.md`.

**At the end of every pass — the ten-minute headset checklist** (the agent writes the exact
build path and steps into the state file; you answer yes/no in the same section):
1. Adapter on DisplayPort 1.4 + USB; PlayStation VR2 App sees the headset; SteamVR shows 90 Hz,
   manual 100% resolution, motion smoothing off.
2. Launch the current package. Does the world appear in stereo with believable aircraft,
   hands, seat and pier scale? Do not infer island metres from the references.
   Move from beach to pier, board, sit/confirm calibration, and reach the cockpit controls.
3. Sitting in the cockpit: is the seat height right; can you see the panel and the nose?
4. Fly a circuit. Any nausea, judder, or exposure pumping? Does the plane feel like a heavy
   1920s flying boat (slow to roll, needs rudder, floats before it flies)?
5. Land. Did it bounce, sink, or stick?
6. `stat unit` on the monitor mirror: is the GPU number under 9.5 ms in the cove looking at the
   wall with the plane in view? (the agent computes the emulation ratio from your reading)

**Decisions the agent will surface in BLOCKED, with its recommendation, and keep working around:**
- a criterion change (always, per CLAUDE.md)
- replacing the scripted S.21 with a purchased or commissioned hero model
- any proposed change to the required shore-to-seat journey (already required; do not ask whether to implement it)
- anything that would change scope (§0)

---

## 10. Risks and stop conditions

| risk | signal | response |
|---|---|---|
| the Blender pipeline does not run on Windows | P0.B1 fails its three cycles | park; fall back to the committed G0 bundle `island-6a94452fb58f8072` for Pass 0 (it exists and is hashed); make "pipeline on Windows" Pass 1's first B item |
| the bake fails again | C-L1 three cycles | park; L1 light = sun + skylight + cavity AO (what exists); record; do not chase |
| translucent water cannot hold 90 | K numbers with water null vs on | opaque water with a depth fake (E-L3 says so); record |
| the flight model cannot meet the envelope | H-L1/L2 after Pass 2 | D-G5 fallback to JSBSim; do not spend a third pass on aero |
| foliage dominates the GPU | K trace | cull distances, shadows off beyond 60 m, billboards; then density — the references show bare rock between groups anyway |
| two agents in one checkout | ACTIVE line already claimed | worktree or wait; never force-push |
| an agent is polishing | third consecutive cycle on one item, or a track two levels above another | the prime directive: park, log, next track |
| gates disagree with eyes | a capture looks wrong and the list is green | the picture wins; open a gate-audit item; measure the gate on the references |

**Complete only when** all required L3 gates, G-JOURNEY and G-VISUAL pass in a current
reproducible package, the user has completed the PSVR2 journey and approved the visuals, and
device performance passes. A failed/unverified required outcome cannot be parked into completion.
Optional work may be excluded only by an explicit scoped decision. If hardware/user input is
unavailable, record that acceptance as blocked and continue independent work; do not claim release.
