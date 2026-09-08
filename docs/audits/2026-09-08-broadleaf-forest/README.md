# Coastal broadleaf grove — 8 September 2026

Latest: the [second-cycle LOD policy](../2026-09-08-crown-distance/README.md) lowers the grove's80m contribution to1.49–1.58ms and is fresh-verified. This page retains the first source/placement checkpoint and its original cost evidence.

**64 coarse forest trees now have textured branching trunks and individual leaves. This is a saved partial visual improvement, with a significant rendering-cost limitation.** The rest of the island remains below the user's AAA target. Source cycle1/3 and native visual cycle1/3 are used; no full-forest rollout is accepted.

The grove replaces64 original CanopyNormals trees around [8000,-23000]cm. Existing roots, quaternions and native heights (6.235–12.173m) are preserved. The saved64 corrected pines and all other scene observations remain unchanged. One new render-only HISM brings the world to336 actors; fourteen prepared assets bring Content to1265 packages. All1250 previous non-map packages and six unrelated tracked edits are byte-identical. The map is now `26476ddfa8451beb9dcd5fa486e64826f291b3d2786846f5847908ec73b6a763`.

Before and saved ground views:

![Original coarse forest](before-ground.png)

![Saved broadleaf grove](saved-ground.png)

The individual leaves and branching trunks are a substantial close-range improvement. Matched overhead views show finer crowns, but also pale fine twigs, visual noise, repeated tree form and gaps revealing the tiled ground. Some original small trees remain inside the grove by design. Source root-foot surfaces need better ground integration. The80m view retains a finer crown outline; continuous motion and actual per-instance LOD selection are not verified. Pier, beach, exterior and aerial island views preserve their composition. The broad cliffs, water finish and simplified aircraft still require substantial art work.

## Source and native checks

Blender MCP qualified complete licensed [Tree Small02](https://polyhaven.com/a/tree_small_02) and [Island Tree02](https://polyhaven.com/a/island_tree_02) assets with front and overhead source renders. Island Tree02 was selected for its denser spreading crown; Tree Small02 remains reference only. Original downloads have verified published MD5, byte count and SHA256 pins, with [CC0 provenance](https://polyhaven.com/license) archived. Both source bundles are retained in the evidence archive.

Blender MCP authored a separate clean `CoastalCrown.blend`. Leaves retain actual concave UV outlines and boundary positions, with763 non-simple components falling back to original source faces. Deterministic whole-leaf thinning and separately reduced wood supply four LODs. The source's camera-dependent leaf colour is replaced by a fixed tint; native foliage transmission is an explicit adaptation, not a full shader-equivalence claim.

| LOD | Triangles | Retained leaf components |
| --- | ---: | ---: |
| 0 | 258,676 | 29,781 |
| 1 | 130,013 | 14,891 |
| 2 | 67,088 | 7,446 |
| 3 | 29,328 | 2,978 |

Host FBX comparisons pass topology, material roles, UVs and normals; centimetre position error is below0.00005. All four native render-buffer comparisons pass: positions/UVs are exact, maximum normal-component error0.00393701 is below the unchanged0.02 limit. No tangent or full shader parity is claimed. Ten2K textures, three explicitly compiled/saved materials and one four-LOD mesh were prepared through serial Unreal MCP. Native geometry has three material roles, one UV channel, no collision sections/simple collision, and automatic LODs. Current source UV scaling and normal-map convention are recorded in the helper/profile.

Eight held native Game View comparisons and two fresh views were reviewed. Source/preparation editor40776 closed normally; placement editor42420 saved the improvement and closed normally. Fresh editor44892 verifies all336 actor observations, saved candidate facts, all1265 package bytes and zero dirty packages. Conservative transformed all-LOD bounds avoid dock/departure prisms. This is not a performed walking/flight/headset test. No C++ or Blueprint implementation changed, so no unchanged runtime build/test campaign was repeated.

The initial read-only planner mistakenly reused a pine-specific scale interval. It failed before mutation; the independent height-preserving planner and measured dimensions are documented in [DECISIONS.md](DECISIONS.md). The original helper and all prior parked caps remain unchanged. Early connection-refused startup attempts, raw failures, source helper snapshots and all native receipts are retained. Blender38512 was explicitly stopped only after a saved/clean inspection; that was an owned background termination, not a normal exit.

## Rendering cost and next step

One finite serial Unreal MCP diagnostic used six completed240-frame captures, with enabled/disabled order E,D,D,E,E,D, four-second warmups and ten edge frames excluded per capture. At the held80m view, visible-minus-hidden GPU medians are **6.375 / 6.320 / 6.364ms**. Whole-scene enabled medians are **20.639 / 20.610 / 20.612ms**. Basepass contributes2.76–3.04ms, shadow depth2.43–2.44ms and prepass about1.29ms. These are RTX3070/D3D11/SM5 monoscopic WindowsEditor measurements at screen percentage100. They neither compare against the removed original64 trees nor predict a full-forest or PSVR2 budget.

The diagnostic restores visibility, camera, Game View, CVars, throttling, all observed scene fields and every package byte. The final FINISH restores the original Game View; editor44892 exits normally at11:04:31 Sydney. All authoring applications owned by this work are closed.

**Do not expand this representation yet.** Preserve the near geometry and saved partial, inspect the observed distant LOD/screen-size contract, and prepare a substantially cheaper distant representation under the remaining source/native cycle allowance. Review native silhouette and temporal noise with the same80m comparison plus farther motion, then measure the revised incremental cost. Avoid repeating passing source/import/readback/persistence checks unchanged. Keep the previous pine, procedural limestone and scanned-wall campaigns parked. AAA acceptance, moving stereo/native90, a current combined package and the full PSVR2 journey remain open.

`index.json` pins the archive contents, map and protected edits. `evidence.zip` contains source assets, derived blends/FBXs/arrays, manifests, reviewed images, raw MCP requests/results, process logs, native observations, six CSVs and performance analysis. The production native assets themselves are versioned separately under `Content/SeaplaneVR/Environment/CoastalCrown_V1`.
