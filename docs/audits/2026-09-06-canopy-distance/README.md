# Canopy distance — 2026-09-06

The distant plateau lost trees because the production canopy stopped drawing at 1,500 m.
A distance-only Unreal MCP change to 2,200 m restores that canopy in the exterior view and
persists in a fresh editor. This is a scoped rendering fix, not full vegetation acceptance.

- All 21 HISM groups and 18,367 instances retain their transforms, geometry, materials,
  collision and LOD settings. Start distance stays zero. Only the map changes; the other
  1,055 saved Content packages remain byte-identical.
- An unlimited-distance null restores the distant trees; restoring 1,500 m reproduces
  their disappearance. The bounded 2,200 m candidate and a fresh editor retain them.
  Fifteen native Game View images were inspected across the three pinned cameras.
- Native root positions plus the verified full-LOD bounds reach at most 1,824.126 m from
  those cameras. The distance guard fails the baseline and passes the saved candidate.
  This checks framing coverage, not moving LOD transitions, stereo or GPU cost.
- Saved/fresh map SHA-256: `a00e0d43464dfb65940249d97656856f4e727a04ea0cb403dc02b262b181e2c8`.
  Editors 17888 and 37948 exited after camera/Game View restoration. Two visual controls
  were used; no third control is needed for this resolved cause.

The preceding host audit measures median equivalent XY bound diameter 5.288 m, height
4.702 m and nearest-root spacing 4.088 m. These are bounds, not crown silhouette coverage.
All leaf roles currently use MI_Leaves_Mid. Host attempt 1 stopped on a duplicated object
path; its source is retained and corrected attempt 2 passes. Shape, colour variation and
ground integration remain the next composition work. Any changed tree footprint needs
fresh ground and route-clearance checks.

`scripts/game/canopy_distance.json` records the current distance layer after the frozen
historical placement policy; `game_tunables.json` points to it. This campaign operation is
not proof of a general clean-clone world rebuild. No runtime suite or package was rerun.
The retained package and native runtime receipts predate these Content changes. Full
journey, actual Sense controls, AAA visual approval and PSVR2 performance remain open.

[Manifest](manifest.json): 104 exact raw/source payloads, 190,441,875 bytes, including
native before/after observations, controls, failures, source snapshots and images.

Before:

![Exterior at 1500 m](control/baseline/exterior.png)

Saved and reopened:

![Exterior at 2200 m](control/fresh/exterior.png)
