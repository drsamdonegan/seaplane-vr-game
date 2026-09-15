# Inner limestone face study — rejected for retention

The first inner-face study adds actual ledges and broad projections to the smooth
sector02/03 wall. It passes source and native geometry checks, but the six matched
Unreal views show regular dark grooves and a rectangular raised patch. It is not a
reference-quality improvement and must not replace the retained V32/c23 scene.

| View | Retained baseline | Rejected study |
|---|---|---|
| Water-level flank | [Before](before-flank.png) | [After](after-flank.png) |
| Close wall | [Before](before-close.png) | [After](after-close.png) |
| Whole island | [Before](before-aerial.png) | [After](after-aerial.png) |

All six images were opened and reviewed. The rejected geometry exposes a weakness
in the current approach: continuous bed profiles over smooth radial projections
produce corrugations, and a common lower fade produces a projecting rectangular edge.
The reference has thinner interrupted strata, irregular fractures and coherent larger
rock masses. The next version should be rebuilt from canonical c23, with natural
continuity into neighbouring rock. Merely adjusting this patch's intensity is insufficient.

The complete 840-object Blender study saved and reopened exactly. Only two terrain
meshes changed; all 822 approved plants and every object pose remain exact. All 9,269
shared controls, topology, UVs, material roles and submerged triangles remain exact.
Both meshes are closed and have positive volume; the finite crossing review found no
new intersections. Native import matches the exported coordinates/connectivity.
All 48 exposed-face contacts pass (maximum error0.000585cm), alongside 822 root checks,
seven route sweeps,16jetty contacts and home-island preservation.

The initial author call stopped before mutation because duplicate scalar keys caused
Python to compare NumPy arrays while sorting. A clean-source readback preceded the
explicit scalar-key correction. The failed source and raw receipt are preserved.
Unreal also logged an existing engine diagnostic-view shader compile failure before
the candidate was applied: CustomDepthWorldUnits/FDebugViewModePS on D3D11. Production
material graphs were not edited; ordinary lit captures completed. Raw logs preserve it.

The preview is restored through a complete saved-map reload and exact world/package
comparison. The six imported study packages remain unbound for reproducibility.
The saved game remains V32/c23 with ShoreDepth_V1 and six ShoreTransition_V1 slots.
The approved natural tree replacements remain installed. No new package, continuous
moving footage, played flight, performance or headset acceptance is claimed here.

See [visual decision and checks](../../../../artifacts/islands/island_02/inner-face-v001/visual-review.json)
and [closed checkpoint manifest](manifest.json). `raw.zip` contains source/native
controller receipts, exact world observations, package records, logs and all captures.
The single NEW-ISLAND block in GAME-STATE owns the next step; the full NI-AAA goal is open.
