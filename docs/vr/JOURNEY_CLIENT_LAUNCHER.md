# Bounded rendered ClientBoarding launcher

`scripts/game/run_journey_client.ps1` runs one exact `SeaplaneVR.Journey.ClientBoarding` attempt against the checkout containing the script. It does not build, author assets, change focus, retry, or update the canonical test inventory. Use it after the compiled active-water getter and a successful fresh fixture `AUDIT` receipt are available and the root engine owner has released the window.

From the populated game checkout:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/game/run_journey_client.ps1 `
  -Campaign journey-boarding-20260905 -Cycle 1 `
  -FixtureAudit gates/mcp/<completed-fixture-audit>/builder.json
```

The receipt path above is a placeholder for actual completed evidence. The engine directory comes from `SEAPLANE_UE_ENGINE_ROOT`, explicit `-EngineRoot`, or this checkout's `scripts/game/env.json`. The latter must also name this checkout's canonical project. An explicit engine path points to `UE_5.8/Engine`, not its executable. The project and working directory always derive from the launcher's own checkout.

Each campaign allows explicit cycles 1–3. The launcher executes one cycle only and refuses any pre-existing cycle or Saved result directory. A failed attempt is retained; investigate it before requesting the next permitted cycle. There is no automatic retry loop or evidence deletion.

The actual command line is recorded in `gates/journey-client/<campaign>/cycle-<N>/manifest.json`. It uses the dedicated map with `?game=/Script/SeaplaneVR.SeaplaneJourneyGameMode`, `-game -flat -NoHMD -DisablePython -windowed -ResX=1280 -ResY=720`, the exact test and unique run ID. The installed UE 5.8 `PythonScriptPlugin.cpp` `IsPythonEnabled()` explicitly handles `-DisablePython` at lines 115–118. This prevents editor authoring Python startup in the rendered client; native error checks remain unchanged. It supplies neither `-NullRHI` nor `-unattended`, and opens the intentionally interactive window normally. Keep that real window foreground, with F/S released and the mouse still. If focus is unavailable, the native test records its failed prerequisite after its bounded wait. No activation event or private state is synthesized.

The native test has a 45-second watchdog; the wrapper allows 120 seconds for client startup, execution and shutdown, with at most 10 seconds per bounded cleanup/drain wait. The wrapper retains the actual process handle before waiting, requires a non-null native exit, and terminates only that owned child on timeout or launcher failure. It records the PID and native start/end times before reading reports. The launcher owns its .NET stdout/stderr copy tasks and disposes their file streams after completed EOF, before hashing. Engine/render failure, process timeout and missing reports remain failures even when a log happens to contain a completion string.

Before launch, the harness checks the fixture map/data and every source/asset binding in its actual AUDIT receipt. It also snapshots all project runtime/test source and configuration, relevant plugin sources/binaries, the runtime/test/XR modules and build receipt, the engine executable, all canonical input assets, aircraft/material/derivative assets and its own scripts. It rechecks both file hashes and source/asset inventories after the process exits. This binds the observed run; the preceding build's own receipt remains responsible for proving which sources were compiled.

A PASS requires all of the following together:

- Unchanged input bytes and inventories, native exit zero, and fresh log, stdout/stderr, Automation `index.json` and the uniquely owned `Saved/Automation/JourneyClientBoarding/<run-id>/result.json`.
- Exactly one successful Automation identity, explicit error/warning fields, consistent aggregate counts and no error entries.
- A successful client result with the same PID/map/test, verified active flat-water event and the final mapped boarding/calibration/neutral-release consequence. Broader acceptance flags remain false.
- Matching exact Automation and client completion log records, the native test-exit marker and no native error/assertion in the log or redirected streams.

Warnings remain visible and are counted rather than silently erased. Failure outputs stay in their original paths. Readable files are hashed; unreadable files are recorded under `finalization_errors`, preserving the native exit and original failure and saving the final manifest. A passing client result is also copied byte-for-byte beside it. No historical result is reused or converted into a current pass.

The host controls are independent of Unreal:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/game/journey_client_evidence_selftest.ps1
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/game/journey_client_io_selftest.ps1
```

Observed preparation result: **39 host controls PASS**, including missing/null error fields, wrong/extra identity, aggregate mismatch, false success, wrong PID/map/result path, missing water/terminal proof, stale/future files, changed/missing source and real retained-handle native exits 0 and 7. No Unreal client has been launched by this source-preparation task. Actual foreground behavior and the rendered boarding sequence remain for root's engine execution.

Root's actual `journey-boarding-20260905/cycle-1` client failed with native exit 255 and a failed Automation result after spawn was refused. Its old wrapper then left `manifest.json` INCOMPLETE because a `Start-Process` redirect writer still locked stdout during finalization. That historical run remains unchanged. The correction adds **8 host I/O controls PASS**: real hidden native exit 255, complete 300-line stdout/301-line stderr, completed drains, ordinary file hashing, unsuppressed error text, and a readable failure manifest with a deliberately locked output. The corrected rendered client and Python-disable behavior still require the next actual engine run.
