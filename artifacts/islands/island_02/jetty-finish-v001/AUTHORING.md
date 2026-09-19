# JettyFinish01 — rounded barrel and rope shading

Parent: verified 56c141972bd96a7031551fb1a18862029b5029d0. NI-AAA remains active.
The previous goal turn was PROGRESS: LeafShade01 revision 02 was saved, verified and delivered.

Fresh native float-height and deck views showed strong flat panels on the barrel sides.
Blender inspection confirmed all 53,832 triangles of the original floating assembly had
flat shading. The source still uses the original 24-sided drums; extra subdivisions were
unnecessary for this surface correction.

The new Blender source keeps every position, triangle, UV, material role and object
transform exact. Curved barrel sides, bands, ropes and fenders now use smooth normals.
Planar end caps, the 1,560 wood triangles and the separate shore-link source remain flat.
The original source file is untouched. See source-inspection.json, recipe.json and
source-manifest.json for exact source hashes and counts.

One mesh was imported into JettyFinish_V1Trial. Every imported triangle maps bijectively
to the original native mesh and new source. Position and UV differences are zero.
Wood normals are exact; all other imported normals match the authored values within
0.31 degrees of packing precision. Triangle count remains 53,832. Materials and collision
mode are copied from the original; the existing component material overrides are retained.
See import-analysis.json and import-proof.json.

Only Island02_BarrelJetty.FloatingDeck changes its mesh binding. All 584 actor records and
1,162 plants otherwise match. Sixteen static deck / shore-link contacts, anchor, endpoint,
motion properties and collision responses remain equivalent. Same-session original and
candidate probes match exactly. The first probes had an unresolved default physical
material (None), later resolving to Engine DefaultPhysicalMaterial, also inside the raw
serialized hit. contact-resolution.json retains both states and the strict original /
candidate comparison; canonical comparison changes only that proven default alias.

Native close and deck comparisons support retaining the smoother surfaces. A 12-second
side pass captured 46 native frames; samples 3, 24 and 43 were actually inspected. Full
world and camera restoration passed. The client printed a 202 session-teardown warning
after successful completion; the run was not repeated. This is sparse mono camera evidence,
not full-rate shimmer, physical bobbing, played taxi or headset acceptance.

Save attempt 1 stopped at the default-material comparison. Attempt 2 preserved a rollback
but stopped before saving because SetStaticMesh had not marked the map dirty. The helper
now explicitly modifies the owned actor/component before saving; attempt 3 succeeded.
No failed attempt is counted as saved. Saved-candidate and the later fresh-editor manifest
are authoritative. The new package passed source/cook/archive verification, three packaged
camera reviews with 600-frame CSVs, and normal explorer/aircraft/ramp startup. Both launchers
now select new-island-jetty-finish-1; the previous LeafShade archive is preserved. Read
package-reverified.json, launcher-selection.json and the dated review audit for delivery.

The existing static lagoon reflection is retained. Barrel paint still lacks fine relief,
and beach pebbles read as isolated grey clusters against uniform sand. Next art priority:
inspect the current ground-dressing source and refine the sand/pebble transitions without
moving the accepted cliffs, changing beach grading, or obstructing walking/taxi space.
Refresh the lagoon cube after a substantive retained beach/scene appearance change.
