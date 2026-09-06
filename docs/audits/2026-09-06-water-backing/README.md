# Water backing controls — 6 September 2026

Neither candidate resolves the water boundary across the required views. Both scene
changes were restored. The production map remains `91038c1c25f7949ea5dab32387716957440834c92b68ed5bb50577de768f3625`.
Pass3.E water visual work is parked at **3/3 controls**; continue track F. This is diagnostic
progress, with no new water-look, gameplay, package, stereo or performance acceptance.

The [previous control](../2026-09-06-water-boundary/README.md) identifies the visible square
as the 2.4 km rendered seabed contribution, rather than the distant edge of the 20 km sea.

| Control | Native operation and result | Visual decision |
|---|---|---|
| 2, PID34260 | Read `r.VertexFoggingForOpaque=1` with agreeing native string/int getters. Match only `GEN_DeepOcean` to existing `MI_Sand_Island`, then restore `MI_DeepOcean`. BEGIN/MATCH/RESTORE/FINISH verified; all1055 saved packages and full observed world outside material arrays preserved. | Nine matched Game View images inspected. Square and grey pier shallows persist. Material match rejected. |
| 3, Blender35744; Unreal36684/38200 | Blender MCP authors one centred metre plane with200 subdivisions per axis,40,401 vertices/80,000 triangles and affine UVs derived from the native Engine Plane. Export/import1 succeeds; a fresh process verifies the saved asset. Only the backing mesh is swapped, then restored. | Nine matched Game View images inspected. Exterior wash decreases, but the aerial square remains and the outside becomes darker. Grey pier shallows persist. Grid scene assignment rejected. |

The geometry result supports sparse backing interpolation as a contributor to the wash;
it does not prove that fog alone explains the residual boundary. Keep the unchanged fog,
surface per-pixel fog correction and shared neutral physics/water settings. A later permitted
water pass needs a measured continuity solution across seabed and backing, plus the separate
shallow/deep colour and wave contracts. Do not add a fourth current-pass tuning render.

## Verification and limits

Preflight1 refused the unavailable `KismetProceduralMeshLibrary` before mutation. Preflight2
uses installed `StaticMesh.get_static_mesh_description`, verifies native triangle IDs and
reads imported position/UV corners. Native import matches all80,000 source triangles and
40,401 unique lattice positions: maximum position error0.000001908cm, UV error0.000000043.
The receipt's `native_vertices=240000` is the expanded **triangle-corner** count. Actual GPU
buffer normals/UVs remain unverified; do not promote imported-source correspondence to that
claim. No C++ or runtime build was changed, and no unchanged passing suite was repeated.

The grid is one LOD/section/UV channel, Nanite off, no simple/section collision, with the
existing backing material. It stays saved as an **unused diagnostic asset** at
`/Game/SeaplaneVR/Environment/WaterBacking_V1/SM_DeepOcean_Grid200`. It adds one Content
package (1056 total); all1055 original package hashes are unchanged. It is not referenced by
the restored production backing. The additional80,000 triangles have no measured VR budget.
The retained package and current-evidence bindings remain stale/unverified as already recorded.

All scene comparisons cover the complete established native observable world, including
actor/component transforms, materials, collision, visibility, foliage instances and world
defaults. Unavailable registration fields remain null. Explicit native Game View is true for
captures; camera and Game View are restored afterward. Both owned editors and the clean,
saved Blender process exited. No production map save was performed. SAVE/AUDIT candidate
map modes exist in the helper but were not invoked or accepted.

## Evidence

`manifest.json` inventories147 raw/source payloads,397,403,234 bytes, with SHA256 for every
file. `control2` and `control3` retain original host/native images, responses and process logs;
`native` retains full world snapshots and receipts, including the failed preflight. Both exact
control2 scripts were copied before the next control. The earlier grid preflight2/import1
script was reconstructed from its single later view-restoration addition and verified byte
for byte against the original native receipt hash; it is not a rewritten receipt.

Canonical Blender/FBX/expected geometry and the unused Unreal asset are retained separately
and bound by the manifest. Binary source/Unreal assets use Git LFS. Native images and JSON
are preserved byte for byte. Unrelated working-tree modifications were left intact.

![Original exterior](control3/baseline/exterior.png)
![Grid exterior: less wash, residual boundary](control3/grid/exterior.png)
![Grid aerial: boundary still visible](control3/grid/aerial.png)
