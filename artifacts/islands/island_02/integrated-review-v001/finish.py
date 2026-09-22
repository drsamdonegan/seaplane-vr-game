"""Record the read-only integrated review and preserve the delivered caustic work."""
from pathlib import Path
import json, hashlib, shutil, subprocess
R=Path.cwd(); H=R/'artifacts/islands/island_02/integrated-review-v001'
def write(p,v): p.write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
def sha(p):
    with p.open('rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()
assert subprocess.check_output(['powershell','-NoProfile','-Command','if (Get-Process -Id 20784 -ErrorAction SilentlyContinue) { Write-Output "LIVE" } else { Write-Output "CLOSED" }']).strip()==b'CLOSED'
base=Path('D:/SeaplaneVR-Authoring/new-island/art-native')
shots=[('aaa121-aerial-1','aerial'),('aaa121-waterline-1','waterline'),('aaa121-shore-float-1','shore_float'),('aaa121-camp-close-1','camp_close'),('aaa121-approach-1','offshore_approach')]
images=[]
for run,name in shots:
    source=base/run/(name+'.png'); dest=H/source.name
    shutil.copy2(source,dest)
    assert sha(source)==sha(dest)
    images.append(dict(run=run,image=dest.name,sha256=sha(dest),visually_inspected=True))
close=json.loads((base/'aaa121-close-1/result.json').read_text())
assert close['result']=='COAST_CONTINUITY_RESTORED_CLOSED'
write(H/'ownership-released.json',dict(pid=20784,process_exited=True,close=close,world_restored=True))
write(H/'visual-review.json',dict(result='INTEGRATED_REVIEW_RECORDED',images=images,scene_mutated=False,
 findings=[
 'The compact bowl, wooded rim, natural arch and offshore rock groups read coherently from the current native views.',
 'Flowing reflected caustic bands remain visible on lower lagoon cliff faces in the production scene.',
 'The hard submerged transition near the jetty remains a known limitation; earlier tiny normal experiments do not solve it.',
 'The tent reads flatter and simpler than adjacent rock and sand at close range. Cloth02 already has filtered weave and directional creases; Tent02 already has modest sag and seam thickness. A future camp pass needs substantive visible construction detail, not another small colour or normal tweak.'
 ],decision='Preserve current production. Deliver the already implemented moving caustics to the user; no unrelated camp revision in this review.',whole_goal_accepted=False))
preview=H.with_name('shore-review-v001')/'cliff-caustics-preview.gif'
write(H/'caustics-delivery.json',dict(preview=str(preview),sha256=sha(preview),bytes=preview.stat().st_size,
 current_map_sha256=sha(R/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap'),
 implementation='ReflectedCaustics02 with BeachLight01 refinement; animated lagoon-local light, height/distance fades, original cliff detail preserved.',
 preview_scope='Previously recorded native moving preview; reduced preview frame rate, not a frame-rate benchmark.',new_art_in_this_review=False))
raw=[]
for folder in [R/'gates/mcp/aaa121-integrated-native-1',*[base/run for run,_ in shots],base/'aaa121-close-1']:
    for p in sorted(folder.rglob('*')):
        if p.is_file(): raw.append(dict(path=str(p),bytes=p.stat().st_size,sha256=sha(p)))
write(H/'raw-evidence.json',raw)
text='''**AAA121 — integrated review complete; delivered flowing cliff light preserved.**
Read-only review of five actual native views: aerial, lagoon waterline, shore/float,
camp close-up and offshore approach, compared with the compact lagoon references.
Current 625-actor production world opened exactly. The reflected moving caustic bands
remain visible on the lower lagoon cliffs. No new art, material, geometry or package
change in this review. Native20784 restored the full world/camera and exited.
Map a3ed9b08/BuiltData148e438f and both horizon-water-1 launchers remain unchanged.
H121=artifacts/islands/island_02/integrated-review-v001 owns images and hash receipts.
The existing native motion preview is shore-review-v001/cliff-caustics-preview.gif.

NI-AAA remains ACTIVE, not finally accepted. Deliver the requested caustics to the
user now. On a future continuation, prioritize substantive reference alignment in
trees/beach/water or camp construction. The tent remains simplified at close range,
but Cloth02 already has filtered weave/creases and Tent02 has sag/seams: avoid tiny
cloth colour iterations. The submerged hard corner remains open; previous small
normal/relief/footing studies were rejected. Normal played journey and headset
acceptance remain unverified; do not repeat unchanged focus/resume attempts.
No live GPU owners. C~492MB free; retain heavy work and evidence on D.
'''
state=R/'docs/goals/GAME-STATE.md'; old=state.read_text(encoding='utf-8')
a=old.index('**AAA121 —'); b=old.index('**AAA120 —',a)
state.write_text(old[:a]+text+'\n'+old[b:],encoding='utf-8',newline='\n')
(R/'docs/goals/NEW-ISLAND-PROMPT.md').write_text('# Resume NI-AAA\nRead CLAUDE.md, NEW-ISLAND-AAA-GOAL.md and GAME-STATE first.\n\n'+text,encoding='utf-8',newline='\n')
(H/'AUTHORING.md').write_text('# Integrated island review — AAA121\n\n'+text+'\nNo assets were authored or changed. The native helper supports bounded inspection, views and restoration only. Source of current delivered art remains AAA115 and earlier accepted revisions.\n',encoding='utf-8')
(H/'RESUME.md').write_text(text,encoding='utf-8')
old=(H.with_name('arch-normal-study-v001')/'verify-preservation.py').read_text()
old=old.replace("'aaa119-arch-shading-checkpoint/head-verified.json'):","'aaa119-arch-shading-checkpoint/head-verified.json','aaa120-arch-normal-checkpoint/head-verified.json'):")
(H/'verify-preservation.py').write_text(old,encoding='utf-8')
attrs=R/'.gitattributes'; s=attrs.read_text()
rule='artifacts/islands/island_02/integrated-review-v001/** -text whitespace=cr-at-eol'
if rule not in s: s=s.rstrip()+'\n'+rule+'\n'
attrs.write_text(s,encoding='utf-8',newline='\n')
print('Review persisted; production unchanged.')
