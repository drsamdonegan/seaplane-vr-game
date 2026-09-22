from pathlib import Path
import json,hashlib,shutil,subprocess
H=Path(__file__).parent;R=H.parents[3];RAW=Path('D:/SeaplaneVR-Authoring/new-island/art-native');A=R/'docs/audits/new-island/2026-09-22-arch-talus'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def write(p,x):p.write_text(json.dumps(x,indent=2)+'\n',encoding='utf-8')
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert read(RAW/'aaa112-close-1/result.json')['result']=='ARCH_TALUS_RESTORED_CLOSED'
assert read(H/'collision-review.json')['pairs']==36
assert read(H/'source-face-audit.json')['unique_source_faces']==32
assert 'LogExit: Exiting.' in (R/'gates/mcp/aaa112-arch-talus-1/editor.log').read_text(encoding='utf-8')
native=[('aaa112-before-down-1','entrance_down'),('aaa112-talus-down-1','entrance_down'),('aaa112-before-exit-1','exit'),('aaa112-talus-exit-1','exit')]
A.mkdir(exist_ok=False)
for run,name in native:shutil.copyfile(RAW/run/(name+'.png'),A/(run+'.png'))
write(H/'visual-review.json',dict(result='REJECT_ARCH_TALUS01_FOR_PRODUCTION',actually_inspected=[str(A/(run+'.png')) for run,_ in native],reference='docs/reference/new-island-compact-arch-2026-09-13/photo-5.jpg',findings=['Downward comparison: added boulders remain visually detached in places and leave the rectangular pillar support visible.','Taxi-height comparison: little improvement to the strong rectangular submerged edge; extra rocks add visual clutter.','Only geometry/placement changed. Water material and bathymetry stayed current; the latter was not recomputed for this transient composition trial, so this is not a complete optical integration test.'],limits='No retained candidate, source edit, save, fresh reopen, motion, performance, cooked package, played route or stereo acceptance.',whole_goal_accepted=False))
raw={}
for folder in RAW.glob('aaa112-*'):
 for p in folder.rglob('*'):
  if p.is_file():raw[str(p)]=dict(bytes=p.stat().st_size,sha256=sha(p))
write(H/'raw-evidence.json',raw)
text='''**AAA112 — submerged arch-foot rockfall trial rejected; NI-AAA ACTIVE / PROGRESS.**
Previous AAA111 delivered reviewed entrance lighting. H112=artifacts/islands/island_02/
arch-talus-v001. Native14868 inspected the exact625actor scene and126actual wall/floor
traces. Twelve temporary existing limestone meshes tested overlapping submerged rockfall
at the inner arch corners, unlike prior XY terrain recesses. All bounds stay below-.85m
and outside central22.4m corridor.36paired vertical/horizontal route rays remain exact;
this is not a full-body sweep, physical playtest or proof of every rock contact.

Four actual matched original/candidate downward and taxi-height images and compact
reference5 inspected. Added rocks look detached in places and fail to hide the square
support convincingly; rejected, restored, never saved or packaged. Current water and
bathymetry remained unchanged during this composition test. No motion/cost/fresh checks
are warranted for the rejected layout. Do not promote or rerun it as untested art.

Read-only geometric attribution matches39actual native wall hits to32delivered source
faces, max plane error.000001999m. Some triangles span13.02m vertically and13.18m along
an edge;13matched faces cross the protected dry band. See source-face-audit.json for
exact source face IDs/vertices rather than assuming native collision face ordering.
This supports a targeted source-detail investigation, not another broad8m recess.

All625original actor records restored/reloaded, map56085884 / BuiltData148e438f exact.
Owner14868 closed cleanly. Production remains entrance-light-1 in both launchers, with
flowing cliff caustics, accepted cliffs,15coastal rocks, foliage and18.5m jetty preserved.
No asset save, C++/Blueprint change or new build. One discovery attempt preceded editor
readiness; the same owner was retained and serial MCP discovery then succeeded.

Next: inspect the attributed source faces in Blender MCP and prototype continuous
underwater limestone relief on the actual support surface. Refine long triangles and
carry geological fractures below the waterline, with a protected dry-band transition
and unchanged central route; avoid detached rock cover or the rejected broad S-shaped
recess. Require topology/normal/contact checks and matched native downward/taxi pixels
before retaining it. Source geometry has NOT been changed in AAA112. Preserve the
corrected downward camera[0,117,12]->[0,91,-8]; the old camera inside the roof is invalid.
Full AAA01..08 remains active, including streaming, played arrival/taxi/escape, stereo
budgets and final user review. No final AAA/headset acceptance is claimed.
'''
(H/'RESUME.md').write_text(text,encoding='utf-8')
p=R/'docs/goals/GAME-STATE.md';s=p.read_text(encoding='utf-8');i=s.index('**AAA112 LIVE');j=s.index('**AAA111',i);p.write_text(s[:i]+text+'\n'+s[j:],encoding='utf-8')
(R/'docs/goals/NEW-ISLAND-PROMPT.md').write_text('# Resume NI-AAA\nRead CLAUDE.md, NEW-ISLAND-AAA-GOAL.md and GAME-STATE first.\n\n'+text,encoding='utf-8')
(A/'README.md').write_text('# Submerged arch-foot composition trial\n\n'+text+'\nFour images are actual Unreal captures, not image generation. Complete raw receipts and hashes: artifacts/islands/island_02/arch-talus-v001/raw-evidence.json.\n',encoding='utf-8')
write(H/'ownership-released.json',dict(result='OWNED_EDITOR_CLOSED',pid=14868,editor_log_closed=True,close_result='ARCH_TALUS_RESTORED_CLOSED'))
print(json.dumps(dict(raw_files=len(raw),reviewed_images=4,decision='rejected',source_faces=32)))
