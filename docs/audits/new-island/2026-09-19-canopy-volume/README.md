# Canopy crown shading — working revision

CanopyVolume01 adds softer, darker interiors to the individual tree crowns, keeping
the brighter peripheral leaves. The improvement is subtle. The close foliage still
has visible card noise, and the distant water reflection band remains unresolved.

![Current packaged canopy](packaged-canopy_detail.png)

![Current packaged shoreline and lagoon](packaged-bowl_waterline.png)

![Actual native camera sequence](canopy-motion.webp)

The 44-frame animation retains original pixels and 13.305s timing. Samples 3, 22 and 42
were inspected in both before and candidate sequences; this is sparse mono camera
evidence, not full-rate gameplay or headset footage.

Ten leaf materials use a smooth instance-local crown gradient. The original textures,
mask coverage, normals, roughness, silhouettes and all 1,162 plant placements remain.
The lagoon's cached reflection was updated to match the canopy. The accepted cliffs,
beach, jetty, home island and controls are preserved.

The saved map reopened correctly in a fresh editor. Full native scope checks verify
593 actors with only 39 leaf material bindings and 1 water material binding changed.
All 86 protected asset/config/source hashes and seven unrelated edits remain exact.

Dense canopy fixed-camera ABAB GPU medians were 21.0872/21.43335/21.18945/21.47790 ms.
This is approximately 0.32 ms/1.5% extra GPU cost; 839 draw calls unchanged. RTX 3070,
D3D11 SM5 mono editor. Packaged GPU medians: canopy 10.496 ms, close leaves 11.5656 ms,
lagoon 8.6902 ms. Camera, startup and source/cook/archive checks pass.
These are not 90 Hz VR, flown arrival, or final AAA acceptance.

Both launchers now select `D:/SeaplaneVR-Builds/new-island-canopy-volume-1/archive/Windows`.
The previous CrestWaves archive remains available. Production map SHA `0c8f6b31a7688db52dd747f19999260e61c70fd16210842c585a2b92bf453ba3`.

See [evidence manifest](evidence-manifest.json), [preservation](preservation.json),
and [authoring record](../../../../artifacts/islands/island_02/canopy-volume-v001/AUTHORING.md).
NI-AAA remains active. Next: beach/shore variation against the references, followed by
further water and foliage refinement and ordinary flight/taxi/headset validation.
