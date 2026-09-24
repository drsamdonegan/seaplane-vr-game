# Pier-side limestone end

Source 70/native 43 carries the erosion of the full pier wall around its entrance-facing end. Matched Unreal views show that the smooth strip and sharp triangular shelves have been replaced by a more continuous rock surface. This is a selected local improvement; adjoining oversized outcrops, broad smooth planes, the upper tree/plateau edge and overall environment fidelity remain unfinished.

The wall contains 496,961 triangles and 2 UV channels, divided into 452,946 dry and 44,015 submerged-material triangles. All original heights, boundary vertices and positive-angle main-face positions stay fixed. Triangles are split at 0.3m before deformation to protect the submerged surface. Every native source/render triangle, winding, position, normal and UV matches the frozen FBX within the established tolerance: position error 0cm, UV error 2.98e-8, normal error 0.003937.

Actor 354 and query 160 use the new exact surface. Shared aircraft barrier 193 uses a bounded correction of the previous backing, 712,008 triangles and maximum 1.9561m source displacement. Outside/submerged coverage at 1,062 source samples changes by at most 0.000023m. The dense native-ray manifest is also checked at source. All 712,008 native backing triangles match exactly.

Native collision: 1,152 exact-surface ray comparisons pass, maximum error 0.001741cm, plus 4 isolated route sweeps. All 754 combined contacts pass, including 54 inherited boundary/submerged approximations explicitly proven unchanged in both source surface and previous backing. These checks do not represent a played journey. The two previously grounded pine instances remain unchanged, with native roots 2cm below their supporting ledges.

Source 69/native 42 was visually selected but rejected by the denser native collision test: three 0.3m contacts differed by 2.94–5.94cm because triangles crossed the vertex-only height guard. Source 70 fixes the triangle boundary. The earlier source 69 backing trial was separately rejected for 4 protrusions. Failures are retained; no tolerance was widened.

Four current native views and 3 of 25 sparse native approach frames (000/012/024) were inspected. This is not continuous video or stereo evidence. Fresh-editor 23340 persistence/collision audit passes, zero unbuilt lights/primitives. All four fresh views were inspected and the editor closed cleanly. Package verification follows.

Mono RTX3070/UE5.8.2/D3D11/SM5 editor, 100% screen percentage: three balanced source 70/source 68 pairs per view. Beach-facing GPU deltas+0.16335,+0.08805,+0.12390ms; close+0.43170,+0.44385,+0.50990ms. Candidate medians 17.5099–17.5616ms and 15.9458–16.0368ms. These are desktop measurements, not headset performance. Physical PSVR2 testing remains user-reported complete under the amended brief.

Saved map: 529 actors, 1,677 packages, SHA256 08fdda351b1d5c2202bae27c56129e468838153eb7f9e5331349a00919cf7171. Aircraft, controls, water and tree placements are preserved. The launchers remain on cliff-full68-1 until the replacement package passes verification.

## Playable integration

Source fa817810 built in 209.25 seconds with native exit0 at D:/SeaplaneVR-Builds/cliff-end70-1/archive/Windows. Strict post-startup verification passes:51 files,2,511,639,232 bytes,1,594 cooked headers,9 required maps,27 journey input packages and3 teleport preview packages. Diagnostic startup19380 exited0; actual startup image inspected. Controls executable SHA256 remains 0f773d4c030adb518eba70bfa73d6dbc92c64b42525fa413b470260d5cbde39a. Both launchers select this build and their DryRun checks pass. This is not a newly played or stereo journey.

Next lower-wall identification: three close-view source rays at pixels1200/250,1450/350,1650/450 intersect current actor355/source14 ahead of the other three candidate surfaces tested. Target the adjoining InteriorCliff01 for the next oversized-outcrop revision; confirm native/source ownership before mutation. Do not assume the distant plateau239 owns these lower-wall features.
