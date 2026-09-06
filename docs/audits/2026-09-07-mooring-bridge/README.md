# Mooring request bridge, 7 September 2026

The existing Chaos adapter now accepts a bounded semantic mooring request and
requires explicit game-thread completion before resuming controls. Native tests
pass. This is the adapter protocol: the production flight component, player,
zone, constraint application and recovery have not yet been connected.

## Behavior

A capture/release edge travels in a new neutral epoch through the existing fixed
SPSC command queue. The consumer rejects invalid, expired or regressing requests,
counts each accepted event once and returns a body-generation/epoch/sequence/kind
token in completed output. Repeated substeps repeat the observation, not the event.
Passive flight/water physics continues while controls stay neutral.

The adapter refuses same-frame application and neutral resume before explicit
game-thread completion. A token can complete only once. A newer reset, rejected
publication, faulted output or callback retirement revokes permission. The callback
never dereferences a player, zone or constraint. `CompleteTransition_External`
records completion; it does not apply a scene operation on behalf of its caller.

## Results

- Editor build1 PASS176.04s, with the existing recovery `SetBase` deprecation.
  The first host proof command used a noncanonical snapshot path and was refused.
  The unchanged original canonical pre-build snapshot produced valid proof without
  another build. Exact executed source versions are retained under `executed-1`.
- Review added immediate revocation on a pending producer fault and its native
  negative control. Editor build2 PASS18.21s. Current compiled proof:
  `ba7551091437adacb5372b470cf792f8f3d25b948103fb495e757ad2e3e1ebfa`.
- Focused physics1 exits0: eight successful tests, seven clean and one
  FlightComponent warning from an external Google HTTP timeout. Zero errors.
  AdapterExecution and ResetBarrier are clean. Duration2.474628s.
- Broader PID27112 exits0:27/27 clean, zero warnings/errors, inputs unchanged.
- The actual solver/adapter completes100 alternating capture/release tokens,
  observes103 events including cancellation, rejected-publication and retirement
  controls, and preserves the neutral/rearm barrier across integration substeps.
  These are100 transitions, not100 physical capture/release cycles. Explicit
  external frames drive the isolated test; no player fade or scene capture runs.

All1,081 Content packages match the existing keel-pressure baseline. No asset,
map, Blender source, rendered campaign or package changes in this sub-item.
The earlier fresh production MCP observation remains in the
[mechanics/inertia audit](../2026-09-07-mooring-primitives/README.md).
Production still uses the six-axis rigid world fixture.

`payloads.json` retains30 payloads (6,768,115 bytes), including both build snapshots,
executed source versions, focused/broad reports and complete adapter evidence.
Five active source bindings, all Content and the six unrelated tracked modifications
are verified against disk; `verification.json` also records actual Git index/LFS
verification. Rebuildable binaries are omitted with their hashes retained.
The engine emitted a relative adapter report path. The archive recipe was corrected
to normalize it without resolving the Saved junction; a verified misplaced copy
and its empty parent directories were removed. The native report was unchanged.

Next implement the production flight-component ingress/hold/completion path and
actual tick scheduling, then the native zone/component, fade, live berth/exit
clearance, boarding/gangway and recovery connections. Follow
[MOORING_IMPLEMENTATION](../../vr/MOORING_IMPLEMENTATION.md). Preserve every parked
campaign cap, including flight3/3. Full populated return, current packaging,
PSVR2/Sense, AAA visual approval, moving stereo and native90Hz remain required.
