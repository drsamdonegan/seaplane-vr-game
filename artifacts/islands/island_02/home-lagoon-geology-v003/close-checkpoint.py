"""Persist the completed art increment after actual packaged review and closure."""
from pathlib import Path
import json
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
audit=read(H/'closure-audit.json');assert audit['result']=='SCOPED_DELIVERY_CLOSED'
delivery=read(H/'delivery.json');saved=read(H/'saved-manifest.json')
review=read(H/'visual-review.json');assert not review['packaged_review_pending']
runtime=read(R/'gates/journey-package/runtime-aaa203-scenery-1/result.json')
cook=read(H/'cook-verification.json')
state_path=R/'docs/goals/GAME-STATE.md';state=state_path.read_text(encoding='utf-8')
a=state.index('**AAA203 LIVE');b=state.index('**AAA202 DELIVERED',a)
old=state[a:b];head=old[:old.index('Build home-lagoon-beauty-4 PASS')]
head=head.replace('**AAA203 LIVE — saved home beach-side limestone; package delivery.**','**AAA203 DELIVERED — finer home beach-side limestone.**')
tail=f'''Build home-lagoon-beauty-4 PASS, native BuildCookRun exit0 in 412.15s.
Full package integrity finalization and wrapper waiter43622 completed.
{cook['direct_assets']} direct scenery assets cooked. Six actual packaged views reviewed;
see visual-review.json for findings. Runtime PID{runtime['pid']} exited0. No flight tests.
Both launchers now select {delivery['archive']}.
Package SHA {delivery['package_sha256']};
selector SHA {delivery['selectors'][0]['sha256']}.
All Blender/editor/game/build owners CLOSED. All19 unrelated files exact;
temporary dispatcher restored; native.py OWNER=None. See closure-audit.json.
This supersedes H202's held Beach02A queue. Do not repeat the completed source,
backing, contact or package work. The full NI-AAA goal is ACTIVE and incomplete;
no full AAA, user visual or performance approval is claimed.
NEXT ART: improve the home island's distant woodland silhouette, then natural
plant/shore transitions. Saved composition is3770trees across18groups, unchanged
since H198. From small_aerial they are4.21–4.74km away; H199 recorded end cull2.2km
and LOD screens[1,.3,0,0]. Freshly inspect native cull/LOD content before choosing
a lightweight distant representation; do not blindly extend detailed-tree range.
See canopy-next-inspection.json. Retain rooted, varied composition and close detail.
Smooth cliff joins and original upper forms remain an art backlog. Refresh home
water's captured scenery reflection after remaining scene changes. Preserve accepted
compact-island scenery. No pilot tuning, flight tests or performance campaign.

'''
note=head+tail
state_path.write_text(state[:a]+note+state[b:],encoding='utf-8')
(H/'checkpoint.txt').write_text(note.rstrip()+'\n',encoding='utf-8')
p=H/'REVIEW.md';text=p.read_text(encoding='utf-8')
text=text.replace('Packaged scenery review and launcher selection are still pending.',
    'Six actual packaged scenery views have been reviewed. The package passed integrity checks and both launchers now select home-lagoon-beauty-4. All native owners are closed and unrelated work is preserved.')
text+='\nPackaged visual findings:\n\n'+'\n'.join('- '+s for s in review['packaged_findings'])+'\n'
p.write_text(text,encoding='utf-8')
p=R/'docs/goals/NEW-ISLAND-PROMPT.md';text=p.read_text(encoding='utf-8')
start=text.index('H202 is delivered in home-lagoon-beauty-3;')
end=text.index('GAME-STATE owns current ownership',start)
text=text[:start]+'''H203 home-lagoon-geology-v003 completes the finer Beach02A face and integrates its
shared backing, preserving the original perimeter, crest above38m and surrounding
collision. It also restores original two-sided collision flags on four prior home
wall assets. Six packaged scenery views reviewed; both launchers select
home-lagoon-beauty-4. See H203/REVIEW.md and closure-audit.json. H202's held Beach02A
work order is superseded; do not repeat delivered source/export/contact work.
Next art: a useful distant home woodland silhouette and natural planting/shore
transitions. Saved3770trees/18groups sit4.21–4.74km from small_aerial; historical
end-cull is2.2km. Inspect fresh native cull and lowest-LOD content first, then use
a lightweight representation that retains close foliage quality. Do not merely
extend all detailed trees. Smooth joins and inherited upper cliff forms remain.
Refresh captured home water reflections after remaining scene changes. Judge
foliage after texture warmup; transient grey cards are not source-asset evidence.
'''+text[end:]
p.write_text(text,encoding='utf-8')
print('GAME-STATE, resume prompt and review updated for delivered H203.')
