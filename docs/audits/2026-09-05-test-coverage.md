# Required test coverage checkpoint — 5 September 2026, 10:10 +10:00

The clean editor build succeeded and all ten required identities ran in their correct
contexts. Coverage is **PASS**; product correctness is **FAIL**: nine tests passed and
`SeaplaneVR.Flight.Smoke` failed. This is evidence for the checkout before null-mode work,
not a claim that later source changes retain these results.

The serial command was `scripts/game/run_test_coverage.ps1 -TimeoutSec 900`.
It used a clean build because prior build provenance was absent. The build completed
38 actions in 143.85 seconds. Seven EditorContext tests passed, then three separately
owned ClientContext runs executed: Flight.Smoke failed, Input.Pass0Replay passed and
Smoke.ChaosLifetime passed. Each test report, launch log, input/output binding and flight
trajectory is retained in [the archive](2026-09-05-test-coverage/archive.json).

Flight reached approximately 21.0 m/s and 1.1 m altitude. The three reported failures were
the 40 m/s and 100 m within 60 s target, return to water by 170 s, and nose-up response
(maximum pitch 1.3 degrees). The runtime physics/test-clock defects already assigned to
P1.H remain relevant; these numbers are a failing diagnostic, not an accepted flight model.

Nineteen coverage self-tests and the PowerShell mutation-during-run rejection control
passed. The coverage composer distinguishes completed evidence from passing tests and
rejects missing identities, wrong contexts, stale or altered inputs, and failed launches.
The focused gate consumer correctly reports TEST.coverage PASS and the named flight FAIL.

The clean build changed runtime binary hashes. Earlier capture and level-audit records
are now historical checkpoints until refreshed against the new binaries. The focused
`run_gates.ps1 -SkipBuild -SkipCapture -SkipPerf` run is archived; it is not the complete
timed suite. Its missing visual-row inventory is being repaired separately. Diagnostic
null modes, complete-suite timing, G-VISUAL and G-JOURNEY remain outstanding.
