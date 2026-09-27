# Rear support casing and engine integration

25 September 2026. `engine_integration.py` combines the reviewed engine03 and
generator-installation01 files in a fresh candidate. It preserves both source files
and transforms the accessory assembly from local Z aft to engine X aft. Generator
and oil-pump assemblies now belong beneath the accessory assembly so they can move
with it during whole-gearbox removal.

## Construction

The core ends at engine X=-0.160 m; the accessory mounting face is at X=-0.300 m.
`rear_joint.py` bridges that space with separate front and rear castings, split
gaskets, front and rear seal cartridges, mounting hardware and a keyed coupling.
The source engine crank ends at -0.200 m and the input sleeve begins at -0.228 m.
Opposed blind coupling bores span this gap; separate parallel keys fit newly cut
keyways in both shaft ends and their matching sockets. The shafts capture the
coupling axially when assembled.

Twelve front mounting bolts sit in dry service towers, reached after the rear cover
is removed. Eighteen outer bolts retain that cover. Twelve separate studs, nuts and
washers attach the accessory case; its front neck is relieved for nut access.
The nut service record describes an initial axial unscrewing movement followed by
radial withdrawal. Helical thread surfaces and a hand/tool animation are not modeled.

All dimensions are original estimates. The FAA chapter 1 accessory-section reference
already recorded in ACCESSORY-CONSTRUCTION.md supports separate castings and geared
drives, not these dimensions or a particular historic installation. The central
drive tunnel isolates the coupling space from the surrounding annular chamber.
That annulus reserves the unfinished induction system: inlet, distribution equipment
and nine outlet pipes are not represented as completed parts in this pass.

## Verification and limits

Source import preserves cylinder shared meshes and individual object identities.
Saved assembled transforms and component removal directions are updated for the
engine frame. Fit checks use the relevant assembly frame, including generator and
oil-pump mounting planes; they no longer assume that the assembly points along
world Z. The generator's sampled withdrawal follows its actual fitted axis.

Native review checks the new solids, service graph, shaft/key/coupling surfaces,
seal seats, casing interfaces, mount hardware and front/rear gasket planes. These
are selected static checks, not a continuous teardown or volumetric containment
proof. Complete induction, ignition, starter, fuel/oil/electrical routing, engine
mounts, full-aircraft structure, final finishes, UVs, LODs and Unreal integration
remain unfinished. No new mechanic gameplay is introduced by this source pass.

## Native iteration

Integration01 passed the solid/identity/dependency/assembled-pose audit and all six
gasket seating checks, but the crank-side coupling bore touched the journal.
Native inspection localized the crossings to its cylindrical wall. A 32-sided
34.95 mm radius cutter has a 34.7817 mm apothem, slightly inside the 34.8 mm journal.
Integration02 uses a 96-sided cutter, retaining the intended diameter and clearance.
The selected joint surface check then passed. Integration01 and the diagnosis
report are retained as failed evidence.

Integration02 also passes the core mechanism, piston-pin placement and cylinder
instance checks, accessory gearing checks, generator/pump internal surface checks,
and both fitted accessory mounting checks in the engine coordinate frame. These
results do not turn the reserved induction volume into a functioning intake system.

The final source contains 1,586 separate service parts across 17 assemblies and
3,259,320 evaluated source triangles; it is not an accepted runtime draw budget.
The new rear-joint assembly contains 107 parts. Saved/reopened structural audit,
all 2,316 selected joint pairs and six gasket-plane checks PASS. The coupling
bridges the 28 mm shaft-end gap. Existing 45 mechanism, 40 accessory, 439 generator,
50 pump, 141 pump-mount and 13,337 generator-mount pairs also PASS. All 808 repeated
cylinder objects retain their shared meshes and solved joint positions.

The generator's eight bolt-withdrawal and nine unit-detachment sample distances
PASS after integration, using the actual rear-facing engine axis. Three fresh
images were visually inspected: full rear engine, opened support casing and exposed
drive coupling. The source was restored to its assembled pose, saved and reopened
clean before final checks. Owned Blender10760 was then closed.

Source: `artifacts/aircraft/warbird-v001/engine-integration-02/Warbird-engine-accessories.blend`.
SHA256: `566c341c2e58648fad99af7cf9573d55734b2c0af723b991f675d60cccf688b2`.
Final evidence: `engine-integration-native-review.json` and
`engine-integration-native-release.json` in the parent artifact directory.
H227 Journey map and normal home-wooded-relief-2 launch selections are preserved;
the separate repair-prototype-2 workshop and all earlier reviewed sources remain intact.
