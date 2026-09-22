# AAA146 waterline capture-start investigation

AAA145 was progress: it delivered the reviewed shoreline. This bounded follow-up
investigated the recorded144.1361ms frame/119.6247ms GPU anomaly before changing art.

All seven prior captures have their maximum frame time at row0. Those rows process
about80,000 additional timing stamps. The installed UE5.8 CsvProfiler source shows
that its development capture benchmark defaults on, runs10,000iterations of four
timed scopes, and emits80,000begin/end timestamps. The existing csvNoProcessingThread
option places processing on the game thread. Source path/hash and line references
are in initial-diagnosis.json; no engine code or game assets were edited.

One owned run used the same current package and waterline camera for benchmark
on600/off3600/on600frames. All4800actual CSVcamera positions/directions matched.
The on phases have80,327/80,304processed timestamps at startup; the off phase has
maximum386. The two on frame maxima occur at row0:15.1034ms and14.4364ms. Off-phase
median/p95/max frame times are10.00015/10.309/14.2116ms; maximum is row60. Off GPU
median/p95/max is9.9922/10.1724/11.0264ms. No frame exceeded20ms; two off frames
exceeded11.111ms. All raw rows, first8samples and later samples remain available.

This confirms a benchmark-induced startup workload and its removal from the
control measurement. It does not prove that the benchmark alone caused the older
144ms anomaly; that event did not recur. It does not prove smooth played flight,
stereo90Hz or headset quality. Median differences between phases are not a causal
optimization claim. No rendering quality was reduced, and no game performance fix
was invented to address a measurement artifact.

For future captures, set csv.Benchmark0 and keep screenshots/camera changes outside
timed samples. The runbook now records this. The actual control screenshot was opened
and retains the delivered waterline scene and caustics. The package, map,24selected
assets,9archiveexecutables/containers,19unrelated/31external files and2launchers
remain exact. Runtime21572 exited0; no GPU owner or authoring listener remains.
The original full archive audit is linked; unchanged history was not fully rehashed.

Continue NI-AAA with remaining reference-led art and user review. The existing
entrance-support edge requires a broad submerged-form concept if revisited; the
AAA118..120 minor normal/rock/erosion trials are exhausted. Do not repeat this
unchanged timing loop or claim the final user/played/stereo gates passed.
