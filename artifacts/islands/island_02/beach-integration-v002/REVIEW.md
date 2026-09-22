# AAA125 integrated broad-bank trial — rejected

Parent977ed501 owns AAA124 BeachGrading02 source and unassigned native terrain.
This stage combined that geometry with all427measured stone Z adjustments and an
optical-depth atlas derived from the actual new surface. The current playable
AAA122 camp-detail-1 map/package/selectors are unchanged. NI-AAA remains active.

## Integration evidence

Current CoastColumn03 atlas was verified and updated only in2832changed terrain
pixels;2236encoded pixels differ after the inherited finite filter. Other raw depth
pixels remain exact. The actual coastal shelf/apron meshes were checked: neither
overlaps this changed XY footprint.49old changed-footprint pixels incorrectly held
15–17m depths although their visible surface was10–94cm ABOVE water. The corrected
values use the visible surface; this explains the otherwise large maximum raw delta.
That observation is not permission to bind this rejected-geometry atlas to old terrain.

Three new saved unassigned assets in BeachGradingWater_V1Trial: copied current
HorizonFiltered01 material/instance and T_BeachGrading02_Bathymetry. Both sample and
texture-object atlas references changed; every other graph field, explicit texture
binding, instance parameter and material flag preserved. Compile returned zero errors.
No C++/Blueprint change. A first offline atlas run referenced a nonexistent export
manifest; corrected to the observed source manifest before producing any atlas.

All2454source stones mapped one-to-one to actual current instances before mutation,
maximum positional error0.000005961cm.427instance Z positions changed exactly;
rotation/scale getter-setter roundoff<=8.89e-16, other fields exact. Complete625world
scope check passed: one terrain mesh, one water material,427stone heights only.
All4,891,151native render vertices match source colour positions exactly; red within
8-bit packing, GBA exact. The inherited source fidelity check separately covers all
2,985,174triangles/normals/UVs. This is transfer fidelity, not gameplay clearance.

## Actual visual decision

Six actual Unreal screenshots were opened and inspected: matched before/after
shore_profile, shore_close and shore_float. Compact reference photo6 was reopened.
The combined result is visibly less suitable than the current shoreline: lowering
the upper submerged bank removes too much pale shallow shelf, creates a more upright
looking waterline drop, and exposes a blunt raised shelf end in the close view.
The deeper profile's improved slope statistics do not make the visible contact
more natural. The current broad pale/turquoise transition is preferable.

Decision: REJECT BeachGrading02 plus matching water/stones. No production save or
package build. No moving capture, collision regression run or performance run was
needed to accept this failing visual candidate; none is claimed. Keep the source,
three water assets, six mesh/import assets and diagnostic receipts unassigned.
The helper's inherited selected-state string ShorelineForm01 refers to this
BeachGrading02 trial; authoritative mesh/material paths and world snapshots identify
the actual candidate. It is not a swap back to the old mesh during after captures.

RESTORE reloaded the current saved map and verified the complete original625world.
CLOSE repeated verification and restored camera/game view before exiting Unreal17852.
Ownership and file-preservation receipts establish actual release/current bytes.

## Next art action

Do not repeat broad cubic grading between the deep bed and upper dry contour: that
strategy trades away the reference's shallow-water shelf. Work from accepted
ShorelineForm01 again, not BeachGrading02. A different source experiment may extend
a gentle shallow apron toward the lagoon while keeping the existing waterline,
dry beach, shore-link roots and protected navigation depth. Use a shoreline-distance
profile or local shallow-only blend; do not lower the upper submerged beach simply
to improve whole-bank slope statistics. Check shallow shelf width/continuity in
source BEFORE export, and require actual camera improvement before promotion.
The current island remains the fallback and its moving cliff caustics stay delivered.

Reuse this stage's verified current stone mapping/water-copy/atlas workflow after
revalidating current world and new source. Do not rerun the rejected shape's import,
colour check, or packaging. Actual played flight/user/headset acceptance is still open.
