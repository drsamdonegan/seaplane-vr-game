# Recovery physics dependency — 6 September 2026

Scoped PASS, cycle 1. Editor build 535.44 seconds; native FlightComponent test
0.149715 seconds, one success, zero warnings/errors, process exit 0 (PID 30036).
Build provenance d45102fb38fe3a376d90899eff491c38d49b8f2d5ee64fb65797b062562aa8ba.

The real Chaos test rejects malformed targets and an external actor's live constraint
without moving the body or neutralizing the pre-existing command. After release, twelve
resets at 60/90/120 Hz clear queued native force/torque, velocities, engine and trim;
retain the actor/root/components, mass and collision settings; start exactly one new body
generation; wait for completed neutral acknowledgement before controls; and leave zero
pending retirement tickets after completed steps. Existing trim, buoyancy and teardown
assertions remain in the same required test identity.

This commits a physics primitive. It does not establish mapped player Reset, destination
clearance, tracked-rig return, automatic hazards, packaged recovery, Sense, or full journey
acceptance. The previous teleport package does not contain this new source.

All original log/report/source bytes are in raw/ with SHA-256 in manifest.json.
