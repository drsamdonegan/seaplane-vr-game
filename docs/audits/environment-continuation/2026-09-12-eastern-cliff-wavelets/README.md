# Eastern cliff and lagoon continuation — 2026-09-12

Source72/native44 and the refined LagoonDepthWater_V1 material are saved and packaged. Both launchers now select `D:/SeaplaneVR-Builds/lagoon-depth1-1/archive/Windows`. The eastern01 face has smaller, less repetitive outcrops; water has continuous near-pier depth colours and conceals the distant seabed rectangle. Broad cliff lips, upper vegetation and cliff-water shadow patches remain unfinished. The complete environment goal is still open.

The first candidate, source71, exposed a basal spear where a large radial change returned too quickly to the fixed waterline. It was rejected before native import. Source72 spreads that transition across nine metres of height, scales boundary blending to displacement and reduces unnecessary subdivision. All heights, shared boundary vertices and the surface at/below 0.3m remain fixed. Source14 is the preserved predecessor; source70/full02B and its grounded trees are unchanged.

- Renderer355 and separate query158/aircraft192 now use `ContinuousCliff_V44/SM_EasternLimestone_72`, retaining their collision roles.
- All428476 source/render triangles, winding, positions, two UV channels and corner normals verified. Native maximum position error0cm; UV error1.1921e-7; packed normal error0.003937.
- 1014 native/FBX ray comparisons and four isolated route sweeps pass; maximum hit error0.004523cm. This is not a newly played journey.
- All four matched native pairs and four fresh views inspected; three of25 sparse approach frames reviewed. No stereo or continuous-footage claim.
- Three paired mono editor GPU deltas: east-water +0.469/+0.492/+0.568ms; east-close +0.066/+0.214/−0.020ms. RTX3070, UE5.8.2, D3D11SM5,100% editor screen percentage; not headset timing.
- Save19160 and fresh20156 pass.529 actors/1678 packages; clean map `7221e1575a4d7ea2529a0d402731fc709020ffcf1e9f3e1eab38878d7ec0c732`; zero unbuilt lighting interactions.

`cliff-evidence.zip` contains209 verified entries: candidate sources/exports, source/native reviews, collision/readback/cost/motion receipts and controller snapshots.483376204 bytes; SHA256 `5ad7601db3767dbcbd26ffe0e0991f40a7e6c34f0ae14956f4ab3ef049f50c79`. Every entry was reopened and checked against `cliff-index.json`. Actual native assets and map are tracked separately.

Next work is the user-requested shallow-water finish, with current colours, foam and995 submerged marine instances preserved during a wave-scale comparison. Physical PSVR2 testing is user-reported complete and is not a dependency for continued environment work.

## Saved wavelet refinement

WaterWavelets_V1 is now saved with source72. Six filtered, warped wave packets give the surface fuller, broken reflections while retaining clear submerged rocks, seagrass and coral. The first four-wave preview produced regular long bands and was rejected. Six refined views, four fresh views and four of58 sparse moving frames were inspected; these are mono editor samples, not continuous or stereo footage.

Save20156/fresh8972 audit PASS:529 actors/1680 packages, clean map `a4256543a8729adfb6dcd54943d7a23cd2fa8305bf16df15f0cf57dc5fa9fdef`, zero unbuilt lighting interactions. Only actor146 water material changed; all geometry, collision, physical water, marine instances and controls are preserved. Beach GPU pair deltas were −0.0676/+0.01025/+0.0676ms. Pier-water results varied substantially (−1.70655/−1.195/+0.79105ms), so no speed improvement or headset budget claim is made.

The first build stopped after an unbound duplicate was created because the graph retained two depth expressions. Recovery verified and discarded only that unchanged, unreferenced clone. The corrected builder follows the depth connected to live froth; the second build compiled and saved successfully.

`water-evidence.zip` contains241 reopened/hash-verified entries,253594619 bytes, SHA256 `d69d5ef150987e6241800d34fe8d64f7bc2b8b1a75382a4f1843520c27b2c241`; `water-index.json` records each source and receipt. The depth-boundary survey is read-only. Rays across the abrupt blue/teal boundary switch from the shallow foreground to deeper triangles of the same LagoonFloor owner230, e.g. pier pixels30,420 and30,440 reach depths1549.2cm and448.0cm. This motivates a world-space bathymetry colour comparison; the boundary remains visibly unresolved at this checkpoint.

Next: remove the viewing-ray colour discontinuity, inspect the resulting water in the full gallery, then package the combined cliff/water scene. Both playable launchers still select cliff-end70-1. FullAAA remains incomplete; physical headset testing remains user-reported complete.

## Saved continuous water depth

LagoonDepthWater_V1 now replaces WaterWavelets_V1 on actor146. A1024-square linear R8 texture records the highest native bed height from the four inspected substrate owners. Square-root encoding retains shallow precision; the texture uses clamped bilinear sampling and a one-texel Gaussian preparation filter. The material bounds its optical depth/path by this world-space water column. Only the three active colour/transmission/scattering consumers use that depth; froth, wavelets, refraction and physical displacement retain their original scene-depth inputs.

The sharp near-pier blue/teal band is removed in the native views and four reviewed samples from59 moving frames. A fixed water-only image strip's maximum smoothed row change in green/blue ratio fell from0.02034 to0.00324; wave phases differ, so this supports the visual observation without replacing it. Seven candidate and five context views were inspected.

The first wider review exposed distant rectangular seabed geometry through deep water. The refined opacity converges smoothly to1 between18m and32m depth, retaining the original transparency formula below18m. The rectangle is absent in both refined exterior/aerial views. All eight refined and five fresh views were inspected. Existing cliff-water shadow patches, coarse cliff lips, upper masonry-like strips and canopy repetition remain unfinished. The fullAAA goal is still open.

Final three-pair mono costs against the saved wavelet baseline: beach −0.107/−0.070/−0.004ms; pier −0.014/+0.013/+0.012ms. Initial pre-extinction results are retained separately. No headset budget claim. The59-frame moving review precedes the deep-opacity refinement; near-pier optics below18m are unchanged by that refinement. No new played journey, continuous footage or stereo claim.

Save8972/fresh18900 PASS:529 actors/1683 packages, map `a4022a307a23e89a1183a4e6df4fea00d6170d42f9b605d0a2078f365ca4649a`, clean/zero unbuilt lighting interactions. All non-water scene state, source72/native44, the995 marine instances, collision and controls are unchanged. Future changes to the four bed meshes or their placement require regenerating and reviewing the bathymetry texture; it is a static geometric field, not a dynamic water simulation.

`depth-evidence.zip`:290 reopened/hash-verified entries,267217208 bytes, SHA256 `b4858bc7d12220e5f186dfbd4dd695cd95705b016004e51805a1e88939a2e020`. Includes native receipts, captures, source atlas/height data, controller snapshots and original CSVs for both wavelet and depth comparisons. See `depth-index.json`. Current authoring/game/build processes are closed; next package the combined saved scene. Both launchers remain cliff-end70-1 until validation passes.

## Playable integration

Source292010e1 built successfully in244.59s, native exit0. Strict post-startup source/cook/stage/archive verification PASS:51 archived files,2522040035 bytes,1595 cooked package headers,9 required maps,27 journey input and3 teleport preview packages. Startup5464 exited0; its actual diagnostic PNG was inspected. This debug-camera capture is visual evidence only, not a newly played journey or ordinary gameplay-UI acceptance.

Runtime executable SHA256 remains `0f773d4c030adb518eba70bfa73d6dbc92c64b42525fa413b470260d5cbde39a`; the current controls and removal work are preserved. Startup reports7 switches and3 handles. Both launcher machine files select lagoon-depth1-1 and both DryRun checks pass, retaining density0.7 and MSAA4. Prior cliff-end70-1 remains available as rollback. All authoring/game/build owners are closed; GPU is free.

`package-evidence.zip`:18 reopened/hash-verified entries,1361355 bytes, SHA256 `771668cd6016efe4c0dca4239f6307534538271a2d506c36f61ea501c7c4b975`. See `package-index.json`. Next continue the remaining limestone lips/joins and water-contact shadows; fullAAA remains unfinished. Physical PSVR2 testing remains user-reported complete, with no new measured headset claim.
