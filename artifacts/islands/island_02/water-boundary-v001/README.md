# Island 02 beach/seabed continuity

This revision reuses the retained ShoreDetail_V1 material on the 18 adjoining seabed
slots. Together with the 17 existing sand slots, the island uses one continuous
world-space substrate shader. No shader, texture, mesh, plant, water or jetty asset changes.

`native-pilot.py` is routed through `ART_ROCK_PATCH_WATER_BOUNDARY_*` by the serial
Unreal MCP island tool. `INSPECT` establishes the exact retained map/world/package baseline.
Temporary diagnostic views restore every changed control and binding automatically.
`PREVIOUS_SAND` and `CONTINUOUS_SUBSTRATE` isolate the substrate material boundary.
`_AERIAL` and `_OVERHEAD` suffixes use the canonical art cameras.

`review.py` runs finite material cost and camera comparisons with exact restoration.
`capture-motion.py` uses serial official native viewport captures during the camera pass.
`summarize-cost.py` requires all eight 240-frame samples and excludes CSV metadata rows.
`retention.py` verifies the existing five ShoreDetail_V1 assets; SAVE explicitly saves,
reopens and verifies the 18-slot-only map change. AUDIT checks the persisted world and
all package bytes. The prior map is copied into the save receipt folder as rollback.

See `visual-review.json` for actual inspected comparisons, limitations and failed-run
recovery. The broader NI-AAA goal and packaged delivery remain incomplete.
