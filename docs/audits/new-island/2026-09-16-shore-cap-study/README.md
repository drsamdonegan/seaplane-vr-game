# Connected shoreline and internal cliff-join repair

Progress within NI-AAA. The approved 822 natural plants remain in the saved V31/c22
scene. The two-section shoreline candidate is preserved for further work, but the map
has been restored exactly. This is not final visual acceptance or a packaged delivery.

The existing limestone now reaches water on the trial east flank. The first close
view replaces part of the level pale bank with continuous rock. A straight-edged pale
underwater strip remains visible, and broad smooth faces/repeated beds remain unfinished.
The existing water-depth atlas is stale for the lowered candidate; the strip's cause
has not yet been isolated. No native water properties were changed in this comparison.

| View | Retained scene | Candidate |
|---|---|---|
| East flank | [Before](before-flank.png) | [After](after-flank.png) |
| Beach to entrance | [Before](before-beach.png) | [After](after-beach.png) |
| Whole island | [Before](before-aerial.png) | [After](after-aerial.png) |

All six actual 1280x900 Unreal images were inspected. Matching cameras and scene
settings were used; water animation is naturally time-dependent. No moving-camera,
VR, performance, current-package or user acceptance result is claimed here.

## What was fixed

The parent shore-rock-v001 source lowers the connected rock on sectors03/04 without
changing XY or any plant. Its internal cap triangles crossed the altered rock outline.
The successful shore-cap-v002 reconstruction changes 213 of232 internal triangles on
each side of the single shared11-degree join. The remaining19 cap triangles on each
side, opposite caps and every exterior triangle position/UV/material are preserved
relative to shore-rock-v001. All840 object poses and822 models remain exact.

Generated normals were explicitly corrected in the incident one-ring face fans:
659 faces per sector. Normals outside those declared fans have error0 against the
parent, with the original1e-5 guard intact. No custom normals were introduced.
This is a new join-and-shading art correction, distinct from the earlier retained
32-triangle closure repair. It does not claim every exterior normal is unchanged.

Closed/manifold/positive-volume checks passed; the finite intersection review finds
no proper intersections in the affected region.9,269 shared source controls and
all822 source roots pass. Full-region self-intersection proof is not claimed; the
exact tested scope is recorded in geometry-review.json.

## Native qualification and restoration

Controller `gates/mcp/aaa04-shore-cap-native-1`, editor PID12440. Serial LIST/DESCRIBE,
INSPECT, three baseline captures, IMPORT, APPLY, CHECK, three candidate captures and
RESTORE completed. Two fresh meshes and four source material packages were saved in
`/Game/SeaplaneVR/Islands/Island02/ShoreCap_V2`. No pre-existing package changed.

Both imported meshes matched exact coordinates, triangle connectivity and material
section counts.48 shore collision contacts passed (maximum0.000536cm); all822 roots,
7 route sweeps and16 jetty contacts passed. Full-world comparison allows only the two
temporary mesh references.529 home actors and1,697 protected packages remain exact.
Jetty verification here is static editor geometry/contact evidence, not moving play.

RESTORE reloaded the unchanged map and proved the complete world and all822 roots exact.
Map SHA256 remains `a3c1ad55fd0914cd5820b3b9a141172c49115e525321dcb6b3030d9a06c7283e`.
Blender8464 and Unreal12440 closed normally. Unreal's QUIT_EDITOR wrote its clean-close
receipt before closing the HTTP connection, so the client reports ReadError. The native
receipt, normal shutdown log and fresh empty process/8000/9876 listener inventory
establish the actual outcome; no forced termination was used.

## Failed attempts retained

1. Initial region planning omitted Blender CDT's required CCW input order. The actual
   API documentation was read and the ordering corrected.
2. A46-face-region reconstruction failed exact normals on19 otherwise unchanged faces.
   The incident shading-fan scope was explicitly declared, with unchanged numerical
   precision outside it. The successful partial source still had34 crossings and was
   never imported.
3. Expansion limited to140 faces still crossed the full cliff silhouette. Checking
   centroids, edge midpoints and every outline edge showed213 faces are needed on each
   side of this join. No geometry tolerance was widened.
4. The first read-only depth-input preparation expected the retained NPZ format. The
   candidate uses Blender metre positions. It stopped after copying three unchanged
   arrays, before rasterization. The corrected preparation uses the checked exporter's
   float32 coordinate conversion, exact native coordinate expectation and triangle
   fingerprint, then the unchanged existing rasterizer. Partial inputs remain preserved.

## Resume

Use shore-cap-v002 as the qualified source for the next optical comparison. The full
18-mesh depth assembly combines16 verified retained arrays with the2 checked sections;
it is derived study data, not a new canonical terrain export. Read depth-comparison.json
for its actual raster result. Compare the new depth texture in Unreal with geometry,
lighting, waves and all other water settings held fixed. If the pale strip persists,
inspect the physical shelf and visible substrate before proposing another change.

Keep the connected source repair. Do not repeat the failed local flips/46-face plan,
the completed tree replacement or the resolved sand/seabed shader-boundary diagnosis.
Expand/grade the remaining shoreline only after judging this consistent trial. Retain
a complete terrain/canopy/water revision only after actual views and affected checks.

Sources/scripts, failure evidence, imported study assets and this audit are scoped in
the checkpoint manifest. `raw.zip` preserves the source/native MCP transport, native
results, executed helper copies, exact world snapshots, logs and closure receipts.
The canonical map, source selectors and public package remain unchanged.
