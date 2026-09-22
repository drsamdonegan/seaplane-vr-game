# AAA130 lagoon palette study — deferred

Turquoise01 is saved and unassigned. Production remains AAA129, both launchers
remain beach-remesh-2. This is progress in diagnosis, not delivery or AAA acceptance.

Eight actual Unreal screenshots were opened in matched aerial, waterline, shore-float
and home pairs. The lagoon-centre water becomes bluer, but the shallow sand remains
predominantly green and the aerial change is small. Retain the study as evidence;
do not promote it as a complete solution to NI-AAA-WATER-PALETTE129.
Home water looks consistent; the home pair is not pixel-identical: aircraft and branch
texture residency differs. Do not use this pair to claim pixel-exact home rendering.

The complete native graph differs only in four RGB literals across two active nodes.
All direct texture bindings, instance scalar/vector/texture overrides, base-property
flags and Lightmass settings match. Both current BeachRemesh01 atlas bindings remain.
Current/candidate instruction counts 4409/4426 pixel, 190/190 vertex, 16/16 samplers.
This is a static compiler statistic, not GPU/headset performance. No new motion,
package or performance claim is made for the deferred candidate.

## Larger visible gap: NI-AAA-SEA-MACRO130

Both aerial views show nearly featureless exterior water beyond the island.
The current Custom17 normal filter returns a flat normal at world footprints >=600cm
and attenuates the entire normal from150cm. This is a plausible contributor, not yet
isolated proof. AAA115 filtering previously removed distant speckles: preserve that
benefit while investigating resolved, longer-scale ocean normal variation. Inspect
active normal paths and actual footprint scales first. Use one bounded comparison
at aerial, arrival and near-water cameras, then motion and cost if worth retaining.
Do not blindly remove all filtering or change accepted cliffs/geometry.

## Next

Prioritize the visible open-sea gap over another four-literal palette iteration.
For the remaining shallow green tint, inspect bed material tint and active transmission
contributions: Custom23 attenuates local base colour and the shallow surface remains
transparent. These are diagnostic leads, not confirmed root causes. Preserve current
remeshed grade, navigation envelopes, shared home sea, cliff caustics and stone dressing.

Editor24152 reloaded original625world, restored camera/game-view and received QUIT_EDITOR.
See owners-released.json for independent process/listener absence. Production map
and prior work must pass preservation.json before checkpoint. NI-AAA stays active;
actual played arrival/berthing, stereo performance and final visual review remain open.

Final audit PASS: 569 pins, 31 external files, 19 unrelated modified files, both
launcher selectors and prior checkpoint files through AAA129 retain exact hashes.
No authoring/runtime processes or MCP listeners remain.
