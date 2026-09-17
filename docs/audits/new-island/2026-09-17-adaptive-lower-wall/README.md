# Adaptive lower wall52 and saved exterior53

Source53 substantially reduces the coarse lower shelf seen in51. It is saved and
reopened, with all822 plants and all840 object poses preserved. It is a working
candidate awaiting Unreal qualification, not a production promotion or final AAA result.

Source53 SHA256: `36a695424b952b235c9c9bc3baed8fa811418121e869f1fd68dc4bb3823f1757`.
Immediate51 SHA256: `548c851efea8941319ba48d943e438893f168da6071cab86363d0d3465a68249`.

## What changed

- Adaptive subdivision follows the actual3D wall. A deterministic diagonal rule makes
  reverse-wound shared faces subdivide identically. All64 tetrahedron edge masks and
  repeated splits preserve closure, orientation, volume and barycentric lineage.
- The stronger foot field reaches above waterline with a0.02–0.7m protection fade,
  replacing the former arbitrary below3m freeze. Maximum additional movement is
  3.348564148m in X; all YZ and submerged vertex positions remain unchanged.
- Duplicate internal caps caused the remaining crossings. Removing their346032 faces
  leaves the exact906-edge join and a closed, consistently wound welded exterior pair.
  Each chunk is open only at that shared boundary. Old per-chunk closed-cap validators
  are therefore inapplicable; use the new paired-source review.
- Source53 contains223854/340970 triangles,564824 total. UVs retain per-corner immediate
  parent interpolation; material roles,232 external end-cap faces per section and
  immutable reference data remain traceable. Maximum barycentric reconstruction error
  is0.000028684736m. Old version-specific change-index arrays remain in parent51.

## Evidence and limits

Saved-source scope/root checks pass for822 plants;838 other objects and840 poses are
exact. Saved normals match the actually rendered study, with maximum encoding error
0.000002562 degrees and intended face deviation below25 degrees. The welded exterior
has no open/nonmanifold edges or winding defects. Its finite crossing screen has0
nonadjacent candidate pairs after exclusions and0 crossings. Shared-vertex neighbours
and coplanar containment are excluded; this is not a global nonintersection theorem.
Source and centimetre-float32 triangles remain nondegenerate.

Ten archived images were actually viewed: three first adaptive52 clays, three selected
exterior52 clays, a fresh matched51 foot baseline, prior51 detail/context clays and the
prior actual51 Unreal foot view. The source views use the same40mm camera definitions,
light and render settings. They are not new Unreal evidence. The large lower blockout
shelf is substantially integrated; broad smooth panels, soft noise, long dark grooves,
straight fractures and the coarse right transition still need art work.

No Unreal session,53 FBX export, native import, new collision/taxi result, motion,
performance, package boot or final visual acceptance occurred in this checkpoint.
The canonical V35/C26 world, selectors and seven unrelated tracked edits remain exact.
Blender14588 reopened canonical26 and closed; final8000/9876 owners/listeners are empty.

## Rejected attempts retained

The initial split implementation disagreed on paired diagonals and was corrected.
Adaptive-v2 collapsed2 triangles and reported93/105 float32 intersections; float64
diagnosis confirmed0/81. Adaptive-v3 prevented collapsed children but retained81
crossings. Collision-driven refinement resolved these after five rounds; that first
study passed822 roots but left the lower blockout intact.

The stronger foot variant initially refined into coordinate-precision folds:3481
crossings in05,3472 within original face54 and9 involving its cap. Orientation vetoes
removed all reference-child YZ flips in foot-v2. Its remaining1/920 crossings all involved
internal caps. The selected paired exterior removes those duplicate internal faces;
the complete exterior and its join then pass the fresh combined geometry check.

The foot-v2 collision MCP client timed out although the completed rejected report and
arrays were written. A first read-only completion request had a string syntax error;
the corrected request independently confirmed completion and clean51. Neither operation
was repeated as a scene mutation. All raw failures are archived.

## Resume

Start saved53 with fresh Blender controls and prepare FBX/native expectations. Reuse51
export/contact/native helpers carefully: do not use `faces[-cap_count:]` when cap_count
is zero or assert each chunk is separately closed. Verify the paired906-edge join in
centimetre precision, actual normals, new lower-wall first-hit contacts and taxi envelopes.
Then inspect matched actual Unreal focus/detail/context/wide/join/foot views before
choosing the next working base. Preserve51 rollback and the canonical map; continue the
full island AAA stages after resolving the remaining visible cliff defects.
