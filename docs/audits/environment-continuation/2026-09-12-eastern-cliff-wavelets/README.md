# Eastern cliff and lagoon continuation — 2026-09-12

Source72/native44 is saved in the production map. The eastern01 face has smaller, less repetitive outcrops; broad smooth lips and upper vegetation remain unfinished. The complete environment goal is still open. Current playable launchers remain `D:/SeaplaneVR-Builds/cliff-end70-1/archive/Windows`; source72 has not yet been packaged.

The first candidate, source71, exposed a basal spear where a large radial change returned too quickly to the fixed waterline. It was rejected before native import. Source72 spreads that transition across nine metres of height, scales boundary blending to displacement and reduces unnecessary subdivision. All heights, shared boundary vertices and the surface at/below 0.3m remain fixed. Source14 is the preserved predecessor; source70/full02B and its grounded trees are unchanged.

- Renderer355 and separate query158/aircraft192 now use `ContinuousCliff_V44/SM_EasternLimestone_72`, retaining their collision roles.
- All428476 source/render triangles, winding, positions, two UV channels and corner normals verified. Native maximum position error0cm; UV error1.1921e-7; packed normal error0.003937.
- 1014 native/FBX ray comparisons and four isolated route sweeps pass; maximum hit error0.004523cm. This is not a newly played journey.
- All four matched native pairs and four fresh views inspected; three of25 sparse approach frames reviewed. No stereo or continuous-footage claim.
- Three paired mono editor GPU deltas: east-water +0.469/+0.492/+0.568ms; east-close +0.066/+0.214/−0.020ms. RTX3070, UE5.8.2, D3D11SM5,100% editor screen percentage; not headset timing.
- Save19160 and fresh20156 pass.529 actors/1678 packages; clean map `7221e1575a4d7ea2529a0d402731fc709020ffcf1e9f3e1eab38878d7ec0c732`; zero unbuilt lighting interactions.

`cliff-evidence.zip` contains209 verified entries: candidate sources/exports, source/native reviews, collision/readback/cost/motion receipts and controller snapshots.483376204 bytes; SHA256 `5ad7601db3767dbcbd26ffe0e0991f40a7e6c34f0ae14956f4ab3ef049f50c79`. Every entry was reopened and checked against `cliff-index.json`. Actual native assets and map are tracked separately.

Next work is the user-requested shallow-water finish, with current colours, foam and995 submerged marine instances preserved during a wave-scale comparison. Physical PSVR2 testing is user-reported complete and is not a dependency for continued environment work.
