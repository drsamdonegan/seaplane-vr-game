# Berth contact and boarding clearance — 7 September 2026

The aircraft's broad box collider hits the boarding step during release from the
fixed berth. This is a measured runtime defect; the prior motionless trace did
not prove free floating or boarding clearance. The saved island, aircraft and
step are unchanged. The Unreal-only PSVR2 journey and AAA visual goal remain open.

## What changed

The managed aircraft body has a disabled-by-default native hit recorder. It
captures bounded game-thread collision notifications without changing flight
forces, pose or velocity. Ending capture or destroying/recreating the body removes
the delegate and restores the original notification flag. Overflow is explicit.
Python cannot bind the engine's sparse `OnComponentHit` delegate in this installed
UE5.8 build; the first diagnostic failed at that preflight before releasing anything.

The Unreal MCP probe now records sleep state, native hits and actual gangway,
body, traversal and anchor geometry. An explicit `step-null` mode temporarily
disables only the boarding step's vehicle collision, then restores it. This mode
is an experiment, never a production collision setting.

## Observations

| Measurement | Production collision, attempt2 | Step-collision null, attempt3 |
|---|---:|---:|
| Completed simulation |20.002746s /200 samples|20.005461s /200 samples|
| Native hit notifications |35, all BoardingStepVehicle|0|
| First sleeping sample |1.110732s|0.941162s|
| Final bow Z |59.397768cm|59.405133cm|
| Final pitch |4.919361deg|4.909964deg|
| Final roll |0.691601deg|-0.001843deg|
| Final body Z |20.972650cm|21.043307cm|
| Final buoyancy |13,864.318N|13,831.278N|

The production impacts impart a summed vertical impulse of-427.769Ns, with the
largest individual impulse253.174Ns. Contact points are on the step underside/edge:
X approximately8605cm, Y-15287.627..-15264.976cm, Z84.006..99.525cm.
The null removes the roll bias; it barely changes the raised bow. Neither20-second
trace is a dynamic bob or an equilibrium proof: most of it records a sleeping
body, and hit notifications are not a complete persistent-contact manifold.

![Native berth comparison](raw/gates/p3-berth-clearance/berth-contact-comparison.png)

The step bounds are X8575..8605, Y-15335..-15265, Z84..100cm. The aircraft's
box half-extents are410/60/70cm. Its side reaches the step edge. Blender MCP
survey1 reads the unchanged86-object aircraft source and verifies exact agreement
with the previously retained Hull vertices/triangles. Of135 rays through the
step side strip at the null pose,134 hit the visible Hull, with gaps7.061..56.556cm
beyond the step end. This is sampled Hull geometry, not all-aircraft or swept
clearance. It supports reviewing the collision proxy before cutting visible assets.

Body-relative shore exit anchors rise to Z154.660/158.943cm at the null pose,
while the dock top stays at120cm. The next design must verify the actual floor,
capsule route and allowed rocking/heave, and use dock-referenced shore geometry
where appropriate. Preserve native mass/COM/inertia independently of collision.
Do not globally shrink the box or ship disabled collision to bypass the defect.

## Verification and limits

- Editor build1: native0,530.795s. A several-minute compiler pause resumed on the
  same build; no overlapping build or timeout restart. Compiled proof
  `974495988ceb74ee0db86c6cfe07ded8f95530c462f6843f2d8db96708714006`.
- Focused MooringPolicy1: native0,0.089717s, zero test warnings/errors. A real
  isolated physics impact produces the expected floor notification and nonzero
  impulse. Separate synthetic controls verify capacity, cleanup and recreation.
- Broad editor run PID40648: native0,27/27 successful identities, zero test
  warnings/errors, all bound inputs unchanged. No new test identity was added.
- Fresh Unreal editors39192/12012 run production/null observations. Both restore
  notification state; null restores step collision. StopPIE, clean288-actor
  inspections and normal shutdowns pass. Game View is restored tofalse. The
  retained SIE screenshot includes editor overlays and is diagnostic only.
- Blender8380 preserves source SHA491bf412 and all86 objects; no asset save.
  Its dedicated background process is terminated only after source-preservation
  and exact owner/start-time verification. No native process remains.
- All1081 saved Content packages match the keel-pressure baseline. Six unrelated
  tracked modifications remain byte-for-byte unchanged. Active native files were
  normalized before build1; compiled bytes were preserved thereafter.

Current coverage is27 valid editor identities with three stale legacy client
receipts, so the30-identity composite is `FAIL / product UNVERIFIED`. Prior
client outcomes remain historical. Seven rendered campaign receipts and the
retained Development package predate this native/Content-Python revision. No new
package, full journey, populated return, physical Sense, visual or90Hz pass exists.

Diagnostic sequence1–3 is complete: unsupported Python preflight, production
observation, explicit null. No unchanged fourth. All earlier component, flight,
wrapper, startup, taxi, depth and art caps remain parked. Next is measured
collision/route/zone implementation within the runbook; semantic mooring and
recovery integration are still unfinished.

`payloads.json` retains238 payloads/8,657,374bytes and139 active source bindings.
`baseline.json` retains all1081 Content hashes. `verification.json` records disk
and Git-index integrity separately from product acceptance. Rebuildable binaries
are represented by their exact build/provenance hashes; no release tag is created.
