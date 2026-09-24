"""Retain the AAA68 diagnostic experiment without promoting a water material."""
from pathlib import Path
import json,hashlib,zipfile,shutil,subprocess
H=Path(__file__).parent;R=H.parents[3];A=R/'docs/audits/new-island/2026-09-21-coast-optics';B=Path('D:/SeaplaneVR-Authoring/new-island/art-native')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(p,v):p.write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
assert not subprocess.check_output(['powershell','-NoProfile','-Command',"Get-Process | Where-Object { $_.ProcessName -match '^(UnrealEditor|Blender|SeaplaneVR)' } | Select-Object -ExpandProperty Id"],text=True).strip()
assert read(H/'assets-verified-25172.json')['packages']==read(H/'assets-verified-13588.json')['packages']
baseline=read(H/'baseline.json');pins=read(H/'protected-before.json')
for row in pins+baseline['external_files']:
 p=Path(row['path']);p=p if p.is_absolute() else R/p;assert sha(p)==row['sha256'],str(p)
for row in baseline['selectors']:assert sha(Path(row['config']))==row['after_sha256']
for path,digest in read(H/'assets-verified-13588.json')['packages'].items():assert sha(R/'unreal/SeaplaneVR/Content'/path)==digest
write(H/'preservation.json',dict(result='COAST_OPTICS_PRESERVATION_PASS',protected_rows=len(pins),protected_unique=len({x['path'] for x in pins}),external=len(baseline['external_files']),selectors=2,trial_packages=40,production_map_exact=True,whole_goal_accepted=False))
for pid,run in [(17612,1),(25172,2),(13588,3)]:assert read(B/('aaa68-close-'+str(run))/'result.json')['result']=='COAST_NATIVE_CLOSED'
write(H/'ownership-released.json',dict(result='ALL_OWNERS_RELEASED',native=[17612,25172,13588],production_restored=True,whole_goal_accepted=False))
names=['ray','norefraction','opaque','noemissive','nobase','nospecular','nofog','noshadow','rawdepth','cappeddepth','solid','terminal','nossr','noao','unlit','litsolid','masks','field-opacity','field-emission','field-colour','column','clear','stable-column','noreflect','rough','constant-depth']
images=[]
for name in names:
 p=B/('aaa68-'+name+'-coast-1')/'coast.png';target=A/(p.parent.name+'-coast.png');assert p.exists() and not target.exists();shutil.copy2(p,target);images.append(dict(file=target.name,source=str(p),sha256=sha(p),actually_viewed=True))
archive=A/'raw-evidence.zip';assert not archive.exists();entries=[]
folders=[('native/'+p.name,p) for p in sorted(B.glob('aaa68-*')) if p.is_dir()]+[('control/'+p.name,p) for p in sorted((R/'gates/mcp').glob('aaa68-coast-optics-native-*')) if p.is_dir()]
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=3) as z:
 for prefix,folder in folders:
  for p in sorted(folder.rglob('*')):
   if p.is_file() and '__pycache__' not in p.parts and p.suffix!='.pyc':
    name=prefix+'/'+p.relative_to(folder).as_posix();z.write(p,name);entries.append(dict(file=name,bytes=p.stat().st_size,sha256=sha(p)))
with zipfile.ZipFile(archive) as z:
 assert len(z.namelist())==len(entries)==len(set(z.namelist()))
 for row in entries:
  with z.open(row['file']) as f:assert hashlib.file_digest(f,'sha256').hexdigest()==row['sha256']
write(A/'evidence-manifest.json',dict(result='AAA68_EVIDENCE_RETAINED',archive=archive.name,sha256=sha(archive),entries=entries,viewed_images=images,whole_goal_accepted=False))
write(H/'evidence-index.json',dict(audit=str(A),manifest_sha256=sha(A/'evidence-manifest.json'),images=images,fresh_reload_verified=True,whole_goal_accepted=False))
note='''**AAA68 — coast optical diagnosis saved; no water trial promoted.**
Previous turn was PROGRESS: restored production and recorded diagnostic evidence.
Terminal04 (12-22m deep response), CoastColumn05 and StableColumn06 did not solve
the boundary; reject for delivery. Do not repeat them. ConstantDepth sets raw vertical
depth AND viewing-ray length to45m; the inspected coast image loses the boundary
but also loses clear shallows, so this is a diagnostic control, not a playable fix.
LitSolid and unlit Solid also remove the boundary. Separate output controls, raw/capped
depth, fog/shadow/SSR/AO/reflection-environment switches and FullyRough did not solve it.
The final colour/opacity/emission probes are locally smooth across some visible boundary
samples. Thus a simple single-output explanation is insufficient; do not claim root cause
fully proved. Clear shows dark tinted submerged geometry. One legacy ocean actor is
already hidden/non-rendering; there is no evidence of two active ocean layers.
26 actual coast stills retained; all20 new material/instance pairs saved and fresh-reloaded
by native13588 with40 exact package hashes and recorded graphs/parents. Extra FullyRough
property also verified. Graph introspection is not complete shader-semantic proof.
Native17612/25172/13588 closed, production594-actor world/map restored exactly. Console
diagnostics restored.425 unique protected files/444pin rows,31external files and2selectors
exact. Both launchers remainAAA66 new-island-canopy-1. Jetty remains18.5m/82boards.
No new geometry, production map save, package, moving/headset/performance or AAA acceptance.
**Next:** use ConstantDepth as a control and reintroduce vertical depth with ray fixed,
then ray length with vertical fixed. Inspect actual outputs at identical coast pixels and
normal/foam dependencies before another art candidate. Preserve lagoon/arch/home optics;
once coherent, review aerial/arch/inner and motion/performance before promotion.
Read coast-optics-v001/AUTHORING.md and
[review/evidence](../audits/new-island/2026-09-21-coast-optics/README.md).
NI-V56-BED-01 and NI-V56-CANOPY-01 remain OPEN. Full NI-AAA ACTIVE; PROGRESS, no blocker.
'''
p=R/'docs/goals/GAME-STATE.md';s=p.read_text(encoding='utf-8');start=s.index('**AAA68 checkpoint');end=s.index('**AAA67 —',start);p.write_text(s[:start]+note+'\n'+s[end:],encoding='utf-8')
p=R/'docs/goals/NEW-ISLAND-PROMPT.md';s=p.read_text(encoding='utf-8');start=s.index('**AAA68 checkpoint');end=s.index('**AAA67 —',start);p.write_text(s[:start]+note+'\n'+s[end:],encoding='utf-8')
author='''# Coast optics — AAA68 retained diagnostics

'''+note+'''
## Evidence limits and operations

All scene/asset mutations used serial official Unreal MCP. CoastShelf01 geometry,
atlas and RayCoast02 are inherited AAA67 assets. No new Blender work this pass.
The three prospective optical changes failed visual review; all 20 new materials are
unassigned. Compilation returned no errors. No C++ or Blueprint changes were made.

Current shader sources are in water.py; native-pilot.py guards the editor owner and
normalizes only transient Unreal struct addresses in whole-world comparisons. A new
owner must INSPECT first. Never rerun material creation over existing packages.

The early VIEW receipt's selected field says Shelf01, which describes the geometry
fixture and is NOT the water selection. Use the immediately preceding SELECT receipt
for the actual water. In particular noreflect-coast-1 used StableColumn06: the attempted
RayCoast02 selection reused an existing run_id and failed before mutation. The reflection
console diagnostic subsequently ran on the still-selected StableColumn06, then restored1.
SSR restored3, AO restored-1; prior fog restored1 and shadows4. The FullyRough parent's
settings were HQ forward reflections true, planar reflections false, SSR false.
SSR/global reflection cvar no-change results alone cannot exclude forward-renderer
reflection paths. The ConstantDepth result is stronger evidence for the next isolation.

Source engine inspection confirmed PixelDepth uses GetScreenPositionDepth and SceneDepth
uses CalcSceneDepth. PNO refraction strength subtracts1; no engine source was edited.
Host image reads sampled raw pixels only; no screenshots were edited or synthesized.
The strong blue treatment of submerged geometry is observed, not a proven root cause.

handoff.py records an interim checkpoint and must not be rerun over this final state.
Previous saved map SHA5a708f1c4dcf489d1563ee6ce19b29302ab48872d32b4949816de3c8bedb6491.
Full goal remains open, including close foliage, beach refinement, played route and
broader performance/user review. No completion claimed from these diagnostic stills.
'''
(H/'AUTHORING.md').write_text(author,encoding='utf-8')
(A/'README.md').write_text('# Coast-water diagnostic review — AAA68\n\n'+note+'\n![RayCoast02 boundary](aaa68-ray-coast-1-coast.png)\n\n![Constant depth diagnostic: shallows lost](aaa68-constant-depth-coast-1-coast.png)\n\nThe second image is not a delivered improvement.\n\n'+str(len(entries))+' raw records and26 actually viewed images retained with SHA256 hashes. See AUTHORING.md in coast-optics-v001 for failed-control details and limits.\n',encoding='utf-8')
print(json.dumps(dict(raw_records=len(entries),images=len(images),packages=40,preservation='PASS')))
