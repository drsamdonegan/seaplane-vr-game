# Populated island gangway test — 6 September 2026

The missing gangway fixture now exists as a separate copy of the current island.
Its production aircraft, six moving gangway parts, query/vehicle collision, foliage,
water, materials and instruments are preserved. Only the copied PlayerStart changes:
it starts beside the aircraft for a bounded boarding/mechanism test. The full shore
walk and complete lagoon journey remain required in the production map.

## Saved fixture

Unreal MCP preflight measured a nonpenetrating 30cm-radius,88cm-half-height capsule
at (8525,-15270,209.999993)cm. A downward sweep reaches CrossarmQuery after2cm,
with upward normal and no Pawn-blocking overlaps. These editor queries do not
substitute for native CharacterMovement or headset validation.

- Production map remains SHA494413d310db8fae4264edf704c8a40204eca6889697ee57178d10973e8ac5d3.
- New `/Game/SeaplaneVR/Maps/L_JourneyGangwayFixture` is SHA934e2e11e6d5d1f490f74f04800b496394b21e9b90a1c8f2082834472a662e5c.
- CREATE1 saved a copy but stopped because SaveMap leaves the original world open.
- RECOVER2 explicitly loaded the exact retained copy, compared the complete world,
  moved/tagged only its PlayerStart, and saved. A Python Vector.equals overload
  error then interrupted the final position assertion; that failure is retained.
- Fresh editor14652 AUDIT1 verified the exact saved map, full scene equality,
  start coordinates/tag, actual gangway bindings, support and clean287-actor editor.
  No additional save or mutation occurred during that audit.

## Rendered client campaign

`run_journey_client.ps1 -Scenario Gangway` runs the existing native
`SeaplaneVR.Journey.ClientGangway` test against this fixed fixture. It binds all
Content packages and current compiled-source provenance, retains the native exit,
and checks the exact report identity and obstruction/motion/focus-stop events.
The default Boarding scenario remains unchanged;39 host completion controls and
8 native host I/O controls passed after extending the wrapper.

Cycle1 PID27112 failed in7.376s after successful mapped resume, grounded approach,
boarding, seat calibration, pitch input and neutral release. Actual focus was true.
The gangway stayed in BOARD and the expected obstruction message never appeared.
Source inspection found that the test established initial public releases for
F/PageUp/PageDown, but omitted LeftMouseButton. The existing analog release guard
requires a known released source; an absent key state cannot satisfy it.

Cycle2 adds the missing public release and verifies/records the raw UseLeft state
before advancing. It changes only test source, preserving the runtime release
barrier and every obstruction, motion and focus-stop acceptance predicate. Editor
build1 passed in421.71s,4actions; all6 Journey editor tests passed with zero warnings.
Build provenance c1aa6446 binds this test source. Fresh MCP AUDIT2 PID1992 again
verified the saved map/scene and binds the runtime/test DLLs used by the launcher.

Client2 PID1064 failed in8.276s, native255. The inserted obstruction was correctly
reported, its removal/release was observed, and a new mapped UseLeft press ran.
The actual aircraft PhysicsBody then blocked the swept path. All bound inputs
remained unchanged in both client attempts. The mechanism never raised and the
focus-stop phase did not run. Client campaign is2/3, with the third attempt reserved
for a justified clearance correction; no requirement has passed by parking it.

## Confirmed departure blocker and next change

A read-only Unreal MCP probe in actual SIE, PID16144, measured the moored force body
and both gangway meshes. The body is stationary with native half extents
(409.999990,60.000002,69.999999)cm at the saved aircraft transform. Relative to the
hinge, its near side is X539.999998cm and top is Z-38.333005cm. The boarding step
reaches X540.000122cm and its underside is Z-40.000008cm.

`analyze_gangway_clearance.py` finds a step corner at0.1degrees of raising strictly
inside that box:0.0691cm into its side and0.7245cm below its top. This supports the
native collision refusal; it is not a reason to ignore the aircraft in the query.

The **unapplied** geometry correction is to raise only the step underside by4cm,
retaining its top, XY footprint, hinge, approach and seat anchors. Its proposed
underside clears the current hull top by2.333cm; the existing conservative0.5degree
arc-box construction retains at least2.132cm vertical separation over0–90degrees.
This analysis addresses this one collider. It does not prove other world/occupant
clearance, a safe complete raise, return, or PSVR2 interaction.

Next: inspect and author that separate derivative through Blender MCP, export matching
render/query/vehicle geometry, import/apply through Unreal MCP, save/fresh-audit the
production and fixture assignments, then run client3. Keep original assets and every
failed receipt. The native asset-path contract must explicitly recognize the new
derivative; do not silently substitute unrelated meshes or weaken collision checks.

All owned editors, SIE sessions, build/test/client processes exited. Final editor16144
was clean with287actors; production494413d3 and fixture934e2e11 stayed unchanged.

The last development package remains `p2-lettering-1` and predates the new test fixture.
This test fixture is not
a production entry point, a PSVR2 result, a complete departure/return test or AAA
visual acceptance. The separate shore-startup campaign stays PARKED3/3.

`manifest.json` inventories95 retained raw/source payloads (107,661,119bytes).
Every recorded size and SHA-256 was verified. Earlier failures remain unchanged.
