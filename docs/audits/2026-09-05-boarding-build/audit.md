# P1.I isolated boarding editor build

**PASS on cycle 2 of the three-cycle limit**, UE 5.8.2, `SeaplaneVREditor Win64 Development`.
Native exit 0, wrapper exit 0, `Result: Succeeded` and `EDITOR_BUILD_DONE` identify the exact
B project. The engine owner explicitly authorized this build window after closing Unreal,
then separately authorized only the two new focused automation identities.

Command from `C:/Users/User/Desktop/seaplane-vr-boarding-spike`:

```powershell
& ./unreal/SeaplaneVR/BuildScripts/BuildEditor.ps1 -EngineRoot 'C:/Program Files/Epic Games/UE_5.8' -Configuration Development -NoUba
```

The unchanged wrapper passed `-WaitMutex -NoHotReloadFromIDE -NoUBA` and ran its installed
engine API audit. Sparse build scripts and the enabled project Gauntlet plugin were
materialized from unchanged base `259744d040dcb7f12b0ea7742f9ca8dabb9751ed` in B. This was a
first build in that isolated checkout, followed by the incremental correction build.
The installed editor executable is shared; project modules and intermediate output are in B.
No G source, content, configuration or binaries were written by this task.

| Cycle | Compiler result | Time reported by UBT |
|---|---|---:|
| 1 | Failed, native exit 6. Five C4458 parameter-shadow errors and one test-only C2248 protected-access error. | 116.46 s |
| 2 | Succeeded, native exit 0. New runtime module and test module compiled/linked; editor target metadata written. | 21.22 s |

The only compile corrections were in three candidate files:

- `SeaplaneJourneyAircraft.cpp` / `.h`: rename method parameters from `Owner` to
  `ControlProducer` because UE treats shadowing `AActor::Owner` as a compile error.
- `SeaplaneSeatMathTest.cpp`: create the raw-key fixture through public
  `FInputKeyEventArgs::CreateSimulated` / `UPlayerInput::InputKey`, then obtain the state through
  public `GetKeyState`. Direct access to `GetKeyStateMap` is protected in UE 5.8.

The new input, explorer, game-mode, seat transform and automation sources all compiled.
No force model, hydrodynamics, inherited router, default mode, required-test manifest or
module dependencies changed. The host structural/preservation check was repeated after
those corrections and remained **38/38 PASS**, including eight negative controls.

Raw cycle logs, target receipt, module map and project descriptor are archived here with
SHA-256 verification in `build-verification.json`; `* -text` preserves their bytes. The report
also binds exact new source hashes, the host report, unchanged build inputs and produced
module DLL hashes. DLL/PDB payloads remain local build outputs and are not archived in Git.

The focused run used the B project, `/Engine/Maps/Entry`, `-NullRHI`, `-NoHMD`, unattended
editor context and only `SeaplaneVR.Journey.`. Both exact identities below were discovered
and reported Success with zero errors and warnings. The child exited 0 in 24.83 seconds,
the report was fresh, and bound source/config/module inputs matched before and after.
`focused-1/verification.json`, raw native/stdout logs and `report/index.json` preserve evidence;
`run-focused.ps1` is the exact one-off isolated runner. Its final console summary uses an
ordered dictionary with Select-Object and displays null fields; the saved JSON and independent
readback contain the actual checked results. No rerun was performed for that display defect.

- `SeaplaneVR.Journey.AnalogReleaseContract`: PASS.
- `SeaplaneVR.Journey.SeatTransformContract`: PASS.

**Not verified:** live input contexts, actual PSVR2 bindings, fade timing, seat late update,
collision/fixture behavior, boarding/exit in a map, packaged journey or visual quality.
No broad suite, interactive editor/PIE, content/MCP operation or required-test manifest change
was performed. The engine window was released immediately after the focused child exited.
