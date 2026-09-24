"""Retain AAA70 source/native experiment and restore the exact playable baseline."""
from pathlib import Path
import json,hashlib,zipfile,shutil,subprocess
H=Path(__file__).parent;R=H.parents[3];A=R/'docs/audits/new-island/2026-09-21-coast-transition';B=Path('D:/SeaplaneVR-Authoring/new-island/art-native')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(p,v):p.write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
assert not subprocess.check_output(['powershell','-NoProfile','-Command',"Get-Process | Where-Object { $_.ProcessName -match '^(UnrealEditor|Blender|SeaplaneVR)' } | Select-Object -ExpandProperty Id"],text=True).strip()
saved=read(H/'assets-verified-13000.json');fresh=read(H/'assets-verified-14064.json');assert saved['packages']==fresh['packages'];assert len(fresh['packages'])==6
baseline=read(H/'baseline.json');pins=read(H/'protected-before.json')
for row in pins+baseline['external_files']:
 p=Path(row['path']);p=p if p.is_absolute() else R/p;assert sha(p)==row['sha256'],str(p)
for row in baseline['selectors']:assert sha(Path(row['config']))==row['after_sha256']
for path,digest in fresh['packages'].items():assert sha(R/'unreal/SeaplaneVR/Content'/path)==digest
source=read(H/'source-manifest.json');assert sha(Path(source['source']))==source['source_sha256'];assert sha(Path(source['fbx']))==source['fbx_sha256'];assert sha(H/'native-expectations.npz')==source['expectations_sha256']
assert read(H/'native-fidelity.json')['triangles']==source['triangles']==92160
assert read(H/'collision-proof.json')['result']=='COAST_COLLISION_PASS'
write(H/'preservation.json',dict(result='COAST_TRANSITION_PRESERVATION_PASS',protected_rows=len(pins),protected_unique=len({x['path'] for x in pins}),external=len(baseline['external_files']),selectors=2,trial_packages=6,production_map_exact=True,source_exact=True,whole_goal_accepted=False))
for i in (1,2,3):assert read(B/f'aaa70-close-{i}'/'result.json')['result']=='COAST_NATIVE_CLOSED'
assert read(H/'source-closed.json')['result']=='COAST_SOURCE_CLOSED'
write(H/'ownership-released.json',dict(result='ALL_OWNERS_RELEASED',native=[18428,13000,14064],blender=[15900],production_restored=True,whole_goal_accepted=False))
motion='aaa70-shelf-motion-coast-1';receipt=read(B/motion/'result.json');assert receipt['result']=='WATER_MOUTH1_MOTION_RESTORED';frames=read(B/motion/'capture-times.json');assert len(frames)==51
write(H/'motion-review.json',dict(run=motion,frames=len(frames),actually_viewed=[5,25,48],result=receipt['result'],findings='Shallower rock shelf visible through turquoise water; lower angle retains surface ripples. Uniform pale continuous bench and abrupt oblique limits remain. Three sampled frames only; not all-frame or gameplay acceptance.',scope='Native editor camera motion only. No aircraft, physics, headset or complete temporal review.'))
stills=[('before-entrance','entrance'),('after-entrance','entrance'),('after-entrance-warm','entrance'),('after-west','west'),('before-west','west'),('before-east','east'),('after-east','east'),('shelf-west','west'),('shelf-west-warm','west'),('clear-west','west'),('clear-coast','coast'),('clear04-coast','coast'),('clear04-aerial','aerial'),('clear04-entrance','entrance')]
images=[]
for run,view in stills:
 p=B/f'aaa70-{run}-1'/f'{view}.png';target=A/(p.parent.name+'-'+p.name);assert p.exists() and not target.exists();shutil.copy2(p,target);images.append(dict(file=target.name,source=str(p),sha256=sha(p),actually_viewed=True,transient_water_missing=run in ('after-entrance','shelf-west')))
for index in (5,25,48):
 p=B/motion/f'native-{index:03d}.png';target=A/(p.parent.name+'-'+p.name);shutil.copy2(p,target);images.append(dict(file=target.name,source=str(p),sha256=sha(p),actually_viewed=True))
archive=A/'raw-evidence.zip';assert not archive.exists();entries=[]
folders=[('native/'+p.name,p) for p in sorted(B.glob('aaa70-*')) if p.is_dir()]+[('control/'+p.name,p) for p in sorted((R/'gates/mcp').glob('aaa70-coast-transition-*')) if p.is_dir()]
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=3) as z:
 for prefix,folder in folders:
  for p in sorted(folder.rglob('*')):
   if p.is_file() and '__pycache__' not in p.parts and p.suffix!='.pyc':
    name=prefix+'/'+p.relative_to(folder).as_posix();z.write(p,name);entries.append(dict(file=name,bytes=p.stat().st_size,sha256=sha(p)))
with zipfile.ZipFile(archive) as z:
 assert len(z.namelist())==len(entries)==len(set(z.namelist()))
 for row in entries:
  with z.open(row['file']) as f:assert hashlib.file_digest(f,'sha256').hexdigest()==row['sha256']
write(A/'evidence-manifest.json',dict(result='AAA70_EVIDENCE_RETAINED',archive=archive.name,sha256=sha(archive),entries=entries,viewed_images=images,whole_goal_accepted=False))
write(H/'evidence-index.json',dict(audit=str(A),manifest_sha256=sha(A/'evidence-manifest.json'),images=images,fresh_reload_verified=True,whole_goal_accepted=False))
note='''**AAA70 — shallower coastal rock shelf authored; trials remain unassigned.**
Previous890b1c15 was PROGRESS. Wider west/east/oblique entrance review rejects
CoastExtinction02 alone as the final solution: the coast is cleaner but clear shallows
nearly disappear. Do not package that as reference completion. Source CoastShelf02
adds a real connected limestone bench starting at-1.6m, grading to-46m; variable
width20.54-55.46m,720radial profiles/64steps,92,160triangles. Accepted terrain untouched.
It underlaps2m; every sampled centre entrance vertex is-46m. These are limited
source/vertical-ray checks, not full aircraft-volume or played-route acceptance.
Blender15900 saved/reopened source31f315bf…; native13000 imported exact positions,
normal error.382573deg/UV1.91e-6.72collision probes max error.004132cm.
Shelf uses existing LagoonShore01 limestone material. ClearShelf03 changes exterior
vertical response to3-9m; ClearShelf04 to6-18m.04 retains more turquoise/rock visibility,
but the pale continuous bench, hard oblique boundary and bright entrance patch need
further work. Neither material/shelf combination passes final reference art review.
14stills viewed (2transient captures lack water, warmed replacements retained).
51native coast-motion frames retained; only005/025/048inspected. No performance,
aircraft/headset or complete temporal acceptance this turn; AAA69timings do not
measure this new92,160triangle mesh. Aerial lagoon remains intact in inspected view.
6packages saved/fresh-verified by14064 with exact hashes, including unused FBX-import
material. Original594actor world/map restored.473unique protected files/492pin rows,
31external files and2launch selectors exact. All3Unreal owners and Blender closed.
Both launchers remainAAA66 new-island-canopy-1; jetty18.5m/82boards preserved.
**Next:** sculpt CoastShelf02 into irregular connected fractured ledges and deeper
pockets so it no longer reads as a uniform pale collar. Keep all terrain above water
and entrance/jetty envelopes unchanged. Review with ClearShelf04; distinguish geometry
and material/partial-coverage effects at the bright entrance patch and oblique edge.
Do not add disconnected bright scattered rocks or hide the whole coast under dark water.
Then measure geometry+water cost, fresh-save and package only a coherent art revision.
Read coast-transition-v001/AUTHORING.md and
[review/evidence](../audits/new-island/2026-09-21-coast-transition/README.md).
NI-V56-BED-01 and NI-V56-CANOPY-01 OPEN. Full NI-AAA ACTIVE; PROGRESS, no blocker.
'''
p=R/'docs/goals/GAME-STATE.md';s=p.read_text(encoding='utf-8');start=s.index('**AAA70 in progress');end=s.index('**AAA69 —',start);s=s[:start]+note+'\n'+s[end:];s=s.replace('AAA69 water-only candidate retained unassigned, wider coast review next.','AAA70 shallower rock shelf retained unassigned, fractured seabed refinement next.');p.write_text(s,encoding='utf-8')
p=R/'docs/goals/NEW-ISLAND-PROMPT.md';s=p.read_text(encoding='utf-8');start=s.index('**AAA69 —');p.write_text(s[:start]+note+'\n'+s[start:],encoding='utf-8')
author='''# Coast transition — AAA70 retained source/native trial

'''+note+'''
## Operations and evidence limits

Source/native changes used official Blender Lab MCP and serial Unreal MCP. No other
GPU owner overlapped. No C++/Blueprint changes. Material recompilation returned no
errors for ClearShelf03/04. Engine logs separately report a D3D11 compiler error for
/Engine/BufferVisualization/CustomDepthWorldUnits, not either water material. This
debug-material failure is not concealed as an all-engine shader pass. Two first
captures lacked water; warmed captures restore it. Cause not exhaustively proved.

Source recipe source.py, saved CoastShelf02 blend and FBX, exact export arrays and
contact proof retained. First author request failed the maximum-height assertion
before mesh creation. Tapering the smallest inner relief corrected it; the gate was
not weakened. Actual maximum height remains-1.6m. Subtle sine relief is insufficient
for the reference's broken rock masses; do not call it finished geological detail.
Source inspection found all5original material slots; slot0Island02_rock was selected.
Unreal assigns existing MI_LagoonShore01, not imported unused Island02_rock.uasset.

Native helper IMPORT is one-shot and guarded. APPLY requires matching verified
triangle count. A future owner must INSPECT the production world first. Existing
source-manifest/native-fidelity now describe02, superseding initial copied01 data.
Raw receipts before the final capture-label correction may say Shelf01: that state
label was stale. The actual mesh was SM_Island02_CoastShelf02, proved by import/APPLY;
later captures explicitly record the mesh path. Use only source geometry from02.
Do not rerun prepare.py, prepare-source.py or author() over this checkpoint.

New shaders duplicate02 and change only the raw exterior vertical smoothstep range;
all recorded other graph fields match. No bathymetry update was made. Existing
partial-coverage atlas formulas may still affect the entrance shelf. No full shader
semantics, whole-scene clearance or reference-grade acceptance is implied.
Original map SHA5a708f1c4dcf489d1563ee6ce19b29302ab48872d32b4949816de3c8bedb6491.

The new shelf is 46,800vertices/92,160triangles; measured depth/width and source
contact checks are geometric evidence only. Review all new underwater shapes with
real water before retaining them. Avoid a continuous smooth ring of constant-height
or uniformly coloured ledges. Preserve source02 and native02 as rollback trial.
Current next stage needs connected uneven rock masses, stepped fracture/depression
relief and material breakup based on actual geometry; then island-wide integration.
No new package or launcher change; full trees/beach/water art, performance, played
arrival/taxi/escape and final user refinement remain open.
'''
(H/'AUTHORING.md').write_text(author,encoding='utf-8')
write(H/'visual-review.json',dict(decision='retain_unassigned_for_further_sculpting',coast_extinction02_alone='Insufficient clear shallows; not selected for promotion',shelf02_clear04='Wider visible connected shelf; too uniform/pale with oblique edge and bright entrance patch',actually_viewed_stills=14,transient_stills=2,actually_viewed_motion_frames=[5,25,48],whole_goal_accepted=False))
(A/'README.md').write_text('# Shallower coastal shelf trial — AAA70\n\n'+note+'\n![ClearShelf04 coast: visible but too uniform](aaa70-clear04-coast-1-coast.png)\n\n![Entrance: bright patch remains](aaa70-clear04-entrance-1-entrance.png)\n\n'+str(len(entries))+' raw records.14stills and3sampled motion frames viewed;51motion frames retained. Not a playable delivery.\n',encoding='utf-8')
print(json.dumps(dict(raw_records=len(entries),viewed_images=len(images),packages=6,preservation='PASS')))
