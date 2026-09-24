# Angular limestone study and reduction

Source69 is a saved, reopened authoring study with more angular, interrupted beds and
1,625,076 terrain triangles, down from source67's9,028,204 (82% fewer). Its closed/wound
topology, precision and finite proper-crossing screens pass. All822 improved plant
meshes, materials and poses are exact. This is progress on AAA-03, not production,
runtime performance, gameplay, root-contact or full NI-AAA acceptance.

Production remains V35/C26 and the canonical map. Source67 is retained as the construction
comparison; source63 remains the native-qualified rollback. No Unreal session, import,
map save, C++ change, Blueprint change or package was made during this study.

## Actual visual review

All18 new clays were opened and reviewed, together with source67's four matching saved
clays, the actual native67 right-wall capture and compact-arch reference6. Cameras,
light and exposure match for the wall/aerial comparisons. Root565 has a separate matched
pair. These are Blender source views; trees are hidden in wall clays to expose geometry.

| Version | Decision from the pictures |
|---|---|
| Angular V1 | Rejected. Sharper faces but continuous grooves and aligned vertical joints read as manufactured courses. |
| Broken V2 | Better interrupted ledges and broader planes; a discontinuity in segment shoulder widths was found in the generator. |
| Broken V3 | Continuity corrected; same improved direction in all four views. Rejected by two finite triangle crossings after reduction. |
| Protected V4 / saved69 | Retains the improved forms; all four saved/reopened views checked. Selected as the next authoring/native study, with open defects below. |

Saved69 views: [context](../../../../artifacts/islands/island_02/cliff-cage-v069/saved-context.png),
[wide](../../../../artifacts/islands/island_02/cliff-cage-v069/saved-wide.png),
[close right](../../../../artifacts/islands/island_02/cliff-cage-v069/saved-right.png),
[aerial](../../../../artifacts/islands/island_02/cliff-cage-v069/saved-aerial.png).

N69-V1: close beds still have coarse edges, broad smooth areas and some long parallel
ledges. N69-V2: upper rim, exterior, arch transitions and submerged profiles remain
comparatively plain/abrupt. N69-V3: exposed trunk skirts remain. N69-V4: actual material,
UV, custom-normal, native collision/render, motion and performance review is pending.
The source clays are not a claim that the reference appearance is finished.

## Construction and geometry

The study measures the current67 inner radial envelope and translates the radial volume
toward unequal angular beds based on the smoothed63 envelope. V2/V3 add deterministic
piecewise planar relief, interrupted projections and staggered fractures. V3 continuously
interpolates shoulder widths. The deformation changes351,725 vertices, maximum5.703282m;
Z is unchanged before reduction. Root slices guard the deformation, not full contact.
No post-sculpt voxel rounding or rejected-triangle/sliver repair was used.

Unrestricted COLLAPSE reduction to18% produced two crossings: one near
(112.9,-169.85,-14.9)m Blender coordinates, outside all sculpture, and one near
(-57.1,-168.6,6.15)m. V4 excludes3m neighborhoods of those folded surfaces from reduction;
all1,417 excluded vertices are retained at exact coordinates on the installed Blender
5.2.1 LTS build. Zero-weight exclusion was informed by the
[official Blender collapse implementation](https://raw.githubusercontent.com/blender/blender/main/source/blender/bmesh/tools/bmesh_decimate_collapse.cc)
and then verified on this actual build. The
[manual](https://docs.blender.org/manual/en/latest/modeling/meshes/editing/mesh/cleanup.html)
also explains vertex-group weighting. No global safety guarantee is inferred from them.

Final812,560vertices /1,625,076triangles: edge multiplicity and winding pass; minimum
source area1.2528015535e-7m2, native float32 area0.00125827198cm2; zero precision failures,
zero collapsed native-coordinate triangles, zero tested nonadjacent overlaps/proper
crossings. The screen excludes shared-vertex neighbors and coplanar containment and
does not establish native collision, clearance or an exhaustive mathematical proof.

Four existing material roles remain: rock, sand, ground, seabed. New8m dominant-axis
box UVs are saved, plus8degree-clamped angle-weighted prototype corner normals. Source
signature and all822 plant signatures match after reopening. Native normal fans, seams,
material appearance and collision/render correspondence still need checking.

## Tree contact diagnosis

The completed replacement remains589 bulky originals replaced +233 improved retained
=822 plants. Do not redo it. All338,601 retained actual-base sample positions hit terrain;
the highest-hit diagnostic still reports233 plants with samples more than2cm above the
surface, no newly exposed or newly embedded plants. Worst sampled gap5.329193m. Equal
counts do not prove unchanged contact at every point or solve the existing skirts.

The largest numerical change was tree565: one negative gap changed by4.328574m. Full
vertical hit stacks show a new overhang at41.353874/40.622860m above that sample. Its nearby
support surface is37.023354m versus37.025299m before (about2mm difference). This was not a
4.3m support displacement. The sample is below the local support in both sources.
Highest-hit-only values can be misleading with overhangs; use local surface/inside-volume
classification when qualifying contact.

Both [before67](../../../../artifacts/islands/island_02/cliff-cage-v069/root565-before67.png)
and [after69](../../../../artifacts/islands/island_02/cliff-cage-v069/root565-after69.png)
show the pre-existing flared root skirt protruding from the sloped cliff. Correct the
visible base/terrain junction while retaining the approved canopy appearance. The old
unchanged128,928-position search seated only19/233 and must not be repeated unchanged.

## Saved source, preservation and continuation

Saved `artifacts/islands/island_02/cliff-cage-v069/DriftwoodCove_AngularStudy.blend`:
310,444,720bytes; SHA256aeb06fc2679261f14c2744c216cfa299296546b1c8ddca3f775bf2effc6132ae.
823objects =one continuous terrain +822plants. Parent67 SHA256
139a5c915838d5a1ac79f8f903125bbf9dc5d564f1ed58cd8f125ffb25535068.

Official serial Blender MCP, sole PID23792/9876. Tools and source were inspected before
mutation. The Decimate API-document lookup returned `kind:missing`; read-only RNA then
confirmed the actual available properties. All author/preview/check/save calls finished.
Saved67 was restored after every temporary scene operation. Canonical C26 was reopened
clean (840objects), then the MCP server closed. Final processes/listeners8000/9876 are
empty. Protected sources/map/selectors and seven unrelated tracked edits are exact.

Control `gates/mcp/aaa03-cliff-cage-source-46`; source and audit are D-backed. Raw requests,
results, logs and helpers are in `raw.zip`; the manifest pins selected source artifacts
and reviewed images. Reproducible interim numeric caches are hash-listed separately
without deletion. The control `checkpoint-head-verified.json` records scoped Git/LFS
verification after commit. No live handle remains.

NEXT source47/native30: start from saved69, inspect actual material/native appearance
before another cliff-shape iteration. Independently verify render/collision/export UV and
normal correspondence at the new triangle count; do not reuse the9million-triangle
native29 assumptions unchanged. Review exposed root bases with local/overhang-aware
surface checks and actual views, then fix contact. Continue exterior/arch/submerged
profile art, coherent shore/water, jetty/camp, lighting, motion, measured performance and
current packaged delivery. Do not redo tree replacement, rejected V1, unrestricted V3
reduction, old sliver loops or unchanged water controls. The prior arch-water audit
corrected N67-V5: side outlines are physical cliff/sea silhouettes and the dark band is
arch shadow, not evidence justifying a water spatial blend. NI-AAA remains ACTIVE.
