# Populated Journey integration — 2026-09-05

The boarding/flight runtime checkpoint `0226ddbf` is integrated in G as `c6ace44`,
with native prompt presentation `7bc4ff3` and aircraft presentation `f1900c7`.
Build 1 passed all 45 actions (637.08 seconds). The first presentation build,
build 2, failed Unreal Header Tool parsing of the inline nested-struct array
declaration. Correction `6668edf` separates the declaration; build 3 passed all
eight actions (13.73 seconds). All original build logs and results are retained.

The focused run at 16:04 Sydney, PID 28924, passed exactly twelve expected
editor-context identities with native exit zero, zero test errors/warnings,
fresh adapter evidence, and unchanged source/configuration/binary hashes.
The wrapper is `scripts/game/run_journey_integration_checks.ps1 -Cycle 1`.
Its full report, input bindings and raw engine output are retained under
`journey-integration/focused-1`; `manifest.json` binds the archived bytes.

This verifies component integration in the populated checkout. It does not
verify the production map, rendered prompt/animation, boarding route, Sense
bindings, frame pacing, packaging or visual quality. Actual input and aircraft
Blueprint asset creation through Unreal MCP is the next operation.
