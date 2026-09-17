# Layer-aligned strata45

Saved/reopened source SHA256:
`d587dd009a6a2d453e521ef4e5f1ecce6db52f0bb1e79489814165c3d323eb7a`.
Parent43: `b62edd9051fdf3b68a15ebedb0caf1fb0841a586820dac3e44a273ccb2886812`.

The44 experiments isolated triangle aliasing from shading. Normal smoothing alone did
not fix serrated ledges. This version replaces two strictly positive local(-Y,Z) disks
with a constrained mesh aligned to bedding shoulders. Original43 vertices, disk boundaries,
all unselected triangles/corner UVs, shared/external caps and838 other objects stay exact.
The new interior erosion is shallower and quieter;25-degree bounded normal fans retain
real creases. The two sectors drop from624820 to441552 triangles (29.33percent fewer).

New vertices retain exact barycentric reference provenance. New triangle UVs use a coherent
physical(-BlenderY,Z) metre chart. The old wall has true per-corner seams, so the initial
vertex-UV collapse was rejected. Retained UV corners are unchanged; native limestone uses
world mapping. Historical42 and29 face-index metadata is not misrepresented as current45
topology; the parent43 cache preserves history.45 has explicit remesh45 provenance keys.

Blender's normal encoder initially combined declared fans around19new04faces, giving
0.2604-degree error. Cyclic corner rotations did not fix this. Explicit sharp boundaries
between distinct intended fans do: no rotations were required in the successful source.
Saved geometric-flat errors04/05 are0.033742/0.053582degrees; deliberate smooth-intent
errors0.035324/0.084890degrees. The0.1-degree guard is unchanged. Intended smooth normals
deviate at most24.9972/24.9981degrees from their faces. Native normals are checked
separately against both declared flat and deliberate smooth corners.

Source scope/roots822, joins, topology, normal readback, local provenance and centimetre
precision pass. Source crossing screen reports no intersections, but tested0 nonadjacent
pairs after exclusions; this is not a complete global proof. Source first-hit contacts:
80 distributed+64 focused04+64 focused05=208, against all18 terrain meshes.

Three saved-source clay images were actually viewed. They confirm cleaner ledges with
less triangular chatter, while long continuous courses, stepped joints, the treatment
perimeter and surrounding cliff consistency remain art defects. Source rendering alone
does not establish native or final AAA acceptance. Check the linked audit for the latest
Unreal result and candidate disposition.

Control: `gates/mcp/aaa03-cliff-cage-source-30` and fresh `aaa03-cliff-cage-native-20`.
Audit: `docs/audits/new-island/2026-09-17-layer-aligned-strata`.

Native20 passed all441552 triangle correspondences and218316 declared flat/smooth faces
(654948 corners), maximum normal difference0.375707degrees.208contacts and7routes pass.
Ten matched native images were actually viewed. Dark continuous shelf profiles, stepped
joints and the conspicuous patch perimeter remain; retain45 only as a technical working
basis. The production world and all2778 packages were restored exactly. Six trial assets
are archived here; both engines are closed. No launcher or packaged-game switch occurred.
