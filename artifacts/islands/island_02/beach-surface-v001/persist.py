from pathlib import Path
import json,hashlib,shutil
H=Path(__file__).parent;R=H.parents[3];A=R/'docs/audits/new-island/2026-09-22-beach-light';B=Path('D:/SeaplaneVR-Authoring/new-island/art-native')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def write(p,x):p.write_text(json.dumps(x,indent=2)+'\n',encoding='utf-8')
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert read(H/'ownership-released.json')['result']=='ALL_AUTHORING_OWNERS_RELEASED'
assert read(H/'preservation.json')['result']=='INTEGRATED_PRESERVATION_PASS'
assert read(H/'asset-verification-24444.json')['result']=='BEACH_LIGHT_SAVED_ASSETS_VERIFIED'
assert read(H/'aaa98-shore-motion-1-complete.json')['frames']==43
A.mkdir(exist_ok=False,parents=True)
viewed=[]
for run,file in [('aaa98-original-detail-1','beach_detail.png'),('aaa98-candidate-detail-1','beach_detail.png'),('aaa98-original-shore-1','shore.png'),('aaa98-candidate-shore-1','shore.png'),('aaa98-original-beach-1','beach_to_water.png'),('aaa98-candidate-beach-1','beach_to_water.png'),('aaa98-fresh-shore-1','shore.png')]+[('aaa98-shore-motion-1','native-%03d.png'%i) for i in (0,21,42)]:
 src=B/run/file;dest=A/(run+'-'+file);shutil.copyfile(src,dest);viewed.append(dict(path=dest.relative_to(R).as_posix(),sha256=sha(dest),actually_inspected=True))
review=dict(result='BEACH_LIGHT_NATIVE_VISUALLY_REVIEWED',decision='retain_for_integration',images=viewed,assessment='Matched close and shore pairs soften excessive reflected light behind dry beach while keeping bright flowing patterns next to water. Beach-to-water pair preserves the main lagoon and arch appearance. Fresh saved shore reproduces the candidate. Actual moving000/021/042 samples show stable receiver placement and changing pattern shapes; sparse samples only.',limitations=['Artistic distance proxy, not a physical caustic transport solver','No new packaged/played/stereo acceptance','Broader beach/shallows/canopy/light reference parity remains incomplete'],whole_goal_accepted=False)
write(H/'visual-review.json',review);write(A/'visual-review.json',review)
note='''**AAA98 — shoreline-aware reflected light saved and freshly reviewed; NI-AAA ACTIVE / PROGRESS.**
Previous goal turn PROGRESS: AAA97 delivered/checkpoint0d7fd15a. Fresh beach/reference
comparison exposed NI-V98-LIGHT-01: bright cliff caustics spread behind the dry beach.
Retained BeachLight01 reduces that spill using measured distance from lagoon water,
while preserving the original moving patterns beside the water and around the arch.
16384native terrain rays,3659inner-water samples ->128square distance field,0..32m.
Back-beach blend over localY185..210; artistic transport proxy, not physical caustics.
No beach material, rock geometry, water, light, plants, home or gameplay change.

Three native assets saved: parent8c9a9810,instance5fb76155,texture5b1c18af;
graph4688decc. All old nodes/settings/parameters/non-emissive outputs exact.
2310pixel/354vertex instructions,13samplers; zero compilation errors.
Owner5200 inspected/made trial; fresh24444 verified asset bytes/graph and actual shore.
Both625actor worlds restored and owners closed. Production f123ba8a/BuiltData148e438f
and both lagoon-sunlight-1 launchers remain exact; this study is not packaged yet.

Seven actual stills (three pairs plus fresh) and43moving frames retained; moving
000/021/042 actually inspected. Same-camera ABAB600frames each GPU medians
9.30205/9.26085/9.24615/9.25900ms, paired-0.04120/+0.01285ms. Narrow mono result;
no stable90Hz, full temporal or headset claim. Client teardown202 followed confirmed
motion restoration; subsequent native calls and fresh owner succeeded.
569pins,31external,19unrelated and all prior AAA85..97checkpoint files preserved.

**Exact next action:** integrate/package retained BeachLight01. H98=artifacts/islands/
island_02/beach-surface-v001; read AUTHORING.md/RESUME.md and audit2026-09-22-beach-light.
Fresh serial BEACH_SURFACE1_OPEN/VERIFY_ASSETS/SELECT_CANDIDATE are available.
Create a successor guarded in-place promotion with rollback and sole terrain slot0
difference, save/reopen and fresh native review, then current package/static/moving/
startup/source-cook-archive/preservation checks before updating launchers. Explicitly
include the numeric distance texture in cooked dependencies. No promotion mode exists
yet. Do not rerun coast rays, field creation or material PREPARE; saved assets are ready.

Then continue coherent reference-led beach/shallows/canopy/light finish. NI-V56-BED-01,
initial post-teleport caustic delay, played arrival/taxi/escape, stereo90Hz and final
user visual acceptance remain open. Preserve accepted cliffs and the full AAA01..08
objective; this receiver-light improvement does not finish the environment goal.
'''
(H/'RESUME.md').write_text(note,encoding='utf-8');(A/'README.md').write_text('# Shoreline-aware reflected cliff light\n\n'+note,encoding='utf-8')
for filename in ('GAME-STATE.md','NEW-ISLAND-PROMPT.md'):
 p=R/'docs/goals'/filename;s=p.read_text(encoding='utf-8');start=s.index('**AAA98 LIVE');end=s.index('**AAA97 —',start);s=s[:start]+note+'\n'+s[end:];s=s.replace('**NI-AAA priority: AAA97 sheltered lagoon water delivered.**','**NI-AAA priority: integrate AAA98 shoreline-aware cliff light.**');p.write_text(s,encoding='utf-8')
for name in ('field.json','asset-verification-24444.json','preservation.json','ownership-released.json','performance-summary.json','aaa98-shore-motion-1-complete.json'):shutil.copyfile(H/name,A/name)
raw=[]
for folder in list(B.glob('aaa98-*'))+list((R/'gates/mcp').glob('aaa98-*')):
 for p in sorted(folder.rglob('*')):
  if p.is_file():raw.append(dict(path=str(p),size=p.stat().st_size,sha256=sha(p)))
write(H/'raw-evidence-manifest.json',raw)
p=R/'.gitattributes';s=p.read_text(encoding='utf-8')
for pattern in ('artifacts/islands/island_02/beach-surface-v001/*.png','artifacts/islands/island_02/beach-surface-v001/*.csv','docs/audits/new-island/2026-09-22-beach-light/*.png'):
 line=pattern+' filter=lfs diff=lfs merge=lfs -text'
 if line not in s:s+='\n'+line+'\n'
p.write_text(s,encoding='utf-8');print(json.dumps(dict(images=len(viewed),raw_records=len(raw))))
