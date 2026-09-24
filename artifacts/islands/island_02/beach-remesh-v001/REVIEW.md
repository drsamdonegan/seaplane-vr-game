# AAA128: refined beach source ready for integrated Unreal review

Previous AAA127 was PROGRESS: its source diagnosis established that coarse triangles
could intrude into the channel despite passing vertex tests. Parent checkpoint is
29c144c2695f765ff24edab4d08e0b2cf7fda03d. This pass is PROGRESS: a different geometry
method produced a saved, reopened, verified and exported source revision. NI-AAA is
active. No native import, production change or new playable delivery occurred here.

## Authored revision

DriftwoodCove_BeachRemesh01.blend SHA256
dbe13ab8080eda884e27b39d54895a6bcdabbcaa591a3919beb13ded7ca0b0eb.
Terrain FBX SHA256
bf13aafad91682a04fb3661a16b39c6a6ad3927be23548be5649e9ed12e9c9fa.
The FBX contains only terrain, not old source vegetation or a replacement whole world.

Starting from accepted ShorelineForm01, conforming shared-edge refinement replaces
10,614 sediment triangles with54,306. There are21,846 added vertices; all382 source
boundary edges remain exact and no hanging interior edges were introduced. Every
new corner records barycentric coordinates in its original parent triangle.
The whole source now has1,514,455 vertices and3,028,866 triangles, of which2,974,560
outside triangles keep exact geometry, materials, UVs and effective corner normals.
Existing vertex colours remain exact; added colours and UVs are parent-interpolated.
Sharp source edges are inherited by their child edges.6054 protected scene objects
and all stone meshes/XY/orientation/scale remain exact across save and reopen.

Raw height-field studies produced abrupt underwater cuts and were rejected. Their
study01/study02 arrays and neutral images are retained. The final constrained
minimum-curvature surface produces a smooth beach-to-bed transition in both the
oblique and close neutral renders.20 cross/alongshore source profiles were reviewed.
The final patch hash is b763d2f1; full assembly ee289b15. These are source diagnostics,
not actual Unreal appearance or motion acceptance. In particular, final custom
normals and the existing water material must still be judged together in Unreal.

## Clearance and contact scope

Refined faces crossingY199 retain their pre-deformation geometry; source interpolation
error is at most7.63micrometres. The prior measured route/turn region lies outside the
deformation. This still requires native regression checks. The berth design uses
measured aircraft root bounds with
centre[+/-8,213,1.265], sampled pitch+/-6deg and roll+/-8deg, explicit margins, and
an additional0.5m downward heave allowance. This is a design allowance, not a measured
wave maximum or a newly passed gameplay test. The expanded positive berth lies at
X[1.7755,14.2245], Y[208.0914,217.9086]. Its nominal nose is1.3428m from the jetty tip;
expanded lateral box clearance to the deck is0.3418m.

The sediment rectangleX+/-14.5,Y199..218.5 contains the design footprint. All15,495
triangles crossing it have every vertex belowZ=-3.001m, so their full affine surfaces
obey that ceiling. The remaining vertical design margin is0.1556m after the stated
attitudes, base clearance and heave allowance. This does not prove a continuous
taxi path, native collision or boarding interaction. Native swept-box checks and
actual berth/water behaviour are still required before production promotion.

Contact checks covered2103 stones and698414 stone vertices;200 stones were reseated
vertically (maximum3.7116m). All other checked props retain exact ground support.
No source scatter/reef stone AABBs overlap the protected approach rectangle.

## Next action

Do not regenerate the source or import the rejected study arrays. Import the saved
BeachRemesh01 FBX into a fresh destination, preserving current build/collision/material
settings. Use the current625-actor AAA122 world and exact rollback. Adapt AAA126's
integrated terrain/stone/water workflow, including both water-atlas bindings.

The topology changed: atlas rasterization MUST use terrain-before.faces for the old
mesh and proposal.faces for the new mesh. Old helpers indexing both meshes with the
same face array are invalid. Determine the changed footprint from patch source faces
and the assembled patch. Update CURRENT coast-column-v001/CoastColumn03 atlas while
preserving fixed coast/apron coverage. Do not bind an old rejected atlas.

Verify imported triangle positions/UVs/materials/normals and vertex colours against
native-expectations.npz and expected-colors.npz. Map all2454 source stone identities
to current instances, applying only the200 measured Z shifts. Then compare integrated
water-visible close/profile/float views and motion, with source/native channel and
berth collision checks. Reject regressions. Only promote after actual visual gain,
scope proof, save/reopen and current playable/package validation. Final whole-goal
user visual and played/headset acceptance remains open.

## Reproduction and cleanup

Official Blender MCP ran inspect/refine, contacts, author, export and source assessment.
Offline math helpers fair-surface.py and assemble.py operate on recorded arrays.
Refine writes raw-refined-proposal.npz; fair-surface always reads that raw input to
avoid cumulatively smoothing its own output. The canonical order is inspect/refine,
fair-surface, assemble, contacts, author, export, assess-source. Output paths are
versioned and the author refuses to overwrite an existing saved source.

The initial refinement guard rejected an already-completed sixth iteration; the
corrected guard requires an empty pending-edge set. A sharp-edge assumption stopped
the first author call before scene mutation; explicit child-edge inheritance fixed
it. A PowerShell quoting error prevented one plotting command from starting; the
corrected plot and actual source review succeeded. All failed receipts remain in
gates/mcp/aaa128-beach-remesh-source-1. No failed attempt is treated as a pass.

Blender25356 closed clean after export/reopen. ownership.json verifies actual owner
and listener absence. Current production mapf5742161, both camp-detail-1 launchers,
delivered flowing cliff caustics, all prior checkpoints and unrelated work remain
unchanged. This revision is an unpromoted art candidate, not a new accepted build.
