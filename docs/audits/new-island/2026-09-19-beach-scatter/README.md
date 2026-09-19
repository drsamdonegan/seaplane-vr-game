# BeachScatter01 — graded limestone pebbles

The beach now has smaller stones mixed through the sand, with varied warm limestone tones
and scanned grain. The isolated grey clusters are replaced while the camp and walking route
stay open. This is a working art refinement; NI-AAA remains active.

![Current packaged beach close-up](packaged-pebble_close.png)

[Before](baseline-close-1-pebble_close.png), [shore view](packaged-beach_detail.png),
[lagoon view](packaged-beach_to_water.png), [moving close-up](beach-candidate-motion.webp).

1,855 source-fitted pebbles replace 393. Four original meshes and their NoCollision settings
are preserved. Every stone intersects current sand; 6,055 other source objects and terrain
are unchanged. Source and native poses pass, including fresh Blender and Unreal reopen.
Native changes are confined to four pebble groups and the refreshed static reflection cube.
Cliffs, trees, water geometry/parameters, controls, camp and jetty remain intact.

Material01 was too bright and 02 too cool; retained 03 adds warm variation and finer grain.
The reflection is rebaked from this scene at 1024px per face; no per-frame capture.
The [scope proof](../../../../artifacts/islands/island_02/beach-scatter-v001/scope-proof.json)
documents graph/parameter/pose checks and their limits.

Both launchers select `D:\SeaplaneVR-Builds\new-island-beach-scatter-1\archive\Windows`. Full source/cook/archive and startup checks
pass. Three diagnostic camera pairs and 600-frame CSVs pass; GPU medians: pebble_close 3.4632ms, beach_detail 6.0426ms, beach_to_water 10.6547ms.
These are 1600x900 mono RTX3070 measurements, not headset or a flown arrival.
Editor paired basepass changes are about +.023/+.025ms with 304 draws. Whole GPU medians
are noisy; no speed improvement claim. The initial profiler metadata issue was corrected
and repeated with actual per-phase counts/material/pose readback.

43 native moving frames are preserved at their original timings, with five inspected samples.
This does not prove full-rate flicker or played movement. Evidence retains 253
raw entries and 21 inspected images. [Preservation](preservation.json) verifies
340 prior files unchanged, with only the map and two selectors changing.
The prior playable archive and seven unrelated edits are retained.

Next: the jagged beach-to-cliff contact strip (BEACH-FOOT-01), visible behind these pebbles.
The existing grass readability and arch-water strip, played arrival, headset and final user
visual acceptance also remain open. Source/map/package hashes are in GAME-STATE and the
saved manifests; this page does not declare the environment complete.
