"""Close this delivered art increment without closing the wider AAA goal."""
from pathlib import Path
import json
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
audit=read(H/'closure-audit.json');assert audit['result']=='SCOPED_DELIVERY_CLOSED'
delivery=read(H/'delivery.json');saved=read(H/'saved-manifest.json');review=read(H/'visual-review.json')
runtime=read(R/'gates/journey-package/runtime-aaa204-scenery-1/result.json');cook=read(H/'cook-verification.json')
assert not review['packaged_review_pending']
note=f'''**AAA204 DELIVERED — home woodland visible offshore.**
Previous turn PROGRESS:cc43a49e24796bd3caf78b54f9da5699c1495437.
H204=artifacts/islands/island_02/home-canopy-distance-v001 (D-backed).
The original3770home trees/18groups disappeared beyond their2.2km end cull.
Authored18six-view crown atlases from current native LOD1 geometry and leaf textures.
Each2048x1024atlas supplies a12triangle far crown. Saved/reopened18Blender sources;
explicitcm FBX exports retain216total triangles. Production clone meshes preserve
exact original LOD0/1 render buffers, original4material slots and bounds/collision.
New LOD2 has12triangles instead of8116, screens1/.3/.008/0, fade7.5–8km.
Only18home mesh/cull bindings changed; exact677actors, all instance poses retained.
All18original asset files match committed bytes; compact island assets unchanged.
Initial far material failed pixel-stage PreSkinnedPosition compilation. Corrected
through VertexInterpolator VS/PS; all18new materials now compile without errors.
No global culling/render variables changed. Offshore before/after views show wooded
green skyline; near/middle and reopened glade keep detailed foliage.72new native
assets explicitly saved; map reopened exact and two persisted views reviewed.
Map SHA {saved['map_sha256']}.
Blender19768 and Unreal9240 closed; editor waiter95895 completed exit0.
Build home-canopy-distance-1 PASS, native exit0 and full integrity finalization.
{cook['direct_assets']} direct/explicit scenery assets cooked; six packaged views actually reviewed.
Runtime PID{runtime['pid']} exited0. Both launchers select {delivery['archive']}.
Package SHA {delivery['package_sha256']};
selector SHA {delivery['selectors'][0]['sha256']}.
All native/build/game owners CLOSED. Temporary dispatcher restored; OWNER=None.
All19 unrelated files exact. See closure-audit.json, visual-review.json and REVIEW.md.
No flight tests or frame-rate/wholeAAA approval claimed. NI-AAA ACTIVE/incomplete.
NEXT ART: natural home planting/shore transitions, using the compact island's
accepted plant/rock palette and fresh aerial/shore views. Preserve current woodland
composition and far representation. Smooth vertical cliff joins and inherited upper
forms remain; refresh captured home water reflections after remaining scene changes.
Do not repeat this completed canopy source/import/package work or resume pilot tests.

'''
p=R/'docs/goals/GAME-STATE.md';text=p.read_text(encoding='utf-8');a=text.index('**AAA204 LIVE');b=text.index('**AAA203 DELIVERED',a)
p.write_text(text[:a]+note+text[b:],encoding='utf-8');(H/'checkpoint.txt').write_text(note.rstrip()+'\n',encoding='utf-8')
p=R/'docs/goals/NEW-ISLAND-PROMPT.md';text=p.read_text(encoding='utf-8');a=text.index('Next art: a useful distant home woodland silhouette');b=text.index('GAME-STATE owns current ownership',a)
text=text[:a]+'''H204 home-canopy-distance-v001 delivers a source-derived far crown level for all18
home tree variants and existing3770placements. Exact close/middle geometry retained;
offshore woodland now remains visible. Six packaged scenery views reviewed and both
launchers select home-canopy-distance-1. See H204/REVIEW.md and closure-audit.json.
Next art: natural home planting and shoreline transitions using the compact island
palette, then remaining smooth cliff joins and inherited upper forms. Preserve the
current woodland composition and its new far representation. Refresh captured home
water reflections after remaining scene changes. Judge foliage after texture warmup.
'''+text[b:];p.write_text(text,encoding='utf-8')
p=H/'REVIEW.md';text=p.read_text(encoding='utf-8').replace('Packaged scenery review and launcher selection are pending.','Six actual packaged scenery views were reviewed, the package passed integrity checks, and both launchers select home-canopy-distance-1. All native owners are closed and unrelated work is preserved.')
text+='\nPackaged findings:\n\n'+'\n'.join('- '+s for s in review['packaged_findings'])+'\n';p.write_text(text,encoding='utf-8')
print('Delivered H204 checkpoint and resume prompt updated.')
