# Physical limestone bedding and connected fractured masses

V14 is a useful candidate for the next saved terrain revision. It passed source, native, movement and two-view cost checks, then the exact saved scene was restored. **It is not retained yet.** The saved game still has V25 terrain, canopy-v018, SurfaceV7, WaterV5 and all822 approved natural plants. NI-AAA remains active.

| View | Saved scene | V14 preview |
|---|---|---|
| Lagoon wall | [Before](../../../../artifacts/islands/island_02/hero-wall-v014/native-before-inner.png) | [After](../../../../artifacts/islands/island_02/hero-wall-v014/native-after-inner.png) |
| Close rock | [Before](../../../../artifacts/islands/island_02/hero-wall-v014/native-before-detail.png) | [After](../../../../artifacts/islands/island_02/hero-wall-v014/native-after-detail.png) |
| Whole island | [Before](../../../../artifacts/islands/island_02/hero-wall-v014/native-before-aerial.png) | [After](../../../../artifacts/islands/island_02/hero-wall-v014/native-after-aerial.png) |

## Source progression and visual decision

V12 replaces vertically stretched strata with beds evaluated at physical height. Its seven enclosed macro outcrops produced visibly rectangular raised panels, so all three source views were reviewed and the version was rejected before native import. Do not repeat this panel construction.

V13 retains physical-height bedding and removes every enclosed macro panel and local grain suppression. A continuous piecewise affine radius field across shared U/Z control points creates broader connected masses. Selected finite fractures become deeper and wider. The dense chart, original triangle UV charts and full measured grain remain. Three actual source views show that the panel borders are gone; V13 was advanced to root qualification.

V14 preserves exact V13 terrain and translates27 supported plants. Models, scales, rotations and prototype assignments remain unchanged. IDs:51,68,131,133,154,156,160,166,192,209,274,282,365,409,430,482,483,489,513,554,560,563,565,589,626,749,799. The complete840-object source was saved and reopened. All822 plants pass unchanged five-point support, height, slope, relief, spacing and protected-prism criteria. The other836 objects retain their represented geometry/UV/sharp/material signatures;813 object poses remain exact. Custom corner normals were not separately hashed.

Four rear sections06..09 each have99533 vertices and199062 triangles. All8588 original shared controls and681 new shared seam positions agree. Each surface is closed, consistently wound, positive-volume and free of zero-area triangles. The finite intersection check found no proper nonadjacent crossings; it is not a complete intersection theorem. The other14 terrain objects remain unchanged. SourceSHA726c9286350504225f055fb437b943bc36d6ebc5087b286d95934ac79a304983.

Actual native comparisons show finer horizontal weathering and broader connected faces replacing the old coarse triangular projections. Some grooves remain straight, the pale rim is bare, adjacent outer walls remain coarse, and the beach foot is too uniform. These are outstanding AAA defects. V14 is a useful bounded improvement for integration, not a claim of final reference quality.

## Native verification, movement and cost

Unreal3700 imported four exact meshes and explicitly saved eight new packages. These packages are now unbound. The owned preview changed four mesh references and27 plant translations. Deferred CHECK passed all822 native plants, seven route sweeps,64 source/native cliff contacts (maximum0.001427120182cm error),16 jetty contacts,529 home actors and1697 protected packages. No C++ or Blueprint changed.

Three matched1280x900 before/after pairs were inspected. A42.080314s lateral camera sweep captured56 native frames and2484 camera samples; representative frames0/14/27/41/55 were reviewed. This is sparse monoscopic editor footage, not continuous video, played flight, stereo or proof of no transient flicker.

Two balanced six-stage cost runs compare the complete proposed change against the saved four meshes and27 plant poses: candidate/previous/previous/candidate/candidate/previous. Each stage warms for4s, captures240 CSV frames and trims five at each end for analysis. Camera, materials, lighting and render settings are held. Automatic foliage LOD is enabled. Both asset sets remain loaded, so resident-memory deltas are not an asset-memory estimate.

| View | Candidate GPU medians | Paired GPU increase | Paired frame-time increase |
|---|---|---|---|
| Inner wall | 8.5345 / 8.59135 / 8.5733ms | +0.36725 / +0.43930 / +0.47455ms | +0.31320 / +0.35165 / +0.32675ms |
| Aerial | 9.2759 / 9.21175 / 9.30025ms | +0.52535 / +0.46425 / +0.50740ms | +0.42820 / +0.45780 / +0.56565ms |

The four sections add524824 triangles. The measured desktop increase is acceptable for provisional art integration, with further full-scene optimization still required. D3D11 SM5 editor timings do not establish the90Hz headset target. Detailed medians/p95 and other counters are in [cost-analysis.json](../../../../artifacts/islands/island_02/hero-wall-v014/cost-analysis.json); all12 CSVs are archived.

Movement and both cost callbacks completed with no restoration errors. They restored camera, game view, CVars, throttle and exact preview world/package state. Separate HERO_RESTORE then reloaded the canonical saved map and repeated all822 plant checks. MapSHA77b3bdf87843677445d481ddfaec8e445bdd762433f454182ee4e8437c1b9386. Blender15348 and Unreal3700 closed; final process/port readback confirms no owner or listener. No callback remains.

## Resume

Follow [integration-plan.md](integration-plan.md) to create a complete terrain/canopy contract and retain this qualified result when storage permits a verified map save. Do not repeat V12 panels, the completed V14 comparisons/movement/cost, or the approved tree replacement. Continue shoulder/foot joins, outer cliffs, water edges, jetty/camp and lighting after this bounded integration. Current package, played arrival, VR performance and final user visual review remain outstanding.

[manifest.json](manifest.json) pins versioned source/native assets and helpers. [raw-manifest.json](raw-manifest.json) pins executed requests, receipts, captures, CSVs and helper snapshots in raw.zip. The pre-cost native helper is preserved separately because COST dispatch was added after motion. [checkpoint-verification.json](checkpoint-verification.json) records verification. Live control: D:/SeaplaneVR-Authoring/new-island/aaa03-macro-fracture-source-1/STUDY-STATE.json.

C: remains full and .git/index is zero bytes. Verified original indices and metadata remain safe onD:. The earlier explicit Git-repair question is still pending; no Git mutation or repair retry occurred. See [repair record](../2026-09-15-hero-wall/git-repair-state.json). After approved repair or user-freed space, refresh all scoped staging including newer V6..V14 studies/audits/state, add newer raw ZIPs to LFS, verify and commit. No commit is claimed here.
