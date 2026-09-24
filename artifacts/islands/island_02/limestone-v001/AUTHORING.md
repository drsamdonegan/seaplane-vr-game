# Limestone01 working revision

Material-only successor to topology011. Read `study-manifest.json` for the current map
and its three owned packages. The Blender source, FBX and terrain mesh remain topology011;
do not re-export them or reset the new rock override when continuing other art.

The cloned limestone parent preserves the inherited observable graph and extends only
base colour with four nodes. Dry RGB multiplier is 1.16/1.07/0.90, gain1, ceiling0.85,
smoothstep from20cm to600cm world height. At/below20cm the inherited colour is returned
unchanged. Normal, roughness, specular, WPO, soil and sediment are unchanged. No new texture
or external licensing dependency. Existing graph inspection has stated API limits.

`material-proof-r1.json` and the archived executed helper preserve the rejected short
20–140cm fade. Final PREPARE now reproduces the retained longer fade directly; REVISE is
historical and should not be replayed against an already prepared final revision.

`native-pilot.py` runs only through serial Unreal MCP via the `LIMESTONE1_` route.
Completed run IDs are immutable; use new review run IDs. For a read-only continuation:
start with the canonical map and no other owner, discover/describe the project toolset,
then OPEN (checks canonical and topology11), REOPEN (checks current saved material map),
VIEW_CONTEXT / VIEW_SUNLIT / VIEW_ARCH / VIEW_OVERHEAD / VIEW_OBLIQUE as relevant,
RESTORE (topology11), CLOSE (canonical), then global CLOSE. Assets already exist:
do not call PREPARE/APPLY/SAVE again. New changes belong in a new owned revision.

The first restoration crashed because the helper loaded a component from the inactive
topology11 map before LoadMap. The log identified the Python reference retaining that
world. The helper now loads that component only for PREPARE/APPLY, never for map switches.
Fresh-process verification and the repaired restore path are recorded in saved-review.

This is a small colour improvement, not full AAA acceptance. Keep the broader shadows,
wet-foot/water interface, large rock form/scan repetition, inherited exposed roots, beach,
jetty, moving/performance/current-package/user-review queue visible.
