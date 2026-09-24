# WeatheredStones01

AAA-36 continues NI-AAA from d058ca06. The user accepts the cliffs and requests beautiful
trees, beach and water. This pass improves the harsh polygon edges of submerged stones.
It is a retained working revision, not final AAA or gameplay acceptance.

Official Blender MCP inspected the latest ShelfFairing01 master and its four flat-shaded
288-vertex/572-triangle reef prototypes. Each copied mesh receives four local convex
Laplacian averages (35 percent per iteration), then smooth vertex normals. This rounds
the layered bevels while retaining the asymmetric slab form. No procedural displacement,
new triangles, textures or external assets. UVs and materials remain from the old mesh.

All 599 object transforms remain exact. All 172,512 stone vertices were checked against
the current terrain for penetration, exposure and submergence; no reanchoring is needed.
The other 7,910 source objects match their geometry/normal/UV/transform/material/parent
observations, including the accepted terrain. The master retains historical tree proxies;
do not import those. Native trees remain TwigContinuity01 over FoliageNormals01.

Source saved/reopened by Blender 17688:
`DriftwoodCove_WeatheredStones01.blend`, SHA
`baee5031a31f98707f97eb21abb4110718678dcce4764d78992bf5973d67bf68`.
Parent ShelfFairing01 and every earlier source are preserved. Export uses the existing
centimetre/reflected-Y convention. Native positions and topology match exactly; maximum
normal packing error is 0.35412 degrees. Meshes remain 572 triangles each with one section.

Serial Unreal MCP dispatcher `ART_ROCK_PATCH_WEATHERED_STONES1_*` runs native-pilot.py.
INSPECT precedes IMPORT/APPLY. The complete 593-actor observer allows only four verified
mesh-binding differences. All materials, placements, collision flags, foliage, terrain,
water, light, jetty, home island and controls remain exact. Stones are visual NoCollision.
SAVE requires the reviewed visual-review.json. LOAD_SAVED in fresh editor 16276 verified
all four saved packages and the complete world after author 412 closed. Both closed.

Matched close/shelf/beach views retain the smoother stone sides and shading. Three of
43 captured frames (3/21/40) from one finite camera move were inspected. Do not describe
the entire sequence, flight or stereo as validated. Uniform gravel, strong dark stone
contrast in some views, fine foliage/performance and arch reflection remain open.

The motion client printed an HTTP session-termination 202 after its successful restored
receipt. The first packaging attempt caught a still-closing editor before starting any
build; the attempted retry caught the existing failed run. Both receipts are retained.
The new immutable build is `new-island-weathered-stones-2`; inspect its actual completed
receipts and the linked audit for delivery, timings and launcher selection.

[Native and packaged review](../../../../docs/audits/new-island/2026-09-20-weathered-stones/README.md).
