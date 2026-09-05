# Pitch trim — runtime and mapped controls passed

6 September 2026, Unreal 5.8.2. Goal remains active. This is a cockpit-control increment;
it does not certify the full lagoon journey, physical PSVR2 or visual quality.

Holding PageUp/PageDown now adjusts persistent elevator trim through the real input
router, validated command queue and Chaos solver. Both buttons cancel. Release holds
the setting; menu/focus/control resets stop the rate and require actual release before
rearming, while retaining the setting. A recreated body starts at zero. Full stick in
either direction retains full authority. The cockpit reports applied trim from completed
physics telemetry. Current Data Asset candidates are +/-0.25 normalized elevator bias
at 0.05 units/second, rather than calibrated S.21 trim hardware. Current VR B/Y mappings
still require actual Sense interaction-profile verification.

## Verification

| Check | Result |
|---|---|
| Editor build | PASS, 30 actions, 426.55 seconds, native exit 0 |
| Real FlightComponent | PASS, 0 errors/warnings; custom +/-0.2 limits and 0.04 rate prove data-driven values, mixed frame intervals agree with completed solver time (0.022667 measured trim), both stops/release/reset/recreation/full-stick override |
| CommandBridge | All 5 PASS, 0 warnings; malformed/out-of-range trim rejected, trim-only input non-neutral, reset/resume cannot carry trim, stale trim expires |
| Journey editor tests | All 6 PASS, 0 warnings |
| Fresh Unreal MCP fixture audit | PASS, editor PID33660; actual trim fields match compiled defaults; 6 actors, no dirty packages, map/data unchanged |
| Host evidence controls | 39 PASS; synthetic verifier checks, no Unreal gameplay claim |
| Rendered mapped ClientBoarding, trim campaign cycle2 | PASS, PID37588, native exit0, 11.865 seconds, 0 errors/warnings, inputs unchanged |

Rendered evidence covers ordinary mapped resume/board/calibrate/pitch/release, then trim
up to 0.030063, both-button cancellation, trim down to 0.00001033, release hold, menu
with PageUp held, resume with PageUp still held (rate remains zero), actual release/new
press, and final release at 0.030047. These events describe software keyboard events
through PlayerController/Enhanced Input in a real foreground rendered fixture. They do
not prove physical keyboard/Sense input, pixel readability, cruise trim or shore traversal.

The new trim sub-item uses `journey-trim-p2-20260906`, separate from the completed boarding
repair campaign. Cycle1 refused before starting a process because I passed the UE install
root to a launcher that expects the `Engine` subdirectory. Cycle2 corrected that argument;
no runtime source or threshold changed. No cycle3 was needed. Keep both outcomes.

Fresh audit SHA256: `eaf8c185a491a6397d1ba74d6143031563da49cb5c4a558d19ce84ad652baf4f`.
Fixture map remains `12cde18511c6aef95a1130893244d4ebf2ff598fa5ab7572dda1d9ef3217faaf`;
Data Asset remains `d4530e1e456abdb29bd7ca310c7543ba85f52968739b30ea4a92f4ce4a17e8a9`.
The fixture's historical v2 airframe/hydrodynamics identity is preserved. New trim fields
receive a separate exact native readback/default comparison in the current DLL-bound audit.

`manifest.json` hashes 44 retained raw payloads, including the exact native source bytes,
build provenance, focused results, fresh MCP audit and both client attempts. No scene or
asset mutation was needed. The old immediate diagnostic path does not implement trim.

An incidental run of the legacy fixture-identity host selftest reported 10 passes and
2 errors: its positive cases require older saved fixture bytes. The current v2 native
audit above passes against the actual saved map/data; the legacy selftest was not changed
or counted among passing controls. A full current aggregate has not been rerun.

## Package status

Two trim packages now exist; see [build/startup evidence and launch instructions](../2026-09-06-pitch-trim-package/README.md).
`p2-trim-1` passes all19 scoped shore checks. The metadata-corrected `p2-trim-2` builds
but its foreground readiness failed; startup is parked3/3. The prior `p2-boarding-canopy-1`
remains historical. Full packaged PSVR2 flight/return/recovery, cruise trim stability,
moving gangway acceptance, teleport/reset, AAA visuals and device performance remain open.
