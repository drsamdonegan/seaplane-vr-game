# Resume NI-AAA from LagoonShore01

Working map: /Game/SeaplaneVR/Islands/Island02/LagoonShore_V1Trial/L_Island02LagoonShore01.
Immediate rollback: LagoonWater_V1Trial/L_Island02LagoonWater01. Topology/source011 unchanged.
All589 bulky trees replaced, all822 plants preserved;233 exposed roots still need attention.

This bounded slope-mask study is retained. It reduces submerged sediment stretching but
does not finish shore blending: angular material boundaries, transitional stretch, wet
strip and hard shadows remain. Do not start another tiny water/tint loop as the next task.

## Next AAA-06: player-distance jetty, beach and small camp

1. Reinspect original photos1/3/6 and compact photos3/6. Open this exact saved map, inspect
   actual jetty component/material bindings and capture close wood/barrel/shore-link views.
   The source manifest and scripts/game/new_island_jetty.json have historical status text;
   derive placement from the current native world, not the old config's island anchor.
2. Version destination-only wood/barrel/rope/rubber materials after inspecting their graphs.
   Existing wood parent is Materials/DockWood_V1/M_DockWood_V1, with DeckGrainAlongX=1.
   Source jetty has metre-scale projected UVs, but dock_wood_profile.py defines a component-
   local dominant-axis projection at150cm and does not sample UV0. It pins the repo's CC0
   Poly Haven Wood Planks Grey4K inputs. Verify the live graph against this code before
   choosing mapping/texture changes; preserve the home parent. Reuse licensed repo
   textures where suitable. Add grain/weathering, paint wear/rust and fibre/rubber detail
   together as a coherent close-distance pass, rather than repeated global tint loops.
3. Existing Blender jetty-v001 has a26m x2.4m deck,24 drums, lashings and fenders, plus an
   11m shore link. Floating assembly53832 triangles, link612;6 material slots/1 respectively.
   Inspect before deciding whether source geometry needs refinement. If geometry changes,
   version the Blender source via MCP and verify the affected motion/collision/hinge contacts.
   Preserve the SeaplaneFloatingJetty assembly, contact endpoints and shared water response.
4. Add a restrained small canvas tent, limited supplies and grounded pebble/talus transitions
   at the back of the beach, leaving walking and aircraft/berth space clear. Author source
   through Blender MCP; use one GPU owner and serial Unreal calls. Judge whole composition
   as well as player-distance views, save/reopen, and record the new working map/rollback.
5. Then AAA-07 light integration and largest remaining reference gaps, followed by AAA-08
   measured cost, affected gameplay, current package and user review. Do not declare AAA
   from these stills; cliff forms, root contacts, lighting and playable delivery remain.

Keep the corrected M_LagoonCaustics01 sun binding. Generic world observation omits it;
verify with lagoon-water-v001/caustic-study.py light_state. Synchronize its fixed refracted
sun slope if later lighting rotates the sun. Warm dry stone, water and envelopes preserved.

Controls: gates/mcp/aaa04-lagoon-shore-native-1. No owners/listeners or pending callbacks.
LAGOON_SHORE1_OPEN opens prior LagoonWater01 and REOPEN opens this saved working map.
Never retain native map-component references across LoadMap. Public launchers remain
lagoon-ripples1-1; current new island has not been packaged or demonstrated in played arrival.
Classification PROGRESS; NI-AAA active. No final visual/performance/headset approval.
