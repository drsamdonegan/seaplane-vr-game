# Induction outlet pipes

26 September 2026. This finite batch adds nine intake connections to the preserved
magneto-installation03 engine source. It does not complete the induction system:
the distribution impeller, its drive and the carburetor inlet remain unfinished.
The existing dry access towers and drive tunnel need a coherent revision before
an impeller can rotate through that chamber. No decorative rotor is placed through
those obstructions.

## Reference and construction

The FAA Powerplant handbook chapter 3, page 3-7 / figure 3-11, was visually read from
the previously downloaded official PDF. It shows a crank-speed distribution
impeller, diffuser/manifold ring, intake slip joint, rubber gasket and gland nut.
The accompanying text distinguishes that distribution device from a geared
high-speed supercharger. Source:
https://www.faa.gov/sites/faa.gov/files/05_amtp_ch3.pdf.
Local PDF SHA256:
`64e7992a65210c11b1bf46bd53e0b4206435ca726322ab786aa0dbb059aa8381`.
The current web reader rejected the 22.6 MB PDF; the intact local copy and its
rendered page supplied the reference. Dimensions below are original estimates,
not manufacturer drawings or a rated engine design.

Each cylinder has a separate straight manifold riser, gland nut, rubber packing,
follower washer, flexible connecting sleeve, two split clamps with screws/washers,
and an upper bent tube with welded head flange. Two mounting bolts and washers
retain that flange against a separate head gasket. The head casting has an
integral machined intake boss; all nine heads still share the same geometry.
The rear support casting gains nine bored outlet bosses. Pipe flow bore is 36 mm.
The two rigid pipe sections stop 10 mm apart inside their flexible sleeve.

Service order is to release both clamps, peel the flexible sleeve clear, undo the
head bolts and withdraw the upper elbow aft. The gland nut can then slide off the
riser; packing/follower and the riser are separately removable. Sleeve deformation,
clamp opening and full tool/hand access remain unvalidated. No new Unreal mechanic
interaction is introduced by this source batch.

## Native iteration and verification

Candidate01 exposed clamp-ear and washer intrusion into the rubber sleeve and
head-bolt heads touching the bent tube. Candidate02 trims the clamp interiors,
moves their screw axes outward and widens the head flange/bolt circle. Rotated
Boolean operations opened tiny seams in three elbow copies; all nine now share
the one closed representative elbow mesh while retaining independent service IDs.
Candidate03 preserves the original head bevel width on the representative head,
matching the other eight heads instead of changing unrelated finishing geometry.

Verification covers solid topology, identities, dependency graph, saved poses,
actual evaluated surface crossings against nearby engine parts, named contact
planes, sampled aft elbow/radial riser removal and bore-centre probes. Bore probes
check nearest solid distance and ray parity outside material; they are not a
continuous flow-area, sealing or fluid-performance simulation.

The broader audit additionally found intersections between each head and both
valves/spark plugs. All 36 named pairs also intersect in the preserved source,
before this intake work. They remain unresolved in this saved candidate; the earlier selected checks did
not establish whole-head clearance. The intake-region check clips the altered
boss/face/receiving-hole area and checks that area against every cylinder component.
Its result must not be read as acceptance of the whole head. Raw candidate and
baseline reports are retained. The later head-fit04 source corrects those interfaces;
see [head interface correction](HEAD-INTERFACE-CORRECTION.md) for its separate
construction and validation scope.

The manifold chamber remains unfed. After the separate head correction,
build the induction impeller/drive and carburetor feed, followed by starter and the remaining ignition/fuel/oil/electrical/
cooling installation. Full aircraft construction, final finish, UVs, LODs and
runtime integration remain incomplete.

## Saved checkpoint

Induction-outlets03 contains 1,949 separate parts in 32 assemblies and 4,162,990
evaluated source triangles. Its 153 new intake parts retain individual IDs and
dependencies. The source reopened clean. Structural audit, 324 selected new-part
surface pairs, 45 contact planes, 234 bore probes and 108 rigid removal samples
PASS. Minimum sampled bore clearance radius is 17.913 mm. All 900 checks restricted
to the changed head region PASS; the 36 inherited whole-head valve/plug findings
remain REVIEW_REQUIRED. Rear-joint and magneto-mount checks PASS, and all 808
shared cylinder instances retain their identities and piston-pin positions.

Three final images were visually inspected: assembled engine, representative
intake connection and separated intake parts. The render request completed its
images but returned a list where MCP expected a dictionary; that response error
is retained. A subsequent separate save/reopen/audit request succeeded. The saved
source is in its assembled pose. Owned Blender18256 was closed and the native
slot explicitly released, with an empty process survey.

Source: `artifacts/aircraft/warbird-v001/induction-outlets-03/Warbird-engine-intake-pipes.blend`.
SHA256: `f3a40701164228cc845c11890c6e29ad4570d73a94e3af6f885fcb4add10aa76`.
Review/release receipts: `induction-outlets-native-review.json` and
`induction-outlets-native-release.json` in the parent artifact directory.
H229 Journey, both normal home-cliff-structure-1 launch selections, the package
receipt, repair workshop and all earlier reviewed sources are preserved.
