# Performance consumer correction — 2026-09-05

The full-suite attempt preserved in [the suite audit](2026-09-05-full-suite.md) refused
performance capture at 18% background GPU use, but the old consumer still graded four cached
numbers. Its CPU PASS was invalid. Raw evidence is retained without rewriting that history.

`scripts/game/run_gates.ps1` now emits all four metric identities as SKIP / UNVERIFIED when
the current producer fails, refuses, has no fresh eligible summary, or is skipped. Cached
numbers appear only in explicitly historical notes. A current successful ordinary producer
with a fresh eligible PASS summary may still produce numeric PASS or FAIL against the same
budgets. Diagnostic output cannot qualify. This does not provide a source-bound cache format;
`-SkipPerf` therefore cannot promote a cached result.

Validation: 24 focused host controls passed in Windows PowerShell 5.1 and PowerShell 7,
including failure, refusal, stale, skipped, diagnostic, malformed and successful cases.
The existing proxy budget calculation is preserved (`Round(9.5 * .85, 2)` is 8.07 here).

The focused `-SkipBuild -SkipCapture -SkipPerf` aggregate contains 106 unique identities:
65 PASS / 31 FAIL / 10 SKIP. All four numeric performance rows are SKIP / UNVERIFIED.
Exact test coverage remains 13/13 PASS (product 12 PASS / Flight FAIL). The level audit
correctly becomes stale after the consumer script hash changes. Its pre-change bound archive
remains valid historical evidence; P1.B will replace the world and require new world evidence.
This focused aggregate is not a replacement full suite or a performance measurement.

Frozen implementation SHA-256:

- run_gates.ps1: `3175a7b8a6d8192321b6fbab3844949c02825a0e9fdc7ec9307627e43016dd75`
- perf_gate_selftest.ps1: `d0bbf51774426e4a8ac9291aee8a29bd03b1c34f19887c7e6dbd00af8aa20b18`

Clean performance acceptance remains parked on ambient GPU load. No product gate is promoted.
