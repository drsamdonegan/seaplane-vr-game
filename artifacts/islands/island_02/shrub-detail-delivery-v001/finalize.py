"""Archive delivered evidence and persist the full AAA goal's next art work."""
from pathlib import Path
import json,hashlib,shutil
H=Path(__file__).parent;R=H.parents[3];A=R/'docs/audits/new-island/2026-09-22-shrub-delivery';D=R/'gates/journey-package';run=D/'runtime-shrub-targeted-review-1';motion=D/'runtime-shrub-targeted-motion-1';baseline=D/'runtime-shrub-baseline-1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(p,v):p.write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
assert read(H/'runtime-retention.json')['result']=='RETAIN_TARGETED_SHRUB_DELIVERY';assert read(H/'launcher-selection.json')['result']=='CURRENT_INTEGRATED_BUILD_SELECTED';assert read(H/'ownership-released.json')['result']=='ALL_AUTHORING_OWNERS_RELEASED';assert read(run/'visual-review.json')['result']=='PACKAGED_INTEGRATED_VISUALLY_REVIEWED';assert read(motion/'visual-review.json')['result']=='PACKAGED_MOTION_SAMPLES_REVIEWED'
A.mkdir(exist_ok=True);archived=[]
for base,names,prefix in [(baseline,['shrub_close.png','whole_island.png','metrics.json'],'baseline-'),(run,['shrub_close.png','inner_wall.png','whole_island.png','home_water.png','metrics.json','result.json','visual-review.json','startup-contract.json','combat-startup.json'],'runtime-'),(motion,['wall-000.png','wall-090.png','wall-179.png','motion-metrics.json','visual-review.json','result.json'],'motion-')]:
 for name in names:
  src=base/name;dest=A/(prefix+name);shutil.copyfile(src,dest);archived.append(dict(source=str(src),audit=dest.relative_to(R).as_posix(),sha256=sha(src)))
src=Path('D:/SeaplaneVR-Authoring/new-island/art-native/aaa105-targeted-fresh-close-view-1/shrub_close.png');shutil.copyfile(src,A/'fresh-native-shrub.png');archived.append(dict(source=str(src),audit=(A/'fresh-native-shrub.png').relative_to(R).as_posix(),sha256=sha(src)));write(H/'archived-evidence.json',archived)
raw=[]
for root in (R/'gates/mcp',Path('D:/SeaplaneVR-Authoring/new-island/art-native')):
 for folder in root.glob('aaa105-*'):
  for p in folder.rglob('*'):
   if p.is_file():raw.append(dict(path=str(p),bytes=p.stat().st_size,sha256=sha(p)))
for base in D.glob('runtime-shrub-*'):
 for p in base.rglob('*'):
  if p.is_file():raw.append(dict(path=str(p),bytes=p.stat().st_size,sha256=sha(p)))
write(H/'raw-evidence.json',dict(files=raw))
m=read(run/'metrics.json');ms=read(motion/'motion-metrics.json')['sequences'][0];saved=read(H/'production-manifest.json');comparisons=read(H/'runtime-comparison.json')['pairs'];times=', '.join(v['view']['name']+' '+str(round(v['statistics']['GPUTime']['median'],3))+'ms' for v in m['views']);deltas=', '.join(v['view']+' '+str(round(v['gpu_delta_ms'],3))+'ms' for v in comparisons if v.get('comparison_run')=='runtime-shrub-matched-old-2')
note='''**AAA105 — fine shrub foliage delivered; NI-AAA ACTIVE / PROGRESS.**
Previous goal turn PROGRESS: AAA104 checkpointf356db26 authored/reviewed fine shrubLOD2.
H105=artifacts/islands/island_02/shrub-detail-delivery-v001. Threemesh references now use the
three saved ShrubDetail_V1Trial assets across420small understorey plants. Fine small sprays replace coarse
large bough cards at intermediate distances; originalLOD0/1/3 andLOD2wood remain exact.
Source ShrubSprays01.blend ac04d9f5 unchanged. No geometry/source reauthoring or C++/BP edits; versioned V2 screen-size trial rejected.

The589larger shrubs keep their original meshes. Initial1009plant V1 integration increased
matched packaged aerialGPU from11.21080 to12.18245ms and was not delivered. FarLOD3 .03
trial V2 did not recover cost consistently. Renderlogs showed480fineLOD2 instances still
rendered. Targeted selection removes2,495,756main-viewLOD2triangles versusV1. NativeABAB
13.931/14.02525/14.001/13.95655ms shows no consistentaddedcost. V2 assets remain a versioned
rejected experiment, unreferenced by production. Full NI-AAA scope remains active.

Production map'''+saved['map_sha256']+'''; BuiltData148e438f exact.
Native25072 saved/reloaded; fresh25304 verifies full625actor world and source/native assets,
with actual close view inspected. Independent whole-world comparison confirms only the
threemesh references changed. All instance transforms/custom data/material overrides and
other observed fields exact; LODscales/forcedlevels/noncolliding states explicitly checked.
Rollback JourneyBeforeShrubDetail.umap.rollback preserves530337ad; JourneyBeforeTargetedShrubs.umap.rollback preservesV1ca59a6c4. Both editors closed.

Current build new-island-shrub-detail-4 source/cook/archive and647integrated dependencies
verified after runtime. Attempt1 failed before native launch because EngineRoot pointed
one level too deep; failedreceipt retained. Correct root=C:/Program Files/Epic Games/UE_5.8.
Attempt3 failed before native launch underPowerShell5.1 (IsPathFullyQualified unavailable).
Attempt4 uses defaultPowerShell7.6.5. Attempt2 remains the rejectedV1 archive.
Four packaged views actually reviewed in order:shrub_close,whole_island,inner_wall,home_water;
600native-pose-verified frames each. Matched prior build baseline close/aerial reviewed.
GPUmedians: '''+times+'''. Deltas against matched-old-2: '''+deltas+'''.
runtime-comparison.json retains both old captures and both V1 captures against current.
Not statistical or90Hz performance acceptance. Native targetedABAB frame maxima18.373/17.713/17.659/18.575ms. Rejected range test retains
first-phase2188.789ms frame spike; do not erase it or claim pacing solved.
Native motion38frames:004/020/036 actually
inspected; lastsample shows righttreeLODdither. Fulltemporal/stereoquality remains open.
Packaged motion1200verifiedframes visits'''+str(ms['distinct_verified_poses'])+'''distinct poses;000/090/179 images
actually inspected among19. Motion maxFrameTime'''+str(ms['statistics']['FrameTime']['maximum'])+'''ms/GPU'''+str(ms['statistics']['GPUTime']['maximum'])+'''ms.
Raw tails retained. All diagnostic renders are1600x900D3D11SM5 mono with screenshot/DEFER
overhead; not playedarrival/taxi, stereo or continuous temporal acceptance. Normal
player/aircraft/lowered-gangway and airborne rival startup pass. No hashing overlapped timing.

Both launchers select new-island-shrub-detail-4/archive/Windows; priorcliffside-growth-1
archive retained. Accepted cliffs/caustics, water, home,1855beach stones,15coastal rocks,
23smaller ledge trees and18.5m rickety jetty remain intact. Prior work/unrelated combat
files preserved; editor/build/runtime owners released. Do not repeat this delivery.

Next substantive art: improve coherent cliffside/shore vegetation grouping using actual
near and broad views against compact references. Fine leaf scale is improved, but repeated
isolated tree silhouettes and sparse repetitive beach grass still fall short. Inspect
current planting pockets/source contact before a distinct composition change. Avoid more
uniform scaling, repeated tuft thickening(AAA43) or blind understoreyfill(AAA91/92).
Preserve accepted cliffs and gameplay. NI-V56-BED-01 entrancecontrast, initialstreaming,
playedarrival/taxi/escape, stereo budgets and final user review remain open. FullAAA01..08
goal stays ACTIVE. Read H105/AUTHORING.md and docs/audits/new-island/2026-09-22-shrub-delivery/.
'''
(H/'RESUME.md').write_text(note,encoding='utf-8');(A/'README.md').write_text(note,encoding='utf-8');p=R/'docs/goals/GAME-STATE.md';s=p.read_text(encoding='utf-8');a=s.index('**AAA105 LIVE');b=s.index('**AAA104 —',a);s=s[:a]+note+'\n'+s[b:];s=s.replace('**NI-AAA priority: AAA104 finer shrubs retained for integration; full art goal active.**','**NI-AAA priority: AAA105 fine shrubs delivered; coherent vegetation grouping next.**');p.write_text(s,encoding='utf-8');p=R/'docs/goals/NEW-ISLAND-PROMPT.md';s=p.read_text(encoding='utf-8');a=s.index('**AAA104 —');p.write_text(s[:a]+note+'\n'+s[a:],encoding='utf-8')
(H/'AUTHORING.md').write_text('''# AAA105 shrub integration and playable delivery

This stage is delivered; do not rerun setup/import/save/package commands.
The final selection integrates H105 candidate.json, derived from AAA104: three component mesh references, using
three saved native assets and ShrubSprays01.blend. It does not reauthor vegetation geometry.
native-pilot.py uses serial official Unreal MCP SHRUB_DELIVERY1_ operations. OPEN inspects
old full625actor world and exactsource/assets; SELECT_CANDIDATE binds the three references.
PROMOTE_IN_PLACE was the rejected all1009plant integration. PROMOTE_TARGETED then saved
the retained420plant selection with separate rollback/candidate snapshots, confirming complete
world and explicitLOD/noncollision settings. OPEN_PRODUCTION verifies fresh saved world.
verify-scope.py independently compares complete world data allowing only three mesh strings.

Package attempt1 failed preflight due installation-root argument, with no native process.
Attempt2 built all1009fine shrubs and revealed an aerialGPUregression. RangeV2 .03 screens
were rejected. Targeted420smallplant selection is the delivery, using only3references.
range-pilot.py PROMOTE_TARGETED saves/reopens with V1rollback and candidate snapshots.
Attempt3 failed pre-native underPowerShell5.1. Attempt4 uses PowerShell7.6.5, UE_5.8root and
an immutable D archive. build-owned.ps1 preserves process receipts;
verify-cook.py checks direct/graph dependencies; reverify-package.py checks full inventories.
restore-build-logs.ps1 restores only two known generated OpenOrder logs from exact prebuild
copies and verifies all19unrelated files. A mapped Windows reader prevented truncating one
log; atomic File.Replace restored the exact prebuild bytes and retained the postcook copy
in the owned control gates aaa105-shrub-package-1 and2. No reader process was killed. No gameplay source or BP changed.

Current/prior packages use matching close/aerial cameras. CSV positions/directions must
match each requested pose across600frames/view. Four newviews plus one1200frame motion
sequence reviewed. Only three selected motion images actually inspected. No full-temporal,
played flight or headset acceptance is implied. Runtime comparison JSON retains measured
deltas and raw tails. Baseline startup warmup/commands and resolution match candidate.

select-build.py only switches two known launcher configs after package,visual,startup,
motion and preservation receipts pass. Old archive remains. All work is versioned under
island_02; GAME-STATE/RESUME retain the full AAA goal and next concrete art direction.
''',encoding='utf-8');print(json.dumps(dict(result='SHRUB_DELIVERY_PERSISTED',raw_files=len(raw),whole_goal_accepted=False)))
