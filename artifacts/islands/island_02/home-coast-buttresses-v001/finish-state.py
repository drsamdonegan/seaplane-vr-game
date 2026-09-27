"""Record rejected coastal studies without promoting them into the game."""
from pathlib import Path
import json
H=Path(__file__).parent;R=H.parents[3]
assert json.loads((H/'closure-audit.json').read_text())['result']=='REJECTED_TRIALS_CLOSED'
block='''**AAA228 REJECTED — three outer-cliff studies; H227 remains current.**
H228 = artifacts/islands/island_02/home-coast-buttresses-v001 (D-backed).
Both prop revisions were visually rejected: detached pointed pillars, then hanging
ledge joins and extra rubble. Third study deformed the connected coast and upper
rock faces by up to 5.10 m while preserving 110,461 soil vertices, external boundaries,
the lower 1.5 m shoreline and all vegetation/dressing. Four actual native views
showed rounded bulges and the same overly regular horizontal bedding; rejected.
This is an art rejection, not a missing flight test. No H228 map or package saved.
Source01/02/03 saved/reopened. Final HomeCoastConnected03.blend SHA
36cd8b58ca34d99951fcfe9f064c2f2fa723cdc9582ab9bc3a7bc7fc5e31ee6d.
H227 restored exactly; two final restored views personally reviewed. The two new,
unassigned connected-cliff assets were removed through Unreal MCP. Three editors
8052/16184/19044 exited0; Blenders 2188/8144/13684 closed cleanly. Dispatcher restored.
Closure audit: 682 actors, 56 protected files exact, zero native processes or pending
calls. Map SHA c1460b3f2b81639b53740f5092cb1047b28e607fca4bbb52e92b45f28f25329d.
Both normal launchers remain home-wooded-relief-2; package SHA
98f503956f1f01f961d62d54ff5a10c8e47b79a70ceddaba66120355a2955f05.
Native/build ownership RELEASED; H228/native-slot-release.json owns handoff.
Obtain a fresh explicit release before another native launch. No flight tests.
Next: replace the larger cliff's overly regular bedding with irregular limestone
structure informed by the accepted smaller island. Work on one coherent section
first, then extend after close/wide visual acceptance. Do not repeat giant props,
preserved-lip radial bulges, or broad forest clearings. H228/NEXT.md owns the exact
continuation and geometry/source identities. Full both-island NI-AAA incomplete.'''
p=R/'docs/goals/GAME-STATE.md';s=p.read_text(encoding='utf-8');a=s.index('**AAA228 ACTIVE');b=s.index('**AAA227 DELIVERED',a);s=s[:a]+block+'\n\n'+s[b:];s=s.replace('Updated 2026-09-25. **NI-AAA priority:','Updated 2026-09-26. **NI-AAA priority:',1);p.write_text(s,encoding='utf-8')
nexttext='''# H228 closed — natural cliff structure is next

Read CLAUDE.md and the latest NI-D15 in NEW-ISLAND-AAA-GOAL.md. No flight tests.
Both islands remain the art goal; the smaller accepted island is the style benchmark.
This is a closed rejected study, not a delivered cliff upgrade. H227 remains playable.

'''+block+'''

## Resume without repeating this study

1. Inspect `closure-audit.json`, `native-slot-release.json`, the three visual-review
   records and the actual `restored03-*` and `connected03-*` pictures. Both prop
   trials and the connected radial deformation were rejected. Do not reapply them.
2. The next useful study must address the existing long, evenly repeated rock
   bands. Inspect the accepted smaller island's cliff source at the same physical
   scale and its original7/compact6 references. Compare geometry and material
   contributions in one representative home section before writing another warp.
3. Author a coherent 20–40 m section with unequal strata, broken ledges and angular
   fracture planes. Derive its fine limestone detail from existing measured
   source. Avoid a global periodic bedding function, inflated scallops or separate
   boulders stretched to the full cliff height. Blend the section through shared
   geometry, with actual ground/shore contacts, not overlapping cladding seams.
4. Acquire a fresh explicit native release from aircraft task
   01a0d68e-5c16-7840-b3b3-9a4a9859ffe1 before Blender/Unreal/package work. Offline
   source analysis can continue. Current acquisition record is historical/closed.
5. Review the same `buttress_close`, `buttress_coast`, `buttress_south` and
   `wooded_coast` cameras. Scale up only after a clear improvement in the pixels.
   If accepted, verify source/native geometry, seam/soil support and affected
   static contacts; retain the existing distance levels; save/reopen and package
   scenery views. No pilot changes, flight tests or repeated route campaigns.
6. Next art priority after rock structure: natural exposed soil/understory
   transitions on H227's wooded rise, followed by a fresh both-island visual review.

## Accepted source and delivery identities

- H227 HomeWoodedRelief03.blend is the source authority, SHA
  f1eccd014e12b76bce3b4b47240f9405b5680adaf0c75688e597f7958244d2ea.
- Upper ground: H227/geometry02.npz, SHA
  c443d6ad179f0756de0f0ae74999b172b1b46145183a75fe5aff111b0df4b7c4.
  Blender object SM_HomeWoodedRelief02; 171,787 vertices / 338,069 triangles. Soil material
  index 0, rock 1. Current native asset HomeWoodedRelief_V1/SM_HomeWoodedRelief02.
- Coast: home-rim-geology-v001/coast-geometry17.npz, SHA
  e6489cc43df00b4cd7a13221bc8cd1ee85136a31ca18ebf2a70b794ecac3a480.
  Blender object HomeRimJoin_Coast_02; 289,066 vertices / 573,061 triangles. Current native
  asset HomeUpperRim_V1/Clean_coast17. Lower/upper join is 18 m. Source vertices are
  Blender world metres; reflect Y for UE world. Do NOT apply actor transform twice.
- Six ground bindings/transforms are in connected-bindings.json. Current scene
  world-baseline.json.gz is the exact H227 682-actor observation. All soil, vegetation,
  root custom data, crest, aircraft/audio/combat and smaller island remain unchanged.
- Accepted package D:/SeaplaneVR-Builds/home-wooded-relief-2/archive/Windows.
  Both NORMAL launchers still select it. Separate repair launcher files preserved.
- Connected study source retained for diagnosis only. Its two native trial assets
  have been removed. No H228 native asset, map, package or launcher change remains.
'''
(H/'NEXT.md').write_text(nexttext,encoding='utf-8')
prompt='''# Resume NI-AAA — both-island environment art

Read CLAUDE.md, NEW-ISLAND-AAA-GOAL.md and the top NEW-ISLAND block in GAME-STATE.
NI-D15: no flight tests. Beautiful natural environments on BOTH islands are the goal.

H228 home-coast-buttresses-v001 is CLOSED/REJECTED. Read its NEXT.md, three visual
review records and closure-audit.json. Two added-rock trials and one connected
radial study failed visual review. Exact H227 restored; native trials removed;
all native apps closed, dispatcher restored, 56 protected files exact. No H228
map/package/launcher change. Native ownership RELEASED to aircraft task; require
a fresh explicit release before the next native batch. Preserve the shared index.

The next cliff method must replace the larger island's overly regular horizontal
bedding with irregular measured limestone and authored angular fracture planes,
using the smaller island as the style source. Prove one coherent 20–40 m section in
close and wide native views before extending. Do not repeat tall stretched props,
isolated ledge joins, preserved-lip radial bulges or broad canopy clearings.

H227 home-wooded-relief-v001 remains the accepted delivered baseline. Its lower
asymmetric wooded rise, 567 fitted trees/plants, 3 fitted glade rocks and H225 eastern
crest are intact. Both normal launchers select home-wooded-relief-2. Separate
repair launchers and foreign aircraft/audio/combat work remain unchanged.

Full NI-AAA is incomplete. After cliff structure, improve exposed earth/understory
transitions and review both islands. The smaller accepted lagoon, cliffs, arch,
clear water, beach and short rickety barrel jetty remain the visual benchmark.
Review actual scenery and deliver saved improvements. No flight or pilot work.
'''
(R/'docs/goals/NEW-ISLAND-PROMPT.md').write_text(prompt,encoding='utf-8')
print('H228 rejected studies and exact continuation recorded; H227 delivery preserved.')
