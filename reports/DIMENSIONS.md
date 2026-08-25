# DIMENSIONS.md

All values in metres. `Z = 0` is the normal ocean waterline.
Authoritative source: `scripts/lib/params.py`. Design units are multiplied by the
solved global affine (`plan_scale`, `height_scale`) to give the world values below,
so the design numbers stay readable while the solver tunes overall proportion.

Regenerate this table with `python3 scripts/06_dimensions.py`.

## Coordinate system

| Axis | Direction |
|---|---|
| +X | right / east |
| +Y | rear, inland — the beach and the tall ridge |
| +Z | up |
| −Y | the sea entrance, arch and open ocean |

## Solved global affine

Fitted by `scripts/04_shape_solve.py` against the reference silhouettes.

| | value | meaning |
|---|---|---|
| `plan_scale` | see table below | horizontal scale on the whole design |
| `height_scale` | see table below | vertical scale on the whole design |

## Scale verification objects

`REF_SCALE_ONLY` collection, excluded from export:

| Object | Size |
|---|---|
| `NOEXPORT_ScaleCube_1m` | 1.0 m cube |
| `NOEXPORT_PlayerCapsule_1m8` | 1.8 m tall, 0.56 m diameter |
| `NOEXPORT_SeaplaneProxy` | 11.5 m wingspan — the anchor used to read scale off the references |

## Measured dimensions

| Dimension | Value | Unit | Brief range |
|---|---:|---|---|
| plan_scale (solved) | 0.90 |  |  |
| height_scale (solved) | 1.22 |  |  |
| Island width (X) | 218.40 | m | 200-240 |
| Island depth (Y) | 187.39 | m | 170-220 |
| Highest point | 80.07 | m |  |
| Sea floor (field bottom) | -42.36 | m |  |
| Outer cliff top, front-left | 37.18 | m | 18-35 |
| Outer cliff top, front-right | 29.26 | m | 18-35 |
| Outer cliff top, left flank | 31.08 | m | 18-35 |
| Outer cliff top, right flank | 30.48 | m | 18-35 |
| Channel-mouth headlands | 28.04 | m | 18-35 |
| Rear peak height | 78.02 | m | 50-65 |
| Rear peak centre X | 40.14 | m |  |
| Rear peak centre Y | 64.58 | m |  |
| Lagoon diameter (X) | 75.94 | m | 75-95 |
| Lagoon diameter (Y) | 65.09 | m | 75-95 |
| Lagoon centre Y | 18.08 | m |  |
| Interior bowl max overhang | 10.85 | m |  |
| Entrance channel width (mouth) | 28.93 | m | 20-30 |
| Entrance channel throat width | 17.00 | m |  |
| Channel mouth Y | -94.02 | m |  |
| Arch clear span | 32.00 | m | 32-44 |
| Arch clear height | 16.53 | m | 16-24 |
| Arch roof thickness at apex | 14.00 | m |  |
| Arch roof thickness at haunch | 26.00 | m | 12-25 |
| Arch depth front-to-back | 22.00 | m |  |
| Arch Y position | -57.13 | m |  |
| Beach crescent radius | 34.35 | m |  |
| Beach band depth | 11.75 | m | 15-28 |
| Beach dry-sand height | 3.41 | m |  |
| Lagoon floor (deepest) | -9.26 | m |  |
| Channel floor | -6.34 | m |  |
| Shallow shelf depth | -15.85 | m |  |
| Shallow shelf radius | 113.90 | m |  |
| Limestone bed spacing | 2.68 | m |  |
| Wave-cut notch height | 1.71 | m |  |

Mesh at `working` quality: **414,640 triangles** (voxel 0.95 m), seabed 256,328 triangles.

