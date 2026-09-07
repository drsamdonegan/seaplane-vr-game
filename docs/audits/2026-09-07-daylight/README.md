# EF8 — saved lagoon daylight, 2026-09-07

The production island now uses one global sun at bearing 225°, elevation 48°.
This replaces 92°/62° and lights the beach-facing limestone wall. The native water
highlight follows the same light. One change/render/review cycle was used; the
four fresh native views show a visible improvement. AAA acceptance remains open.

Unreal MCP inspected the full scene, light/sky/post/fog properties and water graph
before changing only the Sun rotation and recapturing the existing skylight.
Intensity, temperature, sky settings, materials, terrain, physics and runtime code
remain unchanged. `scripts/game/game_tunables.json` and the new
`environment_lighting_finish.json` agree with the saved scene.

SAVE and fresh editor 39576 agree on all 313 observed actors and the extended
lighting state. Of 1,161 Content packages, only the production map changed;
the other 1,160 packages and six unrelated tracked files are byte-identical.
Both owned editors closed after explicit saving and clean verification.

The matched beach wall region increases from mean luma 33.28 to 137.95/255,
with no channel at or above 250 in that region. This measures the lighting
consequence, not a reference-derived quality threshold. See `wall-consequence.json`.

The exposure audit found `r.EyeAdaptationQuality=0`: installed UE 5.8 source
disables the EyeAdaptation show flag and bypasses physical-camera exposure.
The stored EV13.5 settings therefore do not prove active EV13.5 calibration.
No exposure setting was changed; game/editor equivalence and headset comfort
still need runtime evidence. The water graph has no separately baked sun vector.

`final/` contains the reviewed beach, pier, aerial and exterior captures.
`verification.json`, package manifests and `raw.zip` retain the native evidence.
The remaining visible gaps include coarse/sparse canopy, repetitive cliff surfaces,
bare shore areas and unfinished aircraft detail. Next: canopy coverage and quality.
Current packaging, the full PSVR2/Sense journey, moving stereo review and native
90 Hz remain required. No unchanged C++ build or broad runtime suite was repeated.
