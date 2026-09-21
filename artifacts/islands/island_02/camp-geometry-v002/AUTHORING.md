# Camp geometry revision

This is an unpromoted working study. Read RESUME.md and visual-review.json for the
current verdict. No production map or launcher was changed.

The original ArrivalCamp .blend (535900c6...) is unchanged. source.py runs through
the official Blender MCP CLI and extracts the pinned original Builder to retain
coordinate conventions. It creates a standalone scene containing Tent02, a bedroll,
and a crate reference; never apply this small scene as a full island replacement.
New roof grids add sag around the fixed ridge/hem/guy points; seam strips and rolled
edges follow the cloth. Floor/pole/rope/peg source polygons and UVs are copied.
The blanket retains placement, adds a 64-sided body and spiral end ridges.

Do not rerun author against existing outputs. Source02 body/cap normals were inward.
repair.py flips only 4224 body/cap faces into source03. repair-straps.py flips only
112 inward strap faces into source04. Both repairs preserve all vertex positions.
The old production Bedroll01 has the same inward-body/strap defect, visible in the
matched original native close-up. Source04 is the current source, not 02/03.
The current source-manifest.json pins the exact .blend and two FBX exports.

Blender23732 crashed during bpy.data.libraries.write({scene}); crash text and rejected
helper are retained. Blender22940 recovered using normal save_as_mainfile after
isolating just three objects in memory; original source hash stayed exact. Blender
3408 repaired body/caps;12904 repaired straps. All closed. Native17744 exposed the
body defect,15624 exposed straps,24416 retained04. All restored and closed.

native-pilot.py hot-loads via the existing ART_ROCK_PATCH_CAMP_GEOMETRY2_ dispatcher.
It verifies the exact AAA85 world, imports into CampGeometry_V2Trial, preserves old
build settings/collision flags/default materials, and substitutes only two meshes.
Original component overrides (including Cloth02) remain exact. Source/native all
triangle corners and UV signatures match, grouped by material role, at .001cm and
1e-5UV quantization. UV comparison applies Unreal's V flip. This does not verify
normals; actual images caught the inward faces, and repairs were visually inspected.

contact.py checks six peg terrain heights (max error about .00111cm), copied collision
flags and one native collision hit per prop. Unique support vertices and triangle
counts match. The first two over-strict checks failed because original FBX and
explicit source triangulation choose different diagonals. Floor triangles match;
pole/rope total areas match; peg area changes from1138.210 to1140.729cm2 with unchanged
vertices. Failed receipts are retained, and no identical-triangle claim is made.
These are focused checks, not navigation or player/headset certification.

Actual close and lagoon views are retained under the audit directory. The tent has
modest silhouette improvement; the bedroll is now closed and straps render. Both
still need cloth finish work. Initial04 bedroll frame had blurred crate textures;
the later matched cloth frame resolved the original wood without any crate edits.

SAVE_STUDY wrote/reloaded L_Island02CampGeometry02 and compared the normalized full
world, then automatically restored production. Study c30c9114... contains Tent02
(27068tri) and Bedroll04(10496tri); original was14324+1508tri. This cost increase has
not been measured. No new LOD claim, motion review, fresh-editor study check, package,
played route, headset performance or final AAA acceptance. Those are the next stage.

Raw serial receipts, captured images and section arrays remain on D in art-native/
aaa89-*. raw-evidence-manifest.json pins them. Native packages include rejected02/03
for diagnosis, unassigned importer materials, accepted working04/Tent02 and the study
map. Do not promote whole namespace indiscriminately. Prior checkpoint content,
569 protected pins,31 external files,19 unrelated dirty files and two selectors are
verified separately in preservation.json. All scene changes used official MCP.
