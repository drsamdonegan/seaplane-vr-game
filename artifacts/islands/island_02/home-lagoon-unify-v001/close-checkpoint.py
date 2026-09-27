"""Persist this delivery only after actual packaged review and closure audit."""
from pathlib import Path
import json
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
a=read(H/'closure-audit.json');assert a['result']=='SCOPED_DELIVERY_CLOSED'
b=read(R/'gates/journey-package/build-home-lagoon-united-1/build-process.json');assert b['result']=='PASS' and b['native_exit_code']==0
d=read(H/'delivery.json');s=read(H/'saved-manifest.json');runtime=read(R/'gates/journey-package/runtime-aaa207-scenery-1/result.json');assert runtime['exit_code']==0
review=read(H/'visual-review.json');assert len(review['packaged_views_reviewed'])==6 and not review['packaged_review_pending']
assert (H/'NEXT-ART.md').is_file()
note=f'''**AAA207 DELIVERED — coherent home lagoon cliffs and clear timber approach.**
Previous turn PROGRESS:7e0cfb9095c805125699e9770ec13eb0ff8560f3.
H207=artifacts/islands/island_02/home-lagoon-unify-v001 (D-backed).
Five visible walls plus shared backing use a continuous limestone treatment across
3262 shared boundary points and smooth join/upper areas; low shore <=2.5m retained.
Source saved/reopened SHA {s['source_blends']['HomeLagoonUnited.blend']}.
Two local stability pockets protect thin faces; backing seated behind render.
1511 source comparisons show no NEW backing protrusions over4cm; existing differences
are recorded, not claimed eliminated. One0.1mm East vertex correction preserves two
float-collapsed facets. Six native meshes imported exact; five levels per visible wall.
Map saved/reopened exact677actors:14mesh bindings,47overlapping pebbles removed from
the timber approach and one refreshed water material. All other world fields exact.
1802 static contact rays PASS max0.003237cm. No flight tests or aircraft inputs.
Home water reflects the current limestone and woods with a1024cube; shader errors[].
Ten new native assets saved. Map SHA {s['map_sha256']}.
Clay, native candidate/water, two persisted and SIX actual packaged views reviewed.
See visual-review.json for precise findings and NEXT-ART.md for the next visual gap.
Build home-lagoon-united-1 PASS, native exit0/full archive integrity finalized.
Runtime runtime-aaa207-scenery-1 PID{runtime['pid']} exited0.
Both launchers select {d['archive']}.
Package SHA {d['package_sha256']};
selector SHA {d['selectors'][0]['sha256']}.
Blender23128/5884, editors21564/25508/20752, build and game owners CLOSED.
Dispatcher restored, OWNER=None;19unrelated files and10original assets exact.
closure-audit PASS. NI-AAA ACTIVE/incomplete; no wholeAAA/user/performance approval.
Next art: use H207/NEXT-ART.md and actual packaged views. Preserve this completed
cliff join/shelf/planting/reflection work and the accepted compact island. Do not
repeat H207's completed source/import/package work or resume flight testing.

'''
p=R/'docs/goals/GAME-STATE.md';t=p.read_text(encoding='utf-8');i=t.index('**AAA207 SAVED');j=t.index('**AAA206 DELIVERED',i);p.write_text(t[:i]+note+t[j:],encoding='utf-8')
p=R/'docs/goals/NEW-ISLAND-PROMPT.md';t=p.read_text(encoding='utf-8');i=t.index('H207 home-lagoon');j=t.index('Latest user direction',i)
t=t[:i]+'''H207 home-lagoon-unify-v001 is DELIVERED. Six actual packaged views reviewed;
both launchers select home-lagoon-united-1. All owners are closed, closure audit PASS.
Read H207/NEXT-ART.md and the top GAME-STATE block for the next art action.

'''+t[j:]
i=t.index('Next art after delivery:');j=t.index('GAME-STATE owns current ownership',i)
t=t[:i]+'''H207 fills broad smooth home cliff joins with continuous stratified limestone,
clears47pebbles from the timber approach and refreshes the home water reflection.
Fourteen mesh bindings plus one water binding are saved; other scenery fields exact.
1802 static contact checks pass. Native and six packaged scenery views reviewed.
The next art priority is in H207/NEXT-ART.md; broad upper forms remain unresolved.
Preserve current canopy, far crowns, low shoreline, sparse planting and compact island.
Do not repeat completed source/import/cleanup/reflection work or resume flight testing.
'''+t[j:];p.write_text(t,encoding='utf-8')
p=H/'REVIEW.md';t=p.read_text().replace('Packaged scenery review pending.','Six actual packaged scenery views reviewed; build and full archive integrity pass.\nBoth launchers select home-lagoon-united-1. All native/build/game owners closed;\n19unrelated files and10original assets remain exact. See visual-review.json and\nNEXT-ART.md for visible limitations and the next composition improvement.');p.write_text(t)
(H/'checkpoint.txt').write_text(note.rstrip()+'\n')
print('Delivery recorded in GAME-STATE and resume prompt.')
