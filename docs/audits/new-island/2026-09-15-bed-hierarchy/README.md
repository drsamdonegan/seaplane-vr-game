# Rear cliff bedding and dense surface study

V9 is a technically checked native candidate, **not retained in the saved map**. The accepted canopy-v018 game remains intact, with all822 natural plants. The active NI-AAA goal continues.

The same three Unreal cameras were reviewed before and after. Finer continuous weathering replaces the large triangular projections across the rear face. The neighbouring coarse cliffs still expose the boundary of the study; shoulder, beach contact and geological variation need more work. These six stills are neither motion/performance evidence nor final visual approval.

| View | Saved scene | V9 preview |
|---|---|---|
| Lagoon wall | [Before](../../../../artifacts/islands/island_02/hero-wall-v009/native-before-inner.png) | [After](../../../../artifacts/islands/island_02/hero-wall-v009/native-after-inner.png) |
| Close rock | [Before](../../../../artifacts/islands/island_02/hero-wall-v009/native-before-detail.png) | [After](../../../../artifacts/islands/island_02/hero-wall-v009/native-after-detail.png) |
| Whole island | [Before](../../../../artifacts/islands/island_02/hero-wall-v009/native-before-aerial.png) | [After](../../../../artifacts/islands/island_02/hero-wall-v009/native-after-aerial.png) |

## Source progression

1. **V6:** five dominant outcrops among smaller beds, with independently terminating exposures. Removes the earlier continuous projecting-shelf stack while retaining the V3 grain/edge field. Source views still show coarse triangular facets.
2. **V7 diagnostic:** radial fine displacement reduced to0.38. Leaves smooth stretched areas and stark projecting lips; do not use this as the next basis.
3. **V8:** same full V6 relief field, sampled at355 reference rows with maximum0.18m reference spacing. Original33930 vertices per section are preserved exactly; each section becomes99533vertices/199062triangles. Both caps are rebuilt against the actual dense boundary. First attempts stopped before source mutation on discontinuous UVs and alternating source diagonals; final subdivision preserves each original triangle's texture chart.
4. **V9:** exact V8 geometry plus12 supported plant translations. Full840-object source explicitly saved and reopened. Plant IDs51,131,154,166,192,274,482,489,513,560,565,626. Native declarations match these exact changes.

V8 closed-manifold, consistent-winding, positive-volume and zero-area checks pass. V9 preserves the other16 terrain meshes, all838 other objects' represented geometry/UV/sharp/material signatures and828 object poses. Custom corner normals were not separately hashed. The8588 original shared-position comparisons and227 newly added seam positions match. Finite per-sector intersection review reports no proper crossings; shared-vertex neighbours/coplanar containment are excluded, so this is not a complete intersection theorem.

All822 plants pass independent five-point support checks after reopen with unchanged height/slope/root-relief/spacing/route criteria. No canopy mesh or scale was changed.

## Unreal comparison

Unreal26452 imported two meshes at199062triangles each with zero maximum source-coordinate error. Only their two scene mesh references and12 declared plant translations changed during preview. Existing SurfaceV7 materials stayed assigned. Six new HeroWall_V9 packages were explicitly saved, verified, and remain **unbound** after restoration.

Separate APPLY then CHECK succeeded after the HISM bounds had a frame to settle. Full822 native poses, ground controls, bounds, spatial queries and settings pass. Seven route sweeps remain clear. Thirty-two cliff contacts agree with the source within0.001352cm;16 static jetty contacts pass. All529 home actors and1697 protected packages remain exact. Editor jetty water_valid=false is not a runtime water or floating-motion pass.

Three actual1280x900 native before/after pairs were opened and reviewed. V9's finer bedding is a useful direction; the obvious transition into the old coarse walls prevents retention as a finished art change. No new package, moving review, GPU/VR timing, played flight or final AAA approval was produced.

RESTORE reloaded the exact accepted world and repeated all822 canonical plant checks. Saved map SHA remains77b3bdf87843677445d481ddfaec8e445bdd762433f454182ee4e8437c1b9386. Blender11252 reopened canonical canopy-v018 clean before closing. Unreal26452 closed clean after restoration; both owner processes and ports8000/9876 were verified absent.

## Resume

Keep V9 dense sampling and V6 terminating beds as the basis for the adjoining shoulder study. Extend a coherent bedding chart into neighbouring sections so the detailed/coarse transition disappears; preserve shared boundaries and playable routes. Compare the same inner/detail/aerial cameras, then qualify motion/LOD/cost before retention. Do not repeat V7 amplitude suppression or tile whole scan panels. The full island still needs cliff/shoulder, shore, water-edge, jetty/camp, lighting and delivery work.

Live control: D:/SeaplaneVR-Authoring/new-island/aaa03-bed-hierarchy-source-1/STUDY-STATE.json. Scripts/sources are in hero-wall-v006..v009. Native receipts are aaa03-hero-v9-* under D:/SeaplaneVR-Authoring/new-island/art-native, with editor/close records under native. [Manifest](manifest.json) pins the exact source/native/helper bytes; [raw manifest](raw-manifest.json) verifies the ZIP members.

Git checkpointing remains pending the previously requested explicit storage-repair approval. C: is full and its Git index is zero bytes; three exact original backups and the verified metadata copy are onD:. No Git repair was retried and no Git mutation occurred in this study. See the prior [repair record](../2026-09-15-hero-wall/git-repair-state.json). After repair, refresh the scoped staging list for V6..V9, this audit and latest state; add this audit's raw.zip to LFS before committing. Earlier74-file staging proof predates this study. The goal remains ACTIVE and this turn made independent art progress.
