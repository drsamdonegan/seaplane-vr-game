# Left entrance terminal â€” source26/native21

The wrapping terminal now has a more continuous eroded face, reducing the large stacked projections visible from the lagoon and open sea. Source25's seaward-only Y chart was rejected in four clay views because the side shelves remained. Source26 instead uses a curved radial chart around (-120,-260) source metres, retaining 10% of the original radial profile plus measured limestone erosion. It preserves every height, 1,325 boundary vertices and the accepted inner face at source Y >= -245m. It remains an incremental improvement: the upper sawtooth join, adjoining shelves, right terminal and overall materials/water/vegetation finish are unresolved.

The accepted source has 555,097 triangles, 278,212 vertices and two UV channels. Blender reports zero degenerate or nonmanifold triangles/edges. Independent array comparisons preserve all stated boundaries and heights; maximum radial movement13.6103 source metres. Source SHA2568afcb3b144de1fd8b3458e724fa5b40d8a4f040142d260f980ae986a732b90bd; FBX69a39868cf38cb3b7e29233ced20dc161d854dc4013049ca8e42747c4945e104.

Every imported source/render triangle, winding, position, normal and UV was compared with the FBX. Position error0, UV error2.3842e-7, normal quantization error0.003937. Fresh Unreal10524 source/render payloads match the initial read exactly. Render actor358 and existing collision roles150/184 now use ContinuousCliff_V21/SM_CliffMass_Cave_L. The original inner face geometry and original hidden sectors remain retained.

Collision validation includes lagoon rays plus21 open-sea stations at eight heights:856 role-specific traces,476hits/380misses, maximum impact error0.002300cm. Four isolated beach/pier, wall, departure and taxi route boxes remain clear. These are geometry/clearance checks, not a newly played journey.

Five matched actual Unreal views, five samples from24 sparse captures around the80.6m terminal approach and two fresh views were inspected. The revised wall stays connected in the reviewed views. Existing undercuts and the upper sawtooth seam remain visible. Mono editor captures do not prove continuous video or stereo. Physical PSVR2 testing remains user-reported complete.

Three balanced desktop pairs per view: beach medians12.41â€“12.47ms with0.205â€“0.307ms added; open-sea terminal medians24.05â€“24.29ms with0.422â€“0.620ms added. That terminal view is expensive in both versions (baseline23.6â€“23.8ms), so this is not final performance acceptance. First close pair GPU components: candidate Basepass13.603ms/Prepass5.050ms/ShadowDepths3.207ms, baseline13.755/4.968/3.081ms. The native cliff material still merits rendering optimization.

Saved map:519actors/1559packages, SHA256092a2a33aad66e629801223b680df179f1edfdba16004b797caa45785741ba73. Native21asset08c5cff0c46ae9bfc834b32589ed5470cad1f2cd5258413efb5ed299023f8869. Fresh audit has no dirty packages and zero unbuilt light/primitive interactions; editor10524 closed cleanly. Both launchers still use build-cliff-entrance23-1 and therefore need this accumulated source24/source26 change in the next playable build.

Evidence ZIP:191 indexed records/147 unique payloads,260,311,585bytes, SHA256352237b1d969c2bbe1531848d8ef0f7ae6cf7884c88ba1a0f83e2aa09b2183e1. Every payload was reopened and hash-verified; the authoritative hash is also in evidence.json. Source/export are tracked separately. Rejected source25 remains locally retained and hash-indexed, not disposable solely because its metadata is archived.

Next: inspect normals along the boundary responsible for the upper sawtooth join, refine the right terminal, and reduce material rendering cost without weakening the art target. Full AAA completion is not claimed.
