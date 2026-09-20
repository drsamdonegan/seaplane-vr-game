"""Retain the fractured shelf trial and its actual native evidence after clean restoration."""
from pathlib import Path
import json,hashlib,zipfile,shutil,subprocess
H=Path(__file__).parent;R=H.parents[3];A=R/'docs/audits/new-island/2026-09-21-coast-fracture';B=Path('D:/SeaplaneVR-Authoring/new-island/art-native')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(p,v):p.write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
assert not subprocess.check_output(['powershell','-NoProfile','-Command',"Get-Process | Where-Object { $_.ProcessName -match '^(UnrealEditor|Blender|SeaplaneVR)' } | Select-Object -ExpandProperty Id"],text=True).strip()
saved=read(H/'assets-verified-4752.json');fresh=read(H/'assets-verified-23872.json');assert saved['packages']==fresh['packages'];assert len(fresh['packages'])==2
baseline=read(H/'baseline.json');pins=read(H/'protected-before.json')
for row in pins+baseline['external_files']:
 p=Path(row['path']);p=p if p.is_absolute() else R/p;assert sha(p)==row['sha256'],str(p)
for row in baseline['selectors']:assert sha(Path(row['config']))==row['after_sha256']
for path,digest in fresh['packages'].items():assert sha(R/'unreal/SeaplaneVR/Content'/path)==digest
source=read(H/'source-manifest.json');assert sha(Path(source['source']))==source['source_sha256'];assert sha(Path(source['fbx']))==source['fbx_sha256'];assert sha(H/'native-expectations.npz')==source['expectations_sha256']
assert read(H/'native-fidelity.json')['triangles']==source['triangles']==92160
assert read(H/'source-scope.json')['result']=='COAST_FRACTURE_SOURCE_SCOPE_PASS'
assert read(H/'collision-proof.json')['result']=='COAST_COLLISION_PASS'
write(H/'preservation.json',dict(result='COAST_FRACTURE_PRESERVATION_PASS',protected_rows=len(pins),protected_unique=len({x['path'] for x in pins}),external=len(baseline['external_files']),selectors=2,trial_packages=2,production_map_exact=True,source_exact=True,whole_goal_accepted=False))
for i in (1,2):assert read(B/f'aaa71-close-{i}'/'result.json')['result']=='COAST_NATIVE_CLOSED'
assert read(H/'source-closed.json')['result']=='COAST_SOURCE_CLOSED'
write(H/'ownership-released.json',dict(result='ALL_OWNERS_RELEASED',native=[4752,23872],blender=[22840],production_restored=True,whole_goal_accepted=False))
motion='aaa71-fracture-motion-coast-1';receipt=read(B/motion/'result.json');assert receipt['result']=='WATER_MOUTH1_MOTION_RESTORED';frames=read(B/motion/'capture-times.json');assert len(frames)==50
write(H/'motion-review.json',dict(run=motion,frames=len(frames),actually_viewed=[5,25,47],result=receipt['result'],findings='Connected fractured rock sections remain visible in turquoise shallows; at lower angles ripples and reflections increasingly cover the rock. Three sampled frames only; not all-frame or gameplay acceptance.',transport_note='Capture client exited0 after successful restore and reported Session termination failed:202 during MCP session cleanup. Fresh native calls subsequently succeeded; this is retained rather than hidden.',scope='Native editor camera motion only. No aircraft, physics, headset or complete temporal review.'))
timing=read(H/'timing-summary.json');assert timing['result']=='COAST_FRACTURE_ABAB_METRICS_VERIFIED';assert len(timing['phases'])==4 and all(p['frames']==600 for p in timing['phases'])
stills=[('fracture-coast','coast'),('fracture-entrance','entrance'),('fracture-aerial','aerial'),('fracture-dry-entrance','entrance'),('original-dry-entrance','entrance'),('fracture-west','west'),('fracture-timing-camera','coast'),('fracture-east','east')]
images=[]
for run,view in stills:
 p=B/f'aaa71-{run}-1'/f'{view}.png';target=A/(p.parent.name+'-'+p.name);assert p.exists() and not target.exists();shutil.copy2(p,target);images.append(dict(file=target.name,source=str(p),sha256=sha(p),actually_viewed=True,water_hidden='dry' in run,shelf_hidden=run=='original-dry-entrance'))
for index in (5,25,47):
 p=B/motion/f'native-{index:03d}.png';target=A/(p.parent.name+'-'+p.name);shutil.copy2(p,target);images.append(dict(file=target.name,source=str(p),sha256=sha(p),actually_viewed=True))
archive=A/'raw-evidence.zip';assert not archive.exists();entries=[]
folders=[('native/'+p.name,p) for p in sorted(B.glob('aaa71-*')) if p.is_dir()]+[('control/'+p.name,p) for p in sorted((R/'gates/mcp').glob('aaa71-coast-fracture-*')) if p.is_dir()]
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=3) as z:
 for prefix,folder in folders:
  for p in sorted(folder.rglob('*')):
   if p.is_file() and '__pycache__' not in p.parts and p.suffix!='.pyc':
    name=prefix+'/'+p.relative_to(folder).as_posix();z.write(p,name);entries.append(dict(file=name,bytes=p.stat().st_size,sha256=sha(p)))
with zipfile.ZipFile(archive) as z:
 assert len(z.namelist())==len(entries)==len(set(z.namelist()))
 for row in entries:
  with z.open(row['file']) as f:assert hashlib.file_digest(f,'sha256').hexdigest()==row['sha256']
write(A/'evidence-manifest.json',dict(result='AAA71_EVIDENCE_RETAINED',archive=archive.name,sha256=sha(archive),entries=entries,viewed_images=images,whole_goal_accepted=False))
write(H/'evidence-index.json',dict(audit=str(A),manifest_sha256=sha(A/'evidence-manifest.json'),images=images,fresh_reload_verified=True,whole_goal_accepted=False))
note='''**AAA71 — fractured submerged limestone authored and fresh-verified; not yet delivered.**
Previous e3b6d750 was PROGRESS. CoastShelf03 replaces the smooth shelf02 relief with
irregular connected blocks, deep joints and pockets. Same46,800vertices/92,160triangles,
XY/topology and inner/outer boundary as02;42,147heights changed, maximum raise1.546m,
lower14.276m. Highest point-1.6m; sampled centre entrance vertices stay-46m.
Accepted above-water terrain source remains exact. This is source/vertical-ray scope,
not a full aircraft-volume or played-route clearance pass.
Blender22840 saved/reopened03 source08baf64b…; native4752 exact imported positions,
normal error.377424deg/UV1.91e-6;72complex traces max error.004834cm.
Existing LagoonShore01 limestone and retained ClearShelf04 water are used unchanged.
Actual west/coast views and3sampled motion frames show substantially better broken
rock sections through turquoise water. Aerial lagoon intact. East retains a strong
continuous teal band. Oblique entrance still has a bright shelf patch and abrupt edge.
Water-hidden entrance keeps the bright patch; hiding shelf03 then removes it.
Thus the patch exists on the new shelf's lit surface; water is not necessary for it.
This does NOT identify the exact lighting/material cause or explain the oblique boundary.
8stills viewed,50native motion frames retained/005,025,047viewed. Capture client
reported session-cleanup202 after successful motion restoration; subsequent MCP worked.
ABAB600frames each compares original water+shelf hidden against03+ClearShelf04:
GPU medians10.491/10.622/10.506/10.608ms; p9512.381/12.514/12.367/12.466ms.
About.1ms median candidate overhead at this one mono camera,2additional draw calls.
First baseline includes a760.868ms frame/743.537ms GPU outlier; raw rows retained.
No VR90, whole-scene or gameplay performance acceptance.
2new packages (mesh and unused FBX material) saved/fresh-verified by23872, exact hashes.
Original594actor world/map restored.482unique protected files/501pin rows,31external
files and2selectors exact. Both native owners and Blender closed. Both launchers remain
AAA66 new-island-canopy-1. Jetty18.5m/82uneven split boards remains delivered.
**Next:** keep03 as the working shelf. At the retained oblique entrance camera, locate
the bright patch on the actual mesh; refine its exposed cap/depth and local shading
only after that inspection. Separately diagnose the abrupt entrance water transition
with03 and current ClearShelf04, preserving the transparent rock read elsewhere.
Do not repeat the earlier whole-water darkening controls or rebuild the accepted cliffs.
Then integrate/review the coast with the lagoon, beach and canopy; save/fresh/package
when coherent. Current trial is unassigned, no production map save or new package.
Read coast-fracture-v001/AUTHORING.md and
[review/evidence](../audits/new-island/2026-09-21-coast-fracture/README.md).
NI-V56-BED-01/NI-V56-CANOPY-01 and full NI-AAA remain OPEN/ACTIVE. PROGRESS, no blocker.
'''
p=R/'docs/goals/GAME-STATE.md';s=p.read_text(encoding='utf-8');start=s.index('**AAA71 in progress');end=s.index('**AAA70 —',start);s=s[:start]+note+'\n'+s[end:];s=s.replace('AAA70 shallower rock shelf retained unassigned, fractured seabed refinement next.','AAA71 fractured rock shelf retained unassigned; entrance integration next.');p.write_text(s,encoding='utf-8')
p=R/'docs/goals/NEW-ISLAND-PROMPT.md';s=p.read_text(encoding='utf-8');start=s.index('**AAA70 —');p.write_text(s[:start]+note+'\n'+s[start:],encoding='utf-8')
author='''# Fractured coastal shelf — AAA71 retained source/native trial

'''+note+'''
## Reproduction and limits

Source authoring used official Blender Lab MCP; native import/preview used serial
Unreal MCP. One GPU owner at a time. No C++, Blueprint or new shader changes.
Source03 and FBX are versioned new assets; source02 and accepted ShorelineForm01
remain rollback. Do not rerun prepare.py, prepare-source.py or author() over them.
Source uses irregular8.5m Voronoi rock domains,1-4m joints and deeper pockets, tapered
to the preserved shelf boundaries. The outer edge remains-46m. A profile corridor
is not a substitute for the aircraft's full moving collision volume.

Native03 uses existing MI_LagoonShore01, not the unused imported Island02_rock asset.
No new water graph: ClearShelf04 is inherited unchanged from AAA70, with original
production bathymetry. All retained water graphs/parents were compared on each verify.
IMPORT is one-shot; future owners INSPECT original world before APPLY. Restore before
CLOSE; diagnostic visibility and console overrides must be restored explicitly first.
Raw capture records identify the selected mesh even for diagnostic captures with that
mesh hidden. Use preceding SHELF_HIDE/WATER_HIDE receipts and image manifest flags.

Native motion is a finite editor camera move, not a flown or taxied aircraft. The
50raw frames are retained; only005/025/047 were actually inspected. Timing's baseline
keeps the trial actor present but hidden; it compares rendering, not collision/gameplay
cost or a packaged build.600frames per phase, same camera; raw baseline hitch retained.

The new coastal rock forms are progress, not final reference matching. The bright
entrance patch is geometry-lit even without sea rendering. Native debug only hides
visibility, then restores exact tracked component properties. Do not infer that the
whole entrance boundary is fixed or solely caused by shelf geometry. Above-water
cliffs are user-accepted and unchanged. All trees/beach/water integration, actual
arrival/taxi/escape, broad performance and final user visual refinement remain open.
'''
(H/'AUTHORING.md').write_text(author,encoding='utf-8')
write(H/'visual-review.json',dict(decision='retain_shelf03_as_working_geometry_unassigned',coast='Improved irregular connected rock read through turquoise shallows',east='Strong continuous teal band remains',entrance='Bright lit shelf patch and abrupt oblique water transition remain',diagnostic='Patch remains with water hidden, disappears when shelf hidden; no complete lighting/material root cause claim',actually_viewed_stills=8,actually_viewed_motion_frames=[5,25,47],whole_goal_accepted=False))
(A/'README.md').write_text('# Fractured submerged limestone — AAA71\n\n'+note+'\n![Fractured coast through water](aaa71-fracture-coast-1-coast.png)\n\n![Entrance still needs integration](aaa71-fracture-entrance-1-entrance.png)\n\n![Water hidden: patch remains on shelf](aaa71-fracture-dry-entrance-1-entrance.png)\n\n'+str(len(entries))+'raw records;8stills and3sampled motion frames viewed.50motion frames retained. Not a playable delivery.\n',encoding='utf-8')
print(json.dumps(dict(raw_records=len(entries),viewed_images=len(images),packages=2,preservation='PASS')))
