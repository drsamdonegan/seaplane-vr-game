"""Advance durable state only after the exact packaged art delivery is audited."""
from pathlib import Path
import json
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
audit=read(H/'closure-audit.json');assert audit['result']=='SCOPED_DELIVERY_CLOSED';saved=read(H/'saved-manifest.json');delivery=read(H/'delivery.json');runtime=read(R/'gates/journey-package/runtime-aaa211-scenery-1/result.json')
p=R/'docs/goals/GAME-STATE.md';s=p.read_text(encoding="utf-8");start=s.index('**AAA211 ACTIVE');end=s.index('**AAA210 DELIVERED',start)
block=f'''**AAA211 DELIVERED — continuous home entrance seabed.**
Previous turn PROGRESS:25a15b355bf964662da9c3c22af8e037a65fa393.
H211=artifacts/islands/island_02/home-seabed-v001 (D-backed).
Bright entrance triangles came from EntranceSeabed X scale .7 versus adjoining
shelf .525. A smooth submerged taper restores44shared edges/45points exactly.
1130vertices move horizontally at depths>=5.6598m. Heights, topology, UVs and inner
channel above BlenderY=-120m exact. OuterShelf/DeepSeabed already joined and untouched.
Source saved/reopened SHA{saved['source_blends']['HomeEntranceSeabed.blend']}.
Three render/query/physical meshes saved; render has4distance levels. Original
collision flags/profiles retained.384static rays PASS max0.003223cm (192paired reverse).
Map saved/reopened exact677actors except3mesh bindings; all water/material/plant
and compact scenery fields exact. No optical masking or atlas change.
Map SHA{saved['map_sha256']}.
Ten native captures and SIX actual packaged views inspected. Bright triangles gone;
the immediate post-reload grey aerial foliage is green in the warmed packaged view.
Build home-seabed-beauty-1 PASS native411.95s,exit0/full archive integrity finalized.
Runtime runtime-aaa211-scenery-1 PID{runtime['pid']} exited0.
Both launchers select {delivery['archive']}.
Package SHA{delivery['package_sha256']};
selector SHA{delivery['selectors'][0]['sha256']}.
Editors21852/23612, Blender25844, build23692 and game owners CLOSED.
Dispatcher restored, OWNER=None.19unrelated files and15original assets exact.
closure-audit PASS. NI-AAA ACTIVE/incomplete; no wholeAAA/user/headset/perf approval.
Next: H211/NEXT-ART.md. Broad angular underwater colour facets and home root skirts
remain. Regional depth diagnostic exposes the old omitted-entrance rectangle, but
min(scene,atlas) means attribution still needs native evidence. Preserve this exact
geometry join and accepted waves. No flight testing; do not repeat completed H211.

'''
p.write_text(s[:start]+block+s[end:],encoding="utf-8")
p=R/'docs/goals/NEW-ISLAND-PROMPT.md';s=p.read_text(encoding="utf-8");a=s.index('H210 water-naturalness-v001 is DELIVERED.');b=s.index('Latest user direction',a);s=s[:a]+'''H211 home-seabed-v001 is DELIVERED. The bright home entrance triangles are repaired
with an exact shared submerged edge. Ten native and six actual packaged views reviewed.
Both launchers select home-seabed-beauty-1; all owners closed; closure audit PASS.
Read H211/NEXT-ART.md and the top GAME-STATE block for the next visual refinement.

'''+s[b:]
s=s.replace('Pale home entrance seabed\ntriangles remain. Optical masking trials were rejected. H210/NEXT-ART.md owns the\nfresh OuterShelf/EntranceSeabed/DeepSeabed geometry repair and local depth update.','H211 fixes the pale home entrance\ntriangles with a tapered entrance mesh matching44shared shelf edges, three native\nrender/query/physical bindings, four render distance levels and384static contacts.\nAll water materials, surrounding beds and both island environments remain exact.\nH211/NEXT-ART.md owns the remaining underwater colour facets and home root skirts;\nits read-only depth comparison exposes the older atlas missing the entrance region.')
p.write_text(s,encoding="utf-8")
print('GAME-STATE and resume prompt updated to audited H211 delivery')
