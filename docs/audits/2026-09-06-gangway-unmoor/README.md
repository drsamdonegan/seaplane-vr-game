# Full gangway stow and fixture release — 2026-09-06

**Scoped PASS on client attempt 2/3. The complete game remains unfinished.**

The rendered `SeaplaneVR.Journey.ClientUnmoor` test boards and calibrates through
the real Enhanced Input mappings, raises the gangway through the full 90 degrees,
then releases the fixed dock constraint through mapped M. It observes all six scene
and four native collision transforms, actual clearance, held-key barriers and fresh
completed neutral physics. It starts at the dedicated fixture approach, not the
production shore. No asset or saved map was changed.

| Evidence | Result |
|---|---|
| First client, PID9156 | FAIL at near-vertical scene rotation; native255,9.954766s, unchanged bound inputs |
| Editor build1 / build2 | PASS28.83s/4actions and55.24s/7actions |
| Focused GangwayMath | PASS0.011958s;0 test warnings/errors |
| Fresh serial MCP audits, PID38388 /9556 | Both complete worlds, supported clear fixture start and all1,079 Content packages match; clean production map restored |
| Second rendered client, PID20044 | PASS11.545367s native duration/11.538733s wall; native0;0 test warnings/errors; bound inputs unchanged |
| Final native consequences | STOW90degrees; mooring released; reset epoch2→3;255 distinct completed frames after release; neutral controls; held/released M does not recapture |
| Current selected campaigns | Unmoor CURRENT_PASS; the other five are stale or missing current bindings, despite historical passes |

The second client's stow is observed at frame3886, while still moored. M is pressed
at3986; actual release and the new epoch are observed at3987. Controls are initially
not ready during reset, then ready at4141 with M still held. At4242, M is released,
the constraint remains released and completed neutral physics continues.

## Runtime correction

The installed Unreal `FQuat::Rotator` branch uses a near-pole threshold that maps
orientations just below90degrees to exactly90. `USceneComponent` converts its incoming
quaternion to a rotator and regenerates its stored transform from that value. This
explains why the previous short raise passed but the complete raise faulted.

The hinge has one known pitch axis. `SeaplaneGangwayPose::SetHingeRotation` supplies
that pitch through the public `FRotationConversionCache`, then uses the ordinary
scene movement path to update descendants and physics. It retains the0.02cm and
0.0001rad pose limits, finite/rigid validation, clearance sweeps and motion authority.
It does not ignore collision bodies or widen a tolerance to hide the mismatch.

The native regression constructs a registered transient hierarchy. The ordinary
quaternion move at89.95degrees reproduces the mismatch.2,001 corrected moves across
89..90..89degrees preserve both the relative and child world transforms. Existing
float-conversion, quaternion-sign and real-error boundary controls also pass.
The rendered client supplies the separate four-native-body and constraint proof.

## Harness and scope

`ClientUnmoor` is an explicit sixth required rendered campaign. The inventory is
36 identities:27 editor/common,3 legacy clients and6 campaigns. No automatic client
launch or historical re-stamping was added. The previous passing ClientGangway receipt
is explicitly selected in place of the old failed Pass2 receipt, but is correctly
reported STALE after this source/build change. Its original focus result remains
historical evidence; it is not a current whole-journey pass.

Host checks:64 completion/negative controls,28 selected-reader controls,13 gate
controls and23 coverage controls pass. The first coverage check failed because it
still expected five campaigns; that assertion was updated to six and the next check
passed. Initial MCP discovery ran before the listener was ready and was refused.
On the second editor, discovery succeeded but a host `$LASTEXITCODE` check falsely
aborted before description; the pure PowerShell status check was corrected. These
host failures are retained; neither launched an extra native client attempt.

Both audit editors ignored a normal close request. Only each verified-clean owned
PID, checked against executable and process start, was then terminated. Both client
processes exited natively. No owned engine or Blender process remains. The fresh
production map is still `ff410933ff46e82279ddff1ed554f0033dd00a880684194b1fdbe0140ef64ceb`;
the fixture is still `67342b71feaa9557113d0a28603160fb458f1e07ad24afbbf29a635be3b91a22`.
Final build provenance is `ead348cfc69de8ba6c0985d5f99e571246c593021bb8c01b73d0e19a773fbb7c`.

This is still the fixed-world dock fixture, not section9.7's compliant tether.
Taxi/takeoff in the populated lagoon, moving instruments, realistic held Sense
controls, return/capture/lowering/exit, focus restoration, current packaging, AAA
visuals and physical PSVR2/native90Hz acceptance remain open. No screenshot, flight,
graphics or device acceptance is claimed by this campaign. Do not spend cycle3
repeating this passing scope; proceed to populated departure and moving controls.

Raw runs, failed and final source snapshots and installed-engine source provenance
are retained with exact hashes in `manifest.json`. The full client output remains
under `raw/gates/journey-client/journey-unmoor-p3-20260906`; native results are under
`raw/unreal/SeaplaneVR/Saved/Automation/JourneyClientUnmoor`.

All98 retained payloads (43,412,322bytes) match both their disk hashes and actual
Git-index bytes; all are ordinary objects. See `index-verification.json`.
