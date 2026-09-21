# Giant exterior limestone boulders — NI-D11 / AAA85

The user requested giant rocks scattered in the water around the new island's outer
cliff circumference. Fifteen rocks now use the existing closed, scanned
SM_ShoreBoulder_01 mesh (four LODs) and accepted LagoonShore01 limestone material.
Original Blender provenance remains artifacts/environment/shore-rocks-v1/manifest.json:
boulder_01 source SHA d5a9622dc25b51ceeba8ba63a065bcfaa67d2a63e63d7d3345547f412258333d.
No new external asset or generated mesh was introduced. Layout.json plus native-pilot.py
reproduce the placements through serial Unreal MCP, after inspecting actual terrain.

Dimensions vary15-29m across and5-12m above sea level. Deterministic rotations,
nonuniform proportions and setbacks vary the silhouettes.15radial wall surveys and
45seabed samples locate exterior cliff feet; five additional support samples per rock
set a buried base. Rocks exclude the arch approach by conservative XY radius.
All607previous actors are unchanged; the saved world has622actors.45paired complex
collision rays at entrance/lagoon/jetty remain exact and15rock surface controls hit.
These are collision checks, not a played arrival or complete volume sweep.

First placement attempts stopped before spawning because one support ray started
inside a cliff and hit its deep underside. Moving support-ray origins above the
cliffs fixes that diagnosis without relaxing depth limits. Attempts1/2 retained;
attempt3 placed the rocks successfully. OPEN1 found the prior trial's restored but
dirty map; exact AAA83 reload resolved it before OPEN2. No uncertain operation restarted.

Four native views and a fresh-editor coast view were inspected. Rocks look like
irregular fallen limestone and read above/below the water. Entrance stays clear;
existing shelf seams remain visible and are not claimed solved. Editors19376 and23788
saved/reopened/verified the complete world, then closed. Production map
SHA7cb9e738b2e6dba5f25dd563dc371babdd687ef566937e43f6d393e9708c699e.
BuiltData148e438f unchanged; AAA83 map retained in JourneyBeforeCoastalBoulders.umap.rollback.

Current delivery status is in GAME-STATE and the package/runtime receipts. Preserve
the18.5m/82board rickety jetty, home island, controls and accepted dry cliffs.
Full NI-AAA remains active; final environment acceptance is not claimed.
