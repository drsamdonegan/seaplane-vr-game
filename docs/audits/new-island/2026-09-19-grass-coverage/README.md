# GrassCoverage01 — cleaner beach vegetation

The 283 coastal grass clumps retain their smaller proportions with cleaner colour and more
continuous blades. Filtered black edges are reduced; a modest mask gain improves visible
coverage. Fine narrow tips still alias. This is progress toward NI-AAA, not final approval.

![Current packaged beach grass](packaged-pebble_close.png)

[Original native view](original-close-1-pebble_close.png) · [Matched current view](soft-close-1-pebble_close.png)
· [Actual moving camera](beach-candidate-motion.webp) · [Current lagoon](packaged-beach_to_water.png).

All 4,606 upper-island grass transforms,1,162 canopy plants,1,855 pebbles and accepted cliffs
are preserved. Five new beach-only groups allow local materials; no new collision.
The static lagoon reflection is updated to match. Blender geometry/placements are unchanged.
Fresh editor verifies saved assets and world. Read AUTHORING.md for recipe and source mapping.

Both launchers now select `D:\SeaplaneVR-Builds\new-island-grass-coverage-1\archive\Windows`. Current source/cook/archive and normal
player/aircraft/ramp startup checks pass. Three 600-frame packaged captures: contact_close 3.8103ms, pebble_close 3.5656ms, beach_to_water 10.7013ms.
These are1600x900 D3D11/SM5 RTX3070 mono measurements, not flown-arrival/headset acceptance.
Four editor 600-frame ABAB captures show 331 draws per phase, GPU +.3983/+.16385ms and
basepass +.0225/-.0062ms. Grouping cost is not isolated by this material comparison.

Eight comparison stills, the lagoon still and three of 43 motion frames were inspected,
plus three packaged views. The animation preserves native pixels and capture intervals.
Initial Saturate input and fresh editor-only billboard-name mismatches are retained in
the evidence archive with inspected recovery. No original runtime state was normalized away.
Next: coherent canopy/water/light integration and the ordinary playable journey.
