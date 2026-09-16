# Connected cliff-face cage — source study

The new construction method removes the scattered folds and jagged face edges, but the result is still a coarse triangular base. It does not yet resemble the layered limestone reference and is not retained in the game.

| Canonical source | Cage3 source |
|---|---|
| ![Canonical detail](C:/Users/User/Desktop/seaplane-vr-game/docs/audits/new-island/2026-09-16-connected-cliff-cage/canonical-detail.png) | ![Cage3 detail](C:/Users/User/Desktop/seaplane-vr-game/docs/audits/new-island/2026-09-16-connected-cliff-cage/cage3-detail.png) |
| ![Canonical wider view](C:/Users/User/Desktop/seaplane-vr-game/docs/audits/new-island/2026-09-16-connected-cliff-cage/canonical-wide.png) | ![Cage3 wider view](C:/Users/User/Desktop/seaplane-vr-game/docs/audits/new-island/2026-09-16-connected-cliff-cage/cage3-wide.png) |

All six archived source images were actually viewed. The canonical detail was rendered in the Cage1 session with the same canonical source, camera, material and light recipe. Trees are hidden temporarily for these geometry studies. These are Blender CPU renders, not Unreal acceptance images.

## What changed

1. Cage1 established explicit shared final-space planes, but holding inherited Y coordinates folded the skin. Finite original-wall tests found329/1112 physical-projection sign reversals.
2. Cage2 interpolated both final X/Y through a fixed original-column chart. The shared cap needed actual-boundary projected coordinates; its initial failure is archived. The saved source removed visible slivers, but triangles spanning a multi-face corner intersected once.
3. Cage3 cuts wall triangles along the cage creases. The first implementations exposed an incorrect reference coordinate for a cap-centre point, duplicate float32 positions, and accidental outer-wall eligibility. The final version restricts cuts and flat shading to actually changed inner faces. It saves/reopens exactly and eliminates the observed crossing and jagged crease edges.

## Evidence and remaining defects

- Cage3 source SHA256: `6be245fcad931e1f3e1b00ac4976fa4026f05542dff1f2b3d4e29c097d1cf1cf`.
- Two closed positive-volume solids,165750 triangles;7485 identical opposite-wound shared cap faces and243 paired boundary edges. Both232-face external caps, originalZ and below3m remain exact.
- All822plants,840poses and838other objects remain exact. Independent root support passes. The finite geometry screen has zero candidate nonadjacent pairs after exclusions; this is not a global intersection theorem.
- Untouched outer/top/low faces preserve geometry, UVs, material roles and smoothing exactly (35850/35559 faces). Parent-interpolated UV error is at most0.000003391. A separate full clipped-edge UV seam check has not run; the inherited manifest's refinement flag applies to the earlier refinement substep.
- Verified plane-face distances are within0.000016312m, but small triangles have unstable geometric/shading normals. There are27 exterior triangles smaller than1e-7m²; actual normal counts and extrema are in the diagnostic JSON. These require conditioning before native import.
- Large triangular facets, unworked margins and missing geological bedding remain obvious. Plane correctness is groundwork, not art acceptance.
- No FBX export, Unreal mutation/capture, motion, performance, gameplay or final art approval. All three prepared exporters are unrun. Earlier revisions' engine evidence does not apply.
- Blender10436 closed normally; fresh owners/listeners are empty. Canonical V35/c26, both public selectors and seven unrelated tracked edits remain exact. The current review package's strict source/cooked/staged/archive verification still passes; its foreground startup remains pending.

## Resume

Condition near-coincident inserted crease points in a fresh revision. Inspect the recorded tiny faces and short edges; use topology-aware local collapse/snap while preserving original positions, roots, both external caps, shared closure and the low shore. Recheck winding/manifoldness, plane distances and actual normals, UVs and source persistence. Preserve the monotone chart and exact crease cuts. After this source defect is resolved, inspect a plain native comparison before secondary detail. Develop coherent fractured masses and unequal connected bedding; the conspicuous triangular lattice is not the final rock design. Do not return to the rejected additive shelf masks. Full AAA and playable delivery requirements remain open.
