# AAA191 — retain the environment and omit unused foliage velocity rendering

The current Forward/MSAA renderer does not consume deformation motion vectors.
Disabling their output preserves wind displacement, canopy geometry, materials,
shadows, bounds, density and LOD policy. The production change is four comment/value
lines in DefaultEngine.ini: `r.Velocity.EnableVertexDeformation=0` under SystemSettings.
Re-enable if adopting a temporal renderer or motion-vector consumer.

Two bracketed 600-frame-per-phase comparisons on the unchanged H182 package:

| Home view | Original GPU | Candidate GPU | Reduction | Baseline drift |
|---|---:|---:|---:|---:|
| Lagoon | 26.41975 ms | 22.87565 ms | 13.415% | 0.609% |
| Inner approach | 34.803725 ms | 30.1542 ms | 13.359% | 0.238% |

These are desktop D3D11 SM5, 1600x900, mono measurements with fixed 1/30 s simulation,
not headset results. Combined depth and velocity cost falls 50.0%/47.7%; ordinary
prepass stays approximately constant. All 3,600 actual camera samples and settings
passed. Total GPU measurement establishes the gain, not velocity-pass time alone.

Four six-second native moving sequences cover the home approach and second-island
lagoon with original/candidate settings. All 720 adjacent rendered camera poses and
PNGs were verified; four ungraded 30 fps H264 copies are included. Eight motion samples
and four timing stills were visually inspected: canopy, branches, cliffs, water and
caustics remain consistent, with expected wind/water phase differences. This is not
exhaustive continuous temporal review, input-driven flight or headset acceptance.

The new `new-island-velocity-1` archive built successfully in 433.85 seconds with no
compile, material or save errors. Full source/cook/stage/archive integrity passed.
Among 4,168 previous source inputs only DefaultEngine.ini changes. All 620 selected
dependencies remain; 23 earlier unassigned prototypes are excluded from the cook.
All 19 unrelated tracked and 31 external files remain hash-identical. No native asset
content changed. H190's radial-normal shader proposal was already implemented through
VertexInterpolator_1; no redundant shader prototype was created.

A fresh launch loads velocity deformation 0 from SystemSettingsIni without a console
override. Initial player/aircraft, lowered gangway and airborne rival checks pass.
The three delivered views pass 1,800 actual camera samples and visual inspection:
GPU medians 22.82445 ms home lagoon, 29.92030 ms home approach, 10.91890 ms second arch.

Both launchers select `D:/SeaplaneVR-Builds/new-island-velocity-1/archive/Windows`.
The complete archive was rehashed after runtime; sky-seam-1 remains the rollback.
It includes H181 softer/broader cliff caustics and the home refresh, plus H182's sky fix.

Eight owned island asset folders were moved to D-backed junctions, preserving paths
and every byte (`native-storage.json`). The verified 746-file ZIP retains owned logs,
commands and receipts. Raw motion PNGs remain in their D-backed runtime gate with
individual hashes; encoded viewing copies are tracked here.

Full AAA remains active: home GPU cost is still above the native 90 Hz budget, and
input-driven route, headset and user visual review remain open. Next inspect the
existing journey input harness, then review the current build's departure, flight,
offshore landing, arch taxi, shortened jetty approach and return with actual gameplay
inputs and performance telemetry. Do not repeat rejected minor geometry, root, bounds,
wind-cutoff, forced-LOD or shadow-removal trials. PR/LFS publication is separate.
