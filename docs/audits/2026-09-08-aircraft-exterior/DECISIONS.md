# Aircraft exterior decisions

## D-AE-1 — UVs for existing tiny hull faces

Smart projection collapsed seven nonzero hull slivers. Preserve every vertex and triangle; reserve a 64-pixel strip in the shared 4K atlas and give each face a separate 32-pixel triangular UV island. The minimum UV-area guard stays 1e-12. Blender source/reopen and serialized FBX checks pass. Original source remains unchanged.

## D-AE-2 — distinguish old tessellation from source-to-native fidelity

The original-native topology identity check fails for six parts. Blender's current polygon triangulation uses different diagonals/fans while all original vertex positions and triangle counts match exactly. Keep that identity result as FAIL; do not describe the replacement as identical topology to the previous native assets.

The prepared source remains the source-to-native topology authority. Its new native source and render arrays must match its oriented triangles, positions, UVs and normals under the existing tolerances (0.02 cm, 2e-6 UV, 0.02 normal component). Those limits do not change.

For cosmetic use, separately measure 28 barycentric samples per changed triangle in both directions. The first adjacency-only query gives loose bounds on cap fans; the corrected query searches all target triangles where needed. The largest conservative sampled distance is 0.017339 cm, below the existing 0.02 cm position tolerance; this does not prove a continuous surface bound. Surface-area relative change is at most 5.63e-7. Original physics meshes, body, pivots, interaction anchors and traversal geometry remain protected. Permit a native appearance preview on this evidence; require unchanged collision behavior and complete world preservation outside the nine visual mesh/material assignments. AAA acceptance remains open.
