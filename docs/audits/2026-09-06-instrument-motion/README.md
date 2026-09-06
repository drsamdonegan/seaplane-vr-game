# Actual instrument component motion — 2026-09-06

The five production instrument components follow completed Chaos motion and recover
correctly after a real data stall. The first focused native execution and all nine
Journey regressions pass. This closes a component integration gap; moving rendered
visibility, physical controls, the full lagoon journey and AAA/PSVR2 acceptance remain open.

The only shipped behavior change is the mooring action notice: “Mooring released” or
“Mooring secured at berth.” It confirms the action without describing a transient reset
state. The earlier taxi telemetry retained the previous wording, but source inspection
shows that the visible notice already expires after eight seconds. There was no evidence
of an indefinitely visible notice. Reset acknowledgement and control barriers are unchanged.

## Native evidence

Read-only Unreal MCP in owned editor 27612 inspected the production world, then exported
the actual Panel, five needles, DATA flag, DataAsset, parents and local transforms through
`audit_instrument_binding`. It checked one presenter, nonphysical visual components,
the complete saved world and all 1,079 content packages. The final inspection was clean.
Normal close was ignored; only the verified owned process was then terminated. This MCP
inspection preceded the C++ build and binds the prior runtime DLL; it is saved-asset evidence.
No assets or world properties were changed. Host hashes after native tests confirm all
1,079 packages still match that baseline.

The existing `SeaplaneVR.Journey.PresentationMath` test now also creates a real native
Chaos world, loads the production DataAsset and seven saved meshes at those audited
poses, and runs the actual flight model and `USeaplaneInstrumentComponent`. Normal
router engine, throttle, pitch and yaw commands produce the motion. After initial setup,
the test does not inject body transforms, velocity, forces or telemetry.

Across 1,080 frames alternating 60/90/120 Hz, it independently converts completed SI
telemetry to the five readings and dial angles, compares actual needle world transforms,
and checks visibility and nonphysical state. All five needles traverse measurable ranges.

| Channel | Observed range | Accumulated needle travel |
|---|---|---|
| Airspeed | 0.111–68.477 knots | 115.555 degrees |
| Altitude | 328.084–504.375 feet | 7.933 degrees |
| Vertical speed | 0–3,302.270 ft/min | 135.000 degrees; correctly clamps at the printed scale |
| Heading | 0.001–47.870 degrees | 125.142 degrees |
| Sideslip equivalent | −25.022–19.667 degrees | 267.161 degrees |

Stopping the actual physics producer while advancing the presenter past its 0.5-second
freshness limit hides the needles and shows DATA INOP. This presentation update leaves
the completed body state and controls unchanged. A real neutral reset produces fresh
instrument data before controls rearm, and the next completion retains valid readings.
These checks supplement the existing synthetic conversion, invalid-clock and wrap cases.

The fixture is dry and has gravity disabled. It manually sequences the component/physics
boundaries and runs with NullRHI. It does **not** verify world tick scheduling, rendered
pixels, a full printed-scale sweep, realistic flight, mapped player input, tracked hands,
stereo readability or hardware performance. RPM remains INOP.

## Build and execution record

| Invocation | Result |
|---|---|
| Initial authoring / build 1 | Exact text replacement stopped on mixed line endings before C++ writes. The shell incorrectly continued to a successful no-op build: zero actions, 1.23 seconds. This was not a new-test pass. |
| Build 2 | Native failure, exit 6: conditional parent operands were different component pointer types. The failed header is reconstructed and verified against the captured prebuild hash and byte count. |
| Build 3 | Narrow common `USceneComponent` parent fix; PASS, four actions, 9.21 seconds. |
| Focused native execution 1 | PresentationMath PASS, PID 32604, 0.141862 seconds; 1,080 observations, zero test warnings/errors, native exit 0. |
| Broader Journey batch | All nine identities PASS, 0.198497 seconds total, zero test warnings/errors, native exit 0. |

No further repetition of the passing scope is needed. The initial host authoring failure
is described retrospectively; its original transient stdout exists only in the conversation.
Both build logs, the unused tool-method draft, exact failed header, source revisions,
native reports, MCP discovery/inspection results and process closure are retained.

Current compiled provenance:
`0ee62a664e1bb286aa46622db36e6644a592ad95172ed0e41e48b0ac952b9fb9`.
Production map remains
`ff410933ff46e82279ddff1ed554f0033dd00a880684194b1fdbe0140ef64ceb`;
the gangway approach fixture remains
`67342b71feaa9557113d0a28603160fb458f1e07ad24afbbf29a635be3b91a22`.
All owned editor/test processes have exited. No Blender change was needed for this item.

The catalogue remains 37 identities: 27 editor/common, three legacy client tests and
seven required rendered campaigns. Adding the native helper header enlarges the bound
source inventory, so all seven selected rendered receipts now read UNVERIFIED. Their
historical outcomes are retained, including isolated flight PASS and Taxi FAIL. Nothing
was relabelled as a current rendered success, and no capped campaign was repeated.

Next work is rendered moving/stereo cockpit evidence, actual engine/RPM and tracked
control behavior. Final taxi stopping, populated departure/landing/return/mooring/exit,
current packaging, visual quality and PSVR2 performance remain required. Water, foliage
detail, departure-depth survey, powered taxi and old startup/gangway caps stay parked.

The archive retains 54 payloads totalling 11,883,619 bytes. `manifest.json` lists exact
hashes; `verify.py` checks both disk and actual Git-index bytes. `index-verification.json`
records the result. The archive excludes runtime binaries; the compiled provenance
records their hashes and the source/build inputs needed to reproduce them.
