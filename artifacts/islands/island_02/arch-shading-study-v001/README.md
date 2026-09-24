# Arch shape and shading isolation

**AAA119 — original arch shape and shading isolated; scene restored.**
NI-AAA ACTIVE / PROGRESS. H119=artifacts/islands/island_02/arch-shading-study-v001.
Parent AAA118 checkpoint8a69416a rejected coarse radius erosion. Native13880 opened
the canonical625-actor AAA115 world. Two texture-free grey diagnostic materials
compiled with zero errors, explicitly saved unassigned in ArchShadingStudy_V1Trial.
One keeps interpolated normals; one uses derivative geometric face normals aligned
to vertex orientation. Full original ShorelineForm01 mesh unchanged throughout.

Six actual1280x900 native captures inspected: production/neutral/face-normal shading
at matching downward and oblique-close poses, with water/deep surfaces hidden.
The broad straight underwater face persists in both grey controls, proving a
geometric contribution. Production colour strengthens it. Interpolated normals
make the narrow triangular strip more conspicuous; face normals reduce the strip
but facet upper detail and do not fix the broad form. Neither control is production art.
Read-only hash-pinned source survey:3101 faces in absX12..20,Y85..108,Z-12..2m;
17 faces over30deg corner-to-face normal disagreement, none over60deg, maximum
35.00030deg. Original author.py explicitly caps these normals at35deg: deliberate
smoothing, not evidence of corrupt import. Do not replace all normals or dry cliffs.

Initial documentation UTF8 read corrected before write. First downward capture
was absent after asynchronous shader compilation/subsequent capture; discarded and
recaptured after waiting for actual files. Built-in CustomDepthWorldUnits SM5
diagnostic shader emitted D3D11 compiler warnings; new control materials had zero
compile errors. No use of that failed engine mode as evidence. All six reviewed
images are saved, with matching camera/visibility receipts and source survey.

Original five material overrides and visibility restored; full world reloaded and
editor13880 closed. Map a3ed9b08/BuiltData148e438f and both horizon-water-1 launchers
unchanged. Accepted flowing caustics, home, cliffs, trees, beach and jetty preserved.
No Blender/C++/Blueprint/package change; two diagnostic assets remain unassigned.

NEXT: if continuing NI-V56-BED-01, separate the narrow normal transition from the
broad vertical face. A local source normal experiment should target surveyed corner
faces only and retain all positions/UVs/colours/materials/dry normals; judge against
production shading in actual native views, not grey controls. It cannot by itself
resolve the larger geometric form. Any later landform concept must propose a clear
rock-to-bed relationship before another dense export; do not repeat rejected radius
erosion, talus cover, minor relief or broad one-axis footing. Keep user-accepted dry
cliffs intact and prioritise coherent water/shore appearance. Live normal journey
still requires new readiness evidence; do not repeat unchanged resume attempts.
Played arrival/taxi/escape, final package journey, stereo measurement and user visual
review remain open; this diagnostic is progress, not final AAA acceptance.
