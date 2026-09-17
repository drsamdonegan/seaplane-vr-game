# Continuous cliff construction studies

Source 63 remains the working art base; production remains V35/C26. Neither study
65 nor 66 was saved as a Blender source or imported into Unreal. All 589 bulky
trees were already replaced, with 233 retained plants making 822 total. NI-AAA
remains active and incomplete.

## Findings

Study 65 used a shared piecewise affine volume deformation over the wider lagoon
wall, with entire tree-support faces protected. Its independent tetrahedral
Jacobian check passed. Subdivision raised the mesh from 2,850,594 to 5,205,246
triangles. Conditioning removed 4,364 precision slivers, leaving 5,200,882
triangles, closed surfaces, no precision collapse and all 822 supported roots.
However, 25 proper intersections remained and the six matched clay views showed
too little visual benefit. This candidate is rejected. Do not keep repairing it
merely to qualify the same weak appearance.

The corrected residual diagnosis V2 reproduces those 25 failures only after
float32 quantization. V1 misattributed the first nine paired-sector faces; retain
it as a failed diagnostic, not the authoritative interpretation. Screen tolerances
and exclusions were not relaxed. The long conform operation completed after the
300-second observation timeout; it was recovered, never duplicated.

Study 66 rebuilt a continuous exterior with Blender voxel remeshing. Fifteen
actual source clays were reviewed: coarse baseline/sculpted, fine baseline/sculpted,
and the fine baseline with volume preservation disabled, each in context, wide
and right views. The coarse surface rounds the ledges too much. The fine surface
has faceting and spikes, and neither removes the underlying difference in treatment
between wall areas.

| Fine remesher variant | Triangles | Proper crossings | Source precision failures | Native collapses | Potential same-XY root support |
|---|---:|---:|---:|---:|---:|
| Volume preservation enabled, baseline | 1,429,448 | 14,764 | 2 | 2 | 792/822 |
| Same mesh after scanned relief | 1,429,448 | 15,068 | 2 | 2 | 792/822 |
| Volume preservation disabled, baseline | 1,419,308 | 76 | 4 | 2 | 788/822 |

The controlled change disabled only volume preservation, retaining 0.175 m voxels
and 0.25 adaptivity. It identifies a major source of intersections before sculpting.
All three meshes are closed and consistently wound, showing why manifold topology
alone is insufficient. The remaining failures are not qualified away.

805 roots would require changed heights on the preserved-volume fine mesh and
816 on the unprojected mesh, with maximum ground changes of 0.201542 m and
0.216537 m respectively. These are support diagnoses, not accepted placements.
No plant was moved. Materials/UVs, route and arch clearance, shore contacts,
native fidelity, motion and performance remain untested for these candidates.
The coarse geometry and unprojected sculpted variant were not geometry-tested;
the latter was generated but not rendered or visually accepted.

## Reviewed evidence

All images are Blender source clays, with plants hidden temporarily and prototype
normals. They are not Unreal acceptance evidence. `manifest.json` lists the hashes
of all 21 reviewed images, the compact reference photo 6 and the earlier native
63 wide view used for comparison. Existing Poly Haven `cliff_side` CC0 relief was
reused; its provenance is recorded in both versioned study directories.

![Unprojected context clay](66-unprojected-context.png)

![Unprojected wide clay](66-unprojected-wide.png)

![Unprojected right clay](66-unprojected-right.png)

## Resume

Use source 63, not either rejected study. Next isolate raw remeshing from adaptive
simplification: a fresh 0.25 m voxel study with volume preservation, adaptivity and
pole fixing disabled. Measure geometry and inspect matched views before elaborating
it. If it supplies a valid construction surface, apply deliberate broad limestone
forms before a final remesh, instead of deforming already simplified triangles.
Passing geometry does not make a rounded wall acceptable art. Require a clear
reference-led improvement across the wall before source/native qualification.

Do not revive guessed cap removal, source 65 precision micro-repairs, or the completed
tree replacement. Qualify tree support, arch/route/shore, normals, material/UV transfer
and native fidelity afresh if terrain changes. Native 29 has not started.

Every temporary scene reopened source 63 clean. Canonical C26 reopened clean and
Blender 23096 closed through official MCP. Unreal never opened. Final owner/listener
checks are empty. The canonical sources/map, public package selectors and seven
unrelated tracked edits remain exact. No current package or final visual approval
is claimed.

The two large derived study-65 union caches remain on D: and are hashed under
`local_debug_payloads` in the manifest; they are deliberately not Git payloads.
All other source-study files, including original geometry, per-sector results,
scripts, configs, diagnostics and images, are included in this scoped checkpoint.
The excluded union caches can be regenerated from the recorded source and scripts;
they are not inputs to the next study. `raw.zip` contains the serial MCP requests,
results, timeout recovery, cleanup and preservation receipts.
