# Inner limestone fragments and repaired shading join

2026-09-16. NI-AAA progress. The corrected **inner-face-v003** is a qualified local
improvement ready for canonical integration. It is **not yet bound in the saved map**.
V32/c23 and all 822 approved plants remain retained. The full AAA goal remains open.

The new wall has thinner, interrupted layers, staggered joints and irregular projections
and recesses. Its geometry changes only sectors 02/03. The previous V1 study's rectangular
raised patch is avoided. V2 introduced a thin shading seam; V3 removes that visible line
by restoring the original sharp edges separating each internal cap from the visible wall.

## Actual native comparison

All nine images were opened and inspected. Camera definitions and observed scene fields
match; the fresh-session comparison removes only the inspected memory address from a
white light-colour struct representation. First flank texture streaming was coarser than
later views. Do not attribute texture warmup or tree wind to geometry improvements.

| Canonical V32 | V2: interrupted layers, defective join | V3: corrected join |
|---|---|---|
| ![Original inner wall](before-close.png) | ![V2 visible join](v2-close.png) | ![V3 corrected inner wall](v3-close.png) |
| ![Original flank](before-flank.png) | ![V2 flank](v2-flank.png) | ![V3 flank](v3-flank.png) |
| ![Original aerial](before-aerial.png) | ![V2 aerial](v2-aerial.png) | ![V3 aerial](v3-aerial.png) |

The wall remains softer and less geologically varied than reference 6. Neighbouring
cliffs still have jagged repeated slabs. The aerial retains a regular bowl/ring,
conspicuous pale rim and beach slopes, and canopy masses that need further art work.
This qualification is for a bounded improvement, not final environment acceptance.

## Source and native evidence

- V2 complete source: `63a3c70421ddf9bb4c1033deee3cc88f59b9732d42756b08d4b316e0046426a2`.
  Two meshes change 17,173 and 16,308 vertices, maximum 1.46734 m and 1.35872 m.
  Each shared cap is rebuilt with 232 triangles. All Z values, submerged exterior
  triangles, 9,269 coincident controls, 838 other objects and all 840 poses are preserved.
- V3 complete source: `6c524f73588c8572dd79afec1d132ad53d68c00e5e26cc2273a4d037556a7365`.
  Exactly 119 original sharp-edge flags are restored per mesh. V2 positions, topology,
  UVs, material roles and all plants are exact. Corner normals change only in the
  711 incident corners per mesh; the original tolerance outside those fans is unchanged.
- Both sources save/reopen exactly, pass the finite crossing review and all 822 root checks.
  Native imports preserve geometry, triangle fingerprints, sections and material overrides.
- Fourteen sampled native exterior boundary controls: maximum angle mismatch is
  12.548802 degrees for V32, 122.588149 degrees for V2, and 20.400336 degrees for V3.
  The V3 remaining variation is measured; it is not claimed to be zero.
- V3 passes 48 distributed wall contacts (maximum error 0.0008961 cm), 822 roots,
  seven route sweeps, 16 jetty contacts, 529 home actors and 1,697 home packages.
- Complete optical raster regenerated from all 18 meshes / 1,981,118 triangles.
  Raw depth, filtered depth, coverage and encoded PNG are exact to V32/ShoreDepth_V1.
  Image SHA `0b907e3bc8829f411287cdf5f2eb73f21a355db6179616911bcc290fa114132f`.

## Failures and corrections retained

The first V2 author pass caught 18 water-crossing exterior triangles affected by a lower
influence starting at 1 m. Inspection found positive vertices reaching 1.98 m. The source
was reloaded and the influence start changed to 3 m; the same submerged guard then passed.
The first join diagnostic selected the wrong Unreal winding sign and found no samples.
Its preserved successor uses the observed clockwise front winding and requires all 14
controls on both sides. V3 restores the inspected cap sharp edges instead of changing
positions or inventing custom normals. Future cap builders must preserve these edges.

The optical preparation initially assumed the full canonical export schema. Study
expectations contain only vertices, and study NPZs contain Blender positions rather than
preconverted native positions. Both failed helpers and the first partial input directory
remain preserved. The final helper explicitly converts with the export's float32 scale,
checks exact exported coordinates and triangle fingerprints, then creates complete inputs
for the unchanged optical rasterizer. No optical tolerance was relaxed.

Baseline editor logs contain a D3D11 `FDebugViewModePS` diagnostic shader failure for
`CustomDepthWorldUnits`. No production material graph changed. Ordinary lit captures
completed. Full raw logs and receipts are in `raw.zip` with hashes in `manifest.json`.

## Ownership, saved state and next action

Blender 17684 / Unreal 15036 owned V2; Blender 19236 / Unreal 10556 owned V3. Both native
previews restored the exact V32/c23 world and map. All four sessions closed normally;
fresh inventory has no editor owners or listeners on 8000/9876. Native close receipts
preceded the expected HTTP read errors. Twelve study packages are saved and unbound.
No callbacks or pending operations remain.

Saved map SHA remains `db8db7491f01c1b7de67e9d9ea932b27ef776a9b0714d76a3cc3053ebfe2ca1a`.
No new package, continuous traversal, cost comparison or stereo acceptance is claimed.
Public launchers still select `lagoon-ripples1-1`.

Next: integrate the qualified V3 source as complete canonical V33 terrain and c24 canopy,
preserving all plant poses, evaluated shading and the other 16 V32 meshes. Retain the
existing depth material and six shoreline overrides. Compare the canonical imports with
this preview, save/reopen and checkpoint. Then continue broader cliff and pale rim/beach
art. Do not repeat the 822 tree replacements or the completed V2/V3 comparison.
Use `inner-face-v003/checkpoint.py` for this combined archive; the unrun V2-only checkpoint
script is superseded.
