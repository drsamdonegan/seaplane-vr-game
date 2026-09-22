from pathlib import Path
import json
H=Path(__file__).parent;R=H.parents[3]
block='''**AAA149 - connected bedrock prototype REJECTED; NI-AAA ACTIVE.**
H149=artifacts/islands/island_02/bedrock-surface-v001; parentc6ea7342.
PROGRESS: current-source survey, matched connected crop, neutral source pair and
four native water-on views tested a distinct continuous bedrock mechanism.
Clean pair30673vertices/60552triangles,7100moved, max.550001mrelief; highestchanged
-5.666m. PairedXY/triangles/boundaries/protectedroute/turnfaces exact; zero
nonmanifold edges. Native oriented triangles/semantic sections match at.01cm.
REJECT: angular terraced lips, pinched facets and broad dark footprint visible
through water. No full-source/atlas/cook/promotion; read REVIEW.md and limits.
Failed orientation/cleanup attempts retained. Initial host preservation script
expected2packages but importer also saved6materials; corrected to8 and passed.
No UV/normal/collision/selfintersection acceptance. Source02c65ab3e0 retained;
two meshes and six importer materials saved unassigned in BedrockSurface_V1Trial.
Complete625world restored/reloaded; owners26224/6228closed, ports9876/8000free.
Currentmapcae475a6/sourcebbca346d/BuiltData/24packages/19unrelated/31external/
2selectors exact. Playable remains shore-release-2; cliff caustics retained.
NEXT defer this bedrock mechanism. Compare retainedAAA145wide lagoon/beach views
with compactreference6 to prioritize remaining composition work before authoring.
Do not repeat rejected scatter/terraces, hide them with water opacity, or reset
AAA46/47/147 failure history. No unchanged capture/timing campaign.
WholeNI-AAA, finaluserreview, playedarrival/berth andstereo exits remain open.
'''
p=R/'docs/goals/GAME-STATE.md';text=p.read_text(encoding='utf-8');a=text.index('**AAA149 -');z=text.index('**AAA148 -',a);p.write_text(text[:a]+block+'\n'+text[z:],encoding='utf-8')
(R/'docs/goals/NEW-ISLAND-PROMPT.md').write_text('# Resume NI-AAA\nRead CLAUDE.md, goal and GAME-STATE.\n\n'+block,encoding='utf-8')
p=R/'.gitattributes';t=p.read_text();prefix='artifacts/islands/island_02/bedrock-surface-v001/'
assert prefix not in t
t+='\n'+prefix+'** -text whitespace=cr-at-eol\n'
for ext in ('png','npz','npy','blend','fbx','bin'):t+=prefix+'*.'+ext+' filter=lfs diff=lfs merge=lfs -text\n'
t+=prefix+'*.log -text -whitespace\n';p.write_text(t)
(H/'host-failures.json').write_text(json.dumps({'plot':'ModuleNotFoundError: matplotlib; numerical pair proof exists, no plot produced','finish_first_attempt':'Expected two packages, found eight including six importer materials; asset inventory inspected and corrected; subsequent preservation passed'},indent=2)+'\n')
