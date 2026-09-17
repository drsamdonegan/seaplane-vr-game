# Conforming lower-wall source57: source checks pass; Unreal review pending

Source37 continued verified commit `84ceaa23` from immutable source53. A bounded
lower-wall patch now uses relief sampled from the existing CC0 `cliff_side` scan,
with geometry split along the displacement field's breaklines. Source57 was saved,
reopened, independently checked and exported as two FBX files. No Unreal session
was started. Source53 remains the working base; canonical production is V35/C26.

Tree replacement is already complete: all 589 original bulky trees were replaced,
233 improved plants retained, and all 822 plants remain exact in this revision.
All 840 object placements and the other 838 objects are unchanged.

## Actual visual review

Twelve Blender clay images were actually viewed: patch, context and foot for
baseline53, the rejected procedural conditioning trial, the initial scan trial,
and the corrected front-only scan trial. These are supporting source views,
not Unreal acceptance evidence. The final three images use the geometry saved57.

The scan gives more varied angular masses and recesses than the procedural study,
whose repeated horizontal bands still read too regularly. The visible improvement
survives restoring the hidden back surface. Broad inherited grooves, straight
fractures, coarse facets, soft upper panels and the abrupt coarse right transition
remain. This is a candidate for in-game comparison, not finished AAA rock.

| View | Source53 | Selected source57 geometry |
|---|---|---|
| Patch | [Before](baseline53-grid-patch.png) | [Candidate](front-conditioned-patch.png) |
| Context | [Before](baseline53-grid-context.png) | [Candidate](front-conditioned-context.png) |
| Foot | [Before](baseline53-grid-foot.png) | [Candidate](front-conditioned-foot.png) |

The latest reference photo6, prior53 native wide/context, and three existing scan
source/material images were also inspected for direction. The manifest hashes
these six supporting references separately; they are not new candidate renders.

## Representation and failure history

The patch spans game Y178.137..204.137m and Z0.837..16.837m. A shared piecewise-affine
X displacement uses a 0.5m triangular YZ grid and a 2m perimeter fade. The cutter
splits the welded pair at field breaklines and propagates cuts to adjacent faces.
Immediate-parent face and barycentric lineage carries UVs and material roles.

1. The first bounded cutter left 904 unmatched edges because neighboring faces
   outside the patch did not receive their shared-edge cuts. Rejected before save.
2. Corrected cuts closed the pair, but float32 conversion exposed 27 finite-screen
   crossings and 96 precision-bad faces. Rejected, with the complete diagnostic kept.
3. Link-safe endpoint conditioning eliminated slivers but initially also touched
   original-only short edges, causing two crossings outside the patch. Rejected.
4. Restricting conditioning to edges involving newly inserted vertices passed
   source/collision screening. Its procedural bands were not selected visually.
5. Scan-conditioned source56 saved and passed pair, roots and normal checks, but
   the independent external-join check found 0.861328125m movement of the sector04
   back cap. Source56 is explicitly rejected and must never be imported.
6. Front-only support restored 33,516 moving back vertices. There are no triangles
   spanning moving front and back support; the two supports are separated by
   25.292404m in X with an unchanged perimeter. Reconditioning this field produced57.

The geometry-conditioning limit is explicitly 0.5mm of parent reconstruction error;
observed maximum is 0.499022256mm. This is a bounded approximation, not exact original
geometry. UV/material interpolation retains exact declared parent barycentrics.
Do not claim all older cap triangles are unchanged: their topology was subdivided.
Their added field deformation is zero; conditioning error is bounded separately.

The displacement file is the already archived Poly Haven CC0 `cliff_side` EXR,
SHA `5862340f3ac119c715e857ad858aaf2cdc10b7a8c4573c62ccb127c0e84a10d4`.
Local provenance is in `artifacts/environment/limestone-material-source/cliff_side/`.
No user reference bitmap was used as a distributed texture.

## Saved source57 checks

Source SHA: `9c5be963590b3e14ea8b8943a01066e7a68c67cc16fb7b919de22aa0b32b4016`.
Parent53 SHA: `36a695424b952b235c9c9bc3baed8fa811418121e869f1fd68dc4bb3823f1757`.

- 366,526 / 434,660 triangles, 801,186 total; 400,595 welded used vertices.
- Exactly 980 matching shared-boundary edges; welded pair closed and consistently
  wound, with no duplicate internal caps. Each chunk is open only on the shared join.
- No source or centimetre-float32 degenerate triangles; zero finite-screen proper
  crossings. The screen excludes shared-vertex neighbors and coplanar containment;
  this is not a proof of global nonintersection.
- Both external-cap added deformations are zero. Parent reconstruction errors are
  0.492215mm / 0.012443mm there, within the stated conditioning bound.
- Actual saved roots pass for all 822 plants. All 840 placements / 838 other objects exact.
- Full-precision CORNER normals read back exactly; 673,502 declared smooth faces,
  encoding error at most 0.000002562 degrees; intended fan deviation below14 degrees.
- Two FBX exports passed preflight and preserve source positions/normals. Export
  and native expectation hashes are verified in this checkpoint.

Source53's unused historical bookkeeping vertices are retained as a prefix. New
`conforming57_source_faces`, `conforming57_source_barycentric`, and the
`conforming57_newvertex_parent_*` arrays own the new topology's provenance. Do not
interpret old midpoint-parent or adaptive53 arrays as the new vertex lineage.

## Restoration, preservation and next action

Blender304 reopened canonical C26 clean, then closed normally. Independent process
and listener inspection found no engine/game owner and no 8000/9876 listener.
Native25 was not launched. Production map, V35/C26 sources, source51/53, both
launch selectors and the seven unrelated tracked edits remain exact.

Fresh source38 must inspect57 and generate contact rays against the actual saved
mesh plus expectations for the 980-edge paired boundary. Do not reuse53 contacts
or its906-edge expectations without regeneration. Then native25 should import the
two versioned meshes, verify actual LOD0 positions/normals/joins/roots/routes and
inspect matched lit views before deciding whether57 replaces53 as the working base.
Restore/archive that native trial explicitly. Source56 must remain rejected.

Current package foreground readiness is unanswered. No package boot, selector
switch, dynamic water/jetty, played arrival, moving performance, headset or final
user approval was claimed. Full AAA-03 and the remaining art/delivery stages stay open.

`manifest.json` hashes the source bundle, all12 viewed comparisons, supporting
references and `raw.zip`; the latter preserves the source37 MCP requests/results,
diagnostics and checkpoint scripts. Any whitespace-only cleanup of author scripts
preserves the exact executed bytes inside `raw.zip/executed-source/`.
