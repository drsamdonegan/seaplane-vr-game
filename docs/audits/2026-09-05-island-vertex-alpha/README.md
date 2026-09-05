# Accepted island alpha-channel audit

The current exported rock-sector vertex alpha represents **sediment/sand coverage**, not cavity ambient occlusion. Treating alpha as openness therefore darkens dry rock and every plateau vertex whose sediment mask is zero. This is a source-data diagnosis; no material or engine mutation was made here.

The pinned `Island_Sectors.fbx` SHA256 is `cd20520457352db41f1f3d1f3b01f1d215847510bf40073d1e4dd18395b9837e`. `alpha-audit.json` records every encoded color layer, ranges, quantiles and source hashes. The collector uses the installed Blender 5.2 binary FBX parser through host Python; it never loads `bpy` or changes the active scene. Run `python -B docs/audits/2026-09-05-island-vertex-alpha/collect.py` from this worktree.

## Measured FBX facts

- Current unsuffixed Arch, Plateau_L, Plateau_R, Plateau_Rear and RearRidge `MASKS` alpha values are all zero. The Arch has 33,587 encoded colors; the four plateau/ridge meshes together have 356,651.
- Current outer cliff alpha means range from 0.148 to 0.175. Most sectors range from 0 to 0.25. Current interior cliff means range from 0.153 to 0.392.
- Current Beach alpha ranges from 0.4882501 to 1.0, with mean 0.7571110.
- Current render sectors carry `MASKS`, not a separate `CAVITY` layer. A `CAVITY` layer survives on legacy `SM_Island_Macro.002`; its alpha is identically one. This does not establish imported Unreal channel selection.

These are encoded `Colors` values, not area-weighted pixel statistics. Their `ColorIndex` indirection is not used to weight the averages. Constant-zero and range findings remain decisive.

## Source evidence

Read-only source paths are in `C:/Users/User/Desktop/seaplane-vr-game` and bound by hash in the report:

- `scripts/lib/island_field.py:646` labels A as sediment/sand; lines 651–674 build that mask and return it as alpha. It is low on dry cliffs/plateaus and high on the strand and lagoon floor.
- `scripts/lib/island_field.py:676` defines `vertex_cavity`; its documented semantics at line 686 are one for open space and zero for a deep crevice.
- `scripts/03_macro_blockout.py:44` stores cavity in a separate four-channel array: R=cavity, G=bed-phase offset, B=sun visibility, A=one.
- `scripts/lib/blender_common.py:110` creates `MASKS`, while lines 126–127 create a distinct `CAVITY` attribute from the NPZ cavity array.
- `scripts/10_unreal_export.py:64` reads only `verts`, `faces`, and `colors`; lines 94–99 create a `MASKS` color attribute for the current sector objects.

## Bounded next action

Root owns the material change. Bypassing the current alpha-driven cavity contribution is a defensible diagnostic because it removes an incorrect semantic mapping; actual image improvement still needs fresh captures. A later source/export change can carry a documented AO channel and must update its material contract and import checks together. This audit does not authorize interpreting any other channel as AO by guesswork.
