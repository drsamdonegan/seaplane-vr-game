# Current automated inventory and remaining client campaigns

The existing automated suite now requires the exact 24 registered editor/common identities
and its three legacy client identities. The validator, PowerShell preflights, source-file
bindings, manifest and gate consumer all agree on these 27. Unexpected, missing, duplicate,
stale or substituted tests remain failures. `allow_unexpected_tests` remains false.

The 14 added editor identities are Journey AnalogReleaseContract, SeatTransformContract,
GangwayMath, MooringBinding, MooringPolicy and PresentationMath; Physics AdapterExecution,
TorqueComImpulse, FlightComponent and CommandBridge Queue, Epoch, Validity, ResetBarrier and
Retirement. Their eight additional test source files are explicitly bound, together with the
existing complete runtime/config/content snapshots. Current source and independent review
found no rendered-viewport prerequisite for these editor tests; actual execution is pending.

All 30 required identities also include these separate client campaigns:

| Identity | Required context |
| --- | --- |
| SeaplaneVR.Flight.ChaosJourney | Standalone independent aircraft, fresh isolated flight world, completed Chaos trajectory and native report |
| SeaplaneVR.Journey.ClientBoarding | Rendered flat near-berth fixture, real focus and mapped input, fresh authored/source-bound evidence |
| SeaplaneVR.Journey.ClientGangway | Separate physical six-part gangway fixture, obstruction and actual own-window focus loss |

`required_client_campaigns.json` names them explicitly. The whole gate runner always emits
their three `TEST.<identity>` rows as SKIP/UNVERIFIED and `TEST.journey_coverage` as FAIL, even
when another stage aborts. `TEST.coverage` describes only the automated 27. This prevents a
27-test result from standing for all 30, and does not reinterpret old custom reports. Current
campaign evidence integration remains next-pass work. No campaign is automatically launched
here; ClientBoarding stays at its existing three-cycle cap. The fixed boarding launcher does
not support the distinct gangway test.

LOOK consumption now reads only `renders/journey` and requires the exact current production
map, native loaded-map proof and an eligible manifest before grading. The producer currently
marks those fields unverified, so all 55 metric identities remain present but UNVERIFIED.
The sibling old-map shot_stats consumer still needs its production binding update. Retained
`renders/game` pixels are historical; all thresholds and four PERF identities are unchanged.

Validation is host-only: existing coverage mutation controls now use 24+3 exact fixtures;
client catalogue controls reject missing/duplicate/wrong-context/automatic-launch entries and
never accept forged PASS data. No Unreal build, test, capture or fourth client run occurred.
