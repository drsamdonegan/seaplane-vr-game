# Generator and oil-pump installation

25 September 2026. A fresh accessory candidate mounts the detailed generator
beside the oil pump. `generator_installation.py` preserves the earlier reviewed
Blender files and the playable spark-plug repair prototype.

## Construction decision

The standalone generator's 53 mm bolt-circle radius sat underneath its 70 mm
casing radius. That layout did not provide straight withdrawal access for the
mounting bolts. The new original mounting flange has an 88 mm radius and an 81 mm
bolt circle, with the accessory-case pad and gasket enlarged to match. The flange
is 6 mm thick; four separate M6-size bolts and washers connect the two castings.
An estimated 8 mm radius socket has 3 mm nominal radial clearance beside the
casing. These are authored dimensions, not a named period generator specification.

The coupling entry is shortened by 1.9 mm, as in the oil-pump installation, leaving
0.3 mm nominal clearance beyond the gearbox shaft's round shoulder. Both blind
tang sockets and the central torque-transfer web remain present. The flange gasket
stays on the drive pad when the generator is removed.

Service metadata records four mounting bolts before whole-generator detachment,
separately from internal generator teardown. The generator's matching mount-hole
and shaft-coupling connector IDs now point to the actual accessory interface.
Oil-pump parts and its earlier mounting construction remain in the combined source.
Both magneto pads still have explicit transit covers.

## Review scope

The dimensional checks cover flange patterns, casing/socket envelopes, shaft
shoulders and neighbouring pads. Native review checks solids, part identities,
removal dependencies, saved transforms, selected assembled surfaces, mating-plane
contact, and discrete axial positions during bolt withdrawal and generator removal.
Sampled triangle-crossing checks are not a continuous collision or containment
proof. Bolt withdrawal excludes the intended thread engagement and initial washer
contact. A complete ratchet, hand or wiring harness is not represented.

## Saved and reopened result

`generator-installation-01/Warbird-accessory-generator-oil-pump.blend` contains
355 separate parts and 584,830 evaluated triangles. Reopened solid/identity/service-
graph/pose audit PASS. Selected surface checks PASS: 40 accessory pairs, 439
generator pairs, 50 pump pairs, four pump washer contacts, 141 pump mounting pairs
and 13,337 generator mounting/neighbour pairs. Both mounting gaskets have zero
face gap, with 7.4 mm shaft-end separation.

Eight sampled bolt-withdrawal distances and nine sampled generator-detachment
distances pass. These are discrete geometric checks with the limits above.
Installed, bolts-withdrawn and detached images were visually inspected. All parts
were restored to their assembled poses before saving, and the source reopened clean.
Final source/image hashes and report paths are in `generator-installation-native-review.json`
under `artifacts/aircraft/warbird-v001`. Owned Blender25556 was closed after review;
no Unreal assets, game packages or launcher selections changed.

The generator's electrical output wiring, field/brush connections, winding finish,
cooling duct and regulator remain unfinished. Main-engine induction, starter,
complete oil plumbing, whole-aircraft construction, final finishes and Unreal
integration remain required. This pass adds source assembly construction, not a
second playable repair job.
