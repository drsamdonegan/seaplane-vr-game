"""Record the delivered crest increment after actual packaged review and closure."""
from pathlib import Path
import json
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
a=read(H/'closure-audit.json');assert a['result']=='SCOPED_DELIVERY_CLOSED'
b=read(R/'gates/journey-package/build-home-crest-beauty-1/build-process.json');assert b['result']=='PASS' and b['native_exit_code']==0
d=read(H/'delivery.json');s=read(H/'saved-manifest.json');runtime=read(R/'gates/journey-package/runtime-aaa209-scenery-1/result.json');assert runtime['exit_code']==0
review=read(H/'visual-review.json');assert len(review['packaged_views_reviewed'])==6 and not review['packaged_review_pending']
assert (H/'NEXT-ART.md').is_file()
note=f'''**AAA209 DELIVERED — natural home crest and adjoining woodland.**
Previous turn PROGRESS:5a055edd9ef5f3fe43152ce968d69d9a00bef3d2.
H209=artifacts/islands/island_02/home-crest-v001 (D-backed).
The thin Pier02B/East01 crest now blends into a lower broken ledge near the woods.
Four surfaces share one vertical field: both visible walls, backing and Plateau_R.
Local peak49m becomes40m; XY and all geometry below32m remain exact.
421shared seam points agree within0.000006m; original topology retained.
Two almost-collinear inherited facets use common affine pockets, preserving the
original area threshold. Initial failed diagnostic retained.17nearby plants follow
their original supporting surfaces, offsets and rotation/scale; max3.459m shift.
Source saved/reopened SHA {s['source_blends']['HomeNaturalCrest.blend']}.
Four exact cm exports. Five distance levels per visible mesh; original materials
and double-sided collision retained.1189static rays PASS max0.015597cm, reverse0.
Map saved/reopened exact677actors:9mesh bindings,17root translations,1water binding.
Reflection1024cube refreshed, shader errors[]. Eight new native packages saved.
Map SHA {s['map_sha256']}.
Four clay, four native candidate, four persisted and SIX actual packaged views
reviewed across both islands. Source/natural crest improvement is delivered;
remaining water/tree-base observations are recorded in NEXT-ART.md.
Build home-crest-beauty-1 PASS, native exit0/full archive integrity finalized.
Runtime runtime-aaa209-scenery-1 PID{runtime['pid']} exited0.
Both launchers select {d['archive']}.
Package SHA {d['package_sha256']};
selector SHA {d['selectors'][0]['sha256']}.
Blender9680, editors19168/24700, build and game owners CLOSED.
Dispatcher restored, OWNER=None;19unrelated files and8original assets exact.
closure-audit PASS. NI-AAA ACTIVE/incomplete; no wholeAAA/user/performance approval.
Next: H209/NEXT-ART.md. Inspect the visible home offshore arcs and repetitive far
ocean ripples with fresh material attribution; preserve completed geology/canopy.
Do not repeat H209 or resume flight testing.

'''
p=R/'docs/goals/GAME-STATE.md';t=p.read_text(encoding='utf-8');i=t.index('**AAA209 ACTIVE');j=t.index('**AAA208 DELIVERED',i);p.write_text(t[:i]+note+t[j:],encoding='utf-8')
p=R/'docs/goals/NEW-ISLAND-PROMPT.md';t=p.read_text(encoding='utf-8');i=t.index('H208 home-rim');j=t.index('Latest user direction',i)
t=t[:i]+'''H209 home-crest-v001 is DELIVERED. Six actual packaged views reviewed;
both launchers select home-crest-beauty-1. All owners closed; closure audit PASS.
Read H209/NEXT-ART.md and the top GAME-STATE block for the next art action.

'''+t[j:]
t=t.replace('The separate thin Pier02B crest remains: H208/NEXT-ART.md owns its next inspection.','''H209 lowers the thin Pier02B/East01 crest with its adjoining Plateau_R and backing,
retaining XY/lower strata and repositioning17plants on their original surfaces.
Nine mesh/one water bindings and17translations saved/reopened;1189static rays pass.
Four native candidate/four persisted and six packaged views reviewed. The remaining
water/tree-base art observations and next fresh inspection are in H209/NEXT-ART.md.''')
p.write_text(t,encoding='utf-8')
p=H/'REVIEW.md';t=p.read_text(encoding='utf-8').replace('Native material/foliage and packaged review remain pending.','''Four native candidate views, four saved/reopened views and six actual packaged
views reviewed. The lower crest now joins the wooded rim coherently.1189static
contacts pass. Reflection updated; map/8assets saved and reopened. Build and full
archive integrity pass; both launchers select home-crest-beauty-1. All owners closed.
19unrelated files and8original assets remain exact. Remaining art gaps are in
NEXT-ART.md; this increment does not claim final AAA or performance approval.''');p.write_text(t,encoding='utf-8')
(H/'checkpoint.txt').write_text(note.rstrip()+'\n',encoding='utf-8')
print('Delivered increment recorded in GAME-STATE and resume prompt.')
