from pathlib import Path
import json,hashlib,shutil
H=Path(__file__).parent;R=H.parents[3];A=R/'docs/audits/new-island/2026-09-22-lagoon-sunlight';B=Path('D:/SeaplaneVR-Authoring/new-island/art-native')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert read(H/'ownership-released.json')['result']=='ALL_AUTHORING_OWNERS_RELEASED'
assert read(H/'preservation.json')['result']=='INTEGRATED_PRESERVATION_PASS'
assert read(H/'visual-review.json')['decision']=='retain_for_integration'
note='''**AAA96 — cliff-sheltered lagoon illumination saved and freshly reviewed; NI-AAA ACTIVE / PROGRESS.**
Previous turn PROGRESS: AAA95 reflected caustics delivered. This stage uses actual
cliff-to-sun visibility to reduce the water-volume light that previously ignored
cliff shelter.16384native rays ->128x128linear field,28%ambient in full occlusion.
LagoonSunlight01 adds one term before existing reflections. Earlier normal/depth/
opacity/refraction/foam/displacement/parameters remain exact; no scene light change.
Matched waterline/aerial/shore images show deeper shaded water, most apparent
beside the jetty and overhead. Sunlit turquoise and ripple reflections retained.
Three native assets explicitly compiled/saved: parent1eb60a6c,instancee6cd8d03,
texturefbfd46a1,graph29987bfe.4252pixel/190vertex instructions,16samplers.
This is fixed-sun main-terrain shelter only; rebuild for changed sun/cliffs.

Editor3580 authored/reviewed; fresh11848 verified graph/package bytes and actual
shore pixels after shader readiness. Both625actor worlds restored and editors closed.
First motion path began inside a cliff and is rejected; corrected in-basin motion
has37captures, actual000/018/036 inspected. ABAB600frames/phase shore GPU
9.56415/9.59425/9.32915/9.26590ms; paired+0.03010/-0.06325ms. Mono only.
569pins,31external,19unrelated and all prior checkpoints preserved.

**Exact next action: integrate and package the retained LagoonSunlight01.**
H96=artifacts/islands/island_02/lagoon-sunlight-v001; read AUTHORING.md first.
Fresh serial OPEN/VERIFY_ASSETS/SELECT_CANDIDATE are available. Add guarded
in-place map promotion with rollback and exact sole GEN_Sea slot0 difference,
save/reopen then fresh native review; follow current package/static/moving/startup/
source-cook-archive/preservation checks and update launchers only after verification.
No promotion operation exists yet; do not rerun rays/field/PREPARE.

Production map77a4e8cf/BuiltData148e438f and both reflected-caustics-1 launchers remain
exact. No new package or played/headset acceptance this stage.625actors,1757plants,
15giant rocks,18.5m rickety jetty and cliff caustics preserved. NI-V56-BED-01,
broader beach/shallows/canopy composition, played arrival and stereo90Hz remain open.
All owners released. Goal remains full AAA01..08; this study does not complete it.
'''
(H/'RESUME.md').write_text(note,encoding='utf-8');A.mkdir(parents=True,exist_ok=False);(A/'README.md').write_text(note,encoding='utf-8');shutil.copyfile(H/'AUTHORING.md',A/'AUTHORING.md')
for name in ('GAME-STATE.md','NEW-ISLAND-PROMPT.md'):
 p=R/'docs/goals'/name;s=p.read_text(encoding='utf-8');start=s.index('**AAA96 LIVE');end=s.index('**AAA95 —',start);s=s[:start]+note+'\n'+s[end:]
 if name=='GAME-STATE.md':s=s.replace('Updated 2026-09-21. **NI-AAA priority: AAA95 reflected cliff caustics delivered.**','Updated 2026-09-22. **NI-AAA priority: integrate AAA96 sheltered-water illumination.**')
 p.write_text(s,encoding='utf-8')
review=read(H/'visual-review.json');images=[]
for name in review['native_stills_viewed']+review['motion_samples_viewed']:
 source=B/name;dest=A/(name.replace('/','-'));shutil.copyfile(source,dest);images.append(dict(path=dest.relative_to(R).as_posix(),sha256=sha(dest),actually_inspected=True))
(A/'viewed-images.json').write_text(json.dumps(images,indent=2)+'\n',encoding='utf-8')
for name in ('visual-review.json','preservation.json','ownership-released.json','performance-summary.json','field.json'):shutil.copyfile(H/name,A/name)
raw=[]
for folder in list(B.glob('aaa96-*'))+list((R/'gates/mcp').glob('aaa96-*')):
 for p in sorted(folder.rglob('*')):
  if p.is_file():raw.append(dict(path=str(p),size=p.stat().st_size,sha256=sha(p)))
(H/'raw-evidence-manifest.json').write_text(json.dumps(raw,indent=2)+'\n',encoding='utf-8')
p=R/'.gitattributes';s=p.read_text(encoding='utf-8')
for pattern in ('artifacts/islands/island_02/lagoon-sunlight-v001/*.png','artifacts/islands/island_02/lagoon-sunlight-v001/*.csv','docs/audits/new-island/2026-09-22-lagoon-sunlight/*.png'):
 line=pattern+' filter=lfs diff=lfs merge=lfs -text'
 if line not in s:s+='\n'+line+'\n'
p.write_text(s,encoding='utf-8');print(json.dumps(dict(viewed_images=len(images),raw_files=len(raw))))
