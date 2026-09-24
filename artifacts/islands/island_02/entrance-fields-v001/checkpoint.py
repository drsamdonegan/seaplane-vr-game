"""Preserve this unassigned study and its exact continuation state; no editor writes."""
from pathlib import Path
import hashlib,json,shutil,subprocess,py_compile
H=Path(__file__).parent;R=H.parents[3]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def write(p,x):p.write_text(json.dumps(x,indent=2)+'\n',encoding='utf-8')
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
for name in ('aaa110-close-1','aaa110-fresh-close-1'):
 assert read(Path('D:/SeaplaneVR-Authoring/new-island/art-native')/name/'result.json')['result']=='ENTRANCE_FIELDS_RESTORED_CLOSED'
assert read(H/'asset-verification-25964.json')['packages']==19
assert read(H/'aaa110-shadow-timing-1-summary.json')['paired_gpu_median_delta_ms']==[-0.053400000000003445,0.07059999999999889]
write(H/'ownership-released.json',dict(result='ALL_AUTHORING_OWNERS_RELEASED',editor_pids=[26556,25964],ports_closed=[8000,9876],production_promoted=False))
write(H/'visual-review.json',dict(result='RETAIN_UNASSIGNED_STUDY_NEEDS_ENTRANCE_TRANSITION_REVIEW',candidate='MI_EntranceVolume02',fresh_owner=25964,fresh_view='aaa110-fresh-entrance-1/entrance_center.png',motion_inspected={'aaa110-entrance-motion-1':[0,20,40],'aaa110-shadow-motion-1':[0,20,39]},observations=['Original Custom24 volume contribution retains pillar-aligned colour edge with reflections isolated.','Candidate01 softens entrance colour but shows bright mint under unshaded roof.','Candidate02 roof shade reads darker and lagoon beyond brighter.','Residual green entrance transition and conspicuous submerged geometry remain.'],rejected_camera='Both down-1 views used camera inside arch roof; not asset evidence.',production_promoted=False,whole_goal_accepted=False))
raw={}
for folder in sorted(Path('D:/SeaplaneVR-Authoring/new-island/art-native').glob('aaa110-*')):
 for p in sorted(folder.rglob('*')):
  if p.is_file():raw[str(p)]=dict(bytes=p.stat().st_size,sha256=sha(p))
write(H/'raw-evidence.json',raw)
for kind in ('navigation-import','video-captures'):
 p=Path('D:/SeaplaneVR-Authoring/new-island')/('preserved-'+kind+'-aaa110-manifest.json')
 shutil.copyfile(p,H/p.name)
old=(H.with_name('shore-review-v001')/'verify-preservation.py').read_text()
old=old.replace("'aaa108-compact-delivery-checkpoint/head-verified.json'):","'aaa108-compact-delivery-checkpoint/head-verified.json','aaa109-shore-review-checkpoint/head-verified.json'):")
old=old.replace('READ_ONLY_REVIEW_PRESERVATION_PASS','UNASSIGNED_ENTRANCE_TRIAL_PRESERVATION_PASS')
(H/'verify-preservation.py').write_text(old,encoding='utf-8')
b=read(H/'baseline.json');b['previous_goal_turn']=b['previous_turn'];b['native_owner']=25964;b['native_cycles']=2;b['source_cycles']=0;write(H/'baseline.json',b)
text='''**AAA110 — entrance colour/shadow study saved; NI-AAA ACTIVE / PROGRESS.**
Previous AAA109 was review-only. H110=artifacts/islands/island_02/entrance-fields-v001.
Current canonical map e78959f4/BuiltData148e438f and both compact-shrubs-1 launchers
remain exact. No production promotion or new package. The requested cliff caustics
remain delivered; preserve them. Owners26556/25964 restored625actors and closed.

Fourteen saved unassigned diagnostic assets attribute a pillar-aligned entrance colour
edge to the original volume contribution even with reflections isolated; region weight
is uniform there. This is not a complete geometry/refraction diagnosis. EntranceVolume01
adds entrance-local Snell/bathymetry column+path to Custom13/20 colour/scattering; opacity,
refraction, normals, physical waves and reflection equations stay unchanged. It smooths
colour but revealed bright mint water beneath the roof. Original compile failed reserved
word shared; preserved bounded regionalWeight correction compiled/saved successfully.

EntranceVolume02 adds128x128 visibility from16,384 actual cliff-to-sun rays,7,239occluded,
and a small binomial filter. One new texture reuses ExistingSampler; old texture exact.
It shades volume before the unchanged reflection terms, localized at the arch. This is
fixed-sun approximation, not dynamic raytracing.19packages total;02uses4404pixel/190vertex
instructions and16samplers, zero compile errors. All19 hashes/four graphs fresh-verified
by editor25964; actual fresh centre capture inspected. No C++/Blueprint/collision edits.

01motion41frames:000/020/040 inspected;02motion40:000/020/039 inspected.02has darker roof
water with the bright lagoon beyond, but a green entrance transition remains visible.
The corrected downward camera shows unchanged blocky submerged geometry; NI-V56-BED-01
is still open. First down-1 camera intersected roof: reject both baseline/candidate
down-1 captures as camera evidence, not mesh defects. Compactreference5 inspected.
Both ABAB runs completed4x600frames and restored settings.02GPUmedians17.65265,17.59925,
17.5473,17.6179ms; paired-.0534/+.0706ms establishes no meaningful cost change. Raw maxima
retained. This is mono editor evidence, not played motion or headset90Hz acceptance.

Retain02 UNASSIGNED for further review;01alone rejected for under-roof glow. Next:
compare remaining transition at matched original/02 camera poses during movement;
isolate volume coverage versus reflected/contact geometry before revising. Original
motion capture did NOT run (both queried Python interpreters lacked mcp); locate prior
working client environment or use serial official CaptureViewport. Earlier01/02 motion
is intact. Do not rerun PREPARE or repeat old broad colour/substrate experiments. If02
is accepted as a bounded improvement, explicitly integrate with rollback, fresh saved
world, current cook/package and scoped runtime review before launcher changes.

Storage: first editor shutdown failed global EditorSettings.ini write with C disk full;
project asset verification/restoration passed. Byte-exact relocation of VideoCaptures to
D with junction and manifest recovered about118MB; fresh editor exited cleanly (~112MB
remaining). NavigationImport relocation had only moved already-D-backed data. All new
stage/native/raw output and TEMP/TMP useD. Do not claim general disk cleanup complete.
Full AAA01..08 active; initial streaming, normal played arrival/taxi/escape, stereo
budgets and final user review still open. Detailed source/evidence: H110/AUTHORING.md.
'''
state=R/'docs/goals/GAME-STATE.md';s=state.read_text(encoding='utf-8');start=s.index('**AAA110 LIVE');end=s.index('**AAA109',start);s=s[:start]+text+'\n'+s[end:];state.write_text(s,encoding='utf-8')
(R/'docs/goals/NEW-ISLAND-PROMPT.md').write_text('# Resume NI-AAA\nRead CLAUDE.md, NEW-ISLAND-AAA-GOAL.md and GAME-STATE first.\n\n'+text,encoding='utf-8')
(H/'RESUME.md').write_text('# Entrance trial continuation\n\n'+text,encoding='utf-8')
for p in H.glob('*.py'):py_compile.compile(str(p),doraise=True)
subprocess.run(['python',str(H/'verify-preservation.py')],cwd=R,check=True)
print(json.dumps(dict(raw_files=len(raw),packages=19,production_promoted=False)))
