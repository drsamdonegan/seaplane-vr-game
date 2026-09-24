# Shelf transition working revision

AAA-33 continues NI-AAA from commit `32ff79ab`. The user accepts the cliffs and requests
beautiful trees, beach and water. This revision addresses the conspicuous submerged shelf
stripe beside the beach. It does not establish final environment or gameplay acceptance.

## Diagnosis and decision

Inspect the diagnostic-review.json and visual-review.json receipts. The actual shared
sand/seabed section boundary does not coincide with the stripe; 68 shared edges have
matching normals. A transient geometric crease overlay does coincide. Unlit rendering
reduces prominence. A copied SlopeTest01 shader bypassing the sediment slope gate did
not resolve it. That control was restored and remains unreferenced.

Fresh Blender profiles show a shallow ridge followed by a roughly 40 cm depression near
local X35,Y218. `propose.py`, executed through official Blender MCP, applies three bounded
local linear height-fairing passes. Its smooth spatial/depth mask changes 239 vertices and
572 faces, at most -32.37/+34.02 cm, solely within submerged sand/seabed. Entire cliff,
ground, contact, dry/deep and protected route faces stay fixed. XY/topology remain exact.

`author.py` copies the terrain mesh and recomputes only 702 affected/adjacent beach normal
faces, preserving other custom normals, UVs and contact colors exactly. It checks all
172,512 vertices of 599 reef stones against both actual source surfaces and reanchors
71 stones vertically, preserving their original maximum exposure. Other 7,909 objects
are exact. The source still contains historical tree proxies; NEVER reimport those.
Runtime foliage remains the separate CrownLOD01 source and FoliageNormals01 materials.

## Reproducible assets

- Parent: ReefClusters01 `.blend`, SHA `5a7d46a7136320b0d5d1319ca182d4227b8ac17cfdaecc31db58a595dc091d75`.
- Saved/reopened source: `DriftwoodCove_ShelfFairing01.blend`, SHA `31411975b12797bfb8b3aa32ea05444a63795a31696a862db3e240a5d3bd0833`.
- `export.py`: FBX with preserved linear contact colors, every source corner in native-expectations.npz.
- `prepare-atlas.py`: rasterizes before/after overlapping triangles; replaces only 468 raw
  depth pixels in the inherited BeachProfile02 atlas, then its existing finite filter.
  392 encoded pixels change; no new dry pixels. Home depth/physics/waves are unaffected.
- Native assets: `/Game/SeaplaneVR/Islands/Island02/ShelfTransition_V1Trial`.
- Production terrain defaults, component overrides, build/collision settings remain exact.
  The copied water parent changes only its destination bathymetry texture; Reflection10
  and all other water graph nodes/parameters remain. Existing materials are preserved.

Use official Blender MCP and serial Unreal MCP; never overlap native calls or GPU owners.
`native-pilot.py` is reached through ART_ROCK_PATCH_SHELF_TRANSITION1 modes. Read current
GAME-STATE before any mutation. Preparatory scripts are one-shot, with retained receipts;
do not blindly rerun them. New source/asset output names are guarded against overwrite.

## Verification and limitations

All 2,985,174 imported triangles match saved source positions exactly, UV error zero,
maximum packed-normal error 0.390 degrees. All 4,891,157 render colors match the contact
mask within 8-bit red-channel packing; GBA exact. 36 paired protected collision controls
are exact; 100 changed shelf rays match source within 0.000821 cm. No added triangles,
actors, materials per component, draw groups or stones.

Native scope reconstructs the entire 593-actor world: only one terrain mesh, one dependent
water material and 71 reef heights differ. Instance transform decomposition causes at most
2.78e-16 rotation/scale roundoff; unchanged instances and every other observed field stay
exact. Restore by reloading the saved original map, rather than accumulating roundoff.

Before/after close and wide views and three sampled frames per native camera sequence
show a smoother central sediment transition. The whole sequence is NOT visually certified.
Faint variation outside the patch, angular stone silhouettes, gravel uniformity, foliage
twig/LOD continuity and the known arch water band remain open. No editor ABAB timing was
run; packaged mono timings do not establish headset or 90 Hz acceptance.

Failures retained: initial launcher/MCP attempts caught editor shutdown/startup races;
an inherited material override was accidentally made explicit during an earlier diagnostic
and exactly restored; an idempotent set_static_mesh returned false during collision cleanup
despite the correct mesh; predicate corrected and checks passed. Restoring reef transforms
exposed the documented tiny roundoff; saved-map reload proved exact restoration. The
engine's CustomDepthWorldUnits debug-view shader emitted a D3D11 compiler warning; no
candidate water material compile errors occurred. See raw receipts rather than inferring
all log warnings are this asset's errors.

Read saved-manifest.json, package-reverified.json, launcher-selection.json and the linked
2026-09-20-shelf-transition audit when present for final delivery state. NI-AAA remains active.
