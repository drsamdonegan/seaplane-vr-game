# Ground boundary fade — retained checkpoint

The current map reduces the long brown soil stripes at ground/rock material boundaries.
It keeps the compact enclosed lagoon, the navigable rock arch, the jetty, all822plant poses
and the home island. This is a limited art correction; NI-AAA remains active.

## What changed

Blender authored a1024px distance mask from the actual17,724 V25 ground triangles. Soil
coverage fades over2..7m approaching the ground footprint boundary. Interior soil and the
existing geology, normal and roughness treatment remain. SurfaceV7 instances reuse the
unchanged SurfaceV6 rock parent and qualified GroundFeatherV1 ground parent. No terrain,
canopy geometry, water physics, aircraft or jetty changes.

The near-vertical soil/smoothed-normal hypothesis was not supported: source ground faces
already have normalZ>.7. Diagnostic no-soil and no-slope materials helped isolate the hard
coverage edges; both remain unassigned. The first Blender file lost its zero-user packed
image on reopen. That failure was preserved, then fixed with a fake user and an explicit
packed-image reopen assertion before qualification.
Final script review also added that verified flag to future generator receipts; the
retained source receipt already contains it. No saved scene or texture changed.

## Evidence and limits

- Four matched native close/aerial frames were reviewed. Long brown bands recede and
  interior soil patches remain. Retained close/aerial views agree with that result.
- 56 sparse native motion frames span a 28m lateral route; 000/018/036/055 were reviewed.
  No conspicuous new soil seam or swimming in those sampled frames. This is mono camera
  evidence, not smooth video, a played flight or stereo acceptance.
- Six balanced affected-cost stages each used4s warmup and6s capture. Candidate GPU
  medians8.9108/8.43965/8.47555ms; paired deltas+.47560/-.35125/+.03875ms. Basepass
  deltas-.0113/-.0195/-.01125ms and zero draw-call delta. No reliable overall GPU gain.
  Zero memory allocation delta does not prove no texture memory cost. Editor D3D11 SM5
  measurements do not establish headset/native90 performance.
- Exact scene/package/CVar restoration after diagnostics, cost and motion. Source and
  candidate packages are pinned; retained parent graphs and effective parameters verified.
- Saved in Unreal10076; fresh full audit in26036:105cliff contacts,19depth samples,
  7clear route sweeps,16jetty contacts,822plant roots/poses/bounds,529home actors and
  1697protected packages pass. Fresh entrance image reviewed. These are static checks.
- All scene owners and ports8000/9876 closed, confirmed in final-ownership.json.

Broad pale slopes, repeating cliff relief,589coarse small plants, regular bowl geometry,
water/shore joins, jetty/camp detail and lighting still need work. The public launcher uses
the older lagoon-ripples1-1 package. Current packaged play, arrival, VR performance and user
visual acceptance remain open. Next: efficient dedicated small plants while preserving
233retained crowns and all822poses.

## Saved pins and continuation

- Map `f874f63d533c536298679150d13e0ec0f7fdcd1d50be0f517df78951c5521db6`.
- V25 terrain `b756410f467748b1b5a05b5d808e20894da01af48c8399b4199b7dd1357d6839`.
- canopy-v017 `85ebe137956f356b7d5f138b0171aa998262949588218cfeb162758bfb1353d0`.
- Ground source `7c646106e7629633708a5fc0edc18746008785f633142abfcea5933dde45fe3f`.
- Mask PNG `50e9f2222e4a41824b6f4e9184301d352ccb1fe9f21b86439030cac8f7889ae8`.
- Ground graph `599ff29f88fc9afc8b8e2c735f953a0fa9a2bb16e5db5f66636536bbeb8d0e72`.
- Rollback commit `e826f4946d4f860afc9ee98f9601e41d37a3de7f`, map `e0ae7e08...`/SurfaceV6.

[Raw evidence](raw.zip) has321payloads,176694391bytes, SHA256
`5ed9cd0054827aa64a4cd8fee2fc52deadc08c043147be629fddcfcf8b3117f2`.
Every payload and tracked source/native asset is pinned in the verified archive manifest.
The `.blend1` backup is unqualified evidence only. D storage uses new verified junctions;
no previous caches or archives were moved/deleted.

The single [GAME-STATE](../../../goals/GAME-STATE.md) block owns the next step. Raw scoped
checkpoint verification lives at `D:/SeaplaneVR-Authoring/new-island/aaa05-ground-feather-checkpoint-1/`.

![Retained aerial](retained-aerial.png)

![Fresh arch](retained-arch.png)
