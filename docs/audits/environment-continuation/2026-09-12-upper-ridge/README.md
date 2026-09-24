# Exposed ridge limestone continuity

**Current playable checkpoint:** Both launchers select `D:/SeaplaneVR-Builds/ridge1-1/archive/Windows`. Strict post-startup verification passes for the saved ridge correction plus the continuous lagoon water. Full environment completion remains unproven; see the rejected source74 review below.

Eleven original RearRidge renderers now use the existing saved CliffMaterialCost_V1/MI_PlateauLimestone material. This removes the conspicuous masonry-like strips beneath the trees while retaining the identical forest litter textures, 230cm mapping and slope/macro coverage. No material asset was duplicated or edited. Only the eleven production-map material bindings changed.

Pixel rays through native render geometry identify ridge owners241/142 at the visible upper strips, distinct from main cliff renderers353/354. The read-only survey exports27,164 ridge triangles. The first ownership analysis lacked these ridge surfaces; its no-hit results are retained alongside the corrected analysis. Other occluding world objects are excluded from this diagnostic; it is not gameplay collision evidence.

All four matching before/candidate/fresh views were inspected: beach-upper, lagoon-back, east-upper and west-upper. The first three show improved material continuity; west is essentially unchanged. Four of55 sparse motion frames were inspected (000/018/036/054). These are mono editor samples, not continuous footage, a played journey or stereo acceptance. Broad smooth cliff ledges, uneven relief, joins and canopy repetition remain below the brief's target.

Three paired RTX3070/D3D11/SM5 mono editor GPU deltas: lagoon-back +0.0471/+0.0824/+0.05785ms; beach-upper +0.153/+0.02975/+0.04765ms. Candidate totals23.8945–23.94215ms and12.28545–12.40515ms respectively. This is a small measured rendering cost, not proof of headset performance. Both original CSV sets are archived.

Save1184/fresh8216 PASS:529 actors/1683 packages, clean map `c54df226afb7956e3501e2a97f061d57500f7c361b78c86741ed2c709005727a`, zero unbuilt lighting interactions. Full-world comparisons protect all geometry, transforms, collision, contacts, water, marine instances and controls; all non-map package bytes remain identical. Both editors closed normally. The native controller can restore the original bindings during preview; the previous map is also retained in Git.

`evidence.zip` contains230 reopened/hash-verified entries,216540487 bytes, SHA256 `9f48daaa564f1e1133c7a19894b901efa1d34fb42c3788666defe00285028128`. See `index.json` for native receipts, original images, ownership data, profile and CSV provenance.

This change is saved but not yet packaged. Both launchers still select the verified lagoon-depth1-1 build, which includes source72/native44 and the continuous water gradients, wavelets, froth and995 marine instances. Next refine the broad soft cliff ledges and inspect actual Unreal before packaging the next combined candidate. FullAAA remains incomplete. Physical PSVR2 testing is user-reported complete; no new headset measurement is claimed.

## Rejected beach-wall source74

A finer 0.3m source mesh, stronger flattening of the original broad profile (0.9), reduced broad noise (0.8) and increased measured relief (0.9) were reviewed against the saved source59. The candidate has559,550 triangles/291,387 vertices and3 UV channels, preserving all heights and2,811 boundary vertices. Maximum displacement from the original source8 is2.102m. However, the matching clay review shows deeper rounded grooves and lips, rather than convincing fractured limestone. Rejected before export or native import; production geometry and collision remain unchanged. Do not use source74 as an accepted baseline or repeat the same amplitude-only adjustment.

The first six diagnostic source renders lit the wall from behind and were too dark for reliable shape review. A second six-image set uses a fixed front-facing diagnostic sun for both versions; all six were inspected. This lighting adjustment exists only in discarded Blender review scenes. Runtime lighting is untouched. Blender4312's clean saved state was verified before the owned background host was stopped.

Source SHA256 `0f2035b96315336bb43a4d2191db958bb15af1acef4671b5899889d14d842932`. `rejected-source74.zip` contains30 reopened/hash-verified entries,68196658 bytes, SHA256 `7bbf674b6a53def6f16d3d79f740ac139955aa320509160d74e0494c9f559597`. Includes the rejected source, shape data, manifest and both review sets; see `rejected-source74-index.json`. Next package the accepted ridge/water scene, then use an approach that preserves actual fractured surfaces rather than strengthening the smoothed height field.

## Playable integration

Source65797b88 packaged successfully in308.46s, native exit0. Strict verification after startup passes:51 archived files/2522040035 bytes,1595 cooked package headers,9 required maps,27 journey input packages and3 teleport previews. Startup2268 exited0; its actual diagnostic-camera PNG was inspected. This is visual startup evidence, not a newly played journey or ordinary gameplay-UI review.

The controls executable remains SHA256 `0f773d4c030adb518eba70bfa73d6dbc92c64b42525fa413b470260d5cbde39a`; startup reports7 switches/3 handles. Both launcher machine files now select ridge1-1 and both DryRun checks pass, retaining density0.7/MSAA4. The prior lagoon-depth1-1 build is retained. All editor, Blender, build and game owners are closed; GPU is free.

`package-evidence.zip` contains20 reopened/hash-verified entries,1361422 bytes, SHA256 `f5760db373af18c7c35849de950b7af4b0ef61a6c73b1708f8d406a27fd9e6cf`; see `package-index.json`. Source74 is excluded from native content and the playable scene. Continue the remaining cliff-shape and environmental finish work without treating these technical passes as AAA acceptance.
