# Shoreline cove candidate

The current reference gap is the smooth, almost continuous pale bank around the lagoon.
Compact references 1 and 6 show an intimate beach pocket with steep rock contacting the
water elsewhere. This candidate changes the existing connected bank; it adds no props.

The vertical field lowers the low shore by at most 3.449 m. It fades out below -8 m and
above 10 m, outside the inner shoreline and near the arch. An asymmetric protected
ellipse around the beach and jetty shore attachment remains exact. All XY coordinates,
822 approved plant objects and 840 object transforms are unchanged. Sector 08 and the
entrance arch remain entirely unchanged. The candidate is a source/native comparison,
not an approved or canonical revision until actual Unreal views are judged.

Shared controls use the same field; two coarse/fine joins retain their exact coarse
edge relationship. Only internal closure caps are retriangulated where necessary.
The exterior triangle connectivity and all material assignments are preserved.
The geometry review checks finite edge/triangle crossings within each changed mesh;
it excludes neighbours sharing a vertex and coplanar containment and is not a global
intersection proof. All 18 meshes remain closed with positive volume. All 822 root
checks pass with the existing height, normal and relief thresholds.

The first offline guide validation incorrectly limited angular gaps to 0.7 radians.
Inspection found the intentionally open 44-degree entrance and otherwise monotone
guides. The validation now asserts that specific gap and interpolation is periodic.
No scene mutation occurred in that failed validation.

The first authoring proposal stopped before mutation because the previous cap selector
assumed radial boundaries. Current V34 boundaries are curved after the qualified shape
change. The corrected selector uses the verified historical cap face identities from
lagoon-shape-v002, checking current positions/topology and identical cap vertex sets.
The resulting candidate saved/reopened and passed the crossing review.

The first independent scope comparison compared Python tuples with JSON lists. The
corrected comparison normalizes serialization and verifies the exact same values;
no geometry threshold was changed. The first helper-launch command also hit a shell
quoting error before running; subsequent calls use structured JSON request files.

Depth regeneration uses every current candidate triangle and the unchanged production
optical rasterizer. Pixels whose surface crosses water level can change by more than
the maximum vertex displacement: the rasterizer selects the highest underwater hit,
and the former dry shore could previously select the deeper floor. Native review must
check the new physical shoreline and corresponding water appearance together.

Native review exposed angular boundaries between submerged material roles. A water-hidden
view confirmed the patches belonged to the substrate. Transition_V1 extended the existing
shared mineral blend across these roles and removed the patches, but the aerial view
showed an unwanted repeated mineral pattern across the basin centre. Preserve this first
experiment as rejected evidence; do not integrate its broad field.

Transition_V2 confines the same blend to an inward collar following the actual cliff toe.
A degree-five radial fit over 2,305 guides has maximum error 1.707 m. Coverage is full
6 m inward and zero 20 m inward, preserving the deep basin centre. Four actual V2 native
views show the improved beach pocket and continuous cliff-water contact. Each copied
material changes one custom field; other graph fields and parameters remain exact.
Compilation passed. The reported instruction/sampler counts are not frame timings.

The combination is qualified as a visual direction, not a final canonical revision.
All 822 plants and the protected arch/jetty remain exact. Material V2, matching depth and
geometry were restored in that order; the complete saved world and canonical map hash
match the baseline. Blender and Unreal closed normally. The next pass must reuse the
qualified saved candidate for focused movement and paired cost review before canonical
integration, save/reopen and verification. The public playable package is unchanged.
