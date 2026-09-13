# New island: Driftwood Cove

Requested 2026-09-13. `island_02` is the stable implementation ID; Driftwood Cove is a working name.
Status: **construction accepted by the user on2026-09-13; AAA art is the new priority**.
[NEW-ISLAND-AAA-GOAL](NEW-ISLAND-AAA-GOAL.md) supersedes this construction-first work order.
Historical unrun gates below remain unrun; they are not prerequisites for starting art.
Latest NI-D08 requires a smaller island, cosy enclosed lagoon and a natural rock arch as
the sea entrance. The later six references and compact revision in GAME-STATE supersede
the original wide horseshoe dimensions and open entrance described below. Land offshore,
then taxi beneath the arch. Preserve full aircraft/jetty size and the approximately one-minute flight.
This is the construction brief delegated by [GAME-PLAN](GAME-PLAN.md).
Execution belongs to [NEW-ISLAND-RUNBOOK](NEW-ISLAND-RUNBOOK.md), live progress to the
`NEW-ISLAND` block at the top of [GAME-STATE](GAME-STATE.md). Resume with
[NEW-ISLAND-PROMPT](NEW-ISLAND-PROMPT.md).

## The goal

Starting at the existing island, board the existing red seaplane, operate its normal controls,
taxi out, take off, fly for approximately one minute to a **separate new island**, land on the
water, and taxi close to an improvised floating jetty made from barrels and weathered wood
slabs. The destination should feel like the seven supplied references: pale limestone walls,
a sheltered turquoise lagoon, a small pale beach and a wooded green rim above deep blue sea.
Both islands must coexist in the same continuous playable world. Preserve the accepted home
island and its boarding route. A standalone beauty scene does not satisfy this goal.

First deliver a working, modestly dressed journey; then iterate the new island toward the
reference quality. Completion requires played evidence, saved source, a current package and
visual review. Authoring the plan or saving a blockout does not complete the island.

## Reference direction

The seven exact attachments are retained in [the new reference archive](../reference/new-island-2026-09-13/README.md),
with ordered filenames and SHA256 hashes. Treat them as style and composition references,
not a scale survey. The written barrel-and-wood request takes precedence over the fixed
timber piles visible in some photos.

| Reference | Carry into the new island |
|---|---|
| Photo 1 | Clear shallows revealing stones; teal-to-blue depth gradient; small jetty and aircraft read clearly from above. |
| Photo 2 | Tall, pale, stratified lagoon walls; irregular fractured limestone; convincing water-level aircraft scale. |
| Photo 3 | Intimate crescent beach, simple camp and jetty; a calm sheltered arrival area. |
| Photos 4–5 | Distinct rocky offshore silhouette; uneven wooded plateau and high point; lagoon concealed within the mass. |
| Photo 6 | Steep inner bowl, narrow beach and rich shallow-water colour viewed from overhead. |
| Photo 7 | Rugged outer coast, dense green rim, recessed lagoon and optional sea-cave accents. |

Use coherent large rock masses with secondary fractures, weathering and broken edges. Avoid
repeated masonry tiles, evenly stacked shelves, smooth melted grooves and visibly repeated
rock modules. The tree canopy should form varied masses and frame views from the water;
close forest exploration is outside this feature. Concentrate detail around beach, jetty,
waterline and the approach. A tent, rope, cleats and a few supply crates are secondary dressing.
Do not add a town, missions, a second aircraft or new cockpit controls.

## Layout that supports the flight

Use an irregular horseshoe island with a visually recessed lagoon and **an open water entrance**.
Offset the entrance between headlands so the beach and jetty retain the enclosed feeling of
the references. A fully sealed, cliff-ringed sinkhole would make landing and escape unnecessarily
hard. Do not require a tunnel flight or a blind turn between high walls.

The initial route is: home berth → home departure corridor → ocean transit → straight water
landing outside the new entrance → slow taxi through the entrance → sheltered berth beside
the jetty. Landing directly inside the lagoon is an optional second route, accepted only if
actual stopping distance, wing clearance and a go-around route fit. The primary ocean landing
must lead naturally to the lagoon; it must not strand the aircraft behind rocks or shallow bars.

These are **initial design ranges**, not measurements or accepted geometry:

| Parameter | Initial proposal | What determines the final value |
|---|---|---|
| Island spacing | About 2.5 km between island centres; survey before selecting heading | Actual home departure and destination touchdown positions, played flight time and ocean coverage |
| New island footprint | Roughly 600–800 m across | Readable offshore silhouette and space for the lagoon/approach |
| Inner cliffs | Mostly 35–65 m; one 80–100 m high point | Aircraft scale, reference feel, approach visibility and escape clearance |
| Lagoon | About 250–350 m wide and 350–500 m deep into the island | Taxi turning envelope; an intimate beach bay can be smaller |
| Water entrance | Initially 80–120 m clear | Aircraft swept envelope plus turning/error margin, no submerged pinch point |
| External landing lane | Initially 800–1,200 m long and at least 80 m wide | Measured touchdown-to-taxi distance plus at least 25% reserve; use the larger required lane |
| Beach | About 60–100 m of usable shoreline | Natural shore profile, jetty access and cliff contact |
| Floating jetty | About 20–30 m long, 2.0–2.5 m wide, short widened end | Barrel buoyancy/appearance, shore connection and actual aircraft clearance |

Keep dimensions in metres in source/config and explicitly convert to Unreal centimetres
(100 uu/m). Confirm the existing Blender-to-Unreal Y reflection before import. Author the
island around a local origin and place it with one recorded world transform. Heading and
world coordinates remain unset until the survey; do not reuse an arbitrary home offset.

## What “one minute” means

Default interpretation: **45–75 seconds airborne**, aiming for 60, from sustained liftoff at
home to first sustained water touchdown at the destination on a direct, ordinary flight.
Boarding, engine start, water takeoff run, rollout and taxi are recorded separately and do not
count toward that minute. Record total berth-to-berth time too. If the user later specifies a
different timing convention, change this definition and its gate together and retain the decision.

The existing test pilot config requests 50 m/s cruise and 38 m/s approach; older evidence
records 40 m/s flight. Neither proves the current aircraft's normal cruise speed. At steady
40–50 m/s, 60 seconds covers 2.4–3.0 km, which motivates the initial spacing only. Final
placement comes from at least three successful baseline-condition flights, using actual ground
track and timestamps including climb/descent. Adjust destination position first; do not alter
aircraft physics, time scale or controls simply to force a one-minute result.

## Floating jetty and near approach

Build visibly lashed barrel pairs beneath irregular weathered slabs/planks, with cross beams,
rope ties, a few fenders and a short shore gangway. Barrels must be visible at water level and
support a plausible freeboard (start around 0.35–0.55 m, then inspect at aircraft eye height).
Keep posts, rope and end fittings clear of the wing, floats, propeller and turning envelope.

Begin with an anchored assembly following the shared water height/normal with small bounded
bob and roll. Render, collision and any interaction anchors must follow the same transform.
Individual loose simulated planks are unnecessary. If true buoyancy is introduced, constrain
the assembly and prove stability before enabling it in the flight route. Record the implemented
motion model honestly. Calm lagoon motion must not create an impassable moving obstacle.

The required interaction is manual taxi to a safe close berth. Initial acceptance target:
nearest float-to-fender gap 0.5–2.0 m, ground speed at most 0.5 m/s for 10 seconds, no hard
contact and all other aircraft parts clear throughout. Measure from actual collision geometry,
not actor origins; revise the design clearance if necessary and document why. No snap,
teleport or hidden brake may supply the success. Mooring and exiting onto the new jetty are
useful follow-on features, not prerequisites for the requested fly–land–approach milestone.
Preserve the working home boarding/mooring system while adding any destination anchors.

## Runtime integration and preservation

- Add destination source/assets under a distinct `island_02` namespace. Reuse suitable shared
  meshes/materials, but create destination instances when tuning could alter the home island.
- Keep one coherent ocean and water service. The current water subsystem owns one provider,
  and wave render snapshots contain a lagoon centre: inspect these spatial assumptions before
  adding a second shelter region. Cover both islands, transit, landing, taxi and recovery.
  Verify visual water, physical samples and local bathymetry agree; do not duplicate global
  providers, skies, suns, player starts or aircraft by copying the entire home level.
- Choose additive sublevel/actor grouping after inspecting the current world architecture;
  do not migrate the whole project to World Partition merely to add this island. Ensure
  destination terrain, collision and jetty load before approach and remain available during taxi.
- Preserve the accepted home cliffs, cosy lagoon, beach profile, 25 cm berth correction,
  ripples, input mappings and flight behaviour. Necessary shared infrastructure changes need
  before/after home regression evidence. Do not resume old home cliff trials as this task.
- Query, walking and aircraft collision must match new render geometry. Seabed must allow
  float draft and wave travel with an explicit under-keel margin; no hidden collider across
  the entrance. Inspect world/water bounds and navigation/recovery assumptions at both ends.
- Target the existing renderer/device budget. Use instance groups and suitable LODs/HLODs
  after measurement; preserve the destination silhouette at transit distance. Profile with
  both islands visible and through approach/loading transitions.

## Completion gates

These gates supplement the master game's gates. All start **NOT RUN**.

| Gate | Required evidence |
|---|---|
| NI-REF | Seven exact references and manifest preserved; visual brief maps each image to design intent. |
| NI-PRESERVE | Baseline-to-candidate home actor/assets/input/route comparison; any necessary shared changes explicitly tested. |
| NI-WORLD | Both islands present in one session; new island has distinct landform; continuous visible/physical ocean and valid collision/depth along complete route. |
| NI-FLIGHT | Three ordinary-input home takeoff → destination water landing → slow taxi successes in baseline conditions; no pose/physics bypass, recoverable go-around, no nonfinite or unstable flight. |
| NI-TIME | Each of those three direct flights is 45–75 s airborne; start/end events, actual distances/speeds and berth-to-berth times retained. |
| NI-JETTY | Barrel/plank construction visible in actual Unreal views; stable floating motion, clear shore link and measured close approach achieved without collision or assistance. |
| NI-RETURN | At least one destination departure and return landing at home through normal controls; existing home boarding/exit still works. |
| NI-VISUAL | Actual aerial, distant approach, cockpit final, taxi entrance, jetty waterline and beach views inspected; limestone, canopy, depth colour and jetty read coherently; user review recorded separately. |
| NI-PERF | Current packaged route profiled, including simultaneous island visibility and jetty motion; report settings/hardware and baseline deltas. Preserve the master native 90 Hz target; mono screenshots/timings are not headset evidence. |
| NI-DELIVERY | Explicit saves/Blueprint compiles, fresh reopen, required C++ build/tests if changed, current cook/package content check, launch and played route evidence; exact build path and rollback recorded. |

Existing physical PSVR2 testing is user-reported complete and is not a prerequisite for
independent implementation. Do not invent new headset performance or approval of this new
island. Record device-specific evidence gaps accurately without repeatedly asking the user
to repeat old checks. The island remains incomplete if a required flight, visual, delivery or
performance gate is still failing; a parked attempt is not a passed gate.

## Durable working contract

The `NEW-ISLAND` block in GAME-STATE is the only live queue for this feature. It records stage,
accepted source/config/map/package, exact next action, evidence, attempts, rejected ideas,
open issues and editor ownership. Update that block in place after each meaningful step and
before any handoff/compaction. Put detailed receipts in a linked audit, not repeated paragraphs
above the queue. Decisions changing timing, dimensions, scope or acceptance belong in the
decision log there and in this brief when they change a requirement.

Work through [the runbook](NEW-ISLAND-RUNBOOK.md). After repeated failed iterations, use the
project's bounded diagnostic loop, preserve the best result, record the failure and move to
independent work. Preserve newer user authorizations over historical cap instructions; do not
silently reset counters after compaction or use a failed art trial as reason to abandon the trip.
The reusable prompt tells a fresh agent exactly where to resume.
