# Current client evidence and rendered flight — 6 September 2026

The current Unreal project passes a rendered isolated takeoff, circuit and engine-off water landing. The gate runner now consumes explicitly selected native campaign receipts instead of returning five unconditional pending rows. This is desktop physics and integration evidence; the complete lagoon journey, AAA appearance, Sense operation and 90 Hz acceptance remain open.

| Result | Evidence |
|---|---|
| Rendered Chaos flight PASS, cycle1/3 | Unreal5.8.2 PID8400, D3D11/SM5, native0, one exact test, zero native warnings/errors; all launch-bound inputs unchanged |
| Controlled flight | Climb target36.792s; circuit360.003degrees at111.764s; engine cut111.764s; stable water landing160.964s; wall164.244s |
| Envelope observed | Peak50.627m/s,120.483m; minimum altitude−0.135m; pitch−0.017..11.433degrees; roll−0.495..24.837degrees; no water-force clamps |
| Actual completed physics |127,587 finite ordered trajectory records; maximum physics step0.005555556s; production body and source-default1400kg data; normal input-router commands; detached on completion |
| Recovery CURRENT_PASS | Original launch-bound46b4601e build receipt from the recovery archive still validates against all current canonical build inputs and products. The later central receipt was not substituted or restamped. |
| Other three campaigns UNVERIFIED | Teleport and gangway omit subsequently added recovery-source bindings; older boarding has no compiled-build receipt binding. The selected historical gangway FAIL remains visible. |
| Host controls PASS |27 synthetic receipt controls,13 catalogue/selection controls,7 retained-build controls; no engine started by these checks |
| Current host aggregate |48 PASS /11 FAIL /70 SKIP across129 rows;30/30 automated tests retain valid current evidence,2/5 separate campaigns current; no fresh full engine suite, capture or performance run |

The trajectory was opened and reviewed. The aircraft follows a smooth circuit and a controlled unpowered descent. The test's stable-wet landing is not a stop, mooring, return to the dock, a player flight or a populated-island collision test. Native rendering initialization proves this client uses the renderer; this physics fixture does not supply environment screenshots or visual acceptance.

![Native flight trajectory](raw/gates/p3-campaign-reader/rendered-flight-trajectory.png)

## What changed

`scripts/game/client_campaign_evidence.json` selects each receipt by exact path and SHA256. The read-only consumer checks native identity, canonical project/map/run, PID and process lifetime, redirects, source/config/assets/compiler products, scene proof, current file hashes, output freshness, actual rendering initialization and native terminal result. It launches no engine, scans no latest directories and does not edit native payloads. A complete current native failure remains FAIL; stale, missing or contradictory evidence cannot become PASS. Whole-game acceptance stays separate.

`campaign_build_provenance.py` uses the existing strict canonical compiler validator unchanged. An explicitly selected retained receipt must have the exact original launch-bound bytes, still match today's complete source and products, and predate the original launch. Only its read location differs. Negative controls reject changed source/product hashes, an omitted source, wrong original hash, future proof and a launch without a time zone.

`run_chaos_client.ps1` performs one explicit attempt in a fresh campaign/cycle directory. It validates compiled provenance, freezes current inputs, owns the actual process and output drains, records native completion and has a630-second bound. The gate runner never invokes it. Cycle1 passed; no repeat is needed.

The initial reader inspections and failed time-zone check remain in the archive. PowerShell JSON can produce Int64 and UTC DateTime values; treating those as Int32-only or parsing a culture-formatted DateTime string again gave false refusals. The final checks preserve integer types and UTC/offset semantics. The production validator has no synthetic-test bypass.

## Remaining adapter work

The host report retains the existing failures. `capture_shots.ps1` targets the journey map but its no-performance-actor prerequisite currently consumes old removal/lighting receipts. Seven static MCP review images remain a separate visual FAIL and cannot be relabelled as runtime/stereo capture. Track B must provide fresh native production-map/world/collision evidence and a current explicit absence-of-gen:perf proof before the capture adapter can consume it.

`rebuild_world.ps1` and legacy WORLD/LEVEL receipts still describe L_Island. The current journey world has288 actors and separate accepted navigation, canopy, instrument and recovery changes. Do not regenerate the old map over that world or accept legacy success booleans as current world proof. `LOOP.packaged`/`BUILD.provenance` consume the older51-check package_runtime.json; the newer journey package/checker and current startup campaign have distinct contracts. Their integration belongs with the current package proof; package p2-recovery-1 remains retained and startup's old campaign stays parked3/3.

The next gameplay repair is the new-pass gangway pose normalization work. Keep real collision and the original tolerances; no fourth attempt under the parked Pass2 campaign.

## Reproduce the checks

From the game repository:

```powershell
& scripts/game/current_client_campaigns_selftest.ps1
& scripts/game/client_campaign_gate_selftest.ps1
python scripts/game/campaign_build_provenance_selftest.py
& scripts/game/run_gates.ps1 -SkipBuild -SkipCapture -SkipPerf
```

The retained-build control deliberately uses this checkpoint's original receipt and current products; later source changes should invalidate it. Host gate output is not a new native execution. The preserved manifest lists160 copied payloads/39,778,046 bytes, each verified byte-for-byte. Binary Content packages are bound in the original launch manifest and are not duplicated here. Recovery's native producers remain in the [recovery audit](../2026-09-06-recovery/README.md).
