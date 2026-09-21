# Ledge grouping study (AAA106)

This is a rejected visual experiment. Do not promote or package it. Read RESUME.md.

`input.json` comes from the exact AAA105 saved world and its 23 accepted mature-tree
anchors. `source.py`, run through the official Blender MCP client, links the unchanged
terrain and plant prototypes, chooses 50 translations with asymmetric offsets, checks
all-LOD lower vertex heights and travel-prism bounds, then saves/reopens a derivative.
It preserves every instance count, scale and heading; it does not change mesh geometry.

`native-pilot.py` is dispatched by `ART_ROCK_PATCH_LEDGE_GROUPING1_`. OPEN compares the
entire saved world; SELECT previews the recipe, CONTACT checks centre rays, VIEW_* takes
actual captures. CLOSE reloads and verifies production before releasing the editor.
The helper deliberately has no promotion mode. Its unused timing/motion modes were not
run because the close appearance failed; they are not evidence of temporal quality.

The native centre-ray and source-height checks do not establish volumetric containment
on cliff overhangs. Improve this check before retaining future ledge placements. The
visible problem here is thin tree-like stems instead of compact leafy shrub growth.
Keep the current playable scene while authoring that new shape. Reuse these pockets as
candidate locations only after proper shape, contact and performance review.
