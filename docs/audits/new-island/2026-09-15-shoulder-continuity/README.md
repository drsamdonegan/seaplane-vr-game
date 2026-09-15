# Wider rear cliff comparison and moving review

V11 was inspected in Unreal and **restored without retention**. The saved game still contains all822 approved natural plants, canopy-v018, V25 terrain, SurfaceV7 and WaterV5. The broader NI-AAA goal remains active.

The finer limestone field now reaches through four adjoining rear sections. This reduces the previous V9 study boundary, but uniform rippling, remaining coarse interfaces, bare upper slopes and the cliff/beach join still prevent a convincing reference match. No performance or package work was spent on promoting this unfinished study.

| View | Saved scene | V11 preview |
|---|---|---|
| Lagoon wall | [Before](../../../../artifacts/islands/island_02/hero-wall-v011/native-before-inner.png) | [After](../../../../artifacts/islands/island_02/hero-wall-v011/native-after-inner.png) |
| Close rock | [Before](../../../../artifacts/islands/island_02/hero-wall-v011/native-before-detail.png) | [After](../../../../artifacts/islands/island_02/hero-wall-v011/native-after-detail.png) |
| Whole island | [Before](../../../../artifacts/islands/island_02/hero-wall-v011/native-before-aerial.png) | [After](../../../../artifacts/islands/island_02/hero-wall-v011/native-after-aerial.png) |

## Source

V10 extends the connected V6/V8 field into sectors06..09 across117.19885m of angular chart width, with18m lateral feathers, four additional broad outcrop regions and six finite fractures. It retains the central grain/edge field and preserves original triangle UV charts, including alternating source diagonals. It resamples the inner face at355 reference rows with maximum0.18m spacing. Each section has99533vertices/199062triangles. Original inner-face positions change to match this wider field; other source vertices remain exact. All8588 original shared positions and681 new shared seam positions agree.

V11 preserves exact V10 terrain and translates27 plants onto supported ground. The complete840-object source was saved and reopened. The other836 objects' represented geometry/UV/sharp/material signatures and813 object poses remain exact. Custom corner normals were not separately hashed. All822 plants pass unchanged five-point support, height, slope, relief, spacing and protected-route checks. Plant IDs:51,68,131,133,154,156,160,166,192,209,274,282,365,409,430,482,483,489,513,554,560,563,565,589,626,749,799. Canopy models, rotations and scales stay unchanged.

All four surfaces are closed with consistent winding, positive volume and no zero-area triangles. The finite proper-crossing check reports none; it excludes shared-vertex neighbours and coplanar containment and is not a complete intersection theorem.

## Native checks and movement

Unreal26484 imported four exact199062-triangle meshes. Eight new asset packages were explicitly saved and are now unbound. Preview changed only four mesh references and27 declared instance translations; materials remained assigned. Deferred CHECK passed all822 native plant poses/support/bounds/spatial queries/settings, seven clear route sweeps,64 source/native cliff contacts (maximum0.001480cm error),16 jetty contacts,529 home actors and1697 protected packages. No C++ or Blueprint changed.

Three matched1280x900 before/after pairs were reviewed. A finite lateral camera sweep then captured53 native frames with2557 camera samples. Five representative frames0/13/26/39/52 were inspected. The sequence records the wider bedding and remaining ripple/transition defects; sparse frames do not prove absence of transient flicker. This is monoscopic editor evidence, not played arrival, continuous video, stereo or timing acceptance.

The motion callback ended with no restoration errors: camera, game view, CVars, throttle, world and package bytes restored to the exact owned preview state. Its sole pre-existing dirty map remained dirty until the separate HERO_RESTORE reloaded the accepted saved map and repeated all822 canonical plant checks. Blender22872 and Unreal26484 closed; no owner or listener remains. Saved mapSHA77b3bdf87843677445d481ddfaec8e445bdd762433f454182ee4e8437c1b9386.

## Continue

Keep the dense connected chart as a source technique. Next address large fractured masses, uneven exposed ledges and the bare shoulder/foot transitions; do not repeat density-only expansion or globally suppress grain as in rejected V7. Reproject affected plants with unchanged support/route criteria. Require a better native comparison, movement and measured affected cost before retention. Shore, water edges, jetty/camp, lighting, current package and final visual review remain outstanding.

Exact source/native/helper hashes are in [manifest.json](manifest.json); [raw-manifest.json](raw-manifest.json) pins all archived receipts and53 captures. Source hashes: V10 9c7763fb9a94d8fbd9cc6b9886d550793e4b5ef095e37dadfdc2f885baebcbfd; V11 6ec4aa843a6d5525fb55ed8eccd3e0734e25daee419e94eb8748a58d2d78436c. Live control is D:/SeaplaneVR-Authoring/new-island/aaa03-shoulder-continuity-source-1/STUDY-STATE.json.

Git repair remains awaiting the earlier explicit approval. C: is full and .git/index is zero bytes; verified original indices and metadata are safe onD:. No Git mutation or repair retry occurred. See the prior [repair record](../2026-09-15-hero-wall/git-repair-state.json). After approved repair or user-freed C space, refresh all scoped staging including V6..V11/audits/state, add both newer raw ZIPs to LFS, then verify and commit. No commit is claimed here.
