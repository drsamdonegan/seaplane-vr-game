# AAA79 — traced boundary and optical-path water trials

Production stays AAA75 ColumnShelf03 / integrated-2. No new scene or package was
promoted. The previous AAA78 turn made progress by disproving the deep corner
recess as a useful seam correction. This pass tests the optical contribution.

Native viewport capture is 2038x788, FOV90. Six selected screen coordinates were
traced with the official EditorAppToolset, then matched to complex native hits.
All six viewing rays hit Continuous69; vertical probes at their water-surface
intersections hit EntranceApron01. Viewing paths span10.97–37.15m, scene vertical
depth2.69–10.39m, and columns11.81–13.96m. The production shader mixes these
different quantities. This is evidence at these six pixels, not a complete
physical explanation of all coastal defects. See pixel-probes.json,
native-boundary-traces.json and the actual viewport/metadata.

Four saved derivatives, eight new assets, were created through serial Unreal MCP:

- OpticalPath12: actual scene path drives colour and absorption. Smooths the thin
  waterline but makes a broad turquoise patch and exposes submerged wall edges.
- RefractedPath13: samples measured bathymetry along a Snell-refracted ray using
  16 expanding steps and five bisections. This is a height-field approximation;
  the background image itself still uses the existing pixel-normal refraction.
  Improves lagoon continuity but exposes wall silhouettes and outer atlas edges.
- ClearDepth14:11m colour-decay and8m absorption lengths reduce deep leakage.
- Transmission15: retains refracted scattering but attenuates the longer of the
  refracted path and actual background viewing path. Better center approach;
  outer angular colour transition remains and beach/jetty shallows lose clarity.

Transmission15 is a useful comparison candidate, NOT selected production or a
finished coast. Do not re-label opaque shallows as success. Next: preserve its
arch transition while decoupling shallow transmission from the long grazing
screen-space path. Inspect measured shallow column depth and actual near-beach
visibility first; consider a smooth depth-dependent transmission treatment.
Keep the original reference demand for clear stone/sand visible through water.
Do not repeat deeper arch deformation, global darkening or blind tint tuning.
Above-water cliffs, short jetty and other art are unchanged. Close canopy and
beach/camp work remain independent parts of the full NI-AAA goal.

Twenty1280x900 stills and the native viewport were inspected. The first PassageHit10
capture has temporarily absent water after binding, and is unsuitable comparison
evidence; the settled capture was inspected separately. Two16-second camera
approaches retain53 frames each; samples008/025/045 were inspected from each.
These are sparse editor samples, not full temporal/stereo/played flight proof.
Both camera callbacks restored settings and the exact607-actor preview world.

ABAB600frames per phase at the inner lagoon: GPU medians12.5030/12.4999/12.4580/
12.64315ms; translucent-pass medians.1895/.2171/.1894/.2181ms. The added water
pass costs about.028ms here; overall GPU deltas vary. First baseline frame-time
max653.104ms retained. Fixed camera is checked at each phase; CSVs lack per-frame
pose telemetry. Desktop D3D11/SM5 only, no VR90/performance acceptance.

Final verification uses asset-hashes-final.json; initial asset-hashes.json predates
ClearDepth14/Transmission15 and is retained as history. All original assets and
world state remain guarded. No C++, Blueprint, Blender or geometry edits.
Transient missing-BedTex compile warnings occurred during graph construction
before connection. Final recompile returned no errors and native water renders.
The existing CustomDepthWorldUnits D3D11 debug-shader compiler errors remain.
A misspelled FIELD_CLEAR request failed before mutation and was corrected.
The first CSV parser wrongly required identical initial/final headers; metrics.py
now validates Unreal's appended-header format and all600 rows without rerunning.
MCP motion/capture clients report termination202 after successful restoration;
subsequent native tools worked. Explicit CaptureViewport null optionals are needed.

Use the fresh per-PID verification, ownership-released.json, preservation.json and
audit raw archive for terminal evidence. Full goal remains active. No gameplay,
home-water visual comparison, packaging or final user acceptance is claimed here.

Fresh verification:7764 and24136,18packages including eight new. Both owners
restored607actors and closed. Preservation and archive hashes are recorded.
