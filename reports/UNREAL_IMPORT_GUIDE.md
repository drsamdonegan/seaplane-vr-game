# UNREAL_IMPORT_GUIDE.md

Everything needed to bring the Blender island into Unreal Engine as a playable
environment. Generated from `exports/manifest.json` and `reports/quality_report.json`.

## 1. Package contents

```
exports/
├── fbx/Island_Sectors.fbx      primary geometry (sectors + collision proxies)
├── usd/Island_Sectors.usdc     secondary, hierarchy validation only
├── textures/                   baked reference swatches + material_spec.json
├── foliage/*.csv               per-species instance transforms
├── collision/                  (collision ships inside the FBX)
├── manifest.json               sector table, Nanite flags, validation cameras
└── import_island_unreal.py     the import script described in section 6
```

## 2. Target dimensions and axis convention

| | Value |
|---|---|
| Island width (X) | 221.64 m |
| Island depth (Y) | 188.12 m |
| Highest point | 70.14 m |
| Sea level | Z = 0 |
| Units in FBX | **metres** |
| Up axis | **Z** (Blender native) |
| Sea entrance / arch faces | **−Y** |
| Rear ridge and beach | **+Y**, peak toward **+X** |

Unreal works in centimetres, so the import applies a **uniform scale of 100**. Do not
also enable "Convert Scene Unit" — that would double-apply the conversion.

Scale is verifiable three ways in the file: a 1 m cube, a 1.8 m player capsule and an
11.5 m-wingspan seaplane proxy, all in the `REF_SCALE_ONLY` collection (excluded from
the export). The seaplane is the same object used to read scale off the reference art.

## 3. FBX exporter settings used

| Setting | Value |
|---|---|
| `apply_unit_scale` | True |
| `global_scale` | 1.0 |
| `apply_scale_options` | `FBX_SCALE_NONE` |
| `axis_forward` / `axis_up` | `-Z` / `Y` |
| `object_types` | `MESH` |
| `mesh_smooth_type` | `FACE` |
| `colors_type` | `SRGB` |
| `use_tspace` | True |
| `bake_space_transform` | False |
| `path_mode` | `COPY`, textures not embedded |

All sector transforms are identity and the geometry is authored in world space, so
every actor is spawned at the origin and lands in the correct place.

## 4. Expected Unreal importer settings

| Setting | Value | Why |
|---|---|---|
| Import Uniform Scale | **100** | metres → centimetres |
| Combine Meshes | **off** | sectors must stay separate for culling and materials |
| Auto Generate Collision | **off** | collision is supplied |
| Vertex Color Import Option | **Replace** | the RGBA masks drive the material |
| Normal Import Method | Import Normals and Tangents | preserves the authored shading |
| Generate Lightmap UVs | on | UV0 is a Smart-UV unwrap, adequate as a lightmap source |
| Remove Degenerates | on | |

## 5. Mesh sectors

22 sectors, **671,736 triangles** total. Nanite is recommended on the
19 dense rock and seabed sectors and **not** on foliage.

| Sector | Tris | Nanite | Collision | Material slot |
|---|---:|:--:|---|---|
| `SM_Island_Arch` | 15,907 | yes | `COL_SM_Island_Arch` (1,590 tris) | MAT_Limestone_Layered |
| `SM_Island_Beach` | 6,066 | no | `COL_SM_Island_Beach` (1,333 tris) | MAT_Sand_Seabed |
| `SM_Island_Cave_L` | 27,736 | yes | `COL_SM_Island_Cave_L` (2,772 tris) | MAT_Limestone_Layered |
| `SM_Island_Cave_R` | 25,094 | yes | `COL_SM_Island_Cave_R` (2,509 tris) | MAT_Limestone_Layered |
| `SM_Island_DeepSeabed` | 193,050 | no | `UCX_SM_Island_DeepSeabed_00` (401 tris) | MAT_Sand_Seabed |
| `SM_Island_EntranceSeabed` | 2,448 | no | `COL_SM_Island_EntranceSeabed` (243 tris) | MAT_Sand_Seabed |
| `SM_Island_InteriorCliff_01` | 8,512 | yes | `COL_SM_Island_InteriorCliff_01` (850 tris) | MAT_Limestone_Layered |
| `SM_Island_InteriorCliff_02` | 29,701 | yes | `COL_SM_Island_InteriorCliff_02` (2,970 tris) | MAT_Limestone_Layered |
| `SM_Island_InteriorCliff_03` | 30,501 | yes | `COL_SM_Island_InteriorCliff_03` (3,050 tris) | MAT_Limestone_Layered |
| `SM_Island_InteriorCliff_04` | 7,368 | yes | `COL_SM_Island_InteriorCliff_04` (735 tris) | MAT_Limestone_Layered |
| `SM_Island_LagoonFloor` | 6,802 | yes | `COL_SM_Island_LagoonFloor` (1,496 tris) | MAT_Sand_Seabed |
| `SM_Island_OuterCliff_F_L` | 16,866 | yes | `COL_SM_Island_OuterCliff_F_L` (1,685 tris) | MAT_Limestone_Layered |
| `SM_Island_OuterCliff_F_R` | 11,439 | yes | `COL_SM_Island_OuterCliff_F_R` (1,143 tris) | MAT_Limestone_Layered |
| `SM_Island_OuterCliff_L` | 42,302 | yes | `COL_SM_Island_OuterCliff_L` (4,229 tris) | MAT_Limestone_Layered |
| `SM_Island_OuterCliff_R` | 42,066 | yes | `COL_SM_Island_OuterCliff_R` (4,206 tris) | MAT_Limestone_Layered |
| `SM_Island_OuterCliff_Rear_L` | 42,479 | yes | `COL_SM_Island_OuterCliff_Rear_L` (4,246 tris) | MAT_Limestone_Layered |
| `SM_Island_OuterCliff_Rear_R` | 37,204 | yes | `COL_SM_Island_OuterCliff_Rear_R` (3,719 tris) | MAT_Limestone_Layered |
| `SM_Island_OuterShelf` | 47,962 | yes | `COL_SM_Island_OuterShelf` (4,796 tris) | MAT_Sand_Seabed |
| `SM_Island_Plateau_L` | 34,170 | yes | `COL_SM_Island_Plateau_L` (7,516 tris) | MAT_Limestone_Layered |
| `SM_Island_Plateau_R` | 30,989 | yes | `COL_SM_Island_Plateau_R` (6,816 tris) | MAT_Limestone_Layered |
| `SM_Island_Plateau_Rear` | 2,689 | yes | `COL_SM_Island_Plateau_Rear` (590 tris) | MAT_Limestone_Layered |
| `SM_Island_RearRidge` | 10,385 | yes | `COL_SM_Island_RearRidge` (1,038 tris) | MAT_Limestone_Layered |

## 6. Collision

**A convex hull is the wrong collider for this island.** A hull around a cliff sector
would seal the cove and block the arch passage. So:

* Every rock, cliff, arch, beach and seabed sector ships a **`COL_<Sector>` simplified
  triangle mesh**. Assign it as the sector's **Complex Collision Mesh** and set the
  sector's collision complexity to *Use Complex Collision As Simple*. The import script
  does this automatically.
* `UCX_` convex hulls are used only where a hull genuinely is the right shape
  (the far-field seabed plate).

Collision total: **57,933 triangles**
against 671,736 render triangles.

This satisfies the traversal requirements: walkable beach and plateau, a passable arch
passage with no invisible wall across the entrance, solid cliff faces, and a lagoon
floor collider for shallow wading or swimming.

## 7. Material slots and channel conventions

Two slots are used: `MAT_Limestone_Layered` (all rock) and `MAT_Sand_Seabed`
(beach, lagoon floor, shelf, deep seabed).

**Do not rely on FBX material conversion** — the Blender surfaces are procedural node
graphs. Rebuild them in Unreal from `exports/textures/material_spec.json`, which carries
every numeric parameter (bed period, dip, warp, fracture scale, all albedos, roughness
ranges, water depth ramp, lighting key).

### Vertex colours — `MASKS`

| Channel | Meaning | Suggested use |
|---|---|---|
| **R** | geological / alternate rock bed blend | lerp between the pale bed and the darker recessed bed |
| **G** | moss & plant hold | blend in the moss albedo, raise roughness |
| **B** | wetness / waterline influence | darken albedo ×0.5, drop roughness 0.80 → 0.26 |
| **A** | sand & sediment accumulation | blend toward the sand albedo on flat low ledges |

### Projection

The rock meshes come from marching cubes and have **no meaningful surface UVs** — UV0 is
a Smart-UV unwrap intended for lightmaps and baking only. Drive the runtime material with
**world-aligned triplanar** projection. This is also why there is no UV stretching to fix.

### Baked maps

`exports/textures/T_Limestone_*.png` and `T_SandSeabed_*.png` (BaseColor, Roughness,
Normal) are 6.2-metre-scale **reference swatches, not tiling textures**.
Use them to match the look; generate tiling detail textures in Unreal or Substance.

## 8. Water

The Blender water is preview only (`10_WATER_PREVIEW`, `NOEXPORT_` prefix) and is **not
exported**. Rebuild it in Unreal with the Water plugin or a custom material:

* Sea level Z = 0.
* Colour by depth: shallow turquoise → lagoon blue → shelf → deep ocean, ramp stops in
  `material_spec.json` under `water.depth_ramp_m`.
* White surf band where depth < 5.5 m, broken up with noise.
* Hold the specular share to ~0.42; a physically correct grazing-angle reflection renders
  the sea pale and loses the references' saturation.

## 9. Foliage

Do **not** import the Blender instances as individual actors. The package supplies source
meshes and transforms; reconstruct the bulk with PCG or the Foliage system.

| Species | Instances | Transforms |
|---|---:|---|
| `broadleaf_a` | 582 | `exports/foliage/broadleaf_a.csv` |
| `broadleaf_b` | 833 | `exports/foliage/broadleaf_b.csv` |
| `driftwood` | 173 | `exports/foliage/driftwood.csv` |
| `fern` | 7,052 | `exports/foliage/fern.csv` |
| `groundcover` | 3,725 | `exports/foliage/groundcover.csv` |
| `moss` | 4,062 | `exports/foliage/moss.csv` |
| `palm_lean` | 31 | `exports/foliage/palm_lean.csv` |
| `palm_tall` | 69 | `exports/foliage/palm_tall.csv` |
| `shrub` | 4,386 | `exports/foliage/shrub.csv` |
| `small_tree` | 288 | `exports/foliage/small_tree.csv` |
| `vine` | 440 | `exports/foliage/vine.csv` |

Each CSV row is `x,y,z,yaw_deg,tilt_deg,tilt_dir_deg,scale` in **metres and degrees**,
world space. Multiply positions by 100 for Unreal.

* **Canopy** (`broadleaf_a`, `broadleaf_b`, `small_tree`) is placed on a plan grid over
  the plateau and is safe to regenerate procedurally with PCG using a slope + height mask.
* **Palms** (`palm_tall`, `palm_lean`) are the silhouette accents along the rim and behind
  the beach. These read individually against the sky in `REF_01`, so **keep their
  transforms exact** rather than re-scattering them.
* **Understory** (`shrub`, `fern`, `groundcover`, `moss`, `vine`, `driftwood`) is
  surface-sampled by slope, wetness and the moss mask; regenerate procedurally.
* Exclusion rules already baked into the data: nothing on the bare rear summit, nothing
  large on faces steeper than ~55°, nothing over the arch opening, nothing in the wash zone.

## 10. Validation cameras

Recreate these to compare against the references. Sensor width 36 mm; Blender Z-up
metres — convert to Unreal by scaling location ×100.

| Camera | Location (m) | Rotation XYZ (deg) | Lens | Resolution | Reference |
|---|---|---|---|---|---|
| `CAM_REF_01_EXTERIOR_WIDE` | (-4.5, -1028.2, 9.3) | (91.3, 0.0, -0.3) | 153.1 mm | 1448x1086 | REF_01_EXTERIOR_WIDE |
| `CAM_REF_02_ARCH_APPROACH` | (1.9, -109.1, 6.0) | (93.0, 0.0, -2.3) | 30.4 mm | 1672x941 | REF_02_ARCH_APPROACH |
| `CAM_REF_03_INTERIOR_UPWARD` | (23.8, 40.0, 2.9) | (115.2, 0.0, -2.1) | 21.7 mm | 640x1064 | REF_03_INTERIOR_UPWARD |
| `CAM_REF_04_LAGOON_TOPDOWN` | (2.0, 14.1, 112.0) | (9.0, 0.0, 2.0) | 28.0 mm | 1920x1038 | REF_04_LAGOON_TOPDOWN |
| `CAM_REF_05_CAVE_PASSAGE` | (14.9, -41.9, 3.0) | (96.6, 0.0, -0.6) | 34.6 mm | 1102x620 | REF_05_CAVE_PASSAGE |
| `CAM_REF_06_ISLAND_AERIAL` | (-17.5, -247.0, 202.0) | (51.4, 0.0, -3.0) | 41.0 mm | 1448x1086 | REF_06_ISLAND_AERIAL |

Rotation convention: `rot[0] = 90` is horizontal, above 90 tilts up, below 90 tilts down.

## 11. Validation checklist

1. Scale — the seaplane proxy spans 1150 uu; the player capsule is 180 uu.
2. Orientation — the arch opening faces −Y; the beach is on the +Y side of the lagoon.
3. Collision — walk the beach, swim/wade the lagoon, pass under the arch, fail to walk
   through any cliff, and find no gap to fall through at sector joins.
4. Arch clearance — 16.5 m clear height, 32.0 m clear span.
5. Nanite — on for the 19 flagged sectors, off for foliage.
6. Seams — sector cuts are index splits of one source mesh, so they share vertices exactly;
   any visible seam is a normal or lightmap issue, not a gap.
7. Waterline — sea plane at Z = 0; the beach dry-sand crest sits at
   4.6 m.

## 12. Known limitations

* **Unreal runtime validation has not been performed.** Unreal Engine is not available in
  this environment. Everything in this guide is derived from the Blender scene and the
  export data; the import script is written against the documented Unreal Python API but
  has not been executed. This is explicitly pending — see `NEXT_ACTION.md`.
* Baked textures are reference swatches, not tiling.
* The USD file is a hierarchy/scale cross-check; FBX is the delivery format.
* Sector meshes have open boundary edges by construction (they are cut pieces of one
  closed solid); 22,738 non-manifold edges are these shared cuts.
* 3 zero-area faces survive cleanup at working resolution; they are
  removed again if the mesh is rebuilt at `final` quality.
