# AAA86 — underwater passage slope source; not yet a native visual improvement

Previous goal turn: PROGRESS. AAA85 delivered fifteen exterior boulders, saved the
622-actor world and selected the verified coastal-boulders package. Preserve it.

## Observed coast and rejected water trials

Unreal owner 15316 inspected the exact AAA85 world. Ten native images were reviewed:
entrance baseline/no-apron/dry-cliff-and-apron/dry-cliff-only, entrance scattering21
and extinction22, center baseline/extinction22, and jetty baseline/extinction22.
Removing the apron does not remove the straight submerged support edge. Hiding
water, deep plane, shelf and boulders exposes that edge on the main terrain.
This confirms, rather than supersedes, earlier layer-attribution evidence.

Two saved unassigned water derivatives compile without errors:
ColumnScattering21 uses measured column length for coastal in-scattering while
retaining actual screen-path absorption. ColumnExtinction22 adds a column-derived
absorption floor, fading it away for foreground geometry within 1.5–3.5 metres.
Both retain CoastalEnvelope20's shallow/offshore envelope. The seam persists;
22 also produces a more conspicuous light strip along part of the submerged toe.
Jetty shallows stay visibly similar, but neither trial merits promotion. No fresh
asset, motion, performance or package acceptance is claimed for these materials.

The complete AAA85 world and original water were restored, map reloaded and
Unreal closed before starting Blender. No production scene/asset was saved over.

## Broader geometry candidate

Earlier source trials changed only a small inner-corner region near local Y94/97.
Prior actual screen-hit traces include the almost straight support sides around
Y56–74 and X-14. This candidate therefore changes the full submerged support side,
not another small corner. It is still a hypothesis requiring Unreal comparison.

PassageSlope01 is a standalone derivative of the accepted ShorelineForm01 source.
It has 1,610,842 vertices / 3,221,640 triangles and recesses the underwater support
laterally by up to 8 metres with varying depth and longitudinal weight. Y and Z
stay exact. Dry geometry above -0.8 metres and the central abs(X)<=11 metre
corridor remain exact. Coplanar refinement adds no new boundary edges.

The first broad displacement reversed thin triangles even at one-quarter amplitude.
Simple projected corrections and bounded per-face projection did not converge.
Do not repeat those rejected methods. The final sparse linear program maximizes
retained outward displacement subject to every affected face's orientation constraint
and protected vertex bounds. A second set of edge-gradient constraints prevents
the localized spikes found in the unconstrained-gradient solution (maximum gradient
87.17 before correction versus 4.5 after). 397 vertices need constraint adjustment;
maximum local reduction is 4.627 metres. Full float32 orientation and closed-edge
checks pass. These checks do not prove absence of all self-intersections or gameplay
clearance; native collision and actual appearance remain necessary.

Blender MCP owner 12884 inspected the untouched 8,509-object master, authored the
separate candidate, saved/reopened it, verified positions/faces/material roles/UVs/
point colours/custom normals, exported FBX, reopened the saved source and closed.
Unchanged corner-normal error is zero; affected normals follow deformed faces.

- Source: DriftwoodCove_PassageSlope01.blend,
  SHA77d2da31207d002050bab719e40bd065bf20b237a664e49219e8bc5024b4d591.
- FBX: SM_Island02_PassageSlope01.fbx,
  SHAfe4dd385ee65f9decb4cbe3b19ed705c0667c888f644ca190a08ebdec48229d8.
- Numerical proposal: proposal-closed.npz,
  SHA91c4046308adec3f685f591f18b9659cee8ad07dfbbf694ac188f1ed7ce7378b.
- Native expectations:
  SHAbccc96185b8ed55f503b4e623f2782e927e3d2ce4e9074252fdac2732b74f3ec.

The source-sections plot was inspected. It shows a materially wider, undulating
underwater passage; near-surface changes are smaller. It is a geometry diagnostic,
not a rendered result. There is no Unreal mesh import for PassageSlope01 yet.

## Exact next action

Open one new Unreal owner on canonical AAA85. Import PassageSlope01 into a unique
trial namespace, adapting coast-continuity-v001's import/fidelity helpers. Verify
positions, UVs, custom normals, material roles and colours; check changed collision
against the source and the full route envelope. Recompute combined terrain/apron/
shelf bathymetry with the previous complete-footprint raster guard retained.
Use CoastalEnvelope20's water treatment, not the unpromoted21/22 trials. Compare
entrance, center, coast, lagoon and jetty, plus water-hidden views and motion.
Reject the geometry if it merely replaces the seam with an overhang or new join.
Do not promote on source checks or package an unreviewed scene.

The existing fifteen giant rocks, accepted dry cliffs, home island and 18.5m/82-board
jetty remain production. NI-AAA stays active across all AAA-01..08, including canopy,
beach/camp, lighting, final played arrival/taxi/escape and stereo/performance work.
