# CHANGELOG.md

Append-only record of every meaningful change.

- **2026-08-23 18:48:55** [ENV_LOCK] Environment locked: Blender 5.2.0 LTS, headless Cycles+Metal GPU, numpy/scipy/skimage in both host and Blender python.
- **2026-08-23 18:48:55** [REFERENCE_ANALYSIS] Classified and copied the six references; wrote REFERENCE_ANALYSIS.md, landmarks.json and per-view segmentation masks.
- **2026-08-23 18:48:55** [MACRO] Built the SDF island field (outer coastline + cliff-top height + overhanging interior void + arch bridge + strata/meso/micro detail) and marching-cubes mesher.
- **2026-08-23 18:48:55** [CAMERA_SCALE] Built the silhouette-IoU solver (Workbench, ~80 renders/s) and solved camera poses; added waterline clipping so submerged rock cannot inflate the metric.
- **2026-08-23 18:48:55** [MATERIALS] Extracted the reference colour key by cluster sampling; wrote ART_DIRECTION.md.
- **2026-08-23 21:21:40** [GEOLOGY] Rebuilt the strata as irregular bedding (per-bed thickness jitter, plan warp, vertical fluting) after the first version produced a wedding-cake ziggurat.
- **2026-08-23 21:21:40** [ARCH] Found and fixed a field bug: the arch solid had no lateral limit, so the rock bridge extended as a wall across the whole grid and read as a flat-topped mesa.
- **2026-08-23 21:21:40** [BEACH] Rewrote the beach as a band measured inward from the lagoon rim; the previous radial form filled the whole basin with a smooth sand dome.
- **2026-08-23 21:21:40** [WATER] Replaced the transmissive water with a depth-graded stylised surface on a polar grid reaching 7 km, with a surf band. The physical version rendered near-black and the small grid left distant cameras standing outside the water.
- **2026-08-23 21:21:40** [CAMERAS] Solved REF_01 analytically from three landmarks: it is a ~154 mm long-lens shot at ~1 km, not the wide angle first assumed. IoU 0.03 -> 0.85.
- **2026-08-23 21:21:40** [CAMERAS] Fixed a pitch-sign error: in Blender rot[0]<90 looks DOWN, not up.
- **2026-08-23 21:21:40** [EXPORT] Fixed marching-cubes winding (verified by signed volume) - normals were inward.
- **2026-08-23 21:21:40** [VEGETATION] Fixed geometry-nodes instancing: cached node groups held pointers to source objects that are recreated each run, so every instance rendered empty.
- **2026-08-23 21:21:40** [VEGETATION] Canopy moved to plan-grid placement projected onto the height field; mesh-surface sampling is dominated by crinkly cliff area and starved the plateau.
- **2026-08-23 21:21:40** [VEGETATION] Species scattered as independent layers instead of one categorical draw, which let the numerous understory out-compete the canopy for points.
- **2026-08-23 21:21:40** [MATERIALS] Colour key pinned to explicit art-directed albedos after palette-derived values drifted grey under ambient; sun/sky rebalanced 6.6/1.15.
- **2026-08-23 21:21:40** [EXPORT] Exported 22 Unreal sectors with COL_ complex-collision meshes (a convex hull would seal the cove), FBX + USD, material spec and foliage transforms.
- **2026-08-23 21:22:25** [MATCHING] Plan-only shape solve DISCARDED: it raised REF_01 0.85->0.90 and REF_06 0.75->0.81 but dropped REF_04 0.60->0.40 and REF_03 0.69->0.53. Net regression on two views, so the pre-solve parameters were kept (references/analysis/solved_plan.json retained for the record).
- **2026-08-23 21:46:54** [QUALITY] Made the quality checks definitive: island winding is now verified by the signed volume of the closed source solid (+1,742,631 m3, outward) rather than a per-sector heuristic that flags correctly-wound concave shells; the floating-sector probe now tests for support underneath instead of absolute height.
- **2026-08-23 21:46:54** [MATCHING] Final scores: silhouette IoU REF_01 0.848, REF_02 0.897, REF_04 0.656, REF_06 0.750. Colour agreement within 0.02 luminance on REF_01/03/04/06. Exterior/aerial IoU is below the 0.90 target - recorded as defect D010.


## Iterations 37-79 - cliff rebuild and the real seaplane (2026-08-24)

User priority changed to REF_03 / REF_04 / REF_06, cliff faces above all, plus
"add the supplied red seaplane".

**Seaplane.** `scripts/18_seaplane_asset.py` converts the supplied 1.5 M triangle
Savoia S.21 GLB into `assets/Seaplane_S21.blend`: joined, decimated to 260 k,
origin at the float keels, nose along -Y, scaled to an 11.5 m wingspan, textures
unpacked to `textures/seaplane/`. `blender_common._seaplane()` appends it and
falls back to the old block proxy if the asset is missing.

**Three bugs that were invalidating the colour work.**
* `07_materials.py` built the leaf, bark, sand and debris materials but only
  assigned two of them. Blender does not write zero-user datablocks, so the rest
  were dropped on save and `08_vegetation.py` fell back to a flat clay green for
  the entire canopy. Fixed with `use_fake_user`.
* `setup_render()` overrode `view_transform`, `look` and `exposure` on every
  render, so the grade `12_lighting.py` wrote into the .blend was never used.
* `_bed_lines()` compared shader nodes with `is`; bpy hands out a new wrapper on
  each attribute access, so the rewire silently did nothing.

**Geology.** Bedding is now two-scale and, crucially, low-relief: 0.34 m of
displacement on a 2.2 m bed instead of 1.4 m, because relief comparable to bed
thickness turns the face into a 37 degree staircase that no camera distance reads
as a cliff. The lamination is carried by colour instead - a per-bed tone hashed
off `floor((z + phase)/period)` in the shader, phase-locked to the geometry
through a bed-offset baked into `CAVITY.G`. Ambient occlusion is baked
analytically from the field (`vertex_cavity`) rather than sampled by a Cycles AO
node, which rendered identically at roughly 25x the cost.

**Cove.** The lagoon was 105 m across, so from anywhere inside it the wall stood
45 m away and read flat. Reduced to 76 m, with a rear alcove for the beach and
two rock buttresses projecting into the water. REF_03 is framed between those
buttresses; a smooth elliptical basin cannot produce that framing at all.

**Colour**, all measured off the reference masks rather than guessed: canopy was
1.8x too bright in linear, limestone was far too orange (1.00:0.80:0.44 against a
measured 1.00:1.15:0.92), and the lagoon rendered pale cyan because the water
shader gave 42 % of itself to a sky reflection at grazing incidence.
