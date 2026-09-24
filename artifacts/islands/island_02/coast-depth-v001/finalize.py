"""Retain AAA69 evidence; no production promotion or playable-delivery claim."""
from pathlib import Path
import json,hashlib,zipfile,shutil,subprocess
H=Path(__file__).parent;R=H.parents[3];A=R/'docs/audits/new-island/2026-09-21-coast-depth';B=Path('D:/SeaplaneVR-Authoring/new-island/art-native')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(p,v):p.write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
assert not subprocess.check_output(['powershell','-NoProfile','-Command',"Get-Process | Where-Object { $_.ProcessName -match '^(UnrealEditor|Blender|SeaplaneVR)' } | Select-Object -ExpandProperty Id"],text=True).strip()
saved=read(H/'assets-verified-14844.json');fresh=read(H/'assets-verified-16344.json');assert saved['packages']==fresh['packages'];assert len(fresh['packages'])==8
baseline=read(H/'baseline.json');pins=read(H/'protected-before.json')
for row in pins+baseline['external_files']:
 p=Path(row['path']);p=p if p.is_absolute() else R/p;assert sha(p)==row['sha256'],str(p)
for row in baseline['selectors']:assert sha(Path(row['config']))==row['after_sha256']
for path,digest in fresh['packages'].items():assert sha(R/'unreal/SeaplaneVR/Content'/path)==digest
write(H/'preservation.json',dict(result='COAST_DEPTH_PRESERVATION_PASS',protected_rows=len(pins),protected_unique=len({x['path'] for x in pins}),external=len(baseline['external_files']),selectors=2,trial_packages=8,production_map_exact=True,whole_goal_accepted=False))
for i in (1,2):assert read(B/f'aaa69-close-{i}'/'result.json')['result']=='COAST_NATIVE_CLOSED'
write(H/'ownership-released.json',dict(result='ALL_OWNERS_RELEASED',native=[14844,16344],production_restored=True,whole_goal_accepted=False))
motion=[]
for run,indices in [('aaa69-motion-before-coast-1',[5,25,48]),('aaa69-motion-after-coast-1',[5,25,48]),('aaa69-motion-after-approach-1',[5,30,57])]:
 receipt=read(B/run/'result.json');assert receipt['result']=='WATER_MOUTH1_MOTION_RESTORED';frames=read(B/run/'capture-times.json')
 motion.append(dict(run=run,frames=len(frames),actually_viewed=indices,result=receipt['result']))
write(H/'motion-review.json',dict(runs=motion,findings='Three sampled frames per sequence: candidate removes broad cyan skirt while retaining narrow submerged rock lip; clear turquoise lagoon remains through arch. Partial review, not all-frame temporal or gameplay acceptance.',scope='Native editor camera motion only. No aircraft, physics, headset or complete temporal review.'))
stills=[('vertical-coast','coast'),('ray-coast','coast'),('extinction-coast','coast'),('extinction-aerial','aerial'),('extinction-arch','arch'),('extinction-inner','inner'),('wateronly-coast','coast'),('wateronly-aerial','aerial'),('wateronly-inner','inner')]
images=[]
for run,view in stills:
 p=B/f'aaa69-{run}-1'/f'{view}.png';target=A/(p.parent.name+'-'+p.name);assert p.exists() and not target.exists();shutil.copy2(p,target);images.append(dict(file=target.name,source=str(p),sha256=sha(p),actually_viewed=True))
for row in motion:
 for index in row['actually_viewed']:
  p=B/row['run']/f'native-{index:03d}.png';target=A/(p.parent.name+'-'+p.name);shutil.copy2(p,target);images.append(dict(file=target.name,source=str(p),sha256=sha(p),actually_viewed=True))
archive=A/'raw-evidence.zip';assert not archive.exists();entries=[]
folders=[('native/'+p.name,p) for p in sorted(B.glob('aaa69-*')) if p.is_dir()]+[('control/'+p.name,p) for p in sorted((R/'gates/mcp').glob('aaa69-coast-depth-native-*')) if p.is_dir()]
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=3) as z:
 for prefix,folder in folders:
  for p in sorted(folder.rglob('*')):
   if p.is_file() and '__pycache__' not in p.parts and p.suffix!='.pyc':
    name=prefix+'/'+p.relative_to(folder).as_posix();z.write(p,name);entries.append(dict(file=name,bytes=p.stat().st_size,sha256=sha(p)))
with zipfile.ZipFile(archive) as z:
 assert len(z.namelist())==len(entries)==len(set(z.namelist()))
 for row in entries:
  with z.open(row['file']) as f:assert hashlib.file_digest(f,'sha256').hexdigest()==row['sha256']
write(A/'evidence-manifest.json',dict(result='AAA69_EVIDENCE_RETAINED',archive=archive.name,sha256=sha(archive),entries=entries,viewed_images=images,whole_goal_accepted=False))
write(H/'evidence-index.json',dict(audit=str(A),manifest_sha256=sha(A/'evidence-manifest.json'),images=images,fresh_reload_verified=True,whole_goal_accepted=False))
note='''**AAA69 — exterior water candidate retained; production remains AAA66.**
VerticalOnly retains the coast boundary; RayOnly removes it but loses shallows.
This narrows the artifact to the vertical-depth contribution, not a complete physical
root-cause proof. CoastExtinction02 blends exterior vertical depth toward45m over
raw depths1.5-4.5m and confines the atlas correction to lagoon/entrance coverage.
It removes the broad coast boundary/cyan skirt and pale aerial fringe in inspected
views, preserving a narrow transparent rock lip and turquoise lagoon. Tradeoff:
less exterior underwater visibility; coherent rocky coast/seabed art remains OPEN.
Exactly3 Custom node codes differ from production (3,19,22); original production
bathymetry, geometry and other recorded graph fields/settings are preserved.
CoastExtinction01 used the inherited shelf fixture;02 is independent of that fixture.
Do NOT promote the unfinished57,600triangle shelf with this water-only change.
9stills viewed. Native coast baseline/candidate51/51frames, approach candidate59frames;
only3frames per sequence actually inspected. No full temporal/gameplay acceptance.
ABAB600frames/phase: GPU medians10.438/10.370/10.393/10.463ms; p95
10.741/10.775/10.838/11.296ms. Similar medians, last candidate tail slightly higher;
no VR90 or broad performance claim. First baseline CPU/frame outlier573.8ms retained.
8new packages compiled/saved and freshly verified by16344, hashes match14844.
Both native owners closed; original594actor world/map restored.465unique protected
files/484pin rows,31external files and2launch selectors exact. Jetty18.5m/82boards intact.
No production map save, new playable package, aircraft/headset test or AAA acceptance.
**Next:** review CoastExtinction02 at other outer-coast azimuths and the partial-coverage
entrance transition, explicitly judge lost shallows against references. If acceptable,
promote only this water binding through saved/fresh world verification and package
delivery; otherwise refine this candidate without repeating failed AAA68 controls.
Keep NI-V56-BED-01/NI-V56-CANOPY-01 and full trees/beach/water art review OPEN.
Read coast-depth-v001/AUTHORING.md and
[review/evidence](../audits/new-island/2026-09-21-coast-depth/README.md).
Full NI-AAA ACTIVE; this turn PROGRESS, no blocker. All owners released.
'''
p=R/'docs/goals/GAME-STATE.md';s=p.read_text(encoding='utf-8');start=s.index('**AAA69 in progress');end=s.index('**AAA68 —',start);s=s[:start]+note+'\n'+s[end:];s=s.replace('AAA67 coast shelf trial retained unassigned, optical boundary next.','AAA69 water-only candidate retained unassigned, wider coast review next.');p.write_text(s,encoding='utf-8')
p=R/'docs/goals/NEW-ISLAND-PROMPT.md';s=p.read_text(encoding='utf-8');start=s.index('**AAA68 —');p.write_text(s[:start]+note+'\n'+s[start:],encoding='utf-8')
author='''# Coast depth — AAA69 retained water candidate

'''+note+'''
## Authoring and verification limits

All asset/scene mutations used serial official Unreal MCP. No Blender, C++ or
Blueprint changes. Four material/instance pairs were explicitly saved with empty
material compile errors; fresh native graph/parent checks and8hashes passed.
The inspector compares the recorded graph, not complete engine shader semantics.

Current material: /Game/SeaplaneVR/Islands/Island02/CoastDepth_V1Trial/MI_CoastExtinction02.
Unassigned. Both playable launchers still use new-island-canopy-1. Production map
SHA5a708f1c4dcf489d1563ee6ce19b29302ab48872d32b4949816de3c8bedb6491.
Inherited source-manifest/native-fidelity are AAA67 shelf evidence, not new work.
prepare.py is already executed and must NEVER be rerun over this checkpoint.
INSPECT before other native operations in a new guarded aaa69-coast-depth-native owner.
Do not rerun PREPARE_* over saved assets. Select candidate, capture, await file, inspect;
RESTORE before CLOSE. Scene comparison normalizes only transient object addresses.

Component controls bypass the atlas blend in Custom3 deliberately. They are diagnostics.
CoastExtinction02 keeps actual ray length. Its exterior vertical response is an artistic
optical approximation, not a new measured seabed. Full coverage lagoon/passage and
outside-atlas home optics retain their formulas; partial coverage still requires review.
The earlier aerial baseline is aaa67-restored-aerial-1, re-viewed but not a new capture.
All9new stills and9listed native motion frames were actually viewed;161motion frames
retained in total. Motion capture is sampled editor-camera footage, not a flight/taxi test.
Native callback names WATER_MOUTH1_* are inherited utility names, not AAA62 evidence.
The raw timing scope mentions exterior reflections, but this run only toggled the water
binding. No reflection cvar changes this pass. Timing JSON/CSVs preserve all samples.
One baseline CPU spike and the higher fourth-phase tail prevent a broad no-regression claim.

The root cause is narrowed, not exhaustively proved. Current cliff foot still lacks the
varied visible submerged rock and pale shelf in references. Current close leaf edges,
beach detail and actual played arrival/taxi/escape remain in the full goal queue.
'''
(H/'AUTHORING.md').write_text(author,encoding='utf-8')
(A/'README.md').write_text('# Coast water candidate review — AAA69\n\n'+note+'\n![Retained candidate coast](aaa69-wateronly-coast-1-coast.png)\n\n![Lagoon remains turquoise](aaa69-wateronly-inner-1-inner.png)\n\n'+str(len(entries))+' raw records,9stills and9sampled motion frames actually reviewed. All161motion frames retained. Candidate is not delivered.\n',encoding='utf-8')
print(json.dumps(dict(raw_records=len(entries),viewed_images=len(images),packages=8,preservation='PASS')))
