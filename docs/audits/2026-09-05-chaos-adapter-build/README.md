# Isolated Chaos adapter build/test checkpoint — 2026-09-05

The combined B sources **compile**, and all five command/lifetime protocol tests
**pass**. `SeaplaneVR.Physics.AdapterExecution` **fails** during its neutral reset:
the dry, zero-gravity probe falls asleep before it can be armed. The adapter's
`BodyUnavailable` check rejects the sleeping body. It remains inactive; no physics,
flight, runtime, boarding, performance or PSVR2 acceptance is claimed.

This checkpoint follows bridge commit `0e271620a98305b906d322635216728a1f95c5f6`,
the exact R plant/kernel integrations at `4691b4a5f60cb7dcd5b3c94d7661b839c58db243`
and `c89e7b8ccc36e71d9494e2c90b5b1f215c4b06ef`, and execution-probe commit
`3bd2d30587c995b0796166a2560a46fd4cbd421a`. The final bounded fixes add an empty
PreSimulate override and preserve setup callback records. The live flight component
still never creates the adapter. The R plant sources were not altered by this work.

## Actual bounded runs

All builds targeted this isolated `SeaplaneVREditor Win64 Development` project,
using installed UE 5.8.2-56702186, `-NoHotReloadFromIDE` and `-NoUBA`. The executor
banner still names UBA, but individual compile/link actions are marked `[NoUba]`.
No hot reload, test/editor process overlap, MCP, full suite or G write occurred.

| Build | Owned wrapper PID | Start/end UTC | Result |
|---|---:|---|---|
| 1 | 20820 | 04:18:58–04:20:46 | PASS, UHT and 36 actions; native build 107.88 s. |
| 2 | 22888 | 04:23:18–04:23:30 | PASS, empty PreSimulate override; 11.44 s. |
| 3 | 23896 | 04:27:47–04:27:59 | PASS, setup diagnostics; 11.18 s. |

| Focused run | Owned editor PID | Start/end UTC | Actual result |
|---|---:|---|---|
| 1 | 34244 | 04:21:59–04:22:16 | Native 3 assertion; no final test/spike report. Five protocol successes appear in the log only. |
| 2 | 16224 | 04:24:08–04:24:23 | Native 255; fresh six-test report, five PASS / one FAIL. |
| 3 | 29796 | 04:28:42–04:28:57 | Native 255; fresh six-test report, five PASS / one FAIL; exact reset fault captured. |

Run 1 reached `ISimCallbackObject::OnPreSimulate_Internal`'s base assertion at
`Chaos/SimCallbackObject.h:324`. UE 5.8's `HasSimulationCallback` includes
PreIntegrate callbacks and its shared loop still calls PreSimulate. An explicit
empty override resolves that assertion; all force work stays in PreIntegrate.

The fresh run-3 report records Success, zero errors and zero warnings for each:

- `SeaplaneVR.Physics.CommandBridge.Queue`
- `SeaplaneVR.Physics.CommandBridge.Epoch`
- `SeaplaneVR.Physics.CommandBridge.Validity`
- `SeaplaneVR.Physics.CommandBridge.ResetBarrier`
- `SeaplaneVR.Physics.CommandBridge.Retirement`

These remain protocol tests. The actual solver lifetime and force tests did not
reach their acceptance exits.

## Measured reset evidence

Run 3 uses max substep `0.005555556155741215 s`, maximum four steps, a 1000 kg dry
box and a 60 Hz external interval. Its initial reset produces these actual records:

| Callback | Solver start time (s) | Delta (s) | Faults |
|---:|---:|---:|---:|
| 1 | 0.01666666753590107 | 0.005555555845300357 | 0 |
| 2 | 0.022222223381201427 | 0.005555555845300357 | 0 |
| 3 | 0.027777779226501785 | 0.005555555845300357 | 1024 (`BodyUnavailable`) |

All three ran off the game thread, in the physics context, and were observed after
integration. They carry generation 1, epoch 1, input/reset-ack sequence 1 and
waiting-for-resume true. The body readback is asleep. The completed solver time is
`0.03333333507180214 s`. This demonstrates the callback split and fault at this
single setup interval; it does not establish complete 60/90/120 Hz or hitch runs.

The probe intentionally stops after the rejected reset. The known-thrust impulse,
GT final-pose assertion, runtime old-API baseline, repeated body recreation and
world/scene retirement scenarios therefore remain **UNVERIFIED**. No sleeping-body
check or fault was weakened to obtain a pass. The three-run cap was reached and
the engine window was released after confirming no editor process remained.

The next narrow correction should make the dry timing fixture explicitly
never-sleep, with actual setting readback, then rerun unchanged timing/impulse/
retirement expectations. Production sleeping-body activation remains a separate
adapter integration requirement; a fixture setting cannot pass that requirement.

## Evidence boundaries

`run-focused.ps1` uses fresh per-cycle directories, an exact six-identity report
check, native exit/timeout checks, a fresh spike JSON and before/after SHA256 of
required sources, config, project descriptor, loaded module files and build
metadata. Runs 2/3 have unchanged inputs and fresh exact-identity reports; both
correctly classify FAIL. The spike also records its actual engine version and
before/after source/module SHA1 values. Current modules/target metadata are copied
alongside these records; no DLL, PDB, map or content package is archived here.

`manifest.json` binds the archived payload bytes. `.gitattributes` preserves those
bytes. This is an immutable historical checkpoint if later source changes occur;
it is not perpetual evidence for the current checkout. No required-tests manifest,
gate budget or product acceptance row was changed.
