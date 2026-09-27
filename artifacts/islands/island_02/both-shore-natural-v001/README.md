# Natural compact-island shore — H217

This art increment softens the submerged flanks of the small island's jetty bank.
The conspicuous straight diagonal now blends more gently into the surrounding
sand. Thirty-one existing reef stones follow the revised bed, and a matching
optical-depth atlas keeps the turquoise-water transition aligned with it.

The larger island remains part of NI-D15. This pass surveys its remaining sharp
low ledge; it does not claim to have corrected that separate shape. NEXT-ART.md
identifies the current receiver and continuation. No flight tests were run.

## Source and native result

- `DriftwoodCove_ShoreNatural01.blend` is the saved terrain source. `propose.py`,
  `author01.py`, `flank-proposal.npz` and `geometry-change01.npz` own the change.
  It moves6478submerged vertices, retaining topology, material indices, UVs,
  colours, dry ground, central navigation faces and8508other source objects.
- `export01.py`, `export-manifest.json` and `native-expectations.npz` pin the FBX.
  Every oriented native LOD0 triangle, corner normal/UV0 and render UV1/colour
  was compared with source. `native-fidelity.json` reports the actual tolerance.
- `DriftwoodCove_ShoreNatural02.blend` adds31native pose controls to the unchanged
  terrain source. `stone-actual.json` owns exact saved native translations;
  existing reef mesh, orientation, scale and spacing stay intact. The controls
  are world-space reference empties, while the terrain remains island-local.
- `prepare-atlas.py` replaces only2300raw pixels affected by the changed bank.
  The inherited finite filter changes1440encoded pixels. All other raw depths
  remain exact. The new water graph changes only the compact-island depth texture;
  wave, reflection, caustic, colour logic and home optical depth remain intact.
- `saved-manifest.json` records one terrain mesh binding, one water binding and
 31instance height changes in the677actor world. Four new assets are versioned
  under `ShoreNatural_V1`; original assets remain unchanged.

Three distance levels retain the inherited3049728/1524864/762432triangle counts
and screen thresholds.64static scenery traces pass (max.001353cm error). These
are focused shoreline checks, not a flight, performance or whole-AAA pass.

## Review and delivery

Six final and three persisted native views were personally inspected. The sand
transition is softer and reef contacts are improved. A mild near-jetty bank crease,
the large island's low ledge and broader naturalness/performance work remain.
`visual-review.json` distinguishes native, persisted and packaged image review.
Six actual packaged scenery views were also personally inspected. The
shore-natural-1 archive passed integrity verification and its scenery runtime
exited0. Both launchers select D:/SeaplaneVR-Builds/shore-natural-1/archive/Windows.
`delivery.json` and `closure-audit.json` pin the verified final state. All native,
build and runtime owners are closed; protected unrelated files are restored.

The initial mesh normal setter did not update Blender5.2's explicit FLOAT_VECTOR
corner `custom_normal` attribute. Three unsaved attempts were restored. Directly
writing that attribute produced the intended normals without introducing fans.
The rejected setter/fan files are evidence, not instructions to repeat them.

Unreal's three-LOD build took approximately14minutes. Do not send concurrent MCP
calls while it runs. The original temporary dispatcher was restored after editor
closure. A WindowsPowerShell5 packaging preflight failed before launching a build;
its empty directory is retained. Packaging uses pwsh. GAME-STATE owns current
package/owner status and any unfinished delivery work.
