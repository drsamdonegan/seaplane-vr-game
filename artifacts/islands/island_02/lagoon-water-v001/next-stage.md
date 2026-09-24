# Resume NI-AAA from LagoonWater01

Working map: /Game/SeaplaneVR/Islands/Island02/LagoonWater_V1Trial/L_Island02LagoonWater01.
Immediate rollback: Limestone_V1Trial/L_Island02Limestone01. Topology/source011 unchanged.
All589 bulky trees replaced, all822 plants preserved.233 inherited exposed roots remain.

The near arch vertical streak diagnosis is resolved: it was ShallowCaustics_V1's XY-only
sunlight projection. Do not repeat refraction/CVar fishing for that defect. New cloned
M_LagoonCaustics01 changes only local sampling coordinates; light properties and old
formula outside330m remain exact. Light binding is absent from generic world observation:
always verify it separately using caustic-study.py/light_state. Synchronize the refracted
slope if future lighting rotates the sun.

Next AAA-04: inspect the far sunlit submerged cliff foot at localY>110m, already visible
in the unlit/no-water control. The existing rock/sediment transition uses XY-only mineral
mapping without a slope mask. Preview a slope-aware/triplanar treatment on a versioned
copy, preserving the corrected sunlight, warm dry stone and seabed-to-wall transition.
Judge a close waterline view plus the full entrance/jetty, not only overhead. This is a
separate issue from the fixed near-arch caustic streaks. Do not edit the water shader to
conceal it. Then progress to AAA-06 beach/jetty/camp detail and AAA-07 light integration;
avoid spending repeated turns on tiny colour differences.

Latest controls: gates/mcp/aaa04-lagoon-water-native-1. No owners/listeners remain.
Route LAGOON_WATER1_OPEN opens exact Limestone01, then INSPECT and INSPECT_LIGHT establish
bindings; REOPEN opens this saved candidate. Inspect ownership fresh before launching.
No pending callback. Keep all native map-component references short-lived around LoadMap.
Public launchers still choose lagoon-ripples1-1; no current package/played arrival proof.
NI-AAA remains active. This is PROGRESS, not final visual/performance/headset acceptance.
