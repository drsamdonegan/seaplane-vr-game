# AAA166 — full-resolution arch-foot source

Parent: `5a8ebb270d430bddd8a5e8ffab3e33e66bf0b19f`. PROGRESS; full NI-AAA remains active.

Retain **DriftwoodCove_ArchJunction02.blend**, SHA256
`ab62c081116860c03b70f27ccfd82a082480149f4d057e362f6b999e58cd5f69`,
as the full-resolution geometry candidate. It is not selected production.
The original ShoreGrade01 master remains byte-identical (`bbca346d…`).

The source now has a rounder submerged right arch foot. Actual neutral close and down
views show the smoother junction without the black sliver found in the first attempt.
These are shape diagnostics: water and props hidden, neutral material, CPU Cycles,
16 samples, 1280×720, matching cameras. No Unreal or final material acceptance follows.

## Construction and preservation

The full current 3,045,530-triangle master was inspected through Blender MCP. The
patch has one 114-vertex boundary, 2,116 removed faces, and a valid single-valued chart.
Coarse AAA164 is a shape target only; no coarse crop was spliced into the master.

Revision02 replaces those faces with 6,314 triangles and adds 3,101 vertices: total
3,049,728 triangles / 1,525,888 vertices. All existing positions remain exact, including
unused removed-patch interior points. All 3,043,414 outside oriented triangles, UVs,
materials and effective corner normals remain exact. Existing point colours remain
exact; new colours and UVs use barycentric projection to the old source patch.
Maximum projection distance is 1.899816m. This does not prove final shader continuity.
All 8,508 other scene objects retain recorded mesh/UV/normal/material/transform/parent
signatures, checked again after saving/reopening the full 8,509-object source.

The first single-UV/normal-per-boundary-point assumption failed before any mesh edit:
seven boundary vertices have UV seams and 26 have normal seams. The author now copies
corner values from the original incident face and retains each of the 114 boundary
edges' source-side UVs, normals and material. Other boundary corners choose the closest
incident source triangle. Interior normals are angle weighted. Existing sharp edges
are retained. A point-colour attribute remains POINT/FLOAT_COLOR; no new UV mask or
material slot has yet been added. The five original material slots remain.

Independent whole-mesh edge counts confirm zero boundary and nonmanifold edges in
both original and revised meshes. All removed/new triangles lie wholly outside the
22.6m central corridor and below -0.25m. Minimum new triangle area: 0.001997186m².
Chart orientation is consistent. BVH tests against 247 nearby unchanged triangles
return four shared-edge pairs, no nonadjacent intersections and no coplanar cases.
This is not a gameplay/collision/solid-volume acceptance.

## Rejected first construction and correction

Revision01 (`05d9d84d…`) is retained only as evidence. Its unconstrained boundary
derivative produced a tall narrow dark sliver at the join. Five boundary corner
normals opposed their new geometric normals; minimum dot -0.542733. A separate flat
geometric-normal render retained the sliver, so changing normals alone was rejected.
Do not promote 01 or rerun it as a finished candidate.

Revision02 adds a constrained point inside each original boundary face, with maximum
0.10m chart inset. Each boundary edge retains the direction of its old face. A 2m
chart-space collar transitions from the original piecewise-linear height to the
retained smooth target. This is an explicit boundary-constrained reconstruction,
not repeated Laplacian fairing. The resulting surface has no opposing corner normals;
minimum dot 0.732969 / maximum angle 42.864°. Close and down neutral views remove the
sliver and retain the rounded foot. Minor inherited facets at the outer join remain
visible in neutral shading; judge them with the actual water/material in motion.

Seven images were opened: control/candidate01 close/down, geometric01 close,
candidate02 close/down. No image editing or interpolation was used.

## Next action

1. Continue from revision02 via Blender MCP, retaining 01 as rejected evidence.
2. Localize AAA165's continuous material to the submerged right-foot region and a
   transition collar. Preserve all dry geometry/material bindings and original UV0,
   colours and normals. Do not assign the shared-sampler combined shader globally.
   Inspect boundary faces before deciding the collar. A separate UV1 influence mask
   with zero influence along the material-region boundary is an option, not yet
   implemented or validated. Existing runtime UV generation is disabled; verify
   source/native UV channels if this option is used.
3. Save/reopen, export the final localized source, inspect/import through serial
   Unreal MCP, and prove oriented shape/sections/UV/colour/normal transfer.
4. Compare down/inside views and a short moving arch passage, including the shallow
   25–30cm fade and region boundary. Check for new colour seams and filtering changes.
5. Measure incremental GPU cost before promotion: AAA165 adds 175 material nodes.
   Then update affected bathymetry, LOD/collision and verified playable delivery.

AAA165 Blend02 graph signature `e769e472…` and all six packages are retained unassigned.
Its separate fresh-editor reopen remains unrun. Its coarse images removed a saw-tooth
material boundary, but they do not qualify this dense source. AAA166 performs no
native export/import, shader mutation, production map change or cook.

Blender PID16864 closed cleanly; no remaining editor/game/8000/9876 owner. Raw MCP
requests/results, including the initial failed assertion, are archived and rehashed.
See `preservation.json`: H160 production map/BuiltData/master/24 packages, 13 prior
study packages, unrelated work, both selectors and all 51 current archive files exact.
Current `new-island-water-facet-1` remains selected. Reflected caustics remain delivered.
User visual approval, played arrival/taxi/berth/escape and stereo/performance remain open.
