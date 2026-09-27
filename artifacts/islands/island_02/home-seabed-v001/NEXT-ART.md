# Next environment refinement

Read current GAME-STATE for delivery status and ownership. NI-D15: no flight tests.

H211 repairs the bright entrance triangles with a source geometry taper. Do not repeat
the three-bed inspection or scale correction once its delivery is recorded. Source
author.json, saved-manifest.json and native before/after views explain the exact change.
OuterShelf and DeepSeabed boundaries already matched; neither required rebuilding.

The strongest remaining local water defect is the broad angular colour transition
visible on the right of home_arcs. Compare actual delivered views first. Distinguish
surface-normal/LOD facets from the legacy depth atlas before changing anything.

H211/depth-diagnostic.png/json is a read-only regional comparison of the three
current joined beds against the old atlas. The sampled entrance region has complete
geometry coverage. In the central entrance,17,640samples show median absolute atlas
error34.84m;93.1% of samples are over1m too deep. The image exposes the old rectangular
missing-EntranceSeabed area. Runtime Custom16 clamps with min(scene,atlas), so this
mismatch alone does NOT prove it causes the remaining colour facets. Exported bed
normals vary smoothly; there is no evidence of universally inverted or constant normals.
The diagnostic is not a replacement atlas and does not include Beach/LagoonFloor.

1. Fresh serial Unreal inspection: current HomeSeabed_V1 render asset, OuterShelf,
   DeepSeabed, Beach and LagoonFloor plus the current GEN_Sea material graph. Confirm
   current hashes against H211 saved manifest and unchanged assets against inspection.
2. Use one temporary diagnostic at a time with exact restoration. Compare current
   bed normals/LOD0 against the legacy home atlas. No opacity override to conceal gaps.
3. If depth data is responsible, rebuild the local optical atlas from all current
   visible surfaces, INCLUDING the repaired EntranceSeabed. Original recipe omitted
   it. Validate the current world bounds; do not just copy the old raster/UV extents.
4. If normals or coarse geometry are responsible, use Blender MCP to refine only
   the affected submerged bed while retaining exact shared boundaries and matching
   affected collision. Preserve dry shore contacts and navigable water depths.
5. Review close entrance, aerial, waterline and beach views on both islands; save,
   reopen, package and review the actual delivered scene. Preserve accepted waves,
   subtle cliff light, geology, woodland and compact lagoon/arch.

H210/NEXT-ART.md records the older atlas source and rejected optics. Its former
instruction to repair the mismatched entrance edge is superseded by H211.
Current camera: home_arcs position(3932.591,18074.720,2400)cm, looking at
(932.591,15074.720,-100)cm. Native geometry is centimetres; source metres mirror Y.

Secondary art gap after the mouth water transition: pale angular root skirts around
the three home beach trees and some woodland bases. Inspect actual meshes/materials
before editing, retaining grounded roots and current successful far canopy.

No whole-goal completion or visual approval is inferred from a single increment.
