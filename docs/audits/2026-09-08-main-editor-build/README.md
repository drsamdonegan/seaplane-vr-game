# Main editor rebuild after controls integration

The main checkout's `SeaplaneVREditor Win64 Development` build passes all 61 actions
for source commit `4eb2c0f9`. Native execution takes 2,030.65 seconds and completes
at 16:39:06 Sydney. Both project DLLs, module metadata and target receipt have
recorded SHA256 fingerprints. Build output is retained; compiled binaries remain
local generated files.

The build uses the normal API audit and native build entry point, with a two-action
limit and BelowNormal priority. The log confirms that limit. It names the UBA local
executor while individual actions are labelled NoUba; no remote execution or editor
session is started. One owned compiler receives a 20-second Normal-priority probe,
then returns to BelowNormal. The probe does not establish the cause of the initially
slow compilation. No job is restarted on an observation timeout.

Warnings remain: 25 C4305 float-conversion warnings in the merged code and one
C4996 deprecation warning. This is a successful build, not a warning-free build.
The tested controls source is preserved without unrelated warning cleanup.

The controls checkout's actual report is included separately: all 17 focused
Journey/prompt tests succeed with no failed, skipped or warning-bearing tests.
The full runtime/test source matches that controls commit, but this report is not
a rerun against main's newly built modules. Main's focused checks remain pending
the headset handoff. Full physical flight, landing, current combined packaging,
stereo performance and AAA quality remain unaccepted.

The live isolated headset game is preserved. Its performance observations during
06:05:15–06:39:06 UTC overlap this CPU build and cannot be treated as clean timing
measurements. No Unreal editor, automation session or Blender process is opened.

Next: finish and verify the ongoing main push; after the controls task releases
the GPU, run the focused main checks and inspect the current cliff graph through
Unreal MCP. Beach and cliff quality remain the art priority. Grove detail is deferred.
