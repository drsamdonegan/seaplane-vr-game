# First cylinder construction review

25 September 2026. Intermediate source milestone; full aircraft goal remains active.

The dedicated Blender MCP inspected the prior ReferenceFloatplane-contact.blend
without changing it, then authored a fresh metre-scale engine source. The first
cylinder consists of101 individually named service parts, with a parent assembly,
stable IDs, assembled matrices, removal vectors and removal dependencies.

The source includes a hollow finned barrel; finned head and cast rocker housings;
hollow piston with pin bosses, grooves and oil-return drillings; floating tubular
pin with two plugs; four separate split rings; two poppet valves, pressed seats and
guides; paired valve springs, retainers and split keepers; rockers, roller tips,
shafts/bushings, adjusters; hollow pushrod tubes, rods and seals; separate covers,
gaskets, spark plugs and base fasteners. This list describes source geometry, not
completed mechanical interaction in Unreal.

## Findings and corrections

- First assembled render: boxy covers and excessive white studio bounce. Covers
  were rounded before hollowing; the floor received an actual dark shader and
  light power was reduced for readable materials.
- Valve springs were exposed beneath the covers. Integral hollow rocker housings
  now enclose them and provide a continuous casting to the cover gasket.
- Early head Booleans left coincident edges, which then contaminated subsequent
  bore operations. The construction now unions the casting before machining and
  cleans Boolean seams at0.1micrometre tolerance. The structural audit passes for
  all101 meshes in review07 through09; all have positive closed volume, finite
  coordinates, unchanged assembled transforms, no missing dependency or cycle.
- Review07 internal and exploded images confirm the hidden parts and barrel bore
  exist. Review08 adds explicit sharp edges at35degrees to preserve machined
  boundaries in the smooth/weighted-normal pipeline.
- The assembled08 view revealed a spring counterbore breaching the upper housing
  lip. Revision09 limits the pocket to its required lower seating region and adds
  the matching stud holes to the base gasket. Its101-part solid audit also passes.

Review09 source is saved at artifacts/aircraft/warbird-v001/cylinder-review-09/
Warbird-cylinder.blend; manifest and solid-audit.json are beside it. Earlier
failed candidates and diagnostics remain preserved.214132 evaluated source
triangles are not an accepted runtime or VR budget.

The assembled09 image has been inspected, including the repaired housing lip.
Post-render and reopened-source audits both PASS; saved source is clean with101
parts and unchanged assembled matrices. Blender22852 was then closed and the
native slot released to the concurrent environment task. No runtime delivery or
whole-aircraft quality acceptance is implied by this source milestone.

## Required next work

This is an original estimated design, not an exact production engine. The module
still needs head/barrel threaded shrink-fit detail, fastener thread/retention
finishing, valve-port mating flanges, controlled
material wear and texture/LOD work. Review installation clearance and contact
details again in the complete engine; closed volume alone cannot establish fit.

Next assemble and inspect the crankcase, master rod and articulated train. Their
initial code exists but has not run in Blender. Then add cam/tappets, accessories,
intake/exhaust and ignition routing, baffles and engine mount. Continue through
the whole-aircraft completion matrix rather than presenting this module as the
requested AAA seaplane. No runtime aircraft, map or C++ changes belong to this milestone.
