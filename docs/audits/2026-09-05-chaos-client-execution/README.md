# Actual Chaos client flight checkpoint

`SeaplaneVR.Flight.ChaosJourney` passed in the isolated B project with UE 5.8.2, native exit 0, no automation errors and unchanged source/config/module bindings. This is a real six-degree-of-freedom Chaos body driven through the production command router and synchronous solver adapter. It is a flat-water physics test with a feedback pilot, not a player-controlled shore journey, visual review, performance result or PSVR2 test.

Client 2 used PID 12424 and run ID `b-chaos-client-2`. Its fresh result and full trajectory report:

| Measurement | Observed |
|---|---:|
| Reached 40 m/s and 100 m altitude | 36.7891 simulation seconds |
| Completed 360.0004 degree airborne circuit | 111.8280 seconds |
| Engine cut | 111.8280 seconds |
| Two seconds of stable wet landing | 161.0222 seconds |
| Maximum speed / altitude | 50.6264 m/s / 120.4812 m |
| Minimum centre-of-gravity altitude | -0.1353 m |
| Maximum nose-up pitch | 11.4337 degrees |
| Observed completed physics records | 321,808 |
| Final solver callback sequence | 321,825 |
| Largest observed interval / physics step | 0.0222222 s / 0.00555556 s |

All original climb, landing and floor thresholds stayed unchanged. The circuit and stable unpowered landing add checks. No water-force clamp or nonfinite state was accepted. The managed body was detached before destruction. Time comes from observed completed solver boundaries; the test checks the actual pulled body pose and velocity against the completed publication. It does not teleport or inject body velocity after spawn. Gravity was -980 cm/s², mass 1,400 kg and all production data properties are serialized in the result.

The 19 warnings are missing optional S21 visual mesh packages in sparse B. The aircraft ran as its managed physics box plus old cockpit proxy; no aircraft visual acceptance follows. The blank world has no environmental simulation collider, and the aircraft itself must have a real simulation shape. There is no rendered timing or headset evidence from this NullRHI run. The separately retained adapter cadence tests cover their own synchronous 60/90/120 Hz/hitch fixtures; this client run does not establish production frame pacing.

Client 1 failed before spawning the aircraft because its initial preflight mistook the gameplay debugger rendering component's collision flag for an actual simulation shape. Its failed report and empty trajectory remain intact. The corrected preflight reads registered physics objects and actual shape simulation flags, without named exceptions, and positively checks the spawned body. Its first compile exposed a missing full Chaos scene definition; that build failure is retained in the adjacent journey-mooring audit. The include-only correction compiled and all 11 focused physics/journey tests passed before client 2.

An attempted client-2 host launch refused a missing sparse-checkout map before creating an engine process. `client-2-input-refused/refusal.json` records it. The unchanged 8,484-byte map was materialized from the matching base Git LFS object, SHA256 `50cdd0a1b05562495e1443b8890f70f3e88be2c7d4a17f48f9588c3ca3206caf`, then the fresh client ran. No main-tree asset was modified.

`client-2/runtime/trajectory.csv.gz` preserves the exact 85,814,028-byte CSV as a lossless archive; the raw local file remains available but is excluded from ordinary Git. Its uncompressed hash is recorded in `trajectory-archive.json` and verified by decompression. All other payloads retain original bytes. `manifest.json` binds the archival payloads; run launch/verification files retain the full source and binary input bindings at execution. Subsequent source changes make this an immutable historical checkpoint, not a current-source pass.

No required-test catalogue or product gate was changed. Remaining integration includes the populated island, actual aircraft art, reviewed bow socket and gangway/berth, visible boarding prompts, player input, physical Sense tracking/calibration and full rendered/headset verification.
