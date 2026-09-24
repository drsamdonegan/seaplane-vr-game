# Water fields: diagnostic progress, production preserved

NI-AAA ACTIVE. Parent de2c8214; no production art or public-build revision in this pass.
Read [the authoring record](../../../../artifacts/islands/island_02/water-fields-v001/AUTHORING.md)
for the exact experiments, limitations and next bounded pilot.

- Final normal and effective/raw depth shader outputs were rendered and inspected.
- Positive reflection/sky show-flag controls attribute the bright arch patch to sky
  compositing through the capture's opening. The exact combined cause of the flat band
  is not fully resolved; grazing-angle normal filtering also contributes to its flatness.
- Disabling HQ reflection projection did not fix it and is rejected.
- Temporarily Stationary sun + native reflection build + restored Movable sun gives
  brighter limestone reflections. The arch strip persists. A direct normal-rendering
  home comparison also changes aircraft/tree shading; both builds are discarded.
- An initial comparison confused globally disabled reflection flags with a baseline.
  That attribution was corrected; the direct fresh baseline/rebuild pair is retained.
  Do not cite the first disabled-control comparison as proof of a recapture regression.

All8 diagnostic material/instance assets are saved **unassigned**. Production uses the
original BeachProfile02 water graph, ShoreFinish source/material, CrownLOD/LeafPolish
plants and accepted cliffs. Editors17588 and7696 discarded their map/BuiltData previews.
Final fresh editor11584 verifies584actors,1,162plants, extra fields and exact original
map1b549b61.../BuiltData148e438f..., then closes. No Blueprint/C++ changes or new cook.
Both launchers retain new-island-crown-lod-1. No performance/flight/taxi/stereo pass claimed.

Next: local planar reflection pilot, explicitly scoped and costed on the forward renderer,
with home controls and rollback. Inspect the required clip-plane permutation/stereo path
before changing it. If cost/locality fails, try a water-only baked-reflection solution.
Do not repeat the rejected shared capture rebuild or claim the current water is finished.

Evidence filenames distinguish baseline, diagnostic, rejected rebuild and final restored
images. PNGs are actual native1280x900 captures. Render times are not synchronized.
`native-evidence.zip` retains executed helpers, tool results, UI/build logs and raw captures;
`evidence-manifest.json` verifies every entry. `preservation.json` pins308protected files.

![Original water](baseline-water-water_detail.png)
![Rendered surface-normal field](normal-water-water_detail.png)
![Rendered depth field](depth-water-water_detail.png)
![Rejected lit-capture preview](rebuilt-water-water_detail.png)
![Restored original water](final-water-water_detail.png)
