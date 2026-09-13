# Island 02 geological surface checkpoint

NI-AAA remains active. This is a saved art intermediate, not AAA acceptance. The seven
references are not to scale; preserve gameplay space while matching their visual character.

## Result and visual assessment

Massing V4 replaces the sparse inner/outer cliff strips with continuous geometry carrying
filtered sedimentary displacement. The entrance cheeks now have physical relief rather
than large smooth end-cap triangles. Original shoreline rows and lagoon floor are retained.
Surface V2 gives the new island its own material parents, with larger texture mapping and
varied bed heights across patches. The old narrow stripes no longer run uninterrupted
across the walls. Home material parents and textures are unchanged.

Actual Unreal whole-island, inner-wall, offshore and float-height jetty views were inspected.
The cliff relief is substantially more readable than V2, but still too soft/continuous in
places. The broad horseshoe, bare brown ridge, pale shoreline strip, chalky lagoon floor,
and plain jetty remain major differences from the references. This checkpoint does not
complete AAA-02 or AAA-03. Establish the lagoon colours and wooded rim next, then judge
remaining geological structure in the complete composition instead of repeating tint edits.

V3 was a source-only trial: excessive unfiltered relief and a corrugated crown were rejected.
It was never imported. V4 reduces/filter the relief, uses irregular crown variation with
rapid fade into the ridge, and tessellates only the two exposed entrance cheeks. V3's saved
source and review images are retained to explain that correction.

## Reproducible source and native assets

- V4 source: `artifacts/islands/island_02/massing-v004/DriftwoodCove_Massing.blend`, SHA256
  `36b50f625dea5bdc51bd977fb3d82df5291506e356a0b4b0aa00c7f211d8efc9`.
  Seventeen closed manifold meshes, 1,090,770 triangles. Fresh saved Blender readback
  verified every exported coordinate; the source preview helpers are not saved in the file.
- Config: `scripts/game/new_island_massing_v4.json`; geometry module
  `new_island_massing_geometry_v4.py`; source author `author_new_island.py`.
- Verified existing CC0 Poly Haven `cliff_side` displacement SHA256
  `5862340f3ac119c715e857ad858aaf2cdc10b7a8c4573c62ccb127c0e84a10d4`.
  Provenance remains in `artifacts/environment/limestone-material-source/cliff_side`.
  Geometry samples this archived scan, not the user's reference images.
- Native namespace `/Game/SeaplaneVR/Islands/Island02/Massing_V4`; the same seventeen
  actor identities/transforms now carry tag `island_02:massing_v4`. The jetty is unchanged.
- Surface namespace `/Game/SeaplaneVR/Islands/Island02/Surface_V2`: two cloned parent
  materials and two instances, 32 role-checked component bindings. Configuration is
  `new_island_surfaces.json`; the prior mapping is retained in `new_island_surfaces_v1.json`.
- Shader statistics: limestone 1,813 instructions/9 samplers; ridge 1,995/12. These are
  compiler statistics, not measured frame time. Dense geometry has not passed final LOD,
  streaming, moving or headset performance review.

The source author now triangulates end caps and emits six actual triangle-centre/normal
contacts per cliff sector. Native collision traces use those contacts, not the former
undisplaced analytic profile. Exact source/native vertex-set equality has a fast path;
the existing tolerant bidirectional check remains for non-exact imports.

## Verification and rollback

Editor12072 imported all meshes with zero coordinate error. Replacement and explicit
saves passed 96 cliff contacts (maximum error 0.004448633 cm), 23 depth samples and four
clear landing/taxi sweeps. The jetty retained 16 contact checks, its hinge 10.9498 cm above
the ground, and closest barrel 70.8033 cm above the seabed. All 529 protected home actor
records and 1,697 non-map package bytes were preserved.

Saved map `/Game/SeaplaneVR/Maps/L_IslandJourney_V1` with V4 + Surface V2 SHA256:
`ce6836d692d6874fa5b30462e1ff8c84f0b419748a9b025f77e18bd949e38a83`.
Before Surface V2: `8308211d8941e20abb4278f9a37d763f5ee82b06eaebe290d02b58dce21e4c82`.
Before V4, accepted V2 + Surface V1:
`a1a8f5f304aa504ffce4f048e6f45561168fc9c63b39067c316d6f71cefeb170`.
The previous map and exact previous bindings are in `art-native/aaa03-geology4-replace-1`.

Fresh editor19988 reopened this exact saved map and passed the combined surface/geometry,
96-contact, route, jetty and home-preservation audit with the same SHA256. Two fresh
whole-island/inner-wall images were inspected. Both Unreal sessions and Blender18800
were cleanly closed, with host process exits verified.

Receipts live below `D:/SeaplaneVR-Authoring/new-island`: Blender `aaa03-geology*`, native
`art-native/aaa03-geology4-*`, `art-native/aaa03-surface2-*`, and the clean-close receipts
in `native`. `evidence.zip` preserves these receipts, exact images and editor logs with an
internal SHA256 manifest. Do not confuse the static view cameras with played footage.
The archive verifies 78 files, 25,079,617 bytes; SHA256
`efefaf791b5cd0ec926aef9ccb72712eb8e1d4400d963f7cc0618e01597751ed`.

The editor log retains the known engine `CustomDepthWorldUnits` / SM5 debug-shader X8000
failure during screenshot permutations. No island material compile failure was reported.
Editor geometry extraction also warns that CPU access would be required in a cooked build;
these checks run in the editor, not a runtime mesh conversion. Existing home navigation
geometry warnings remain. A clean log is not claimed.

## Next work

Begin AAA-04 from this saved map. Inspect the actual shared water material, seabed and
shore slots, then establish clear turquoise shallows, darker depth and natural sand/stone
transitions for island_02. Preserve Z0 water, the protected route/depth and jetty support;
avoid overlapping coplanar water surfaces. Follow with AAA-05 canopy masses and ledge
growth. Carry unresolved geological softness, seams/contact and large-form composition
into the integrated review. Moving footage, measured performance, current packaging and
user visual refinement remain mandatory final work.
