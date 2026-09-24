# Local submerged rock/sediment transition

Unbound NI-AAA study on qualified ShoreCap_V2 geometry with its matching ShoreDepth_V1
water copy. Canonical V31/c22 remains the rollback. All 822 approved plants stay intact.

The previous hidden-water view and native triangle extraction found a straight material
interface at -165 cm across sectors 03/04. Both retained materials already treat submerged
light; their treatments differ. This study adds the same textured mineral bed to both
materials locally, blending through an irregular shallow edge and into the existing deep
bed. It changes no source positions, collision, depth atlas, dry material nodes or plants.

Six component slots receive four fresh material packages. The mask is zero above water,
full at the flat boundary in the main patch, and fades at the original deformation's
angular margins. Shared physical gravel mapping, albedo absorption, normal relief,
roughness and specular response avoid a separate appearance on either side of that join.
Existing original graph nodes/settings and other outputs are checked against their copies.
Actual native water-present/hidden, beach and aerial views determine whether this is an
improvement. No acceptance is inferred from compilation or preservation checks alone.

Serial replay after fresh LIST/DESCRIBE:
1. SHORE_CAP_INSPECT, SHORE_DEPTH_INSPECT, SHORE_TRANSITION_INSPECT.
2. The four packages already exist and are verified by APPLY. Do not BUILD again.
   BUILD is for a fresh empty version; saved packages precede the terrain preview snapshot.
3. SHORE_CAP_APPLY, SHORE_CAP_CHECK, SHORE_DEPTH_NEW, SHORE_DEPTH_CHECK.
4. Baseline views; SHORE_TRANSITION_APPLY, CHECK; matched views, HIDE/view/SHOW.
5. SHORE_TRANSITION_RESTORE, SHORE_DEPTH_OLD, SHORE_CAP_RESTORE, CLOSE.

All operations use ART_ROCK_PATCH_ prefixes. No map SAVE operation is provided. Stop and
inspect a failed call; retain its receipt and exact executed helper. Restoring a nested
preview out of order is intentionally rejected. Check work-in-progress.json and native
receipts before resuming; the numbered list is not evidence that those steps have run.

This version is now qualified for integration; see visual-review.json, cost-analysis.json
and integration-notes.md. The scene was restored and closed; no temporary map was saved.
