# Retained scene repair operation

Source prepared in isolation. This operation has not been executed by its author.
It creates no actors, maps, assets or physics overrides.

Register fixed `scripts/game/repair_journey_rotations.py`, function
`main(target, mode, run_id, previous_run_id='', fixture_run_id='')`. The equivalent
environment keys are `SEAPLANE_ROTATION_TARGET`, `MODE`, `RUN_ID`,
`PREVIOUS_RUN_ID`, `FIXTURE_RUN_ID` (each with that prefix), and
`SEAPLANE_ROTATION_EVIDENCE`. Evidence must be the fresh fixed
`gates/mcp/<run_id>/builder.json`. Targets are `FIXTURE` or `PRODUCTION`; modes
are `REPAIR` or `AUDIT`. Load the exact clean target first. No caller-supplied
asset path or arbitrary transform is accepted.

1. FIXTURE REPAIR requires the retained map `b5837cf3…cf868d` and data
   `d4530e1e…e8a9`, with every payload in archived `repaired-save-reopen` intact.
   Both actual actor poses must independently read pitch90/yaw0/roll0; the full
   existing scene must pass the explicit nonaccepting before-state contract.
   Repair sets the two existing actor rotations to pitch0/yaw90/roll0, raises
   only the fixture Start from208 to210cm from the measured probe2, and replaces
   the exact old WorldSettings identity tag with the new desired v2 identity.
   All other locations, local transforms, actor/component identities, collision,
   packages and lights are preserved. Save/reload runs strict semantic checks.
2. Restart and run FIXTURE AUDIT with that repair run as `previous_run_id`.
   Require fresh PID, unchanged current map hash, immutable repair inputs,
   all scene checks, basis proof, and no map save. Then call the normal fixed
   fixture `AUDIT` operation to produce its canonical schema consumed by the
   client launcher. Do not run source-changing work between REPAIR and fresh
   AUDIT; the repair's inputs must still match.
3. Review that new normal fixture AUDIT and update the existing fixed
   `navigation_scene_contract.FIXTURE_AUDIT_RUN/SHA` pins to it. This is an
   explicit integration dependency; this source commit intentionally does not
   invent future successful receipt hashes.
4. PRODUCTION REPAIR requires retained diagnostic candidate `a79d9cf5…c8dc`,
   every `failed-assembly-1` payload intact, and the new fixed fixture run.
   Prove the full266+7 scene against the exact old identity and two independently
   observed bad rotations before any write. Set only those two actor rotations;
   production Start location remains the source-derived beach position. Advance
   its WorldSettings identity solely because its prerequisite fixture identity
   changed. Full107 components, protected actors/materials/water/light/defaults,
   bidirectional gangway and actual mooring checks remain required.
5. Restart and run PRODUCTION AUDIT against that repair. This is the retained
   candidate's new composition checkpoint, not a fourth ASSEMBLE or recreation.

Result schema `journey-rotation-repair-v1` contains `target`, `mode`, `run_id`,
`pid`, `map`, `before_map_sha256`, `map_sha256`, `authored_sha256`, `input_sha256`,
`rotation_contract`, `orientation_readback` keyed by both exact actor paths,
and full before/after scene checks. Success is `result=PASS`, `ok=true`,
`status=SAVED_WORLD_ROTATIONS_VERIFIED_RUNTIME_PENDING`, always
`acceptance_eligible=false`. Fresh AUDIT additionally has
`repair_predecessor_run_id` and `fresh_process_audit=true`.

The independent orientation proof contains native XYZW, expected XYZW and all
three native transformed basis columns. A normalized quaternion with the wrong
pitch/yaw permutation fails. Nine host controls pass against actual archived
maps/probe data, including archive corruption, wrong source/margin/rotation and
same-process/stale-map audit refusal; the eight pure quaternion controls pass.
Actual editor persistence, registration, client spawn, contact, boarding,
physical gangway STOW, takeoff and PSVR2 remain the root's execution gates.
