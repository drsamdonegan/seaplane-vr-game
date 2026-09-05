# Journey integration follow-up — 2026-09-05

This extends the earlier populated-checkout integration archive without changing
its build 1–3 or focused-1 evidence. Thirteen raw files (770,059 bytes) were copied
from G's completed gates. `manifest.json` records each source path, SHA256, byte
count and expected raw Git blob identity; `.gitattributes` disables newline
conversion. No DLLs or report web UI are included.

| Attempt | Observed outcome |
| --- | --- |
| Build 4 | C++ compilation completed, then linking failed on `UMotionControllerComponent` because the test module lacked an explicit `HeadMountedDisplay` dependency. Native build exit 6; wrapper exit 1. UBT reported 48.94 seconds. |
| Build 5 | Bootstrap failed because `EngineRoot` / `SEAPLANE_UE_ROOT` was absent. Wrapper exit 1; UBT did not start, so there is no UBT duration or native build result. |
| Build 6 | Editor build succeeded with five actions, including the native navigation audit helper and test-module DLL link. Native/wrapper exit 0. UBT reported 23.93 seconds. |

The subsequent focused run used PID 17272 at 16:52 Sydney (06:52 UTC), loading
`/Engine/Maps/Entry` with `-NullRHI -NoHMD`. Exactly twelve expected editor-context
identities succeeded with zero test errors/warnings and native exit zero. The
original verification reports fresh report/adapter evidence, unchanged bound
inputs and no timeout. The adapter's before/after source/module hashes match.
Its runtime engine identity is `5.8.2-56702186+++UE5+Release-5.8`.

The exact identities, individual timings, command arguments, input bindings and
raw output are retained in `journey-integration/focused-2`. The report's
0.129329-second total is test execution time, not process startup or build time.
The manifest independently reconciles the report's twelve names, states and
counts with the wrapper verification, without rerunning the engine.

This is editor component integration evidence. It does not execute the
client-context `ClientBoarding` or `ChaosJourney` fixtures. Compiling the native
navigation helper does not prove an import or its corner-stream readback. The
production map, route, rendered controls, PSVR2/Sense, graphics, packaging and
frame pacing remain outside this archive's acceptance scope. Historical input
bindings describe this completed run, not a claim that later checkout bytes are
unchanged.
