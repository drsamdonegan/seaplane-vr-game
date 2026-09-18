# Leaf coverage — AAA-14

The existing trees and shrubs keep fuller leaf coverage as their textures shrink with
distance. Three island-specific texture copies preserve mask coverage; ten leaf material
copies bind them to the existing 1,162 plants. No additional shader texture samples.
The approved cliff geometry/material, tree shapes/positions/roots, beach, water, lighting,
home island, jetty and controls remain unchanged. NI-AAA remains active.

![Current packaged trees](packaged-canopy_detail.png)

The .333 coverage trial thinned small plants under MSAA. The retained .6665 threshold
keeps the shrubs fuller and makes crown coverage more continuous. Leaf-card lighting,
fine-detail noise, costly foliage LODs and full-rate transition/shimmer still need work.
This is a targeted improvement, not final AAA visual approval.

Actual native camera sequences: [before](baseline-motion.webp), [retained](candidate-motion.webp).
Each contains40frames at recorded timings, roughly3frames/second; decoded pixels and
durations verified. Selected samples inspected; sparse footage is not full-rate motion,
physical flight/taxi, input, stereo or native90Hz proof. The two moving runs have independent
capture times, so individual frame numbers are not pixel-exact camera matches.

Saved map SHA `bc3fa4f3cbf23c18de33a6372148931d16045e70f0880231c2f8e5dde6897cad`.
Saved by editor25460, verified in fresh editor17916: all584actors,1,162plants, extra root/
LOD/velocity/light/beach fields and13newasset hashes. Only38leaf material bindings differ.
Source remains ShoreFinish01 SHA90f27c6c...; reflection BuiltData148e438f... remains exact.
Original leaf materials/textures/meshes match the prior commit, and graph comparisons prove
only declared texture references changed. No C++ or Blueprint changes.

Four alternating600-frame editor captures show GPU median deltas -0.00475/+0.03720ms,
with822median draws for both. They show no meaningful cost increase in that scoped view;
they do not establish statistical equivalence. Editor GPU was21.72–21.84ms.
Packaged diagnostics below use1600x900 mono D3D11/SM5 on RTX3070,600frames per fixed camera:

| View | GPU median | GPU p95 |
|---|---:|---:|
| Canopy detail | 11.2404ms | 11.5272ms |
| Lagoon overhead | 11.3245ms | 11.4115ms |
| Beach to water | 11.3285ms | 11.8498ms |
| Shore detail | 6.6826ms | 6.9775ms |

Shore frame-time p95 is33.609ms and maximum277.6231ms; deferred diagnostic commands/logging
may affect pacing. This remains a limitation, not a native90Hz pass. Native CSV confirms
the actual camera positions/directions; startup has one possessed explorer, one independent
aircraft and the normal initial lowered ramp. No played arrival or headset run this pass.

![Current packaged lagoon](packaged-lagoon_overhead.png)

![Preserved shore](packaged-shore_detail.png)

Build `new-island-leaf-polish-2` succeeded with exit0 in247.34seconds. Its source/cook/archive
and both launcher selections are verified in `delivery.json`. Both launchers select this build.
Previous ShoreFinish1 build is preserved. The flat distant arch-water band remains unresolved;
the earlier rejected reflection controls must not be repeated as if they proved its cause.

Next investigate the measured far-LOD cost outlier in the first31-tree Crown_A group,
preserving its accepted near tree/root data and checking moving silhouette transitions.
Then continue leaf shading and water appearance. Do not reopen approved cliff art or
resolved shoreline triangles/scallops/shelf work.

Detailed authoring, failed attempts and reproduction: `leaf-polish-v001/AUTHORING.md`.
High-resolution motion capture hit its watchdog; lightweight CaptureViewport capture
succeeded. A queued fresh-editor screenshot did not finish before close; no such image
is claimed. The first build preflight refused an exiting editor; no child build launched.
A transient generated-log restoration lock cleared on the bounded retry. All failures
and successful receipts are retained in `native-evidence.zip` and its hash manifest.
