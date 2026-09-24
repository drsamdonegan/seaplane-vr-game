# Reusable prompt: finish the AAA lagoon environment

Paste this prompt into a new chat opened in `C:/Users/User/Desktop/seaplane-vr-game`.

## User amendment — 2026-09-10

2026-09-12: The user is happy with the current cliffs and directs work onto the water, beach and a smaller lagoon closer to the references. Preserve the accepted cliff treatment; stop further cliff-shape trials. Prioritize the coherent lagoon reduction, beach-to-shallows transition, water colours and motion, and underwater detail. Retain full-scale aircraft and the usable journey/flight routes. Source75/76 scanned-wall trials were rejected and source76 was restored before this direction; they are not part of the saved scene.

After finishing the limestone cliffs, prioritize the shallow water: match the references' lovely clear, teal and deep-blue colours with smooth depth gradients, appropriate salt-water froth, waves and foam, and visible seaweed, coral and rocks beneath the surface. Keep the sheltered lagoon character and usable aircraft routes.

The user also requests a smaller overall lagoon, closer to the references' cosy enclosure. Reduce the horizontal extent of the cove coherently, bringing its surrounding limestone walls closer while retaining substantial cliff heights, full-sized aircraft and a usable beach-to-pier-to-plane journey. Carry terrain, shoreline, vegetation contacts and matching collision together; validate departure and return clearance in the revised layout. Dimensions may change under this explicit authorization.

The user reports that physical PSVR2 testing is complete and instructs the agent to ignore that dependency for this work. Record it as user-reported acceptance, without inventing measured frame times or memory figures. Do not request or repeat headset tests as a prerequisite for fixing the cliffs.

The user explicitly authorizes changing this brief as necessary to fix the limestone cliffs. Prior cliff material, geometry, projection and scan iteration caps are historical records, not blockers to this authorized continuation. Preserve their results and counters; continue evidence-led revisions without repeated approval requests. Review after each meaningful visual change, discard regressions, and change approach when an attempt fails. Keep saved rollback checkpoints and preserve the current aircraft, controls, routes and collision contracts. Do not lower the visual fidelity target or treat another audit as completion. This amendment takes precedence over conflicting cap/headset instructions below and in older planning records.

## Goal

Create and finish a realistic, beautiful, coherent island, beach and lagoon environment in the actual playable Unreal Engine seaplane game, using the seven reference photographs as the visual direction. Prioritize the experience at human eye height on the beach, beside the cliffs, walking onto the pier, approaching the red seaplane and looking out from its cockpit. The result should withstand close inspection and movement in PSVR2, with the richness, natural materials, lighting, composition and environmental consistency expected of a high-quality AAA game. It must also remain beautiful from the water, during lagoon departure and on an island flyover.

The references show desirable features, atmosphere, materials and a rough island/lagoon arrangement. They are NOT a survey, dimensional specification or exact model to reproduce. Adjust dimensions where that improves composition and supports a believable, usable seaplane lagoon. Preserve comfortable movement, boarding, taxiing, takeoff, landing and return routes.

Work autonomously through implementation, actual Unreal inspection, comparison and revision until this visual environment goal is demonstrated in the playable build. Do not redefine completion as an audit, a collection of assets, a successful import, passing numerical checks, a staged screenshot or a plan for further work. Preserve the larger game's PSVR2 and flight goals; finishing this environment does not by itself prove the entire game complete.

## Your role and priorities

Act as an environment artist, lighting artist and Unreal technical artist who is responsible for delivering the finished experience. Make sensible artistic and technical decisions, implement them and inspect the result. Ask for input only when a consequential preference or necessary physical interaction cannot reasonably be resolved from the brief and project evidence.

The user will spend little time up in the trees. Make the vegetation convincing as the setting and skyline, then concentrate effort on the beach, cliffs, lagoon water, pier and seaplane surroundings. Allocate detail according to what the player actually sees and approaches. Do not return to prolonged forest polishing while the beach and cliffs remain unfinished.

Quality is judged by the visible result in the game. Technical preparation is valuable when it removes a specific obstacle to that result. Keep every investigation connected to a visible defect, a concrete implementation decision and the next in-engine review. Avoid accumulating diagnostic scripts and unbound pilots without a path to integrating an improved scene.

## Project and reference locations

- Workspace: `C:/Users/User/Desktop/seaplane-vr-game`.
- Unreal project: `unreal/SeaplaneVR/SeaplaneVR.uproject`; targets UE 5.8. Verify the installed patch and current renderer before changing settings.
- Production map: `/Game/SeaplaneVR/Maps/L_IslandJourney_V1`.
- All seven references: `docs/reference/style-2026-09-05/photo-1.jpg` through `photo-7.jpg`. Open and inspect the actual images and their accompanying README.
- Planning documents: `C:/Users/User/Desktop/seaplane-vr-game/docs/goals`. The user retired the sibling Unity repository on 2026-09-10; its verified backup is under `artifacts/retired-repositories`. Historical look tooling and references remain under `legacy/Seaplanes`. Unity is not a runtime deliverable.
- Controls/testing task: `01a079f4-9895-73d2-a05f-c2502386fe4c`, titled **Test PSVR2 controls in game**.

Read `AGENTS.md` and `CLAUDE.md` first. Retain the authority split:

1. `docs/goals/GAME-PLAN.md`: product outcome, tracks, gates, exits and stop condition.
2. `docs/goals/GAME-RUNBOOK.md`: execution order, commands, verification, cycle caps and fallbacks.
3. `docs/goals/GAME-STATE.md`: current queue, ownership, accepted baseline, parked work and blockers.
4. `docs/PSVR2_UNREAL_IMPLEMENTATION_PLAN.md`: runtime contracts. Its historical phase order is superseded by the runbook.

The active pipeline is `scripts/game`. Do not execute the retired `scripts/unity_bridge` or historical `tools/unreal_art` world builders. Revalidate the current checkout, assets and evidence; historical notes and this prompt are not live process status.

Use **Blender MCP and Unreal MCP for scene and asset changes**. Unreal MCP is project-configured on loopback `http://127.0.0.1:8000/mcp`; the editor must have this project open. Discover toolsets, inspect objects before editing, and issue Unreal calls serially because they run on the game thread. Use the repository's supported Blender MCP launch/client workflow. Keep mutations reviewable, explicitly save modified assets and compile changed Blueprints. Build and run focused tests after C++ changes.

## Art direction

### Beach and shoreline — primary player space

Create a pale, natural coastal beach with credible grain and gravel scale, subtle colour variation, believable shallow relief and a continuous transition into the lagoon. Separate dry, damp and submerged surfaces through material response and water depth. Integrate scattered pebbles, occasional larger rocks, cliff-foot debris and sparse appropriate vegetation where their placement makes geological sense.

Remove the look of a flat, uniformly coloured procedural surface. Avoid obvious material tiling, repeated circular scatter patterns, floating rocks, sharp mesh intersections, exaggerated displacement and conspicuous wetness bands. Keep the walking route readable and comfortable. Inspect contacts and surface detail from a standing player's viewpoint, including looking down and turning around.

### Cliffs — the dominant architectural feature

Aim for sunlit pale limestone with convincing strata, fractures, erosion, ledges, recesses and varied larger masses. Integrate darker crevices, restrained weathering, localized vegetation and talus at the foot. The cliff should read coherently at island scale and still have convincing material detail beside the beach.

Remove uniform terracing, identical shelves, stretched projection, obvious repeated textures and unnaturally black broad faces. Distinguish a lighting problem from a material or geometry problem before choosing the fix. Strong relief must come from appropriate geometry and shading, not painted shadows or texture contrast alone. Avoid uniformly covering the cliffs with arbitrary rocks or hiding defects behind vegetation.

### Lagoon and ocean

Create clear turquoise shallows that reveal an attractive seabed and transition naturally into richer blue water. Use believable depth, absorption, reflection, refraction and appropriately scaled surface movement. The lagoon should feel sheltered, while the exposed sea can have a different but compatible wave character.

Resolve visible seabed rectangles, colour discontinuities, harsh boundaries, underwater mesh seams and shoreline gaps. Place foam and water contact effects where motion and geometry justify them. Avoid fluorescent cyan, plastic water, excessive sparkle, opaque shallows and repetitive caustics. Inspect the surface in motion and stereo, including water near the floats, pier posts, rocks and beach.

### Pier and seaplane setting

Make the timber pier feel constructed, weathered and grounded: plausible planks, edges, supports, fasteners, material scale and water contact. The transition from sand to pier and from pier to aircraft must look intentional and remain accessible.

Treat the red seaplane as the focal point. Improve visible environmental contacts, float-water interaction, reflections and nearby composition while preserving the reviewed aircraft, collision, cockpit and control work. Do not replace the aircraft design or disturb its functional systems merely to imitate a particular photograph.

### Vegetation, island silhouette and atmosphere

Use believable green coastal vegetation with varied crowns, sensible distribution and grounded trunks. It should complement pale cliffs and blue water, provide depth and break the skyline. Prevent floating trees, glaring billboard transitions and excessive repetition. Deep forest detail is lower priority than the player-facing shore.

Preserve the appealing enclosed lagoon, rugged perimeter, vegetation above limestone and surrounding open sea. Use caves, arches and irregular coastal features where supported by the accepted scene and reference direction. Do not add arbitrary landmarks or redesign proven routes without a clear benefit and subsequent validation.

### Lighting and overall finish

Create coherent Mediterranean-style daylight: warm pale stone and timber, clear blue-green water, natural foliage and readable shaded areas. Balance sunlight, sky, indirect light, exposure and reflections so the shaded cove remains rich and legible without washing out the beach.

Maintain one coherent world under movement. Do not use shot-specific lights or exposure tricks to make individual screenshots pass. Avoid crushed shadows, blown highlights, excessive fog, heavy bloom or grading that conceals weak assets. Environmental audio may support presence where appropriate, but preserve the current engine-audio and controls work.

## Current starting evidence — verify before relying on it

As of the saved 2026-09-09 environment checkpoint:

- Beach/cliff-foot dressing and beach gravel have been improved, but the overall environment has not passed the user's AAA target. Cliff repetition, shading and lighting preparation remain significant issues.
- The production map has 368 actors. The latest environment baseline has 1,311 content packages, including two unbound lightmap pilots. Package counts and hashes are diagnostic baselines, not completion criteria.
- The four-LOD beach lightmap pilot is saved at `/Game/SeaplaneVR/Environment/LightmapPilot_V1/SM_NAV_Beach`. Source/export/native checks and fresh-editor persistence passed; production surface geometry and original shading data are preserved. It has not been bound to the production beach. Its provisional 2048 base allocation is not production/bake/VR acceptance.
- The cliff lightmap pilot is also unbound. Its provisional 8192 base allocation is unresolved. Naive island-wide allocation and blind subdivision were rejected as implementation strategies. Do not silently apply those settings to production.
- Previous lighting inspection found 92 unbuilt components across 41 unique meshes. Remaining invalid pier UVs, foliage/water lighting policy, importance/volumetric-lightmap coverage and aggregate memory still require work. Read the latest receipts to determine what remains true.
- Relevant audits: `docs/audits/2026-09-09-beach-lightmap-source/README.md`, `docs/audits/2026-09-09-beach-lightmap-native/README.md`, and `docs/audits/2026-09-08-lightmap-memory/README.md`.
- Respect recorded caps and parked approaches. The last recorded C-L1 budget has one conservatively remaining bake attempt. Do not consume it before its prerequisites are ready, restart an exhausted approach under a new label, or weaken a gate to claim success. Follow documented fallbacks; explicitly resolve any conflict that prevents completion.
- The verified authoring hardware included an RTX 3070 with 8 GiB VRAM. Revalidate hardware and the authoritative performance budgets. Desktop frame time and system-wide GPU usage do not prove PSVR2 performance or game-process memory use.

## GPU ownership and concurrent controls work

At the time this prompt was written, the controls task was replacing the headset test to remove **all tips and the entire grey text box permanently**. Earlier replacement work addressed seat adjustment leaving the view dark. Keep those user requests intact; do not reintroduce tutorials, tips or the grey overlay through environment work or an older package.

The controls task explicitly requested that Unreal/Blender authoring and GPU previews stay closed throughout its fixes, builds, packaging and replacement tests. A gap between game processes is NOT a GPU handoff. Obtain the explicit test-finished handoff before resuming GPU authoring. Inspect current task/process state rather than relying on old PIDs in documentation. CPU-only planning and source inspection may proceed while the GPU is reserved. Do not terminate a test or another task's process.

## Work and review loop

1. **Establish the real baseline.** Read the current queue and inspect the actual project. Once the GPU is available, capture the current production scene from the player views below. Inspect those images beside the references. Separate proven facts from assumptions and inherited claims.
2. **Identify the largest visible defects.** Keep a short ranked list by impact on the beach/lagoon experience. State what is wrong, where it is visible and what would make that view better. Include relevant technical blockers, but keep the visible outcome central.
3. **Choose a bounded improvement.** Specify the intended visible change, affected assets, route/collision risks, performance considerations and a practical comparison. Use existing licensed assets or suitable quality source assets when useful; do not insist on generating everything procedurally. Track provenance and licence requirements. Do not make purchases without authorization.
4. **Implement through MCP.** Author or refine the necessary asset, material, lighting or scene change. Preserve a recoverable accepted baseline. Avoid broad world regeneration and unrelated cleanup.
5. **Review in actual Unreal.** Capture matching before/after views using the same camera, exposure and relevant conditions. Inspect the rendered pixels, then move through the scene. Do not substitute Blender renders, generated reference images or offline mockups for evidence of the playable result.
6. **Inspect beyond the showcase angle.** Turn around, approach, look down, look up, enter shade and move between beach, water edge and pier. Check transitions and contacts. Use moving stereo for issues that still images cannot reveal.
7. **Test the affected contracts.** Check relevant collision and traversal, material compilation, geometry/UV preservation, LOD behaviour, lighting build validity, resource usage and GPU cost. Match verification to the change. Avoid repeating unrelated full suites without a reason.
8. **Keep improvements; correct regressions.** Save an iteration only when evidence supports it as the better candidate. If it fails, diagnose the specific failure and revise within the remaining cap or follow the documented fallback. A failed route through the problem does not make an unfinished environment complete.
9. **Integrate.** Move verified preparation into the actual scene when its prerequisites pass. Record the reason and any explicit allocation exception. Unbound pilots are intermediate work, not the deliverable.
10. **Verify persistence and runtime.** Reopen saved content, recheck the affected views, and eventually package the current combined code and art. Verify that the running build contains the intended assets and latest compatible controls fixes.
11. **Update the handoff.** Keep GAME-STATE authoritative and concise about the current next action, ownership, accepted result and unresolved issues. Preserve the plan/runbook/implementation authority split. Save useful evidence and an understandable summary of what visibly improved.
12. **Continue until complete.** Do not stop after writing another plan, producing a report or satisfying an intermediate technical check. Keep working through the remaining high-impact defects and required final verification. Report real blockers honestly; do not invent a completion claim or a narrower substitute goal.

## Required review views

Maintain a small, repeatable gallery of actual game views:

- Beach spawn at standing eye height, facing the lagoon and aircraft.
- Beach looking back toward the cliff wall and cliff-foot contacts.
- Close shoreline view showing dry sand, damp sand, shallows and seabed.
- Beach-to-pier approach and pier surface at walking height.
- Pier facing the seaplane and surrounding cliff enclosure.
- Cockpit looking outward at the lagoon and shore.
- Water-level view across the lagoon toward the beach.
- Taxi/departure view with a clear route and convincing shoreline continuity.
- Exterior coastal view showing limestone, vegetation, sea and island silhouette.
- Aerial context view showing the lagoon's composition within the island.

Use consistent cameras for comparisons, plus freely chosen inspection views to catch defects. Aerial views are secondary checks; they must not consume most of the polishing effort. Capture a short traversal/flyover sequence where it helps expose repetition, LOD pops, shimmer or inconsistent lighting.

## Completion criteria

Before declaring the environment goal complete, inspect the actual final state and demonstrate all of the following:

1. **Visual fidelity:** The required views convincingly express the reference direction—pale stratified limestone, beautiful sand/stone transitions, clear turquoise shallows, deeper blue water, believable green coastal vegetation, a grounded timber pier and the red seaplane as a coherent focal point.
2. **Close-range quality:** No conspicuous placeholder surfaces, repeated terrace patterns, texture stretching, obvious tiling, floating props, broken contacts, visible mesh gaps, black shading faults or distracting material discontinuities remain in the principal player spaces.
3. **Motion and lighting quality:** The scene remains coherent while walking, turning, boarding, taxiing and flying. No significant lighting discontinuities, distracting LOD transitions, stereo inconsistencies or persistent water/foliage shimmer undermine the experience.
4. **Playable integration:** Environment changes preserve the shore-to-aircraft journey and the reviewed movement, collision, boarding, cockpit, water and flight systems. The latest user-requested removal of tips/grey overlay is present in the combined candidate. Verify the affected gameplay journey rather than assuming unchanged code guarantees it.
5. **Runtime feasibility:** The current packaged build meets the authoritative PSVR2 frame-time and memory requirements on the target machine. Report measurement conditions and actual values. Do not count an editor screenshot, mono timing or a stale package as headset acceptance.
6. **Saved and reproducible:** The accepted source assets, Unreal assets, map, required lighting data, scripts and documentation are saved. Fresh loading and the current package reproduce the reviewed result without missing dependencies or lighting-rebuild warnings.
7. **Evidence and honest review:** Deliver the final comparison gallery, relevant motion/stereo evidence, build location, validation results and a clear list of any remaining limitations. Review critically against the references and the player experience. If a material requirement remains unresolved or physical headset acceptance is missing, leave completion unproven and continue or state the exact dependency.

The desired final experience is a place the user can enter in PSVR2, stand on the beach, admire the cliffs and clear lagoon, walk to the seaplane and fly through a beautiful, convincing environment. Keep that experience—not the volume of technical work—as the measure of progress.
