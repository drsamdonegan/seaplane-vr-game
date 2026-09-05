# Gangway clearance and remaining pose fault — 6 September 2026

The boarding-step underside is now 4 cm higher in the production island and the
populated gangway fixture. Its top, footprint, hinge and all player/aircraft anchors
are preserved. This removes the measured initial aircraft intersection. Departure
is still blocked: client cycle3 starts raising, then the native pose check faults.
The original three-attempt campaign is **PARKED3/3, FAIL**, not complete.

## Saved change and verification

- Blender MCP author1 crashed in `bpy.data.libraries.write`; the source stayed intact.
  Author2 saved a separate complete `.blend`, preserving all185 other object records.
  Only four underside vertices on each of the three step meshes changed.
- Initial export omitted hidden collision objects. Unreal import1 saved the correct
  visible mesh, then refused the empty query FBX. Export3 temporarily unhides selected
  collision objects during export. Import2 preserves the verified visible package
  and imports only the two missing collision packages. Failed evidence is retained.
- Native MeshDescription and rendered corner comparisons pass for all three meshes:
  twelve triangles each, zero position error, matching topology, winding, normals,
  colours and authored UVs. Query and vehicle surfaces remain ComplexAsSimple with
  no generated simple collision. Existing materials and collision profiles remain.
- The runtime explicitly accepts a coherent set of three `GangwayClearance_V1`
  step assets. Crossarm paths remain `NavRuntime_V1`; mixed step revisions fail.
  Aircraft, world, head and hand collision checks and tolerances are unchanged.
- Editor build:133.00s, seven actions, PASS. Six focused Journey editor tests PASS,
  zero warnings. Build provenance `2ffc4c85d13a24d5595ee2fe074aeca4e23447564bd6b72c7859a04a4719bec1`.
- Unreal MCP apply1 PID21404 saves two maps. Complete before/after scene comparison
  permits only three step mesh references per map. Each retains287 editable actors.
- Fresh editor14532 AUDIT1 verifies both complete saved scenes and package hashes.
  Its source/render corner bytes equal the host-verified import readbacks exactly.
  Both editors and all owned Blender/build/test/client processes exited.

| Saved artifact | SHA-256 |
|---|---|
| Production `L_IslandJourney_V1` | e7d4d95b76165ecdd3613b0e44a16b6892e68dd5b22bd0a1902df345f89ea259 |
| Test `L_JourneyGangwayFixture` | 67342b71feaa9557113d0a28603160fb458f1e07ad24afbbf29a635be3b91a22 |
| Step render | 6b8fd770e69c775df46292095ce3055397ef104e2fb54ca53a6b7efde4fccb88 |
| Step query collision | d176bb1437987e5779f75af19ef51679a979391d5871c9ee2f8926c9a606d3ed |
| Step vehicle collision | 6470d2e8c562e51d0eb32eae7bc50df00b5dcafc1cedaebff9133f69644d5363 |

## Third client attempt and diagnosis

The unchanged `journey-gangway-p2-20260906` campaign's third client, PID23784,
fails in8.277562s, native255. Mapped resume, grounded approach, boarding, calibration,
pitch/neutral, inserted obstruction refusal, removal/release and fresh raise press
execute. The step clears the aircraft and reaches0.475872degrees. The state then
becomes Fault: `Gangway native collision pose has not reached its scene pose`.
Actual focus remains true and every bound input is unchanged. The focus-loss test
phase is unreached; full STOW, unmoor and the complete journey remain unverified.

Read-only analysis of the retained failure sample finds all four actual native
collision positions exactly equal their scene positions. Their quaternion norm is
0.999999980051951 after physics float storage. The installed engine's AngularDistance
formula reports0.000399480rad, exceeding the existing0.0001rad limit. After normalizing
both already-rigid quaternions, the actual angular difference is5.012e-10rad.
This proves a precision defect in comparing these retained poses; it does not prove
every earlier physics tick synchronized. A new runtime attempt has not been run.

Next pass: normalize valid rigid rotations before comparing them, keep the existing
0.02cm/0.0001rad tolerances, and add a float-to-double pose regression that also rejects
real displacement/rotation errors. Then build/focused-test and verify native motion
under a legitimately advanced work pass. Do not relabel a fourth attempt as another
current-pass campaign, exempt the aircraft, or lower an acceptance threshold.

The latest development package remains `p2-lettering-1`; this change is newer and has
not been packaged. The prior startup campaign stays PARKED3/3. PSVR2/Sense, the full
shore-to-flight-and-return loop, AAA appearance and90Hz device acceptance remain open.

The fixed source scripts are `author_gangway_clearance.py`, `export_gangway_clearance.py`,
`unreal_gangway_clearance.py`, `verify_gangway_clearance.py` and
`analyze_gangway_pose_precision.py` under `scripts/game`. Author/export/import/apply
IDs are historical and must not be rerun. A new read-only fresh audit may use
`gangway_clearance(mode="AUDIT", run_id="<new unique ID>")` through Unreal MCP.
`manifest.json` inventories the retained raw/source evidence by exact size and hash.
