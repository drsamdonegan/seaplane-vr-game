"""Record delivery only after actual packaged and timed scenery review."""
from pathlib import Path
import json
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
a=read(H/'closure-audit.json');assert a['result']=='SCOPED_DELIVERY_CLOSED'
b=read(R/'gates/journey-package/build-water-naturalness-1/build-process.json');assert b['result']=='PASS' and b['native_exit_code']==0
d=read(H/'delivery.json');s=read(H/'saved-manifest.json');runtime=read(R/'gates/journey-package/runtime-aaa210-scenery-1/result.json');assert runtime['exit_code']==0
review=read(H/'visual-review.json');assert len(review['packaged_views_reviewed'])==6 and not review['packaged_review_pending']
assert review['timed_sequence_review']['reviewed'] and len(review['timed_sequence_review']['sampled_frames'])==9
note=f'''**AAA210 DELIVERED — natural exterior waves shared by both islands.**
Previous turn PROGRESS:00bf223592cb06c3a117619bdd7682d7fd33160a.
H210=artifacts/islands/island_02/water-naturalness-v001 (D-backed).
Six irregular crossing wave families now serve both exterior seas. The old far
fade excluded the home island; new home/compact shelter masks keep both lagoons
calm. Wavelengths180..2600cm, varied phase warp and amplitude packets, per-frequency
derivative filtering retained. Original shore/lagoon tail byte-identical.
Saved graph changes ONLY Custom17 code in versioned M/MI_WaterNatural01. All other
nodes, edges, settings, reflection textures and instance parameters exact.
Map saved/reopened:677actors exact except one GEN_Sea material binding. Two native
assets saved; shader errors[]. All original material packages and visibility exact.
Map SHA {s['map_sha256']}.
Five persisted native and SIX actual packaged scenery views reviewed across both
islands. Thirty timed frames captured; nine samples across three sequences reviewed.
This is sparse mono temporal evidence, not continuous/stereo/performance approval.
Build water-naturalness-1 PASS; native exit0 and full archive integrity finalized.
Runtime runtime-aaa210-scenery-1 PID{runtime['pid']} exited0.
Both launchers select {d['archive']}.
Package SHA {d['package_sha256']};
selector SHA {d['selectors'][0]['sha256']}.
Editor14952, build12148 and game owners CLOSED. Dispatcher restored, OWNER=None.
19unrelated files and4original assets exact. Two older source folders moved into
existing D storage after C filled; all bytes/original paths verified and retained.
closure-audit PASS. NI-AAA ACTIVE/incomplete; no wholeAAA/user approval. No flight.
Known remaining defect: pale home entrance seabed triangles. All optical trials
REJECTED/restored: direct makes dark triangles; continuous makes rectangular band.
Next: H210/NEXT-ART.md. Add OuterShelf to fresh bed inspection, join actual surfaces
through Blender MCP, then rebuild local depth data if needed. Old atlas source
omitted EntranceSeabed224. Do not repeat shader-only hiding or completed wave work.

'''
p=R/'docs/goals/GAME-STATE.md';t=p.read_text(encoding='utf-8');i=t.index('**AAA210 ACTIVE');j=t.index('**AAA209 DELIVERED',i);p.write_text(t[:i]+note+t[j:],encoding='utf-8')
p=R/'docs/goals/NEW-ISLAND-PROMPT.md';t=p.read_text(encoding='utf-8');i=t.index('H209 home-crest');j=t.index('Latest user direction',i)
t=t[:i]+'''H210 water-naturalness-v001 is DELIVERED. Five persisted and six actual packaged
views reviewed, plus nine sampled frames from three timed water sequences.
Both launchers select water-naturalness-1; all owners closed; closure audit PASS.
Read H210/NEXT-ART.md and the top GAME-STATE block for the next geometry repair.

'''+t[j:]
t=t.replace('water/tree-base art observations and next fresh inspection are in H209/NEXT-ART.md.','''water/tree-base observations led to H210. H210 now shares varied exterior waves
across both islands; only one water graph node changes. Pale home entrance seabed
triangles remain. Optical masking trials were rejected. H210/NEXT-ART.md owns the
fresh OuterShelf/EntranceSeabed/DeepSeabed geometry repair and local depth update.
Do not repeat the completed wave material pass or the rejected optical trials.''')
p.write_text(t,encoding='utf-8')
p=H/'REVIEW.md';t=p.read_text(encoding='utf-8');t=t.replace('Packaged scenery and timed frame review are pending until visual-review.json and\nclosure-audit.json record their actual results. NEXT-ART.md owns the next repair.','''Six actual packaged scenery views and nine samples from three timed sequences
have been reviewed. Thirty temporal frames are retained. This is sparse mono
evidence, not continuous stereo or performance acceptance. Build, source/cook and
full archive integrity passed; runtime exited0; both launchers select
water-naturalness-1. Original packages and19unrelated files remain exact.
The known home seabed triangles are still present. NEXT-ART.md owns their repair.
Two old source directories were moved into existing D storage to recover space;
every byte and original path remains verified. All native owners are closed.''');p.write_text(t,encoding='utf-8')
(H/'checkpoint.txt').write_text(note.rstrip()+'\n',encoding='utf-8')
print('Delivered wave increment recorded; AAA goal remains active.')
