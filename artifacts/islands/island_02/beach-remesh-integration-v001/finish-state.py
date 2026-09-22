from pathlib import Path
import json
H=Path(__file__).parent;R=H.parents[3]
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
saved=read(H/'production-manifest.json');assert saved['package_pending'] is False
assert read(H/'launcher-selection.json')['result']=='CURRENT_INTEGRATED_BUILD_SELECTED'
assert read(H/'owners-released.json')['result']=='GPU_OWNERS_AND_AUTHORING_LISTENERS_ABSENT'
assert read(H/'package-reverified.json')['result']=='CURRENT_ARCHIVE_SOURCE_COOK_REVERIFIED'
text='''**AAA129 — refined beach DELIVERED; flowing cliff light preserved. NI-AAA ACTIVE.**
Previous AAA128 PROGRESS, checkpoint3b8703ce. H129=beach-remesh-integration-v001;
immutable source H128=beach-remesh-v001 (dbe13ab8 / FBXbf13aafa).
3,028,866native triangles, exact corner positions/UV; packed normals<=0.3891deg,
colours<=1/255.200stone Z reseats exact; all other625world fields preserved.
Current BeachRemesh01 atlas changes8917geometry/8561encoded pixels; other raw exact.
One preexisting dry pixel incorrectly encoded12.505m depth now correctly zero;
actual surface change there0.474cm. Both TextureSample and TextureObject bindings match.
Six matched native views show smoother curved beach and broader sand bed with seated
stones. Retain working revision. Shallower water reads greener; palette review remains.
Native shore41frames/cliff40frames (~13s) captured; sampled frames inspected and GIFs
retained. Existing reflected cliff light flows above waterline; camera/settings restored.
Static editor berth4644sweeps clear,2positive controls hit. Sampled attitudes/heave and
conservative root boxes along two berth paths; not actual physical taxi/flight/boarding.
Fixed-shore editor ABAB600frames/phase GPU9.776375->9.890225ms (+1.1645%); not VR.
Saved/reloaded625world then fresh24552 verified9native packages and water graph.
Map5b02bed4f13ec22e45cdefd120e39b7acb6dc59967b04e1a928cdab78d9d5550;
BuiltData148e438f unchanged. Rollback JourneyBeforeBeachRemesh.umap.rollback=AAA122.
Both launchers NOW D:/SeaplaneVR-Builds/new-island-beach-remesh-2/archive/Windows;
previous camp-detail-1 archive intact. Full source/cook/archive reverified,652required
dependencies present. Run1 failed engine-root preflight before native build; retained.
Runtime-beach-remesh-review-1: four actual packaged views inspected, startup/player/
aircraft/ramp and24part rival pass.600frames per camera verified at1600x900D3D11/SM5.
GPU median/p95(ms): shore_close11.0229/11.1411,profile9.4188/9.5017,
float6.9959/7.0790,wall8.60055/8.7092. Close view near90Hz budget already in mono;
these are not headset/90Hz acceptance. User's earlier device checks stay recorded.
Owners12716/24552(editor),15648(game) closed; actual processes/listeners absent.
9newnative assets moved exactly to D-backed junctions to relieve full system disk.
Postbuild569pins,31external,19unrelated,all prior checkpoints throughAAA128 preserved;
two launcher-only changes then reverified. No C++/Blueprint changes in this art pass.
Scoped checkpoint receipt: gates/mcp/aaa129-beach-remesh-checkpoint/head-verified.json.

NEXT: H129/REVIEW.md and actual packaged views. Keep successful remeshed grade/source
and caustics. Fresh integrated reference comparison should address NI-AAA-WATER-
PALETTE129 (green shallows versus turquoise), NI-AAA-SHORE-JETTY129 (steep submerged
bank; preserve berth envelope), and NI-AAA-PERF-SHORE129 (close-shore cost). Prioritize
the largest visible gap across whole lagoon/arrival/close views before another edit.
Current accepted atlas is H129 depth-atlas.npz, not prior CoastColumn03 or rejected
bank atlases. Preserve both bindings. Do not repeat rejected lifts/vertex-only gates.
Final actual played arrival/berthing, stereo performance and user AAA review remain
open; no invented acceptance or old flight prerequisite loop. NI-AAA not complete.
'''
p=R/'docs/goals/GAME-STATE.md';s=p.read_text(encoding='utf-8');a=s.index('**AAA129 —');b=s.index('**AAA128 —',a);p.write_text(s[:a]+text+'\n'+s[b:],encoding='utf-8',newline='\n')
(R/'docs/goals/NEW-ISLAND-PROMPT.md').write_text('# Resume NI-AAA\nRead CLAUDE.md, NEW-ISLAND-AAA-GOAL.md and GAME-STATE first.\n\n'+text,encoding='utf-8',newline='\n')
for p in (R/'.gitattributes',R/'docs/goals/GAME-STATE.md',R/'docs/goals/NEW-ISLAND-PROMPT.md'):p.write_text(p.read_text(encoding='utf-8').rstrip()+'\n',encoding='utf-8',newline='\n')
print('Live state updated with delivered revision and honest remaining review items.')
