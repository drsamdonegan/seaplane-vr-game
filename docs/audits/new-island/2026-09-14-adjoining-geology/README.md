# V15 adjoining lagoon cliffs — retained checkpoint

The thin limestone bedding introduced on the V14 main wall now extends into the
adjoining inner cliffs. The matched Unreal views show less of the former broad,
continuous terrace pattern and a more consistent bowl. This is incremental art
progress; it does not satisfy the full AAA goal.

| Saved V14 | Retained V15 |
|---|---|
| ![Prior inner wall](cliff-before.png) | ![Refined inner wall](cliff-after.png) |
| ![Prior whole island](island-before.png) | ![Freshly reopened V15 island](compact-island.png) |

[Actual entrance view](arch-entrance.png) shows the intact roofed water passage.
Its rounded shoulders and regular sloping ledges still need substantial shaping to
match compact reference 5. Coarse foliage, faceted rock edges, bare crown slopes,
plain beach/jetty and water/shadow transitions also remain visible.

## Source and protected geometry

- V15 changes eight adjoining inner-wall meshes, sectors 03–06 and 09–12:
  122,721 vertices, maximum displacement 6.530621216 m. All elevations and protected
  shore, exterior, crown, arch and underwater coordinates remain exact V14.
- The 83,520 vertices in the retained central 66–115-degree rows remain exact V14.
  V11 supplies only the original backing to prevent applying relief twice.
- Eighteen closed manifold solids retain 1,162,608 triangles. Source checks cover
  15 passage rays, 19 depths, 822 roots and nine recomputed arch first-hit contacts.
- The 260.3685 × 253.9766 m dry footprint, 79.3 m high point and the aircraft/jetty
  dimensions remain unchanged. Canopy-v009 preserves all 822 plant poses.
- Surface_V3, Lagoon_V1 and Water_V4 remain selected. The V11 water depth atlas is
  still valid because underwater coordinates remain exact.

V15 source SHA256 `a58d0658284906e7747bc7c17f5a2a4bc75429969fab8737b0fdf26f8fb762bb`.
Canopy-v009 SHA256 `16b7a81c69766fce506727c9b63d6072da1344b8d555ab9d26992a32373cfa92`.
Saved map SHA256 `803531868cfd8edf058d24811136f703c320d380e3f6bf3149c73ccf47f71124`.

## Verification and limits

`aaa03-geology-v15-save-1` and `fresh-audit-1` pass. The fresh editor loaded the same
saved map. Checks cover all 18 source-matching native meshes, 34 rock/ground and 35
shore/seabed bindings, 105 terrain contacts (maximum error 0.00046644 cm), 19 depth
controls, seven clear route sweeps, 16 jetty contacts and all 822 native plant roots
(maximum error 0.00556636 cm), including bounds and spatial queries. All 529 home
actor records and 1,697 protected packages are preserved; 41 destination actors remain.

`aaa03-geology-v15-motion-1` records 57 native PNGs and 2,679 camera samples over
41.1688308 seconds. Frames 000, 028 and 056 were inspected. Rendered local endpoints
are X −26.8637661 to +27 m, Y 171 m, Z 4 m. Camera, console settings, world and packages
restore successfully; no dirty packages or restoration errors remain. STATUS and CANCEL
both report inactive. These are sparse mono D3D11 SM5 editor views, not smooth video,
played flight/taxi, stereo, shimmer acceptance or a performance benchmark.

No C++ or Blueprint changed. Existing engine CustomDepthWorldUnits D3D11 shader errors,
editor CPU-access warnings and collision-export warnings remain in archived logs; the
changed assets do not establish a completely clean engine log. The public package is
still the older build. Current packaged gameplay and headset approval remain outstanding.

Unreal PIDs 23744 and 26096 closed cleanly; host verification confirms no remaining
Unreal, Blender or game owner. Blender 24508 had previously exited after its clean save.

## Reproduction and next action

Canonical pipeline selects previous V14 / candidate V15, canopy CONFIG v9 and lagoon
terrain V15. Source recipes, FBXs, NPZs and Blender files are versioned in massing-v015
and canopy-v009. The prior V14 map is also retained in the replace receipt's rollback.

Continue with a bounded arch/outer-shoulder source revision: retain the usable roofed
passage, replace rounded sloping terraces with unequal fractured limestone masses,
and inspect neutral/front/oblique/passage views before import. Existing arch code is in
`new_island_massing_geometry_v7.py`; do not copy the inner-wall displacement blindly
onto the Boolean tunnel. Recompute contact expectations if actual arch geometry changes.
Preserve the compact bowl, shore link and measured aircraft clearance.

`raw.zip` contains 220 payloads plus its manifest: exact executed helpers, all V15
source/native receipts, rollback, previews, native images and editor logs. All payload
hashes and CRCs pass. Size 176,187,277 bytes; SHA256
`ea735be222ba670699f1a59ca6415dc0ec5a9c1dd2faff75e27e00fccd03c171`.
`checkpoint-files.json` pins 109 source/config/native files. The ZIP is immutable;
`archive_new_island_adjoining_geology.py` refuses to overwrite it.

The source/native checkpoint is committed in `8107e3fb`; all 109 pinned file bytes
match the Git index. Later local storage maintenance relocates massing-v012..015 and
canopy-v008..009 to `D:/SeaplaneVR-SourceStorage/island_02` using directory junctions at
their original project paths. Every copied file was verified before its duplicate on C
was removed. All 248 current/prior source checkpoint hashes still match and scoped Git
status is clean. `source-storage.json` records the paths, per-file hashes and recovered
PowerShell target-validation issue. The immutable raw archive predates this maintenance.
The guarded `Move-NewIslandSourceStorage.ps1` preserves already-completed receipts.
