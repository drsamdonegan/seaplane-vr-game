# Separate island blockout checkpoint

The destination exists in the production map and survives a fresh editor reopen.
This is a route blockout, not completed reference art or a proved flight.

- Source: `artifacts/islands/island_02/v001/DriftwoodCove_Blockout.blend`;
  SHA256 `7ed64d5d0fa41a2098171c94d955d3f05226b0c16c93045a304dcc93b54415f3`.
- Config: `scripts/game/new_island.json`, revision1, deterministic seed213.
- Native: `/Game/SeaplaneVR/Islands/Island02/Blockout_V1`; 17 actors tagged `island_02`,
  9280 triangles. All native render coordinates match authored source exactly.
- Placement: [150000,200000,0] cm, yaw -36.86989764584402 degrees; provisional 2.5 km
  from world origin, entrance toward home. Flight time remains unmeasured.
- Map: `/Game/SeaplaneVR/Maps/L_IslandJourney_V1`;
  saved/fresh SHA256 `eeeba63de8827ef37e4c129e340b79d0a1af1bb89b390bbb8014549e44e9d34a`.
- Protection: 529 existing home actor records and 1697 non-map packages unchanged.
  The map adds only the 17 tagged actors. Original map retained on D: as rollback.
- Native collision: 16 source-derived positive cliff contacts (maximum position error
  0.00112 cm), 23 depth samples (minimum hit depth 14.1279 m; eight open-sea samples
  have no hit within 60 m), 100 m wide landing sweep and three 16 m wide taxi sweeps clear.
- Editor6508 explicit save; editor11052 fresh audit. All three Blender previews and
  all three actual Unreal cameras inspected. Geometry is deliberately simple: regular
  walls and cut headlands still need natural limestone forms, materials and foliage.

Pilot import1 imported geometry but validation failed because Unreal's embedded Python
does not include numpy. Pilot2 reused the saved mesh with host-generated expectations;
full17 import/readback then passed. The failed receipt is retained in the evidence archive.
No flight model, Blueprint, home material, physics or input setting was changed.
The editor launcher adds an explicit `-Flat` option for ordinary desktop PIE review.

`native-evidence.zip` contains baseline, import, placement, collision, save/fresh receipts
and actual screenshots. Source previews/manifest are versioned beside the Blender file.
Live raw evidence remains `D:/SeaplaneVR-Authoring/new-island/`. Source/native validation
scripts are under `scripts/game/new_island*`, `author_new_island.py` and
`prepare_new_island_expectations.py`; scene mutations were executed through Blender/Unreal MCP.

Next: actual home boarding/departure, water landing and taxi; barrel jetty; measured
45–75 second flight placement; reference art, performance and current package. Read the
top NEW-ISLAND block in GAME-STATE for volatile ownership and the next executable action.
