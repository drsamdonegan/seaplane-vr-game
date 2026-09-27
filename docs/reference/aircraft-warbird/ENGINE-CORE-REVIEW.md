# Radial engine core — construction review

25 September 2026. This is a source construction milestone, not the completed
aircraft or final engine finish. The complete objective remains in
[AIRCRAFT-AAA-GOAL](../../goals/AIRCRAFT-AAA-GOAL.md).

The source now contains nine individually addressable cylinder assemblies, a
split crankcase and nose, crankshaft halves, removable counterweights, a master
rod and eight articulated rods, bearings/pins/retainers, a compound timing train,
double-track cam, eighteen roller tappets and their guides and mounting hardware.
The original 32:64 external and 32:128 internal gear arrangement gives a reverse
one-eighth-speed cam. Dimensions are original design estimates, not manufacturing
drawings for a named engine.

Engine01 exposed nonmanifold Boolean edges in heads03/08. Identical manufactured
cylinder pieces now reuse the verified cylinder01 mesh while retaining separate
objects, stable IDs, removal relations and assembled transforms. Piston groups
translate independently to the solved master/articulated linkage positions.
This is geometry sharing, not merging service parts.

Engine02's assembled, rotating-core and timing views were inspected. The nose
bolt heads were buried in its sloping casting. Targeted surface checks also found
six cam rollers crossing lobe flanks, plus timing-carrier interference with the
idler spindle and retainer. Engine03 adds real nose counterbores, solves roller
centres against the actual polygonal cam surface, provides a spindle passage and
blind mounting socket, relocates the idler retainer to its serviceable rear end,
and mounts the cam carrier with six separate bolts and receiving holes.

## Native evidence

Artifacts: `artifacts/aircraft/warbird-v001/engine-review-03`, backed by D:.

- `Warbird-engine.blend`: 1,124 separate service objects, 13 assemblies,
  2,509,070 evaluated source triangles. This is not an accepted runtime budget.
- Source SHA256: `706b589af4f551eae7a38f89bb92bb61de0067d67237be981e0e43e6918c2c18`.
- `solid-audit.json`: positive-volume closed meshes, unique IDs, normalized
  removal vectors, an acyclic dependency graph and assembled matrices PASS.
- `mechanism-placement.json`: all nine actual piston-pin/bushing centres agree
  within 0.067 micrometres; all808 repeated pieces remain independent objects.
- `surface-clearance.json`: all45 selected evaluated-surface pairs are clear at
  the saved18-degree crank pose. This does not test containment or full motion.
- Engine03 assembled and timing-rear images were personally inspected; the bolt
  pockets now expose the heads and the rear timing view exposes both gear meshes.
  Engine02's unchanged rotating-core view supplies the exposed piston/rod review.
- `post-render-audit.json` and all three reopened native audits PASS. The source
  reopens clean with1,124 parts. `native-slot-release.json` records verified closure
  of the owned Blender15504 and handoff back to the environment task.
- `engine-layout-prebuild.json` in the parent directory checks the named cylinder
  flange/stud clearances and timing pitch-centre/ratio contracts only.

The OptiX renderer reported an internal kernel compilation error. Review images
use Cycles CPU; this did not invalidate saved meshes. Final image inspection and
source-reopen receipts are recorded in AIRCRAFT-AAA-STATE.

## Remaining engine work

Later engine-integration02 combines this preserved core with the accessory gearbox,
generator and oil pump, adding a rear support casing and keyed crank connection.
See REAR-JOINT-CONSTRUCTION.md for its current evidence and limits. The following
list describes gaps in standalone engine03; the live queue is AIRCRAFT-AAA-STATE.md.

Add accessory housing/drives, starter, generator, magnetos and ignition wiring,
induction/carburettor, intake and exhaust pipes, oil equipment/lines, cooling
baffles, engine mounting and propeller interfaces. Complete valve lift/phasing
and corresponding pushrod/rocker/spring poses; the current static components are
not a validated operating valve train. Complete threaded/retained interfaces,
connector frames, removal-path checks and broader assembly/motion clearances.

The current covers and castings still need silhouette refinement, UVs, purposeful
wear, stamping/machining marks, oil/heat history and distance representations.
They are clean construction materials. The worn but cared-for red aircraft,
complete airframe/float/cockpit interiors and native Unreal integration remain
required. Do not substitute additional core-part polishing for that wider work.
