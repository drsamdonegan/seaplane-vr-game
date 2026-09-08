# Scanned east-wall source review — 8 September 2026

Three source attempts are rejected. None was imported into Unreal, and no production asset or scene changed. The larger AAA environment and PSVR2 journey remain open.

1. The complete Coastal Cliff 01 scan was fitted around the east wall. Its long, low proportions required substantial height stretching; abrupt contour changes produced sharp folds and weak close detail.
2. Intact Rock Face 01/02 scans were assembled with uniform scale and rigid rotations. Their natural ledges looked promising in isolation, but the existing backing buried much of each sloping face. A backing-hidden control showed both the real source forms and remaining gaps.
3. Seven upright, overlapping masses were fitted below measured nearby ridge heights. More relief became visible, but the pier and wide views still read as separate slabs with exposed perimeters and repeated joins. This fails the coherent cliff requirement. The common campaign is parked at source 3/3, native 0/3; do not make a fourth trial under another name.

![Rejected final pier joins](final-pier.png)

![Rejected final wide assembly](final-wide.png)

Blender MCP performed all source operations. The original rock positions, UVs and corner normals were preserved in the two rigid assemblies. Source files and textures match their pinned hashes. Derived blends were explicitly saved. The new rock review and assemblies continue to report Blender's dirty flag after save/reopen; this is recorded rather than called a clean-state pass. A qualified-source before/reopen comparison matches the observed geometry, UV, triangle, normal, transform and camera data. That scoped comparison is not a complete saved shader-graph audit.

The first assembly invocation accidentally selected all backing LODs and stopped at its count assertion before linking them. Reopening the saved review and selecting the five base meshes corrected that implementation error. It did not produce an extra visual candidate. Raw failures, source renders, controls, original provenance, saved blends and executed helpers are retained in `evidence.zip`; `index.json` verifies every payload. The source-review clean assertion failure and unsuccessful path-format comparison are also retained.

Sources: [Coastal Cliff 01](https://polyhaven.com/a/coastal_cliff_01), [Rock Face 01](https://polyhaven.com/a/rock_face_01), [Rock Face 02](https://polyhaven.com/a/rock_face_02), all [CC0](https://polyhaven.com/license). Source creator/provenance records are in the archive.

The production map remains `22c926bb5fae946448db231c44fb07e2b9c009d87a236d0933910f3fe00c77dc`, with 335 actors/1,251 packages from the last native audit. Shadow configuration and six unrelated edits remain byte-identical. No runtime code changed, so unchanged runtime tests were not repeated.

Next: qualify an independent forest representation that addresses the original coarse crowns. Preserve the parked 64-pine trial and its distant-cluster caps, current tree roots and route clearances. Review source silhouette and density before any bounded native comparison; then assess held close/wide views and cost. These rejected cliff studies provide source evidence, not delivered graphical improvement.
