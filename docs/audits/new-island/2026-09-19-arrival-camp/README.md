# Cove arrival — saved working revision

Added a small canvas tent, crate and bedroll beside the beach access. The jetty now has
weathered wood, worn barrel paint, rust and rope/rubber variation. The approved cliffs,
existing trees, beach and water are preserved.

This is progress toward NI-AAA, not final visual approval or a newly delivered game build.

## Saved arrival

![Saved camp and jetty](saved-arrival.png)

## Camp at player distance

![Before](before-camp.png)
![Saved canvas camp](saved-camp.png)

## Jetty surfaces

![Before](before-jetty.png)
![Saved weathered jetty](saved-jetty.png)
![Saved deck toward shore](saved-deck.png)

The existing barrel facets remain visible at close range. Initial rust coverage was
reduced after review. Canvas has soft irregular normal detail and distance-filtered weave.

## Whole island and movement

![Saved aerial](saved-whole.png)

[Actual saved camera movement](saved-motion.webp): 42 captured frames, about 3 fps,
with exact decoded pixels and captured timing. No interpolation. Frames 20 and 40 were
inspected directly. This is monoscopic editor art evidence, not a played arrival.

The aerial view still exposes thin canopy areas and abrupt soil/rock boundaries. The
arrival beach and water are cooler and darker in shadow than the references. These are
the next integrated scene priorities, while preserving the approved cliffs.

## Verification

- Saved/reopened Blender source: 6,108 objects; all 6,105 inherited meshes/poses exact.
- Saved/reopened Unreal map: 583 actors; every inherited actor unchanged except the
  declared jetty material arrays. Three camp meshes, 13 local materials and one map saved.
- Source/native vertices match exactly. Import removes 24 zero-area apex triangles;
  18,732 meaningful camp triangles remain. Static camp collision stays outside shore access.
- Jetty geometry, settings, shore-link alignment and 16 contact traces remain exact.
- Materials compiled successfully. No C++ or Blueprint changes.
- Editor A/B median GPU: 9.53035 → 9.5588 ms (+0.02845 ms); 1,006/1,003 measured frames,
  585 → 613 draw calls. Fixed arrival camera, ten seconds per phase after warmup.
  Not a statistical equivalence result, packaged benchmark or headset acceptance.
- Parent and canonical maps restored; both authoring owners closed; no listener remains.
  All 243 protected files, including seven unrelated edits, remain exact.

Source/native provenance is in `arrival-camp-v001/AUTHORING.md` and its manifests.
`raw-evidence.zip` contains the transport/authoring receipts and failures, including the
diagnosed initial triangle-count mismatch. The final editor close disconnected its RPC
while exiting; the close receipt, exit log and empty process inventory confirm shutdown.
Public launchers still select the previous `lagoon-ripples1-1` package.
