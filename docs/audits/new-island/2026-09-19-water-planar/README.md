# Lagoon reflection pilot — not promoted

Live planar reflections improve the rippled limestone reflection, but cost too much
for this project. The original saved scene and playable build are preserved.
NI-AAA remains active; this checkpoint is diagnostic progress, not finished environment art.

Before:

![Original water](clip1-water-water_detail.png)

Corrected horizontal reflection at50%:

![Live reflection trial](horizontal-water-water_detail.png)

From the beach:

![Beach trial](candidate-beach-beach_to_water.png)

The smooth strip near the arch is only partly improved. At50%, two paired600-frame
editor comparisons add5.014/4.928ms GPU time. At25%, they still add4.502/4.457ms.
The launch-only shader setting also showed roughly.8ms cost across separate editors.
These are desktop editor measurements, not packaged or headset acceptance.

Held-camera home comparisons are visually consistent; initial camera-jump frames had
differing texture detail and are not valid isolated before/after controls. See
water-planar-v001/home-comparison.json for static-region measurements and limitations.

The two saved WaterPlanar_V1Trial material packages remain unassigned. The temporary
reflection actor and map edits were discarded. Fresh editor7556 verified584actors,
1,162plants, roots/light/beach extra fields, original water graph and renderer clip0.
All317protected files remain exact. Existing CustomDepthWorldUnits debug-shader failure
is logged; the trial water compile returned no errors. Initial property/rotation mistakes
were recovered and retained as failure evidence, not used as successful comparisons.

Full recipe, observations, costs and next implementation:
`artifacts/islands/island_02/water-planar-v001/AUTHORING.md`.
`native-evidence.zip` contains executed scripts, actual captures, CSVs, results and logs;
`evidence-manifest.json` verifies every archived entry. `preservation.json` verifies bytes.

Next: bake a local lit reflection for the destination water, avoiding a second live scene
render and shared capture rebuilds; retain the existing depth/shore behaviour. The public
package remains new-island-crown-lod-1. No new motion, flight/taxi, stereo or user acceptance.
