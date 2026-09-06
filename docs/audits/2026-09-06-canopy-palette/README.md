# Canopy palette — 2026-09-06

Unreal MCP now applies warmer olive and deeper green materials to the corresponding
source leaf roles. A matched restoration control removes the variation; the saved map
and a fresh editor retain it. This improves leaf colour separation but does not meet
the vegetation quality target.

- Two material instances duplicate the current MI_Leaves_Mid and change only three
  vector parameters each. Parent, all scalar/texture values and all 32 base-property
  fields match the source; all 16 override flags remain disabled. The existing Mid
  leaf and bark roles retain their original materials.
- 28 material slots change across the existing 21 canopy groups. All 18,367 tree
  transforms, meshes, collision and LOD settings remain unchanged, with native
  cull readbacks still 0/220000 cm. Whole-scene comparison allows only those material
  arrays; all 1,055 original Content files outside the map remain byte-identical.
- CREATE2, APPLY1, RESTORE1, reapply, SAVE1 and fresh AUDIT1 pass. Explicit material
  and map saves produce two new assets and map
  `f6daa6761ddc67e897869f8a08a45298db6a9fcddcd6839409c822c00218841e`.
  Fresh PID31712 agrees with PID39336 on every saved Content hash and the complete
  scene. Total Content packages: 1,058. Both editors close cleanly after restoring
  camera/Game View. No C++, Blueprint, input or physics change was made.

One visual palette candidate was tested, with restoration and fresh confirmation.
Fifteen native Game View images cover the three existing framings and a closer canopy
view. The warmer highlights and dark patches read most clearly close to the trees.
The same view exposes chunky leaf lobes, repetitive dark trunks and streaked ground
textures. Wide views still have sparse small crowns and excessive pale gaps. Water,
cliffs, aircraft and the broader scene remain below the reference target.

Before replacing meshes, distinguish source geometry/normals from LOD selection using
the pinned close view. Any subsequent scale/footprint edit requires fresh ground and
route-clearance checks. Palette changes alone cannot establish shape, moving/stereo
quality or native 90 Hz performance. No package or runtime suite was rerun; the retained
package and runtime receipts predate the current Content.

The first asset attempt stopped before save because the installed Unreal vector setter
returns false even after setting its value. Native readback and the installed
MaterialEditingLibrary.cpp:1573 confirm the unconditional false return. The one unsaved
duplicate was discarded with owned editor39396; all 1,056 original Content files were
unchanged. Attempt2 records every return and explicitly compares all six vector writes,
then verifies each complete material before saving. The failed source and receipt are
retained. The initial read-only inspection39780 also exited without saved changes.

`scripts/game/canopy_palette.json` owns this deterministic overlay; `game_tunables.json`
points to it after the historical frozen foliage placement policy. This fixed campaign
is not a general clean-clone world rebuild. No old acceptance receipt is restamped.

[Manifest](manifest.json): 129 exact raw/source payloads, 68,547,541 bytes, including
source versions, native reads, failure, complete baseline/saved worlds and images.

Restored original:

![Original leaf tones](control/restored/close.png)

Saved and reopened:

![Olive and deep leaf roles](control/fresh/close.png)
