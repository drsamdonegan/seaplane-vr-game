"""Record the inspected source study and preserve its no-promotion decision."""
from pathlib import Path
import json,hashlib,shutil
H=Path(__file__).parent;R=H.parents[3]
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def write(p,v):p.write_bytes((json.dumps(v,indent=2)+'\n').encode())
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
checks=read(H/'fair-invariants.json');assert checks['result']=='FAIR_CANDIDATE_INVARIANTS_PASS'
fair=read(H/'fair-review.json');assert fair['proposal_sha256']==checks['proposal_sha256']
outputs=[]
for run,name in [('aaa133-jetty-bank-1','jetty_bank'),('aaa133-shore-profile-1','shore_profile'),('aaa133-jetty-float-1','jetty_float_height'),('aaa133-jetty-bank-settled-1','jetty_bank'),('aaa133-shore-float-1','shore_float')]:
 source=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run
 for suffix in [name+'.png','result.json']:
  src=source/suffix;dst=H/(run+'-'+suffix);assert src.is_file()
  if dst.exists():assert sha(dst)==sha(src)
  else:shutil.copyfile(src,dst)
  outputs.append(dict(source=str(src),copy=dst.name,sha256=sha(dst)))
decision=dict(result='REVIEWED_NOT_ADOPTED',candidate='faired shoulder retreat, study03',proposal_sha256=checks['proposal_sha256'],reason='Matched neutral renders show only a modest shoulder change; the broad shelf/berth transition remains. The limited visual gain does not justify disturbing 1054 stones and 191 other dressing objects. Keep the delivered source and native world.',earlier_studies={'study01':'Rejected: abrupt fixed boundary creates maximum slope 82.5 degrees.','study02':'Rejected: boundary fade still creates thin-triangle slope 79.6 degrees.'},final_candidate_invariants=checks,source_authored=False,native_promoted=False,package_changed=False,whole_goal_accepted=False)
write(H/'proposal-review.json',decision);write(H/'slope-review.json',dict(result='FAIRED_CANDIDATE_NO_NEW_MAXIMUM_SLOPE',proposal_sha256=checks['proposal_sha256'],slopes_degrees=fair['slopes_degrees'],acceptance='Numerical check only; candidate not adopted after visual review.'))
write(H/'review-evidence.json',dict(native_outputs=outputs,neutral_preview=read(H/'neutral-preview.json'),neutral_images_opened=['before-neutral-oblique.png','after-neutral-oblique.png','before-neutral-close.png','after-neutral-close.png'],final_decision=decision,source_closed=read(H/'source-closed.json')))
block='''**AAA133 — near-jetty shoulder retreat REVIEWED, NOT ADOPTED; NI-AAA ACTIVE.**
H133=artifacts/islands/island_02/shore-arrival-v001. Read REVIEW.md.
Production/launchers remain AAA132, checkpoint28b17151,625actors/map6e835473.
Fresh native five views opened; first dark canopy cleared after loading. No native edits.
Official Blender MCP inspected accepted source dbe13ab8 and rendered four matched
neutral before/after views, all opened. Studies01/02 rejected for thin-triangle spikes.
Study03 mesh-aware displacement smoothing passes shape invariants:2027vertices,
4343faces, maxlower0.65m, affected-face p95 slope32.32->29.34deg and max53.85->53.44.
Final proposal3b25eda2; topology/materials/XY, patch boundary, centre/shore link/camp
and protected berth exact. Minimum required berth depth retained (top -3.001m).
Visual benefit modest; broad shelf transition remains. Would require reseating1054
stones and191other dressing objects. NOT adopted; no blend/FBX/native/package edits.
Final proposal-review/fair-invariants are authoritative; study01/02 files are rejected.
Unreal26512 and Blender8180 closed cleanly; listeners8000/9876 absent.
Current playable keeps turquoise shallows, ocean waves, accepted cliffs and moving
caustics. Do not repeat narrow-shoulder lowering or mark this as a delivered sculpt.
NEXT retainH132; investigate NI-AAA-PERF-AERIAL131 with a measured, reversible
overhead cost breakdown before any foliage/water optimization. Preserve visual quality.
Played arrival/berthing, stereo/90Hz and final user AAA review remain open.
Scoped checkpoint receipt: gates/mcp/aaa133-shore-arrival-checkpoint/head-verified.json.

'''
state=R/'docs/goals/GAME-STATE.md';text=state.read_text(encoding='utf-8');start=text.index('**AAA133');end=text.index('**AAA132',start);text=text[:start]+block+text[end:]
old='''NEXT: retain H132 and approved cliffs/caustics/trees/jetty. Green shallows addressed by
active absorption control; do not repeat weak irradiance-only or surface-only studies.
Review the near-jetty shoreline silhouette/reference relationship without encroaching
on the protected berth. Use current shore_float/shore_profile/jetty_bank views andH129
berth sweep evidence; do not repeat rejected bulk lifts or triangle-warp edits.
'''
replacement='''NEXT: retain H132 and approved cliffs/caustics/trees/jetty. Green shallows addressed by
active absorption control; do not repeat weak irradiance-only or surface-only studies.
AAA133 completed the near-jetty shape study without adopting its limited improvement.
Use its evidence to avoid repeating narrow lowering, bulk lifts or triangle-warp edits.
Investigate aerial cost next, preserving berth clearance and current appearance.
'''
assert old in text;text=text.replace(old,replacement,1);state.write_bytes(text.encode())
(R/'docs/goals/NEW-ISLAND-PROMPT.md').write_bytes(('# Resume NI-AAA\nRead CLAUDE.md, goal and GAME-STATE.\n\n'+block.rstrip()+'\n').encode())
attrs=R/'.gitattributes';a=attrs.read_text(encoding='utf-8');line='artifacts/islands/island_02/shore-arrival-v001/** -text whitespace=cr-at-eol'
assert line not in a;a=a.rstrip()+'\n\n'+line+'\n'
for ext in ['npz','png']:a+='artifacts/islands/island_02/shore-arrival-v001/*.'+ext+' filter=lfs diff=lfs merge=lfs -text\n'
attrs.write_bytes(a.encode())
print(json.dumps(dict(result='STUDY_REVIEW_RECORDED',native_evidence_files=len(outputs),decision=decision['result'])))
