# Shore sediment pattern — AAA29

Retained Pattern03 changes only the sand branch of ShoreFinish03 and BeachContactBlend01.
World-local warped multiscale noise blends existing fine-sand albedo and normals with gravel.
Weight is exactly one above -35cm and on steep faces; fades in on gentle submerged shelf,
then returns to gravel between7–10.5m depth. Original geographic coast mask remains exact.
Fine sand uses accepted brightness2.45 and tint(1.16,1.065,.89); both layers share existing
mineral attenuation(.38 exp(-depth/[280,850,1250]cm)). No new texture or geometry.
Original0/18/20 sand custom nodes (contact373/383/386) change; two nodes added per parent.
Prepared normalized full graphs prove original nodes/settings/outputs otherwise exact.
All instance parameters retained; cliff side of contact material remains unchanged.

Pattern01 revealed green legacy absorption and is rejected. Pattern02 was too dull/brown.
Both remain saved but unassigned. Pattern03 is a working improvement, not final AAA acceptance.
The horizontal shelf band, sparse stones, foliage card noise and arch water band remain open.

Use serial official Unreal MCP ART_ROCK_PATCH_SHORE_PATTERN1_* via native-pilot.py.
Never rerun prepare on existing assets; inspect prepared*.json and current state first.
SAVE backs up the previous map. LOAD_SAVED verifies new editor/world/packages/parameters.
Motion/performance callbacks are bounded and restore state; no other MCP operation while active.
ReefShelf01 Blender master and CrownLOD01 tree source remain exact. Water/Reflection09 unchanged;
no above-water asset changed, so no new offline reflection was needed. No C++ or Blueprint edit.
