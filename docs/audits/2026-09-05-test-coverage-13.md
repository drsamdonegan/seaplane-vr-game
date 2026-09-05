# Required 13-test checkpoint — 5 September 2026, 11:14 +10:00

The clean editor build and all thirteen required test identities completed in their correct
contexts. Coverage is **PASS**; product correctness is **FAIL**: twelve tests passed and
`SeaplaneVR.Flight.Smoke` failed. The composite SHA-256 is
`693124d54468eba5ba23d2094a78f9cf211dbbc414b4dfe4b0c6b5ab446a1d63`.

Ten editor/common tests passed, including the new
`SeaplaneVR.Diagnostics.NullModes.ConfigContract`, `HashContract` and `ScopeContract`.
Three separate client runs followed: `Input.Pass0Replay` and `Smoke.ChaosLifetime` passed;
`Flight.Smoke` failed. The null-mode contract tests do not establish that a rendered runtime
diagnostic applied its intended effect; those captures and effect acknowledgements are
separate evidence.

Flight reported maximum speed **21.0 m/s**, altitude **1.1 m** and nose-up pitch **1.3 degrees**.
Its three errors were the 40 m/s and 100 m within 60 s target, return to water by 170 s,
and nose-up response. The complete failing report and owned trajectory CSV are retained.

The [archive manifest](2026-09-05-test-coverage-13/archive.json) records 21 copied files
(3,142,135 bytes): the coverage composite, required-test manifest, build provenance,
complete coverage/build log, four child evidence files, their reports and launch logs,
and the flight trajectory. Every copied file was verified byte-for-byte against its
source and independently rehashed against the manifest. The local `.gitattributes`
contains `* -text` to preserve those exact bytes through Git.

This is an immutable historical checkpoint of the source/content/binary bindings recorded
inside the evidence. Later changes require a fresh live run; they do not alter this result.
No stale focused gate snapshot is included. This checkpoint does not establish full-suite
timing, visual acceptance, a current package or the PSVR2/Sense journey.
