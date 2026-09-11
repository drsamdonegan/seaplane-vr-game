# Shallow seabed dressing, 12 September 2026

The saved lagoon now includes65 additional smaller rocks,16 seagrass clumps and32 coral pieces along the shallow contours. Existing meshes, materials and86 original marine instances are retained. The result is a modest increase in submerged variation, with open sand between irregular patches. Water colours, foam, surface movement and refraction are unchanged in this pass.

There are199 marine instances in the same seven HISM owners:79 rocks,74 seagrass and46 coral. No new actor, mesh, material or collision was introduced for the dressing. Ground heights come from the native149,729-triangle seabed survey; the four surveyed mesh packages and their transforms are unchanged. Positions reject the pier/aircraft approach, overly steep footprints, overlaps and tops above−35cm. Native readback verifies every declared transform and all other observed world properties. Original instances are preserved to native floating-point tolerance. Existing source asset provenance remains applicable; no reference photograph was imported as an asset.

The first preview encountered an Unreal Python transform-constructor type error after clearing the first group. The exact failed state was inspected, the original group was restored and verified, and transform conversion was corrected before retrying. All transforms are now prepared before clearing any group. The failed receipt and recovery are preserved. The restoration resaved the map; no protected non-map asset changed.

Eight matching candidate views, eight fresh views and four of46 sparse native shoreline-approach frames were inspected. Mono balanced comparisons gave beach deltas−0.025..+0.124ms and mixed close deltas−1.575..+0.090ms. The slow comparison samples remain in the evidence; no speedup or PSVR2 frame-budget acceptance is claimed.

Fresh editor23544 verified528 actors,1622 content packages, clean content and zero unbuilt light/primitive interactions. Saved map SHA256:2216378a52ce4f9b8ffec1e7b277bcf4d2df2c13e0c0f06ab268fb95bc3030eb. The two extra content packages are rejected, unbound water-contact diagnostic materials from the preceding investigation. Both authoring editors closed cleanly after review.

The environment is not finished. Sparse marine vegetation, missing convincing moving caustic light, broad cliff-water shadow shapes, residual cliff repetition and overall pier/vegetation finish remain below the full reference direction. The next water pass should address the light visible through the shallows and the broader underwater composition, with actual moving views. Physical PSVR2 testing remains user-reported complete; these receipts do not invent headset measurements.

## Playable integration

Source5955192a packaged successfully in199.98s/native exit0 as `D:/SeaplaneVR-Builds/shallow-dressing-1/archive/Windows`. Strict post-startup source/cook/stage/archive verification passes:51 files,2,423,345,601 bytes and1,585 cooked package headers. The package receipt SHA256 is e9adf78bd5749157edd50f234b99f0402d3a6fc83032f73e97c3662aef350906.

Diagnostic desktop startup22176 exited0 and the actual PNG was inspected. The log records one explorer, one independent aircraft, seven switches and three handles, without Error/Fatal entries. The executable remains byte-identical to the previous reviewed controls build:0f773d4c030adb518eba70bfa73d6dbc92c64b42525fa413b470260d5cbde39a. Debug-camera text in this diagnostic is not the removed normal-play grey tips overlay. This run is startup/visual evidence, not a new played journey or stereo test.

Both main and playtest launchers select this verified archive. Both DryRun checks pass at pixel density0.7/MSAA4 with no busy processes. Previous packages are retained. The verified package-evidence ZIP is1,344,923 bytes, SHA256c7f122e0f1abe1eb3f3459d9501e70539dd97e729eb44e6717c863b01044cb5c. Authoring and game processes are closed; GPU free.

![Saved shoreline](after-shore.png)

![Saved lagoon](after-lagoon.png)
