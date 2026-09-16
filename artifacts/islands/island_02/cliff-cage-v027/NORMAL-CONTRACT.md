# Explicit shading-study limits

Geometry, topology, UVs, roles, all822plants and838otherobjects remain exact toCage26.
This variant intentionally changes normals and smoothing/crease settings on the two
cliff meshes. It does NOT claim every untreated cliff corner normal is byte-exact.

The existing flat geometric-normal guard remains0.1degree. Requested curved normal
encoding is also checked at0.1degree. At fan boundaries Blender re-encodes some original
smooth corner normals: attempts1/2 measured0.676204degree maximum on sector04. An attempted
packed-data restoration failed because the custom-normal setter also changed sharp flags.
Those attempts are preserved; no exact-normal-preservation pass is claimed for them.

For the final isolated shading study the original automatic/smooth corners have a separate
1degree encoding limit, matching the existing native normal-transport tolerance. This is
a changed contract for the NEW shading experiment, not a relaxation of the pre-existing
0.1degree flat-face geometry guard. Report measured drift explicitly. Every saved corner
is exported and checked against actual native normals; no visual acceptance follows from
these numerical limits alone. Compare actual clays and Unreal before deciding to adopt.

## Terminal outcome

Attempt 4 failed on sector 04: curved requested-normal encoding error was 0.40499537
degrees against its 0.1-degree limit. Remaining flat geometric error was 0.03817264
degrees; original smooth-corner drift was 0.67620359 degrees. No Cage27 source was
saved, no export or native import was made, and no Cage27 render exists. Blender
reopened clean Cage26, then canonical canopy-v026 was reopened and closed cleanly.
Keep this failed experiment as evidence; do not treat prepared helpers as a qualified
variant or relax the curved guard to force a pass.
