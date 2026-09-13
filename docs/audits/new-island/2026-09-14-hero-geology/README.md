# Compact lagoon — retained V14 inner-wall geology

V14 replaces the broad repeating profile in the central lagoon wall with thinner measured
limestone bedding, unequal projecting masses and finite eroded joints. The matched source
and Unreal views show a useful local improvement; the surrounding repeated cliffs,
coarse foliage, plain beach/jetty and water/lighting defects still prevent AAA acceptance.
The NI-AAA goal remains active. Reference images are not to scale.

![Retained compact island](compact-island.png)

## What changed

Only the inner faces of sectors 06–09 change: 64,209 source vertices, maximum movement
6.565743 m. All elevations and all protected crown, shore, underwater, arch and outer-face
coordinates remain exact. The compact dry footprint remains about 260 × 254 m, with the
roofed rock entrance, aircraft scale and barrel jetty retained. Eighteen closed source
meshes retain 1,162,608 triangles. This count does not establish rendering cost.

V12 was rejected for straight, engineered cuts. V13 was rejected for stretched vertical
forms. V14 retains the irregular large masses and finite joints but reduces measured
erosion to thinner beds. Both rejected sources, configs and actual previews are retained.
The scan remains the existing verified CC0 coastal-cliff source; no reference-photo pixels
were used as game textures.

![Matched V11 before](cliff-before.png)
![Matched V14 after](cliff-after.png)

The geometry module is `new_island_massing_geometry_v13.py`; V14 is its separate immutable
recipe, not an overwritten V13 source. Its dependency modules and exact authored config
are pinned. Canopy-v008 measures every retained plant's support on V14 and saves the combined
Blender source. All 822 placements and twelve Crown V2 pilot meshes remain unchanged.
Surface_V3, Lagoon_V1, Water_V4 and the existing water-depth atlas remain assigned.
Underwater coordinates are exact, so the V11-authored atlas remains geometrically valid.

## Verification and persistence

| Check | Result |
|---|---|
| Blender source | 18 manifold positive-volume solids; exact protected coordinates; 15 clear passage rays; 19 depth controls; 822 supported roots |
| Arch schema completion | Exact V11/V14 arch arrays and topology; nine actual source first hits, maximum error 0.00000152 m |
| Native import | All 18 meshes match source coordinates, zero coordinate error |
| Save / fresh reopen | `aaa03-geology-v14-save-1` and `fresh-audit-1` pass; same map hash |
| Native geometry/contact | 105 contacts, maximum error 0.00046644 cm; 19 depth controls; seven clear route sweeps |
| Jetty | 16 contacts, maximum error 0.00008049 cm; existing geometry, pose and shore attachment retained |
| Vegetation | 822 native root controls, maximum error 0.00556636 cm; all bounds/spatial-query/settings checks pass |
| Materials | 34 rock/ground and 35 shore/seabed bindings verified; water graph and atlas pins pass |
| Home preservation | All 529 original actor records and 1,697 original non-map packages preserved |

The first native replacement completed the mesh swap but its following check rejected
the new audit's missing legacy arch schema. The failure is retained. A read-only source
adapter verified the complete unchanged arch arrays and recomputed all nine control hits,
then emitted the existing required schema. Native CHECK passed afterward; the geometry
swap was not repeated and no tolerance was relaxed.

Fresh editor PID 24464 verified the saved map after PID 21324 closed. A finite lateral
camera review produced 40 native PNGs and 3,158 camera samples over 41.407553 seconds.
Frames 000, 020 and 039 were inspected. Rendered cameras span local X −23.8991 to +18.1999 m
at Y 184 m, Z 4 m; the final requested +24 m endpoint was not captured. Scene, camera,
materials, CVars, package bytes and clean editor state restored, with no restoration errors.
Separate STATUS and CANCEL both report inactive. These sparse mono frames are not smooth
video, played flight/taxi, stereo shimmer or performance acceptance.

![Retained navigable rock entrance](arch-entrance.png)

Both editors closed cleanly and host checks find no authoring/game owner or 8000/9876
listener. Blender 21824 was stopped by the host after verified clean canopy-v008 save:
the exposed quit operator was rejected, its suggested `bpy.app.quit` API was unavailable,
and the timer did not execute. All failed close receipts and owner-guard outcomes remain.

The existing `/Engine/BufferVisualization/CustomDepthWorldUnits` D3D11 compiler failure
appears in both editor logs. No changed V14 or retained surface/water material compilation
failure was found. Old MCP session IDs reinitialized after restart. No C++ or Blueprint
change was made. No new GPU/VR timing, package or played journey is claimed.

## Exact checkpoint

- Map SHA256: `d2b1094c1317a63c29b12c58e79e49b40a30c1487fa2fa7dc48c7d08784dc926`.
- V14 terrain Blender SHA256: `cf4c9f7cd324c2b895c89599507543826b949bf4bb3f31b77682173b89d70041`.
- Canopy-v008 Blender SHA256: `cfcbf46003a869fb6d32e3aac2ab7fbfe4ee6712ea75e641353ad6b4b7f2567f`.
- Previous map: `04883e4381169d681dcdff9a72c750e550b848045f4ad9fc2f5948ba3785b427`.
- Raw archive: 216 payloads plus manifest, 141,071,478 bytes; SHA256
  `fbc6a2adf06cdc2012507cbb7ea24369b2a6906c93d7fa0ce9158a6b263d5fb5`.

Every archive member hash and ZIP CRC was verified. `checkpoint-files.json` pins 195 source,
recipe and native files. `raw.zip` contains all three source comparisons, native receipts,
failure records, editor logs, camera captures, exact helpers and the prior map rollback.
Versioned Blender/FBX/array/native assets are tracked separately through Git LFS.

Next: extend the successful thin bedding to adjacent inner-wall sections using V14 as the
baseline, then refine the repeated arch/exterior surfaces. Preserve the roofed passage,
compact enclosure, depth and berth. Inspect actual source/native comparisons before saving.
The twelve natural tree pilots stay; fix cached HISM bounds in both cost-test conditions
and restoration before broader canopy rollout. Previous mesh-only foliage timings remain
provisional. Final package, affected gameplay, measured performance and user visual review
remain required under the full NI-AAA goal.
