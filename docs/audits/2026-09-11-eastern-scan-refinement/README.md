# Eastern limestone scan refinement

The saved foot10 scene and both cliff-foot10-1 launchers remain the playable checkpoint. These comparisons are rejected trials, not AAA acceptance.

- Source8/native11 and source9/native12 placed one scanned section along the lower eastern cliff. All five actual Unreal views were inspected for each. Both read as an attached rectangular slab with abrupt joins and heavy shadow; both were restored and purged after verified native rollback archives.
- Source10 projected measured scan relief over a full-height surface. Its clay comparison showed stretched vertical features and a conspicuous foot. It was not imported.
- Source11 integrated scan-scale erosion into a complete wall based on the earlier mass2 source. Its clay comparison improved the geological scale, but inspection found40 nonmanifold edges. It was not imported.
- The subdivision diagnosis starts with the original CliffStructure wall (401 boundary edges, zero nonmanifold edges). Subdivision preserves manifold connections; the subsequent diagonal triangulation introduces faults. Centre-fan triangulation of the remaining polygons preserves those connections. Extra boundary edges subdivide the existing perimeter; boundary positions are retained during deformation.
- Source12/native13 rebuilds from that original source, with225278 triangles and two UV channels. Every native source/render triangle, winding, position, normal and UV passed transport verification. All five Unreal comparisons were inspected. The complete face integrates better, but oversized rounded cavities and the transition into the smooth western section still need refinement. It was restored and hash-archived; no collision, cost or motion acceptance was claimed.

The archive contains216 indexed files with148 unique payloads, including actual comparisons, native receipts, source recipes, topology diagnostics and the saved foot10 rollback profile. Local Blender files are separately hash-indexed; they are not accepted production source assets. The archive was reopened and every payload verified. Native rollback ZIPs remain in gates/cliff-continuous and are referenced by their retained receipts.

The next candidate, source13, uses thinner beds,55% of the prior erosion depth and a wider supported angular domain. Its source pair has been reviewed and it is being imported for a new Unreal comparison. The original01 wall supports radial profile sampling from approximately-67 to-9 degrees; the selected deformation fades at its boundaries. Full environment completion remains unproven.
