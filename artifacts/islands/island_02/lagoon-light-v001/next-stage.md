# Resume NI-AAA: plant bases and ground transitions

User NI-D09 accepts cliffs. Preserve accepted cliff geometry/material and the existing
replacement canopy. Do not restart old bulky-tree replacement or cliff authoring.
Current map /Game/SeaplaneVR/Islands/Island02/LagoonLight_V1Trial/L_Island02LagoonLight01.
SHA c2a918c0c40603bc2bedf8a2c478528424493ea896a413173c34938ec4d198a9.
Rollback LagoonBeauty01; topology011 unchanged. Five new native packages, 571 actors.

1. Inspect process ownership and read root-handoff.json. It locates the existing 233 exposed
   bases by plant ID/prototype, using 338,601 actual samples, with exact source evidence hashes.
   Source topology011 retains all 822 plants. The full footprint diagnostic is
   cliff-cage-v068/footprint.py: a 3 cm local-height section sampled every 5 cm plus all lower
   vertices, against highest vertical terrain rays. Those rays can hit overhead ledges;
   tree 565’s 4.328574 m highest-ray change was not actual support movement. Inspect local
   support, mesh inside/outside and overhangs before changing bases.
2. Open current topology011 Blender source through Blender MCP (one GPU owner). Inspect
   the problematic root skirts/mesh sections and actual local terrain. Version the plant
   source and adapt the lower plant geometry to the existing terrain, preserving crowns
   and accepted cliffs. Do not repeat the old 128,928-candidate placement search, which
   seated only 19 of 233. Global tree sinking or adding bulky crowns would not meet the goal.
   Keep the repair reproducible and efficient for instancing/LOD; inspect representative
   flat, sloped and ledge plants before generalizing. No new base repair is approved yet.
3. Bring the versioned repair to Unreal, preserve current leaf/water/beach materials and
   verify source/native geometry, affected base contacts, collision and routes. Judge
   actual close roots plus waterline/aerial silhouette. Broader ground cover should support
   the repaired bases. Then finish grounded beach detail and supporting jetty/camp.
4. Integrate lighting, measure performance, package current scene and demonstrate arrival
   and taxi for user review. Public launchers still select lagoon-ripples1-1.

Water-light study is retained. Do not repeat shadow-isolation controls or another small
tint study before tree/base work. Direct sunlight shadows were already established in
historical arch controls and reconfirmed here; no seam correction is indicated. Retained
water reduces contrast without removing shadows. Beach lattice correction is verified in
refined/reopened canopy views. These are partial improvements, not final art acceptance.

Controls gates/mcp/aaa04-lagoon-light-native-1. No owner/listener or pending callback.
LAGOON_LIGHT1_OPEN opens LagoonBeauty01, then REOPEN loads this saved map; never rerun
PREPARE/APPLY for the saved study. Keep native component references out of map transitions.
Explicitly verify the M_LagoonCaustics01 sun binding and shadow properties; generic world
observation omits them. If sunlight rotates later, synchronize its saved refracted slope.
15 still images and 43 sparse camera frames retained; only 20/40 motion frames visually checked.
No C++/Blueprint, new package or played-arrival claim. NI-AAA remains active.
