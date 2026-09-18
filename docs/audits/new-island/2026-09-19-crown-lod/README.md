# Distant trees with the close-up crown preserved

The last31-tree group now uses the same source-derived bough LOD approach as the
surrounding forest. Its close-up mesh remains exactly intact. This improves rendering
cost and keeps fuller branch clusters at distance. Foliage lighting/noise remains open.

![Current packaged canopy](packaged-canopy_detail.png)

The verified playable archive is `D:/SeaplaneVR-Builds/new-island-crown-lod-1/archive/Windows`.
Both launchers select it. The previous LeafPolish archive is preserved. Save/reopen,
complete source/cook/archive verification, three packaged camera pairs and normal
initial player/aircraft/ramp state passed. No played flight/taxi or stereo approval.

| View | GPU median, ms |
| --- | ---: |
| Canopy | 10.2805 |
| Overhead lagoon | 9.8601 |
| Whole island | 9.0014 |

These are600-frame monoscopic1600x900D3D11/SM5RTX3070 diagnostic measurements.
Matched editor ABAB captures saved.5213 and.6879ms, with822draws. They are not90Hz headset evidence.

[Before motion](crown-baseline-motion.webp) · [After motion](crown-candidate-motion.webp)

The animations preserve40native frames each and their captured timing (roughly3fps),
with pixel/duration verification. Motion review was sampled. Aerial and close stills
are included beside this document; no generated render is used as acceptance evidence.

LOD1/2/3 triangles fall from130013/67088/29328 to10122/8347/8347. LOD0's258676triangles,
render attributes, materials and collision are exact. All1,162placement hashes, roots,
accepted cliff/beach/water materials, lights, jetty and home environment remain unchanged.

`delivery.json`, `preservation.json`, `motion.json` and `evidence-manifest.json` bind the
saved source/map/assets, package, launchers, measurements and native-evidence.zip.
Recovery details and reproducible source/native entry points are in
[AUTHORING.md](../../../../artifacts/islands/island_02/crown-lod-v001/AUTHORING.md).
NI-AAA remains active. Next: diagnose the flat arch/water band, then foliage shading.
