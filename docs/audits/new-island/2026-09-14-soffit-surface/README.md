# Arch underside — retained Surface V6

The existing compact island remains about 260.37 × 258.01 m, with its enclosed lagoon,
natural rock entrance and original aircraft/jetty dimensions. This pass replaces the
brown, soil-like arch underside with layered limestone and matching normal detail.
The full NI-AAA environment goal remains open.

## Actual Unreal comparisons

| Before | Retained |
|---|---|
| ![Original underside](underside-before.png) | ![Bedded limestone underside](underside-retained.png) |

![Retained entrance](entrance-retained.png)
![Compact island](compact-island.png)
![Fresh reopen, looking into the lagoon](lagoon-from-arch.png)

The current material reads as limestone in shade. The broad aerial composition is retained.
The water has conspicuous sharp shadow patches and an offshore shelf outline; most tree
canopies still look coarse. Those are larger remaining visual gaps than further small
arch material adjustments. Current frames do not establish AAA completion.

## Diagnosis and revisions

Reference 6 in `docs/reference/new-island-compact-arch-2026-09-13/` was reinspected.
The downward arch faces were already assigned the rock material: its section contains
72,236 triangles with average vertex normal Z below −0.55, while the ground section has
none. The inherited roof/ledge treatment uses `abs(N.z)`, applying its mottled brown
texture to downward surfaces as well as upward ledges.

- **V4 rejected:** changed downward colour only. The underside became lighter but kept
  its soil-like pattern. It was never saved to the map. The first rollback guard failed
  before mutation because the editor reported no dirty map after component overrides;
  the corrected guard allows a clean map or only the owned map to be dirty, pins the
  saved V24/SurfaceV3 bytes, and successfully reloaded that saved scene.
- **V5 trial:** added downward-only bedded limestone projection using the existing
  `CliffMaterialFinish_V4/T_Limestone_Base` and paired normal texture. Two smoothly
  blended crop phases break repetition; explicit unshifted gradients preserve mip choice.
  Actual underside pixels were inspected. No new texture source or geometry was created.
- **V6 retained:** preserves the old normal output exactly when the downward mask is
  zero and branches around the four added texture samples in that region. Derivatives
  are evaluated before the branch. This is a source-level optimization, not a measured
  GPU-cost result. Preview, explicit save and fresh native surface audit all passed.

V6 uses an 8 m local XY texture repeat with a downward blend from −N.z 0.25 to 0.8.
Normal detail is projected into world space and blended into the existing world-space
normal output. The 34 destination rock/ground bindings use versioned parent/instance
copies. Original Surface V3 and source texture package hashes remain exact. All represented
inherited graph nodes/settings and unrelated material outputs are checked against their
actual source; only declared appended nodes and base-colour/normal output links differ.
Both new material parents compiled without material compile errors and saved explicitly.

Native statistics report 1,911 / 2,093 pixel instructions and 9 / 12 samplers for the
limestone / rocky-ridge parents. These are static material statistics, not runtime timing.
The previous V5 reported 1,888 / 2,070 instructions; the branch adds instructions while
allowing unaffected pixels to skip the new samples. VR performance is still unverified.

## Saved state and checks

- Map: `/Game/SeaplaneVR/Maps/L_IslandJourney_V1`.
  SHA256 `10ba88f85d6ff5ba7ecb0ed9a5b26444250a6f237c2560659a45874833b3e3db`.
- Terrain remains Massing V24; Blender source SHA256
  `a75530eef6e82eec212253e3fa683d867c2db4ce57a3509230221df1b9fcac0a`.
- Canopy-v012 source SHA256
  `9b0038ebee6e724c3c073e642c89db810850354c89a5e6e4e715288f8e752305`.
  No terrain, plant, jetty, collision or water changes in this pass.
- `aaa03-soffit-v6-save-1` and fresh `aaa03-soffit-v6-fresh-audit-1` pass. The fresh
  editor verified all 34 material bindings, graph proofs, 18 source-matching terrain
  meshes, 105 cliff contacts (maximum error 0.00046644 cm), 19 depths, 7 clear route
  sweeps, 16 jetty contacts and 822 plant/root controls (maximum error 0.00556636 cm).
  Bounds/spatial checks pass; 529 home actor records and 1,697 protected packages remain
  unchanged, with 41 destination actors.
- `aaa03-soffit-v6-motion-1`: 41.5236886 s, 59 native PNGs, 2,640 camera samples.
  Frames 000/029/058 inspected. Restoration errors and dirty-package lists are empty;
  separate STATUS/CANCEL both report inactive. This is sparse monoscopic D3D11 SM5
  camera evidence, not piloted aircraft, smooth video, stereo or performance approval.
- No C++ or Blueprint changes. Existing CustomDepthWorldUnits D3D11 debug-shader errors
  and collision-export/CPU-access warnings remain. Fresh startup initially returned a
  connection error before the server was ready; discovery recovered. No wholly clean
  engine log, cooked CPU-access approval, or new playable package is claimed.

Unreal owners 24304 and 24976 received clean CLOSE and their host exits were verified.
The public launcher still uses the previous package. The next pass should inspect the
visible offshore water/shelf boundary using the retained Water V4/path history, then
address canopy quality; do not restart arch construction or repeat water colour tuning
to compensate for already diagnosed foliage shadows.

## Reproduction and rollback

Current recipe: `scripts/game/new_island_surfaces.json`, identical to versioned V6.
`new_island_soffit_surface.py` extends the actual inspected Surface V3 parents through
the existing serial Unreal `ART_SURFACE_*` operations. The inspection receipt and V6
graph proofs reside under `D:/SeaplaneVR-Authoring/new-island/art-native/aaa03-soffit-*`.
For a clean machine, restore those archived `art-native` directories to that root before
using the recipe; they are verification inputs, not optional stale screenshots.

`raw.zip` contains inspection, trial, preview/save/fresh-audit and motion receipts,
editor logs, executed trial helper snapshots and final helper/config sources. Its manifest
pins every payload; `archive-verification.json` records the ZIP verification and
`checkpoint-files.json` pins current source/native/helper bytes. Native V4/V5 are retained
as unassigned trial assets. Preserve them as history; do not reassign them as accepted art.

Prior commit `1d7b4f0a` is the complete V24/SurfaceV3 rollback, with map SHA256
`81664f16dce715cbf4e2841678beaad31a3ae332da46d47e726e9c4368919d8d`.
Use the paired map and surface recipe together. The trial `SOFFIT_ROLLBACK` operation
deliberately refuses the newly saved V6 map; it only restores the pinned original map.
