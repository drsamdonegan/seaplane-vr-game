# Pass 2 boarding transition — 6 September 2026

**Rendered `SeaplaneVR.Journey.ClientBoarding` passes in cycle 3**, PID28648:
native exit0, zero test errors/warnings, 6.71 seconds of observed interaction,
all bound source/assets unchanged and redirected logs finalized. This is a flat
development fixture, not the island shore route or PSVR2 acceptance.

The actual mapped-input sequence verified initial release and resume, restored
walking/ground support and on-foot contexts, a separate boarding press, faded
seated calibration, another explicit confirmation, seated S/pitch input, and
neutral release. Holding one F press cannot skip the next confirmation.

| Attempt | Result | Finding |
|---|---|---|
| 1 | Refused before launch | Old fixture audit bound an older runtime DLL. |
| 2 | Native FAIL, PID28616 | Resume, ground support, contexts and held F all passed. Boarding then suspended at the first seat-follow transition with `Completed aircraft physics pose unavailable`. |
| 3 | Native/host PASS, PID28648 | Both tick prerequisites are established at aircraft selection, before the boarding frame is queued. Exact current-frame pose validation remains enabled. |

`AVRExplorerCharacter::SetApproachAircraft` now installs the input-producer and
seat-follow dependencies. They remain across exit/reboarding and are removed on
aircraft replacement or EndPlay. `BeginSeatFollow` no longer adds those dependencies
from inside PrePhysics Tick. Missing-pose failures now log native frame, completed
frame, validity, callback and epoch before suspending.

The SeaplaneVREditor Development build and all six focused Journey editor tests
passed before the final client attempt. Unreal MCP refreshed the saved fixture audit
in fresh editors5376 and16928; both audits passed without changing map/data bytes.
The production map retains SHA256
`466e7f6de1dbe01187c04c4d546ed13b16f31c13d4928cc766255ca051d6e2c5`.

`manifest.json` lists25 retained payloads: original failures, exact before/after
runtime source, native client reports/logs/results, fresh MCP audits and build/test
proof. The previous runtime source was recovered from the already retained build16
archive and matched against cycle2's exact input SHA256. No old receipt was rewritten.

The separate gangway obstruction/focus-stop campaign, full beach-to-flight route,
current packaged journey, PSVR2 controls, device performance and reference-quality
visuals remain open. A new package is being built separately with canopy and this fix.
