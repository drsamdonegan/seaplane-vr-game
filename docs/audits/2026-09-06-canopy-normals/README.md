# Canopy normal shading — 2026-09-06

Closed crown lobes now shade more smoothly in the saved production level. This is a
limited visual improvement. The leaf cards, crown silhouettes, trunks and ground still
look coarse; the environment does **not** meet the user's AAA reference target.

The Unreal map is `L_IslandJourney_V1`, SHA256
`ff410933ff46e82279ddff1ed554f0033dd00a880684194b1fdbe0140ef64ceb`.
There are1079 saved Content packages. Only21 new `CanopyNormals_V1` mesh packages and the
map differ from the pre-import1058-package baseline. All other1057 original packages
retain their bytes. The existing18,367 instances, four LODs, palette,0/220000cm culls,
collision, transforms and other scene fields are preserved.

| Evidence | Result |
|---|---|
| Blender MCP author2, save/reopen | 84 meshes;2969 smoothed lobes/117226 polygons.80 lobes remain original. |
| Actual FBX readback | 84 exports; serialized normal directions exactly match export copies. Eight corrupt-input controls rejected. |
| Editor build and focused native test | Build373.33s/5actions PASS. `SeaplaneTools.FoliageCollectorScope` PASS,0warnings/errors. |
| Native imports and fresh asset audit | 21 meshes/all84LODs; MeshDescription and completed render-buffer geometry/normals and per-triangle material roles match serialized source. |
| Scene trial and restoration | One visual control. Only21 mesh references change; all instance data and other scene fields match. |
| Final fresh editor | Entire saved world, all1079 package hashes and completed HISM trees verified;14 native Game Views inspected across the control. |
| Complete game | AAA visuals, populated journey, current package, real Sense/headset and90Hz remain open. |

[Original close view](control/views/baseline-1/close.png) ·
[Saved/fresh close view](control/views/fresh-1/close.png) ·
[Saved/fresh island](control/views/fresh-1/exterior.png) ·
[Saved/fresh pier](control/views/fresh-1/pier.png)

The saved/fresh close view:

![Native Unreal Game View; remaining coarse cards and streaked ground are visible](control/views/fresh-1/close.png)

The original Blender source remains byte-identical. The authoring algorithm selects closed,
leaf-only connected lobes and limits smoothing to a60-degree face-normal cone. Author1
stopped before saving when five first-tree corners failed the0.002 component tolerance.
Native update, input feedback and sharp-flag probes did not resolve the conversion error.
Author2 preserves an entire disconnected lobe when any corner fails that same tolerance;
no threshold is widened. Cards, bark, unselected normals, smooth/edge flags and all
geometry/channels remain original. The saved derivative is `candidate/Canopy_Normals.blend`.

The native readback collector explicitly adds the21 `CanopyNormals_V1` identities while
retaining the original/runtime scopes. It gives the new role and raw files distinct names.
The tool-only scope test is separate from the unchanged27-test product inventory. No
physics, player-input or flight implementation changed in this checkpoint.

`manifest.json` binds913 raw/source payloads totalling298,051,551bytes. Failed authoring
and parser-dependency attempts are retained alongside successful results. Historical import
receipts bind the earlier builder source, retained under `control/import-source-1`; fresh
asset/scene receipts bind the current source. Original historical recipes/receipts were not
restamped. Replaying an author/import run against its existing destination is deliberately
refused. The saved overlay is declared by `scripts/game/canopy_normals.json`; a general
clean-clone rebuild remains unproved.

Next: make a visible improvement to leaf-card, branch and crown detail, with renewed
ground/route clearance if footprints change. Preserve the accepted normals, palette and
distance overlays. Do not spend another cycle repeating the passing normal/null test.
Water remains parked3/3 for this pass. The latest packaged build still predates these assets.
