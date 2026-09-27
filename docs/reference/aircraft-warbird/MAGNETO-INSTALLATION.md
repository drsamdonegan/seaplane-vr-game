# Dual magneto installation

26 September 2026. `magneto_installation.py` imports the preserved engine-integration02
and magneto-review02 Blender files into a fresh candidate. Neither input is rebuilt
or overwritten. The reviewed magneto has an impulse coupling; its later draft wiring
changes are deliberately outside this installation checkpoint.

## Construction and service order

Both magnetos replace the two gearbox transit covers. The left unit keeps its
impulse coupling inside a separate 40 mm mounting spacer. A removable steel adapter
joins the gearbox tang to the impulse cup's two drive dogs. The spacer has separate
upper and lower flanges, an upper gasket and its own lower mounting hardware.
The right unit uses a shortened shaft and a separate double-tang direct coupling;
the impulse mechanism and its unused housing bores are absent from this variant.

The housing flange seats are machined flat. Two 14 mm mounting bolts and narrow
washers retain each unit. Removing those bolts allows axial withdrawal of the
magneto while its adapter, base gasket and left spacer stay on the gearbox.
The source metadata separates those mounting assemblies from each removable unit.
Future ignition leads and P-leads must be disconnected before unit removal; they
are not modeled as connected components yet. Service motion is a construction
record, not an added interaction in the playable repair prototype.

The fitted shaft shoulders have nominal 0.3 mm clearance. Blind drive sockets
retain a solid torque web between the separate input and output engagements.
The left spacer moves the unit aft by 40.4 mm, including its upper gasket. The
right unit seats directly on its existing gearbox gasket. These are original
estimated dimensions, not a replica of a rated historical installation.

## Native findings

Candidate01 passed selected surface and removal checks but exposed a gasket-face
defect inherited from the accessory casting. Its bosses extended 0.15 mm beyond
their specified mounting plane. Candidate02 faces that stock off the new casting;
the generator and oil-pump gasket planes are checked as well. Its Boolean cut left
four loose edges with no faces. Candidate03 removes only those wire remnants and
unconnected vertices, retaining the solid surfaces. The accessory builder now puts
its overlap allowance below the mating face to avoid repeating the defect.

The checks cover solid topology, unique identities, dependency graph, saved poses,
selected internal/drive/fastener surfaces, external engine proximity, gasket planes,
and eight bolt-withdrawal plus nine unit-detachment positions per magneto. They do
not establish continuous sweep, volumetric containment, hand/tool access, thread
engagement, crank/distributor phase, impulse release or operating reliability.

Ignition harnesses, P-leads and internal lead terminations remain unfinished.
Induction, starter, complete fuel/oil/electrical/cooling systems, engine mounts,
aircraft exterior/interior, finishes, UVs, LODs and Unreal integration remain open.

## Saved checkpoint

Magneto-installation03 contains 1,796 parts across 22 assemblies and 3,679,848
evaluated source triangles. The saved file reopened clean. Structural audit,
38 left and 28 right internal surface pairs, 139 selected mounting pairs, eight
gasket contacts and all 34 removal samples PASS. The removal samples include
nearby engine obstacles. Existing accessory gearing, rear joint and generator/
oil-pump mounting checks also PASS. Full rear engine, installed accessory cluster
and detached magneto images were visually inspected. The source is restored to
its assembled pose. Owned Blender9796 was closed and the native slot released.

Source: `artifacts/aircraft/warbird-v001/magneto-installation-03/Warbird-engine-magnetos.blend`.
SHA256: `5ecf6009a7175c4e14939621814bb13df66e82b70c7c316b0e4f163f647676e4`.
The parent directory contains `magneto-installation-native-review.json` and
`magneto-installation-native-release.json`, including source and image hashes.
The H227 island, normal launch selections, workshop and earlier sources are preserved.
