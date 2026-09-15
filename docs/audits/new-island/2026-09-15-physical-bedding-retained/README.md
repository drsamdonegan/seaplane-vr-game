# Limestone revision retained with all natural plants

Massing V28 and canopy-v019 are saved and verified after reopening Unreal. The four lagoon-wall sections now use the qualified physical-height limestone bedding and connected fractured masses. All 822 approved natural plants remain, including the 27 supported translations already reviewed with V14. NI-AAA remains active; this is a retained improvement, not final environment approval.

| Actual Unreal view | Capture |
|---|---|
| Integrated whole island | [Aerial](../../../../artifacts/islands/island_02/massing-v028/native-preview-aerial.png) |
| Saved and reopened lagoon wall | [Inner wall](../../../../artifacts/islands/island_02/massing-v028/native-retained-inner.png) |
| Saved and reopened arch passage | [Arch](../../../../artifacts/islands/island_02/massing-v028/native-retained-arch.png) |

## Retained source and runtime

- Map: `/Game/SeaplaneVR/Maps/L_IslandJourney_V1`; SHA256 `46da8664a364b18ded624c821ab449f70a6bf6061ae6c53d601c2bbc0d77de30`.
- Terrain: `artifacts/islands/island_02/massing-v028/DriftwoodCove_Massing.blend`; SHA256 `c704865b0ff7929de357c534e95eeffe8cd3d9f53d8c9fc3a9f6c0a8deafd51b`. Eighteen closed meshes, 1,876,652 triangles. Sectors06..09 match qualified V14; other14 match V25. Complete geometry, UV, sharp edges and evaluated corner normals survived save/reopen.
- Canopy: `artifacts/islands/island_02/canopy-v019/DriftwoodCove_Canopy.blend`; SHA256 `2199fd6b603fe178d826dc1ec92ba9fa709888e74d224b8654b42756e81c53ab`. Complete840-object source; all822 natural plants, all21 prototypes, model/material/rotation/scale unchanged. Exactly27 translations inherited from V14.
- Active art selector: previous V25, candidate `massing-v028`; runtime config is inside that versioned source directory. Active canopy selector is `c19/authoring-config.json`, through a scoped scripts/game junction to canopy-v019. Lagoon terrain config resolves the same complete V28 recipe. SurfaceV7, LagoonV1 and WaterV5 remain.
- All18 native meshes use canonical names beneath `/Game/SeaplaneVR/Islands/Island02/Massing_V28`. Four imported FBXs and14 exact duplicated meshes were checked with zero coordinate error; all26 owned packages were explicitly saved. Actor count and component materials did not change.

The first native import failed because Unreal duplication did not copy SourceFbx provenance metadata. A separate read-only inspection found the expected DerivedFrom links, empty source tags and no dirty packages. The bounded repair populated the tags from checked originals and byte-identical FBXs; the resumed import passed. Failed receipts and both earlier helper versions are archived. No verification threshold was weakened.

## Verification and limitations

Blender23416 saved/reopened both complete sources. Source checks include15 passage rays,9 actual arch contacts,19 depths,8588 old shared controls and all822 five-point root/spacing/protected-prism checks. Native deferred CHECK in Unreal24352 verified the full integrated world against the qualified V14 preview, allowing only canonical asset paths/tags. Thus its completed three comparison pairs,56 sparse motion frames and two balanced six-stage cost runs remain applicable; see the [qualification audit](../2026-09-15-physical-bedding/README.md). No redundant motion/cost rerun was performed for version naming.

After explicit map save and clean close, fresh Unreal8784 passed the full lagoon -> surface -> massing audit:35 lagoon bindings,34 surface bindings,18 meshes,105 cliff/arch contacts (maximum0.000466444cm error),19 depth samples,7 clear route sweeps,16 jetty contacts,822 native roots (maximum0.00556636cm error),529 home actors,1697 protected packages and41 destination actors. Fresh observed world and all saved package hashes match retention. Both inner-wall and arch PNGs were inspected. No C++ or Blueprint changed.

Four end caps were retriangulated, so their submerged triangle indices are not identical. The complete1024px bathymetry pipeline produced exactly the same depth, filtered depth, coverage and encoded PNG as V25 (SHA `a74a4bfe0c77efdde661b9ebb11a25c03324b998bc8d722220ca45e025a7886f`). WaterV5 and its historical V25 generation provenance remain unchanged. This is explicit raster equivalence, not a claim that every wet triangle is identical.

The wall reads as connected limestone with finer horizontal relief. Remaining visible defects include pale bare rim/ground transitions, some straight grooves, coarse outer-wall joins, an overly uniform beach foot, water-edge artifacts, unfinished jetty/camp and lighting. The arch-side close faces remain coarse. Editor static checks do not demonstrate played flight or taxi. Prior mono GPU increases (+0.367..0.475ms inner; +0.464..0.525ms aerial) do not prove the90Hz headset target. Current package and final user review remain outstanding.

## Storage, rollback and handoff

C: has no free space. The14-file Maps directory was copied to `D:/SeaplaneVR-Authoring/new-island/runtime-maps-v28`, verified byte-for-byte, then reconnected at its original logical project path with a junction. The original14-file C: directory remains untouched as rollback at `.runtime_logs/island02-maps-before-v28`. Fresh Unreal opened and saved through the original path. Other13 files remain byte-identical; only the journey map changed. Exact storage receipts and pre-save map/config copies are archived. Do not delete the rollback or copy it over the retained map.

Blender23416 and Unreal24352/8784 are closed; final process and listener readback is empty, with no active callbacks. Current live control: `D:/SeaplaneVR-Authoring/new-island/aaa03-physical-bedding-integration-1/INTEGRATION-STATE.json`.

Git metadata was not changed. `.git/index` remains zero bytes and the earlier Git-repair approval is pending. Do not retry that rejected action or use ordinary Git operations until authorized repair or user-freed space permits exact index restoration. Verified original metadata/index backups remain onD. No commit is claimed. The newer source, helpers, assets and audit must be included in refreshed scoped staging after repair; add new raw ZIPs to LFS then.

Continue with [next-art-plan.md](next-art-plan.md), not the completed integration plan. [manifest.json](manifest.json), [raw-manifest.json](raw-manifest.json) and [checkpoint-verification.json](checkpoint-verification.json) pin the source, native assets, helpers, raw requests, failures, captures, saved/fresh checks and storage proof.
