from pathlib import Path
import json,sys,hashlib
H=Path(__file__).parent;R=H.parents[3];status=sys.argv[1]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
saved=read(H/'saved-manifest.json');source=read(H/'source-final.json')
assert not saved['root_source_pending'] and saved['root_source_recipe_verified']
p=R/'docs/goals/GAME-STATE.md';s=p.read_text(encoding='utf-8');a=s.index('**AAA216 ');b=s.index('**AAA215 DELIVERED',a)
body=f'''**AAA216 {status.upper()} — reconstructed home upper coast and planted rim.**
Previous delivered commit:eae0ac6292d9abd527592160f12fe4478a24ef64.
H216=artifacts/islands/island_02/home-rim-geology-v001 (D-backed).
The folded upper home rock is replaced by a continuous band down to an18m cut;
lower coast retained. The soil lip blends2085adjusted vertices into the nearby
ground. New strip118088faces; final upper338069/lower573061faces. Two meshes,
five LODs each, six render/query/physical bindings.93affected trees translated
onto nearby supported ground; count/crowns/rotation/scale/root data retained.
96static cliff contacts PASS, max0.004476cm error. No flight tests.
Final source {Path(source['source']).name} saved/reopened SHA
{source['sha256']}.
Parent17 mesh source SHA{source['parent_sha256']}.
Exact upper/coast-geometry17.npz arrays and export.py own the export recipe;
root-actual.json and author-root18.py own the native tree pose recipe.
Map saved/reopened SHA{saved['map_sha256']}.
Ten final native and three persisted views reviewed. Broader both-island views
retain composition. Thin angular crest facets/too-uniform upper bedding remain;
both-island beach/water joins are still angular. This is incremental acceptance.
Source12 native trial rejected for torn lip/unsupported trees and removed.
Sources01..16 studies retained locally; only chosen17/18 source/exports ship.
Blender15776/20820/14152 and Editors396/4200/17244 CLOSED. Editor17244 exited0;
MCP transport ended after saved-close receipt. Dispatcher restored byte-exact.
All94original assets and19unrelated files remain protected. No authoring owner.
'''
if status=='building':body+='''Build home-rim-geology-1 is running (exec22267); do not modify Content/Config.
Await final package.json PASS, then prepare-runtime.py, launch-runtime.ps1,
finish-delivery.py and inspect all six delivered scenery views. Update packaged
observations before record-packaged-review.py. Restore protected build logs;
select-delivery.py, audit-closure.py, scoped staging/commit close this increment.
Both launchers still select H215/home-rim-joins-1 until packaging passes.
'''
elif status=='reviewing':body+='''Build home-rim-geology-1 PASS with finalized archive integrity. Protected build
logs restored;19unrelated files exact. Runtime-aaa216-scenery-1 is capturing six
views (PID19724, exec62675). No flight inputs. Wait for result.json exit0, then
finish-delivery.py and personally inspect all six delivered images. Update
record-packaged-review.py observations to this pass before recording acceptance;
select-delivery.py, audit-closure.py and scoped commit finish this increment.
Both launchers still select H215/home-rim-joins-1 until the review finishes.
'''
else:
 delivery=read(H/'delivery.json');audit=read(H/'closure-audit.json');assert audit['result']=='SCOPED_DELIVERY_CLOSED'
 body+=f'''Build home-rim-geology-1 PASS, archive integrity finalized. Six actual packaged
scenery views inspected; runtime-aaa216-scenery-1 exited0. Both launchers select
{delivery['archive']}.
Package SHA{delivery['package_sha256']}.
Closure-audit PASS: source/map/assets/20protected files (includes dispatcher),
selectors and package agree; no native/build/runtime owners remain.
'''
body+='''NI-AAA ACTIVE/incomplete. No whole-goal/user/headset/performance approval.
Next: H216/NEXT-ART.md — both-island beach/water joins, then local crest facets
and more varied natural bedding. Do not repeat93tree fitting or H215normal repair.

'''
p.write_text(s[:a]+body+s[b:],encoding='utf-8')
p=R/'docs/goals/NEW-ISLAND-PROMPT.md';s=p.read_text(encoding='utf-8');a=s.index('H216 home-rim-geology-v001' if 'H216 home-rim-geology-v001' in s else 'H215 home-rim-joins-v001');b=s.index('Latest user direction NI-D15',a)
text=f'''H216 home-rim-geology-v001 is {status.upper()}. Read GAME-STATE for the current
build/launcher/owner state before any action. Source17 reconstructs the upper
home coast and softens its soil lip; source18 records93targeted tree translations.
Ten native final/three persisted views and96static contacts reviewed. Final source
HomeCoastEnvironment18.blend, parent HomeUpperLimestone17.blend, exact geometry17
arrays and root-actual.json reproduce the pass. Five LODs on each of two meshes;
six render/query/physical bindings changed. No flight tests.
H216/NEXT-ART.md owns the next art queue: both islands' angular beach/water joins,
then remaining local crest facets and more varied upper bedding. Whole NI-AAA is
not complete. Do not repeat the completed93tree placements or H215normal matching.

'''
p.write_text(s[:a]+text+s[b:],encoding='utf-8')
print('GAME-STATE and continuation prompt:',status)
