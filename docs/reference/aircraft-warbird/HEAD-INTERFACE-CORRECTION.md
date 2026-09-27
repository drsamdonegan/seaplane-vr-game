# Cylinder head interface correction

26 September 2026. This finite source batch starts from the saved induction-outlets03
candidate. It corrects inherited intersections found by the induction batch's
broader head audit. That baseline had all 36 head/valve and head/spark-plug pairs
intersecting. Additional diagnosis found the separate seat inserts also crossing
the head because their receiving pockets had never matched their outer form.

## Construction

The FAA Powerplant handbook explains a ground valve face mating with a ground
insert seat, with 30 or 45 degree faces used in different designs. This original
model now uses complementary 45 degree faces for both valve types. Reference:
[FAA AC 65-12A](https://www.faa.gov/documentlibrary/media/advisory_circular/ac_65-12a.pdf),
valve construction section; the earlier chapter 1 reference also establishes
separate seats, guides and spark-plug bushings. These sources support component
relationships; dimensions and inspection clearances here remain design estimates.

The stem tips, guides, rocker datums and cylinder positions are retained. Each
valve has a shaped crown/neck and a matching steel insert. The head has a receiving
pocket opening toward the combustion chamber, a flat backing land and an open
throat leading into the side port. Integral annular stock restores the backing
land where the original port drilling had removed its support.

Each plug keeps its original axis. An open machined well clears the plug body
through the cooling fins. A separate stepped threaded bushing and copper sealing
washer seat the plug. Each is independently named and removable after the plug.
There are four new parts per cylinder, 36 in the engine. Heads and corresponding
manufactured parts share their representative geometry across all nine cylinders,
with separate identities and assembled transforms.

The original head's cast-fin bevel is applied before cutting the new receiving
pockets. Reapplying the same global bevel after machining had rounded the support
corners into the inserts. The new machined pocket faces retain sharp support
edges. Threads and interference fits are represented by nominal clearances;
physical thread flanks, press forces and sealing compression are not simulated.

## Iteration and check scope

Candidate01 eliminated the original valve/head and plug/head crossings but still
flagged the new inserts. Candidate02 separated intended seating contacts from
actual overlap and preserved the existing fin radii before machining. Native
support probes then exposed missing back support at the old side ports.
Candidate03 adds the annular backing stock around an open central throat.
Candidate04 overlaps the backing stock before cutting its final faces, avoiding
coplanar Boolean seams that opened the candidate03 head mesh. It also finishes the
valve's neck transition before the guide entrance; the stem tip remains fixed.
The earlier neck touched the guide during the first two sampled opening positions.

Direct surface tests cover the head, valves, guides, plugs and plug inserts.
Seat and washer contacts are measured independently. A 0.1 mm opening at each
intended mating interface checks that surfaces separate without crossing. Four
valve-opening and five plug-withdrawal distances test their immediate receiving
parts; they do not establish the complete moving valve train, spring behavior,
piston clearance, continuous tool/hand paths or rated operation. The intake pipe
and bore tests must also pass in the final combined candidate.

The induction impeller/drive and carburetor feed remain unfinished. Starter,
ignition harnesses and complete fuel/oil/electrical/cooling installation, engine
mounts, full aircraft construction, final finish, UVs, LODs and Unreal integration
are still open. This source correction adds no new runtime repair interaction.

## Saved checkpoint

Head-fit04 contains 1,985 separate parts in 32 assemblies and 4,464,832 evaluated
source triangles. It reopened with an unmodified assembled pose, no hidden parts
and no temporary cutaway object. Solid/identity/dependency/pose checks PASS.
All 108 direct surface pairs, 468 contact probes, 90 opened mating interfaces and
486 sampled motion pairs PASS. The original 36 head/valve/plug pair names were
checked separately and now PASS; their failing baseline reports are retained.

The combined engine also passes 324 intake surface pairs and 45 contact planes,
234 bore probes and 108 rigid pipe-removal samples. Minimum sampled bore clearance
radius is 17.913 mm. Prior rear-joint and magneto-mount checks remain clear, and
840 shared cylinder instances retain their geometry identities and datums.
Cutaway, separated plug fittings and full assembled engine images were inspected.

Source: `artifacts/aircraft/warbird-v001/head-fit-04/Warbird-engine-head-fit.blend`.
SHA256: `0e593a73495e339a43143e3569eeca4e22b17272bfcf7a83a2ae949a392a5af4`.
Review and release receipts: `head-fit-native-review.json` and
`head-fit-native-release.json` in the parent artifact directory.
Owned Blender26312 was closed after process identity verification; the final
native/build survey was empty with no pending native calls. The H230 Journey map,
both home-cliff-join-1 selections, package receipt, workshop and prior reviewed
sources remain unchanged. No Unreal/package change or flight test was performed.
