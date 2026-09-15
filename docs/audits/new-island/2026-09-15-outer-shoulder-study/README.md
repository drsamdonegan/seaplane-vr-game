# Outer shoulder study — V29/canopy20 remains retained

All822 original bulky plants have been replaced by the approved natural canopy in the
saved scene. This subsequent rock study is progress toward NI-AAA, not final approval.

Blender15880 authored and reopened the candidate; Unreal9124 inspected, imported,
previewed, checked and restored the exact saved scene, then closed cleanly. No owner,
listener, unsaved preview or callback remains. The public package is still the older
lagoon-ripples1-1 build; this work does not update that package.

## Saved authority

- MapSHA256 `cf7b83bf870c62dc85a1b2108fcc00e9be6a23a2430315dc9462d4f47f0ddf4c`.
- Terrain massing-v029 / native Massing_V29; canopy-v020; SurfaceV7/LagoonV1/WaterV5.
- All822 plants, the compact island, natural entrance arch and floating jetty preserved.
- Previous retained checkpoint:762a17cd268ee34d1e80f32bd1d8df8d41dc334d.

## Study and result

V21/V22 continuous shoulder scarps were rejected for smooth curtain-like faces.
V23 replaced them with six unequal inclined outcrops, fragmented ground and varied
outer buttresses on sectors08/09. V24 is the full supported source snapshot:
`artifacts/islands/island_02/rim-v024/DriftwoodCove_Rim.blend`, SHA256
`82fe070079750cfea65101dd283d05028263f41db493ac8ed915eb64858d92a7`.

The two meshes each have235356triangles, adding72588combined. Other16terrain meshes
and9269shared positions remain exact. Closedness, nonzero areas and bounded crossing
checks pass; unchanged-region positions/UVs/materials/smoothing and corner normals are
preserved. New steep shoulder faces use the existing rock slot (6901triangles).
All822plants remain;30declared translations have maximum length2.000092m. Support,
spacing and protected envelopes pass, including independent saved-source readback.

Native Rim_V24 contains two verified meshes and four importer materials, all saved.
Mesh coordinates match the source exactly and retain the original bounds. The unsaved
preview changed only two mesh references and30plant poses. Native checks passed:
822ground probes,142cliff contacts(max0.00195831cm error),7route sweeps,16jetty contacts,
529home actors and1697protected packages.

Three matched native before/after pairs were actually viewed. The outer buttresses
improve depth and silhouette, but the close view exposes hard brown outcrop caps which
read as artificial platforms. **V24 is not retained.** Cost and motion were deliberately
deferred until that visible defect is corrected. No final AAA or headset claim is made.
Baseline D3D11 debug-shader compiler errors and existing CPU-access/navigation warnings
remain in the log; this is not a claim of an error-free engine session.

RESTORE `aaa03-rim-v24-restore-1` verifies the exact saved map/world and822canopy.
`aaa03-rim-v24-close-1` and the host receipt verify clean close and empty8000/9876ports.

## Next action

Derive a new material-role correction from the saved V24 source. Inspect the outcrop
top/side face roles first. Make newly exposed caps read as weathered limestone with
restrained natural soil pockets, avoiding abrupt brown polygons. Preserve the geometry
and all822poses while doing this. Compare corrected native close/outer views, then run
finite motion and measured cost before considering a canonical terrain/canopy retention.
Do not repeat the rejected V21/V22 continuous-scarp trials or restart tree replacement.

The larger goal still includes bare rim/arch-side joins, natural shore and water contact,
jetty/camp detail, lighting, current packaging, played arrival and user visual review.

## Evidence

The paired PNGs are actual native captures; source images are diagnostic support.
`manifest.json` pins the saved map, source files, study assets and archive.
`raw.zip` contains source/controller/native receipts and logs, excluding duplicated
large blend/FBX/NPZ payloads and Python caches. Those payloads remain in the versioned
study source directories and are hashed in the manifest.
