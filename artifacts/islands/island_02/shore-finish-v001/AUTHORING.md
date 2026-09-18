# Shore finish: two sand faces and a continuous wet fringe

Parent: verified `c5640a4b`, BeachProfile02. NI-AAA remains active.

The pale triangular patch survived a constant normal and a uniform sand material.
Native screen traces identified the terrain surface near island-local (22,222.5,0.29)m.
The corresponding source faces 708149 and 708150 were assigned rock, surrounded by
sand. Their combined area is 0.061681 m². Blender MCP changed only these material
indices from 0 to 1 in `DriftwoodCove_ShoreFinish01.blend`.

All positions, topology, UVs and corner normals remain exact, as do the other 6,447
source objects. Save/reopen passed. The native import has all 2,985,174 triangles;
comparison against source and the previous native mesh confirms exact positions,
normals and UVs after moving those two triangles between material sections. The
existing BeachProfile02 bathymetry and contact/depth measurements still apply.
Six native patch rays returned identical hit positions; seven route sweeps were clear.

The retained material is **MI_ShoreFinish03**, parent **M_ShoreFinish03**, in
`/Game/SeaplaneVR/Islands/Island02/ShoreFinish_V1Trial`. It uses the same textures and
changes four wet-edge parameters (see `wet-config.json`). The fine/coarse sand
blend now transitions across vertex-normal Z .30–.55 instead of .55–.85. This removes
the scalloped dark band along the sloping beach in the camp and beach-detail views.
The observed graph delta is confined to that expression. Original cliff materials,
water materials/atlas, lighting, plants, camp, jetty and gameplay controls are preserved.

DiagnosticNormal/Flat and MI_ShoreFinish01/02 are retained study assets, never selected
in the delivered world. The cavity-isolation experiment did not resolve the band and
its parameter change is not retained. Original assets and map rollback remain intact.

Author through the official Blender MCP `source.py` functions; native changes use
the serial Unreal MCP `ART_ROCK_PATCH_SHORE_FINISH1_*` dispatcher. Helpers guard their
expected parent state. Do not rerun creation operations over existing assets or use
the old INSPECT/IMPORT path after promotion. OPEN_SAVED verifies the retained version.
Raw executed helpers and receipts are in the audit archive. The fresh-reopen receipt
has an inherited `mode: SAVE` field; its result, PID4508, save PID15116, map/assets,
full world and surface checks establish the actual reopen operation.

This pass resolves two beach artifacts and refines wet sand. It does not establish
final AAA appearance, a played flight/taxi/berth route, stereo quality or VR performance.
Continue distant arch/water reflections, foliage appearance/cost and close jetty detail
from GAME-STATE; do not restart the accepted cliffs or repeat the two-face investigation.
