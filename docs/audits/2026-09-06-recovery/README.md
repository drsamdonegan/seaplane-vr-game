# Manual shore and aircraft recovery — 6 September 2026

Scoped desktop recovery PASS, campaign cycle 2 of 3. This does not establish a
complete playable PSVR2 journey or the AAA visual target.

Open the menu and hold Reset for 1.5 seconds. On desktop this is **Escape, then
hold R**. Recovery returns the existing player rig to an authored beach point and
the same aircraft to its original berth, under a full fade. It clears seat
calibration, engine/throttle/trim, velocities and native force accumulators;
retains the aircraft, tracked rig, components and dock constraint; then waits for
completed neutral physics and safe footing before restoring movement.

The runtime refuses blocked beach or berth destinations and live external
constraints. Tracking/focus interruption holds the transaction under fade and
requires explicit confirmation. Held Reset cannot retrigger across menu changes.
The existing gamepad top-button and Touch B candidates remain unverified for Sense.

## Evidence

- [Physics dependency](../2026-09-06-recovery-core/README.md): committed `e4a7de2`;
  twelve actual Chaos resets at 60/90/120 Hz, queued native force/torque, invalid
  target/live external constraint refusal, preserved mass/collision and retired
  callback checks. Native test passes with zero warnings.
- Unreal MCP PREFLIGHT/APPLY1 in PID 30628 adds one runtime TargetPoint tagged
  `seaplane-recovery:shore` to production and a new recovery test map. Each has
  288 actors. All other production actors and all unrelated Content are preserved.
  Fresh AUDIT1/2/3 verify complete saved worlds; latest PID 22132. Blender asset
  changes were unnecessary for this gameplay item.
- Production map SHA-256:
  `4549fc4516e0c5a985c608350e5bc3bce9c311fdcc060fd123c3ebabd33c7d9c`.
  Recovery fixture:
  `7087172423cb559fa0d3b0a0eb432c2db3754d6bf402451b4f1aa4eaa28f4fc2`.
  The parked gangway fixture remains
  `67342b71feaa9557113d0a28603160fb458f1e07ad24afbbf29a635be3b91a22`.
- Integration build 2 fails an ambiguous `ACharacter::SetBase(nullptr)` call;
  the explicit primitive-pointer overload fixes it. That build also followed a
  refused inventory snapshot and has no valid provenance claim. Its failed source
  and log are retained. Builds 3 and 5 pass; both nine-test Journey batches pass
  with zero warnings. Build 6 only refreshes inventory metadata, with no native
  code change. Final editor provenance:
  `46b4601e2b1e523e1c693742db30249cc6cbeab3d29bee2f90c10a005752e88b`.
- Client 1, PID 25704, reports three successful returns in 31.739 seconds but
  emits ten `COLLISION PROFILE [Custom] is not found` warnings. Its berth query
  result is superseded. The body has per-channel overrides; recovery now queries
  the actual object type and response table instead of a nonexistent profile.
- Client 2, PID 24260: native/host **PASS in 34.416237 seconds**, native exit 0,
  **zero warnings**, every bound source/config/asset unchanged. It verifies mapped
  boarding and engine/trim, real beach and berth obstruction/refusal/removal, an
  injected displaced/inverted moving aircraft under fade, three returns with
  body generations 2/3/4, neutral thrust/trim, zero pending retirements, retained
  rig/components/constraint, the held Reset barrier and actual own-window
  minimization before commit. The interrupted fourth request remains held;
  restoring focus is not claimed by this test.
- Host controls: 54 client evidence checks, 23 coverage checks and 7 campaign
  inventory checks pass. There are 27 editor/common tests, 3 legacy clients and
  5 separately required current campaigns: 35 identities. The aggregate campaign
  evidence adapter remains UNVERIFIED. No broader green result is inferred.

Native source: `RecoveryWorldSubsystem.h/.cpp`, explorer routing and
`JourneyClientRecoveryTest.cpp`. Scene authoring: `scripts/game/recovery_scene.py`
through Unreal MCP `recovery_scene` with explicit saves and fresh audit.

The first author editor's shutdown and second editor's startup overlapped by
approximately three seconds. No MCP operation or mutation overlapped; the second
editor was the sole owner during AUDIT1. Subsequent sessions wait for confirmed
editor exit before launching another owner. Raw logs preserve the timing.

## Limits and next work

The native shore screenshot was opened and reviewed. It still shows coarse,
repetitive cliffs, a simple beach/water boundary, sparse canopy at eye level and
placeholder pier/aircraft forms. **AAA visual acceptance remains FAIL.** References
continue to govern style and rough island/lagoon shape, with flexible dimensions.

Recovery currently reuses the fixed berth fixture. Automatic deep-water/crash/
inversion/bounds/timeout detection, safe-air recovery, compliant mooring, actual
focus restoration, physical Sense/comfort and 90 Hz acceptance remain open.
Returning the gangway to its original BOARD pose does not fix or prove STOW.
Gangway and packaged startup campaigns remain PARKED 3/3; neither was retried.
Next work is the Pass 2 exit review and explicit carry-forward of parked defects.

## Development package

`p2-recovery-1` passes BuildCookRun in418.40 seconds and strict host verification:
51 files,1,607,929,485 bytes;1264 cooked packages including nine maps,27 input
packages and all three teleport preview dependencies. It contains the tested
recovery runtime and production shore marker. No new packaged startup or physical
PSVR2 run was made; the old startup campaign remains parked3/3.

Archive:
`C:/Users/User/Desktop/seaplane-vr-game/gates/journey-package/build-p2-recovery-1/archive/Windows`

Desktop launch from the game repository:

```powershell
& scripts/game/launch.ps1 -PackagedBuild "C:/Users/User/Desktop/seaplane-vr-game/gates/journey-package/build-p2-recovery-1/archive/Windows" -Flat
```

Keep the game window focused, release controls, then press F to resume. Walk with
WASD; hold T and press Enter for teleport. F boards/confirms sitting. Seated:
I engine, Up/Down throttle, WASD pitch/roll, Q/E rudder, PageUp/PageDown trim.
Escape opens the menu; hold R for1.5 seconds to recover to shore. Release R before
another reset. Departure remains blocked by the separately parked gangway defect.

`manifest.json` hashes each retained raw log, native report, screenshot, source
snapshot and package receipt. Package binaries remain in the development archive;
their individual hashes are retained in the package receipt. Native screenshots
are source evidence, not reference-quality artwork.

Archive verified:245 raw payloads,206,840,684 bytes; every size and SHA-256 matches.
