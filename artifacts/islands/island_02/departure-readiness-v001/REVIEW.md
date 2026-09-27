# AAA194 — measured turning space; departure remains open

The current playable remains `new-island-velocity-1`, including the softer, broader
cliff caustics and the original island's refreshed cliffs, water and detailed canopy.
This stage changed no art, assets, physics, C++, production configuration or launcher.

The actual uninterrupted desktop PIE journey passed normal home walking, boarding,
ramp stowing and mooring release, followed by `OUTBOUND_LANDING_PASS` and
`TAXI_IN_PASS`. Airborne time was **59.65755 completed-physics seconds**. All 2,143
flight/taxi samples had finite, valid completed physics and ready controls. The 276
arch-passage samples stayed within 0.346 m of the centreline. `actual-arch.png` is the
native cockpit capture inspected during that journey; the shaded limestone, clear
arch opening and turquoise lagoon remain readable. A still does not prove temporal
or headset quality.

## Two rejected turning pilots

The prior AAA193 ten-second close berth remains a valid earlier result. Its proposed
3 m radius departure arc was only geometry, with no steering demonstration. Before
attempting that berth this stage measured actual idle-power turning in deeper water.

Before each trial, four complete circular paths of radius 3/6/10/20 m cleared all
5,328 conservative swept-component queries per circle, including the earlier 25 cm
base and interpolation margins. These prescribed circles **did not bound the real
startup, heading-braking and coasting path**. Do not use this static-circle check as
sufficient preflight for another control trial.

- **Trial 1 failed its heading stop.** It rotated 410.981 degrees after cutting the
  engine at 340.153 degrees. All 138 actual clearance samples, each with 80 part
  checks, were clear. A circle fit to its full-rudder 60–300 degree samples gave
  radius 7.408 m, with 1.189 m maximum radial residual. This is diagnostic, not an
  exact radius, minimum possible turning radius or accepted departure path.
- **Trial 2 failed its movement envelope.** Earlier counter-rudder with the engine
  still idling improved angular braking but prolonged forward travel. The plane
  crossed local Y=192 m; the guard cut the engine, then it coasted as far as
  approximately [-42.24,206.19] m. Three of 162 actual clearance samples flagged
  `PropHub`/`PropDisc` boxes against `StaticMeshActor_380` near shore. This is a
  conservative clearance failure, not proof of exact mesh impact. It finished at
  377.678 degrees. The full-rudder portion fitted 8.255 m radius with 0.555 m maximum
  residual. No success is claimed from its improved final heading.

Both pilots stopped normally, released injected controls and unregistered their
callbacks. Final native readback was stationary, engine off, 14 wet probes, finite
and ready; all 80 component queries were clear. No transform, force, velocity,
focus, input guard or physics override was used. No new jetty arrival, outward arch
passage or return flight was attempted. `arrival-pilot.py` and `berth-config.json`
were prepared but **never run**; their hypothetical 3 m exit premise is unproven.

## What the new evidence changes

`departure-review.png` plots both actual paths and 943 native terrain rays across
both sides of the berth (762 hits, 2 m spacing, +3 to -15 m). Both sides shoal toward
the beach. Missing ray hits are not proof of depth; the grid is not continuous
clearance. It does not justify moving the accepted jetty or reshaping the beach.

Next, use the recorded engine wind-down, yaw inertia, full movement bounds and
terrain to plan **the entire approach, turn and coast** before another native pilot.
Evaluate an outward-facing or angled arrival with swept aircraft clearance, or
validate an earlier engine-cut/counter-rudder schedule in a sufficiently spacious
area that includes its whole stopping path. Keep normal controls and the accepted
scene; do not repeat the unmodified 340-degree cut, the trial-2 powered heading hold,
or a tight 3 m berth turn. A fitted circular radius is not a viable path guarantee.

## Preservation

Editor 21400 stopped PIE and closed normally with recorded OS exit **0**. The fresh
625-actor world exactly matched the delivered baseline before and after, normalizing
only transient pointer addresses. All 26 protected runtime/source files and the
external launcher selector remained byte-identical. The temporary dispatcher was
restored. Stage helpers are unregistered and guarded to closed PID 21400; future use
requires deliberate reinspection and rebinding.

`native-evidence.zip` contains 41 native files with verified per-file hashes in
`evidence-manifest.json`, including failed trials and their exact executed sources.
`route-summary.json` separates passed flight/taxi checks from rejected turn checks.
No packaged-input, motion-video, manual/headset, performance or whole-AAA acceptance
is claimed. The full goal remains active; PR/LFS publication remains separate.
