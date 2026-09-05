# Full-suite attempt — 2026-09-05, before consumer correction

`scripts/game/run_gates.ps1 -NoUba` ran from 11:45:32 to 11:53:18 Sydney time,
taking 466.064 seconds and exiting 3. No skip flags were requested. **Not all required
stages executed:** performance capture was refused because background GPU utilisation
was 18%, above the 10% admission limit. This is an attempt duration, not an accepted
complete-suite timing or performance measurement.

The [archive manifest](2026-09-05-full-suite/archive.json) binds 29 copied files
(14.18 MB), including the untouched [original report](2026-09-05-full-suite/latest.pre-correction.json),
[original timing](2026-09-05-full-suite/timing.original.json),
[log](2026-09-05-full-suite/full-suite.log), current test evidence and images.
All **106 unique gate identities and full values/notes** are retained in the report and
the [untruncated table](2026-09-05-full-suite/gate-rows.md).

| Evidence | Observed result |
|---|---|
| Original gate rows | 71 PASS / 32 FAIL / 3 SKIP, before correction |
| Current named automation | Coverage 13/ 13; product 12 PASS / 1 FAIL: `SeaplaneVR.Flight.Smoke` |
| Current look checks | 34/ 55 PASS; 21 FAIL |
| Cove shot | 15 PASS / 5 FAIL |
| Island shot | 8 PASS / 6 FAIL |
| Aerial shot | 11 PASS / 10 FAIL |
| Required visual/journey outcome | `G-VISUAL` and `G-JOURNEY` remain UNVERIFIED |

The three reported skips are `WORLD.collision`, `G-VISUAL` and `G-JOURNEY`. The original
timing field `required_stages_skipped:false` is preserved byte-for-byte; it must not be
interpreted as proof that every required stage ran. The
[execution-semantics record](2026-09-05-full-suite/execution-semantics.json) records
`skip_flags_requested:[]`, `all_required_stages_executed:false` and
`performance_stage_outcome:REFUSED_BEFORE_CAPTURE`.

## Known performance-consumer defect

After `PERF.run` was refused, the consumer still read
[historical P0.A2 performance evidence](2026-09-05-full-suite/perf.latest.historical-rejected.json).
It displayed CPU 0.865 ms as PASS, GPU 20.907 ms as FAIL, render 19.536 ms as FAIL and
frame p99 22.595 ms as FAIL. **All four numeric rows lack current accepted evidence;
the CPU PASS is false for this attempt.** The archive deliberately retains those
original rows as evidence of the defect. Its reported counts are not corrected or
accepted gate totals. Consumer correction is separate work, not retroactive validation
of these timings.

## Preserved visual and test evidence

The [capture manifest](2026-09-05-full-suite/shots/_manifest.json) binds these exact
canonical PNGs; all three hashes were checked against the manifest during archival:

- [Cove from water](2026-09-05-full-suite/shots/ue01-cove-from-water.png)
- [Island from sea](2026-09-05-full-suite/shots/ue02-island-from-sea.png)
- [Aerial into cove](2026-09-05-full-suite/shots/ue03-aerial-into-cove.png)

The [55 look checks](2026-09-05-full-suite/look.current.json) and
[current 13-test coverage report](2026-09-05-full-suite/test_coverage.json) are archived with
the four producer runs' evidence, reports, logs and available trajectories. This keeps
the suite's automation run distinct from the earlier 13-test checkpoint.

The [15 null-mode screenshot controls and separate physics functional probe](2026-09-05-null-mode-diagnostics.md)
remain diagnostic evidence outside this canonical suite. The current level audit is
separately hash-bound in `archive.json`; an inventory is not a visual, performance or
playable-journey pass.

Archive verification compared every copy with its source bytes and checked report
counts, unique identities, test outcomes, look counts and image hashes. Archive-local
`.gitattributes` uses `* -text`; the PNGs additionally use Git LFS. No originals,
runtime, harness, assets or source files were changed, and no commit was made.
