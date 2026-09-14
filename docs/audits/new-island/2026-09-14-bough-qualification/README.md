# Bough crown qualification and retained pilot — 2026-09-14

Seventeen A01 trees now use a fuller source-derived crown with efficient distant boughs.
This is a limited AAA-05 improvement. The compact enclosed lagoon, navigable rock arch,
terrain, water, aircraft, jetty and all 822 planting poses remain intact. The scene still
needs substantial canopy, cliff, shoreline, beach, lighting and performance work.

## Retained result

- Complete Blender source: `artifacts/islands/island_02/canopy-v014/DriftwoodCove_Canopy.blend`,
  SHA256 `ec522c4ccf35e3ce43c0669a0526f85452c45e852faa7be0e869bd53b43f1f36`.
- Unreal map: `/Game/SeaplaneVR/Maps/L_IslandJourney_V1`, SHA256
  `fdf8a39dad75b9dbcd0b3adf913de160f5e07a5dc3111446a8e1f41d4f34c13f`.
- Crown: `/Game/SeaplaneVR/Islands/Island02/BoughCrown_V6/SM_Island02_Crown_A01`,
  SHA256 `b9a83c42608f799bae883c26f01d6cf836fe04ead151ade2341e71d02b3b456d`.
- Native/runtime recipe **v7** selects native asset folder **V6**. Earlier recipe numbers
  differ from native folder numbers; use the explicit paths, not number inference.
- 12 previously retained natural crowns + 17 new bough crowns = 29 natural crowns;
  793 coarse plants remain. No claim that the entire forest is finished.

![Retained compact island](retained-aerial.png)

![Freshly reopened rock entrance](retained-arch.png)

## Appearance and failed attempts

The previous bough V2 looked fuller but became conspicuously dark when switching from
geometric leaves to distant cards. The finite angular motion review exposed the problem.
Forced LOD0/1 images reproduced it. It persisted with target shadows disabled and with
lighting disabled, directing attention to the colour path.

| Trial | Result |
|---|---|
| Native V3: cancel backface reversal of baked normals | Did not fix darkening; unassigned. |
| Atlas v002 / native V4: pad transparent RGB within each tile | Preserved alpha, opaque RGB, geometry and normals exactly; padding alone did not fix darkening. |
| Atlas v003 / native V5: rebake from linear source interpretation | Removed darkening but overshot to bright/yellow foliage; unassigned. |
| Native V6: explicit distant-crown colour balance | Much closer near/distant appearance; retained for this 17-tree pilot. |

ImageCore's RGBA16 handling motivated the linear rebake, but it is **not a proven complete
root cause**. The final distant tint is an empirical art correction: near RGB
`[.30,.34,.25]`, distant RGB `[.15,.1632,.1925]`. Two fixed unlit crown ROIs informed the
balance; coverage and neighbouring foliage affect those measurements. Geometry, atlas
alpha, normal image and LOD screen sizes stayed unchanged. No lighting, camera exposure
or hidden neighbours were used to flatter the comparison.

![Balanced near leaves](balanced-near.png)

![Balanced distant boughs](balanced-distant.png)

The final motion run captured 66 native 2038×788 frames over the angular 35–65 m pass.
Frames 000/022/044/060/065 were reviewed. The abrupt dark transition did not recur in
those frames. Residual shading and coverage changes remain. This is sparse mono camera
evidence, not smooth video, played aircraft, stereo or final user visual acceptance.

## Verification and cost

Four native LODs match the source/FBX positions and UVs; normal correspondence passes.
Triangle counts are 258676 / 10122 / 8347 / 8347. Source save/reopen preserves all
822 poses, 805 other plants and 18 terrain objects. The source and native material
palettes are explicitly recorded in the retention recipe.

Six balanced 240-frame close samples compared the final candidate with the original
17 coarse trees, with all 822 plants visible. Each stage verified native bounds and
102 face-centre overlap controls. Candidate minus baseline GPU medians:
**+0.15305 / +0.50475 / +0.04200 ms**. Candidate medians were
7.98105 / 8.10275 / 8.15570 ms. Basepass rose about .096–.099 ms, shadows .215 ms,
prepass .051–.055 ms and draw calls by 9. These are finite RTX3070 D3D11 SM5 desktop
samples; do not extrapolate them to all 822 plants or the headset 90 Hz target.

Every diagnostic restored camera, CVars, shadows, bindings, poses and saved packages,
followed by a separate verified saved-map reload. Retention then inspected and changed
exactly one HISM component without reconstructing its actor. Separate CHECK and SAVE
passed. A fresh editor reopened the saved map and passed CANOPY_AUDIT:
105 cliff contacts, 19 depth controls, seven route sweeps, 16 jetty contacts and all
822 roots/bounds/poses. 529 home actors, 1697 protected packages and 41 destination
actors are preserved. Static checks are not played arrival evidence.

No C++ or Blueprint changes. Material compilation and explicit source/asset/map saves
passed. Public launchers still select the older `lagoon-ripples1-1` package; current
packaging, played delivery, final VR performance and user visual review remain open.

## Evidence and continuation

`raw.zip` contains native run receipts, untouched source/owner requests and results,
66 final and 64 earlier native motion frames, both six-stage CSV series, executed
helper snapshots and `MANIFEST.json`. `archive-verification.json` records every
retained source/native pin and the verified ZIP hash. Failed experiments remain
available; they were not silently promoted to the production map.

The older baseline map was `06228492149f979a86462e02fd55dab974677d1a8be6a1b9c0aea9484193e886`.
Historical runtime recipes pin that baseline and cannot be replayed blindly on the new
map. Create a fresh inspected recipe for future comparisons.

Next: extend the qualified bough representation to varied neighbouring crowns while
preserving existing planting envelopes. Review the whole wooded rim and water-level
silhouette. Coarse crowns, hard shadows, regular bowl/exterior forms, shore transitions
and visible bright water edges remain recorded defects. NI-AAA stays active in GAME-STATE.
