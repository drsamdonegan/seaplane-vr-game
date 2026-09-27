# Next: continuous home entrance seabed

Read GAME-STATE first for actual delivery and ownership. NI-D15: both-island
environment art only; no flight testing or pilot tuning. Keep the accepted cliffs,
canopy, clear lagoons, modest cliff light and compact natural arch.

H210's accepted material changes only Custom17 exterior waves. It deliberately
restores all failed opacity/depth experiments. Do not reapply `path`, `direct` or
`continuous` trials. Do not repeat a full wave investigation or repackage H210
without a new reason.

The remaining pale shapes offshore of the home entrance are sharp triangles,
not shoreline foam. Fresh native inspection, visibility isolates, geometry exports
and material graphs are in this directory. Use them to start a geometry repair.

1. Compare persisted-home_arcs.png, persisted-home_aerial.png and the delivered
   equivalents with references 1/4/7. Use the home_arcs camera in views.json:
   position (3932.591,18074.720,2400)cm, target (932.591,15074.720,-100)cm.
2. Open the current saved map; serial Unreal MCP only. Freshly inspect and export
   OuterShelf LOD0, all relevant query/physical backings, collision flags and
   transforms. The existing DeepSeabed/EntranceSeabed exports are fresh H209/H210
   visible geometry; they are unchanged by H210. Verify hashes/world before reuse.
3. Inspect the three surfaces together through Blender MCP in common world metres.
   Match actual visible triangles to coverage gaps/joins. Do not assume z-fighting
   or inverted faces without proof. Native triangle winding is negative Z for
   BOTH exported beds, so the sign alone does not prove an inverted mesh.
4. Author a versioned continuous submerged transition joining the entrance bed,
   outer shelf and deep bed. Preserve shore contacts, dry scenery and existing
   usable depth. Avoid another overlapping coplanar cover. Carry any affected
   physical/query surface coherently; only static checks needed, no flight tests.
5. Regenerate the local optical bathymetry from the final actual joined surface if
   necessary. Keep both lagoon shallows clear. Judge surface continuity from the
   close offshore, aerial, entrance and low-water views before committing assets.
6. Save/reopen source and native assets; inspect both islands, including timed
   water views. Package the actual accepted result, review it, select launchers,
   preserve unrelated combat files and update GAME-STATE. No final AAA claim until
   the wider environment meets the reference direction and remaining gaps close.

## Current native surfaces

- DeepSeabed actor219: LagoonCompact_V2/SM_LM_Flat_DeepSeabed. Translation
  (0,-9025,0)cm, scale (.525,.525,1). World bounds X ±63000cm,
  Y -73705..94295cm, Z -4567.62..-129.56cm.
- EntranceSeabed actor224: FlatLighting_V1/SM_LM_Flat_EntranceSeabed. Same
  translation, scale (.7,.525,1). Bounds X ±7560, Y -6190..15335,
  Z -1347.16..-136.8cm.
- OuterShelf actor237: FlatLighting_V1/SM_LM_Flat_OuterShelf. Same translation,
  scale (.525,.525,1). Bounds X ±27720, Y -38425..17080.974,
  Z -1636.46..142.196cm. Not exported in H210; inspect/export next.
- GEN_DeepOcean actor147: background plane at Z -4500cm, no collision.
  Temporarily hiding it did not remove the original bright triangles.
- All three beds use HomeRefresh_V1/MI_HomeBeach01, which already has submerged
  absorption. It is not plain dry sand. See bed-materials-before.json.

Read-only analyze-seabed.py finds no projected triangle in either exported bed
at (0,15000) and (0,16000)cm. DeepSeabed starts covering (0,18000), depth1447.95cm.
EntranceSeabed covers (0,14000), depth1049.49cm. OuterShelf must be added before
calling these true scene holes. seabed-topology-analysis.json preserves local
boundary edges and samples. Do not repeat only the two-surface analysis.

The original HOME depth atlas is
artifacts/environment/continuation/lagoon-bathymetry-v1/T_LagoonBathymetry.png,
1024², depth = channel² * 5000cm. UV=(P.xy-(-30000,-39250))/(60000,57000).
Source recipe: scripts/game/prepare_lagoon_bathymetry.py and lagoon_depth_water.json.
The failed continuous-depth trial revealed an abrupt rectangular atlas region;
blindly trusting the old atlas makes appearance worse.

Read-only source inspection during packaging found an additional concrete clue:
inspect_lagoon_depth_boundary.py exported Beach216, DeepSeabed219, LagoonFloor230
and OuterShelf237 for that old atlas. EntranceSeabed224 was NOT included.
prepare_lagoon_bathymetry.py originally rasterized bounds (-40000,-46000) to
(40000,30000); the current water graph uses the later reduced bounds listed above.
Verify the actual current actor transforms and all visible bed owners when rebuilding
the atlas. Do not assume the old image includes the entrance or current geometry.

H210 runtime is a scenery review, not a flight/performance test. Its timed images
are sparse samples, not a continuous stereo-motion acceptance. Home pale angular
tree-base skirts remain a secondary art gap after the water/seabed repair.
