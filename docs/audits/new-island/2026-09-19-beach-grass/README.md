# BeachGrass01 — lower, more natural beach planting

The283 beach grass clumps now sit lower among the pebbles, keeping the beach open.
Their previous triple enlargement produced31–161cm reeds; this revision gives approximately
12–65cm clumps with broader proportions. The original scanned variants and placement
positions remain. Fine blade edge/coverage quality still needs work; NI-AAA is active.

![Current packaged beach grass](packaged-pebble_close.png)

[Before](before-close-pebble_close.png) · [Matched current native view](candidate-close-pebble_close.png)
· [Moving camera evidence](beach-candidate-motion.webp) · [Current lagoon](packaged-beach_to_water.png).

All4,606 upper-island grass instances,1,162 canopy plants,1,855 pebbles, accepted cliffs,
beach contact, camp and jetty remain intact.283 grass scale/Z fields change; no added
grass actors or collision. Static lagoon reflection06 is refreshed to match the scene.
The saved source and fresh Unreal reopen pass. Both launchers select
`D:\SeaplaneVR-Builds\new-island-beach-grass-1\archive\Windows`. Source/cook/archive and normal player/aircraft/ramp startup checks pass.

Three packaged camera views each have600-frame captures: contact_close 3.8492ms, pebble_close 3.5768ms, beach_to_water 10.7223ms. These are1600x900
mono D3D11/SM5 RTX3070 measurements, not flown-arrival or headset acceptance. Editor
ABAB tests show318draws in every phase, noisy GPU changes and+.021/.076ms basepass.
The first profiler attempt's harmless transform roundtrip mismatch and its measured,
scoped recovery are documented in AUTHORING.md; no unreported broader state normalization.

Four candidate stills and three sampled frames of43 actual editor frames were inspected.
The animation preserves all native pixels and capture intervals; it is sparse camera
evidence, not full-rate gameplay. Raw tools, failed attempts, images and CSVs are retained
in the verified evidence archive. Next: isolate the remaining fine-edge/coverage issue
without changing the original shared grass assets or returning to oversized plants.
