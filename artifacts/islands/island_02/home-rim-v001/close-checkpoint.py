"""Persist this increment only after package review and closed delivery pass."""
from pathlib import Path
import json
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
a=read(H/'closure-audit.json');assert a['result']=='SCOPED_DELIVERY_CLOSED'
b=read(R/'gates/journey-package/build-home-rim-beauty-1/build-process.json');assert b['result']=='PASS' and b['native_exit_code']==0
d=read(H/'delivery.json');s=read(H/'saved-manifest.json');runtime=read(R/'gates/journey-package/runtime-aaa208-scenery-1/result.json');assert runtime['exit_code']==0
review=read(H/'visual-review.json');assert len(review['packaged_views_reviewed'])==6 and not review['packaged_review_pending']
assert (H/'NEXT-ART.md').is_file()
note=f'''**AAA208 DELIVERED — layered home upper cliffs and grounded wooded rim.**
Previous turn PROGRESS:39682f248e1f46388cad25e19b87508940d006a3.
H208=artifacts/islands/island_02/home-rim-v001 (D-backed).
The previously smooth RearRidge recess now uses connected limestone relief and
the accepted rock palette. Four render partitions refined, seven unchanged;
all7712planted top vertices and outer boundaries fixed.164812source triangles,
max1.7824m radial displacement. Four render meshes each have five distance levels.
Fifty roots follow the same supporting ledge, max0.943m translation; rotations,
scales and original offsets retained. Long vertical rays were rejected because
overhangs can change the supporting ledge; same-surface mapping fixes that issue.
Source saved/reopened SHA {s['source_blends']['HomeWoodedRim.blend']}.
Five cm FBX exports exact. Six native meshes include two distinct static backings.
2010 static contacts PASS max0.001895cm; original single-sided collision retained.
Map saved/reopened exact677actors:6mesh,4material,50root translations and1water
material binding only. Reflection1024cube refreshed, shader errors[].
Map SHA {s['map_sha256']}.
Clay, settled native, four persisted and SIX actual packaged views reviewed.
Initial dark aerial textures resolved after warmup; no geometry regression inferred.
Build home-rim-beauty-1 PASS, native exit0/full archive integrity finalized.
Runtime runtime-aaa208-scenery-1 PID{runtime['pid']} exited0.
Both launchers select {d['archive']}.
Package SHA {d['package_sha256']};
selector SHA {d['selectors'][0]['sha256']}.
Blender17280, editors23832/8792, build and game owners CLOSED.
Dispatcher restored, OWNER=None;19unrelated files and10original assets exact.
closure-audit PASS. NI-AAA ACTIVE/incomplete; no wholeAAA/user/performance approval.
Next art: H208/NEXT-ART.md. The separate thin Pier02B crest remains unchanged.
Inspect its adjoining East01/Plateau_R and backings before reshaping together.
Preserve completed ridge, lower strata, canopy, beach, water and compact island.
Do not repeat completed H208 work or resume flight testing.

'''
p=R/'docs/goals/GAME-STATE.md';t=p.read_text(encoding='utf-8');i=t.index('**AAA208 ACTIVE');j=t.index('**AAA207 DELIVERED',i);p.write_text(t[:i]+note+t[j:],encoding='utf-8')
p=R/'docs/goals/NEW-ISLAND-PROMPT.md';t=p.read_text(encoding='utf-8');i=t.index('H208 home-rim');j=t.index('Latest user direction',i)
t=t[:i]+'''H208 home-rim-v001 is DELIVERED. Six actual packaged views reviewed;
both launchers select home-rim-beauty-1. All owners closed; closure audit PASS.
Read H208/NEXT-ART.md and the top GAME-STATE block for the next art action.

'''+t[j:]
t=t.replace("The next art priority is in H207/NEXT-ART.md; broad upper forms remain unresolved.",'''H208 replaces the older smooth RearRidge recess with connected limestone relief,
reanchors50roots on their same ledges, and refreshes the home water reflection.
Six mesh/four material/one water bindings and50translations saved/reopened;
2010 static contacts pass. Six actual packaged views reviewed on both islands.
The separate thin Pier02B crest remains: H208/NEXT-ART.md owns its next inspection.''')
p.write_text(t,encoding='utf-8')
p=H/'REVIEW.md';t=p.read_text(encoding='utf-8').replace('Packaged scenery review pending.','Six actual packaged scenery views reviewed. Build and full archive integrity pass.\nBoth launchers select home-rim-beauty-1. All native/build/game owners closed;\n19unrelated files and10original assets remain exact.');p.write_text(t,encoding='utf-8')
(H/'checkpoint.txt').write_text(note.rstrip()+'\n',encoding='utf-8')
print('Delivery recorded in GAME-STATE and resume prompt.')
