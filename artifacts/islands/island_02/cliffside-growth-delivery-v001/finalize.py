"""Archive the actual packaged review and advance the persistent full art goal."""
from pathlib import Path
import json,hashlib,shutil
H=Path(__file__).parent;R=H.parents[3];A=R/'docs/audits/new-island/2026-09-22-cliffside-delivery';run=R/'gates/journey-package/runtime-cliffside-review-1';motion=run.with_name('runtime-cliffside-motion-1')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert read(H/'launcher-selection.json')['result']=='CURRENT_INTEGRATED_BUILD_SELECTED';assert read(H/'ownership-released.json')['result']=='ALL_AUTHORING_OWNERS_RELEASED'
assert read(run/'visual-review.json')['result']=='PACKAGED_INTEGRATED_VISUALLY_REVIEWED';assert read(motion/'visual-review.json')['result']=='PACKAGED_MOTION_SAMPLES_REVIEWED'
A.mkdir(exist_ok=True);archived=[]
for base,names in [(run,['ledge_close.png','inner_wall.png','whole_island.png','home_water.png','metrics.json','visual-review.json','result.json','startup-contract.json','combat-startup.json']),(motion,['wall-000.png','wall-090.png','wall-179.png','motion-metrics.json','visual-review.json','result.json'])]:
 for name in names:
  src=base/name;dest=A/(('motion-' if base==motion else 'runtime-')+name);shutil.copy2(src,dest);archived.append(dict(source=str(src),audit=dest.relative_to(R).as_posix(),sha256=sha(src)))
src=Path('D:/SeaplaneVR-Authoring/new-island/art-native/aaa103-fresh-ledge-1/ledge_close.png');dest=A/'fresh-native-ledge.png';shutil.copy2(src,dest);archived.append(dict(source=str(src),audit=dest.relative_to(R).as_posix(),sha256=sha(src)))
(H/'archived-evidence.json').write_text(json.dumps(archived,indent=2)+'\n')
raw=[]
for root in (R/'gates/mcp',Path('D:/SeaplaneVR-Authoring/new-island/art-native')):
 for folder in root.glob('aaa103-*'):
  for p in folder.rglob('*'):
   if p.is_file():raw.append(dict(path=str(p),sha256=sha(p),bytes=p.stat().st_size))
for base in (run,motion):
 for p in base.rglob('*'):
  if p.is_file():raw.append(dict(path=str(p),sha256=sha(p),bytes=p.stat().st_size))
(H/'raw-evidence.json').write_text(json.dumps(dict(files=raw),indent=2)+'\n')
m=read(run/'metrics.json');ms=read(motion/'motion-metrics.json')['sequences'][0];saved=read(H/'production-manifest.json');times=', '.join(x['view']['name']+' '+str(round(x['statistics']['GPUTime']['median'],3))+'ms' for x in m['views']);peaks=', '.join(x['view']['name']+' '+str(round(x['statistics']['FrameTime']['maximum'],3))+'ms' for x in m['views'])
note='''**AAA103 — smaller cliffside growth delivered; NI-AAA ACTIVE / PROGRESS.**
Previous goal turn PROGRESS: AAA102 checkpointb4a8a06c authored/reviewed23 smaller ledge trees.
H103=artifacts/islands/island_02/cliffside-growth-delivery-v001. The playable island now uses
those23 trees at55percent of their former scale, with three downward root-contact adjustments
(-12.5,-30,-2.5cm). Dense rim canopy remains full sized. Existing meshes/materials/custom root
parameters are unchanged. No source reauthoring or native asset imports were necessary.

Production map'''+saved['map_sha256']+'''; BuiltData148e438f exact.
Source102CliffsideGrowth01.blend0c5b1b64 and dependencies are unchanged. Owner9808 saved and
reloaded; fresh2616 verified complete world, source/native references and actual close view.
Both closed. Independent625actor comparison checks all instance arrays against the exact
recipe; maximum scalar discrepancy1.555e-15, with all other observed fields exact. The
rollback JourneyBeforeCliffsideGrowth.umap.rollback preserves prior production620699fa.
Accepted cliffs/caustics, other plants,1855beach stones,15coastal rocks,18.5m jetty,home and
gameplay remain intact. Only noncolliding tree instances changed; no C++/Blueprint changes.

Current source/cook/archive and integrated direct/graph dependencies verified. Four actual
packaged views reviewed:ledge_close,inner_wall,whole_island,home_water;600pose-verified frames
each. Packaged cliffside motion has1200telemetry-verified frames across'''+str(ms['distinct_verified_poses'])+'''distinct poses;
actual samples000/090/179 reviewed. Normal player/aircraft/lowered-gangway and combat startup
pass. These are diagnostic cameras, not a played arrival/taxi, stereo or full temporal review.
GPU medians: '''+times+'''.
Static frame maxima: '''+peaks+'''.
Motion maxima FrameTime'''+str(ms['statistics']['FrameTime']['maximum'])+'''ms/GPU'''+str(ms['statistics']['GPUTime']['maximum'])+'''ms.
Raw tails retained.1600x900D3D11SM5 desktop captures include deferred-command/screenshot costs;
they do not establish stable90Hz or headset performance. No preservation hashing overlapped
the runtime captures. PriorAAA102 reload-heavy timing tails remain unresolved evidence.

Both launchers now select new-island-cliffside-growth-1/archive/Windows. Previous scanned-beach-1
archive retained.569pins,31external,19unrelated and priorAAA85..102checkpoint files preserved.
All editor/build/runtime owners and MCP listeners released. Do not repeat this delivery.

Next substantive art work: coherent cliffside/shore vegetation grouping, using actual broad
and near views against compact references. The size mismatch is improved; isolated repeated
tree silhouettes, rudimentary small-plant shapes and sparse repetitive beach grass remain.
Inspect existing SmallPlants/Understorey02 source and material/LOD history before deciding
replacement or placement changes. Avoid another uniform scale tweak, repeated tuft-density
work (AAA43) or blindly adding understorey (AAA91/92). Preserve the accepted cliff geometry,
current caustics/water, flight/taxi/escape envelopes and functioning short jetty.
NI-V56-BED-01 entrance contrast, initial streaming, played arrival/taxi/escape, stereo budgets
and final user visual review remain open. FullAAA01..08 goal remains active.
Read H103/AUTHORING.md and docs/audits/new-island/2026-09-22-cliffside-delivery/.
'''
(H/'RESUME.md').write_text(note,encoding='utf-8');(A/'README.md').write_text(note,encoding='utf-8')
(H/'AUTHORING.md').write_text('''# AAA103 cliffside growth delivery

This stage integrates the reviewed AAA102 candidate, not a new vegetation prototype.
candidate.json pins the105400byte source and23 explicit instance changes. Seven existing
TwigContinuity crown variants are reused. Source102 contains all fourLOD foundation checks
and the three minimal downward contact corrections. No new meshes or materials are imported.

native-pilot.py uses serial official Unreal MCP. OPEN inspects original625actor production;
SELECT_CANDIDATE marks only the selected actors/components modified and applies each pose
once. PROMOTE_IN_PLACE retains a byte-exact rollback, saves current level in place and reloads.
It verifies the source-derived23 changes, all unaffected fields and save persistence. Repeated
matrix roundtrips are avoided. verify-scope.py independently checks every selected/unselected
instance array within1e-10, masks only derived transform hashes after that check, and compares
the rest of the complete world exactly. Serialized transforms differ from intended arithmetic
by at most1.555e-15; no visibility, collision, shader or root custom data changes are allowed.
Fresh editor2616 separately opens and verifies production; its actual close capture is archived.
An initial second-editor launch correctly refused because owner9808 was still closing. The
same pending editor was allowed to exit normally; no duplicate owner was started.

The Development build uses the existing owned package pipeline with no C++/Blueprint changes.
verify-cook.py retains644 direct/material-graph dependencies; full package integrity uses the
source/cook/staged/archive receipt. Actual four-view and moving runtime review precede launcher
selection. Only normal startup is checked for gameplay: it is not a flown seaplane journey.
Old launcher/archive remains available. The19 unrelated files, including combat work and
generated build-order logs, are preserved against immediate prebuild hashes, not reset toGit.

The motion path follows the actual source102 cliffside review with180 interpolated poses;
it is not the older stationary caustic-wall diagnostic. Native1200frame telemetry checks>=140
visited poses. Only000/090/179 image samples are visually inspected. Capture/DEFER overhead and
raw frame tails remain part of evidence. No VR90Hz, full-frame temporal or user acceptance claim.

Fresh review: launch-owned.ps1 with a new numbered owner, discover/describe NewIslandTools,
CLIFFSIDE_DELIVERY1_OPEN_PRODUCTION, VERIFY_ASSETS, VIEW_*, CLOSE. Never repeat PROMOTE_IN_PLACE
once production-manifest exists. RESUME.md owns next art work; full NI-AAA remains active.
''',encoding='utf-8')
p=R/'docs/goals/GAME-STATE.md';s=p.read_text(encoding='utf-8');a=s.index('**AAA103 LIVE');b=s.index('**AAA102 —',a);s=s[:a]+note+'\n'+s[b:];s=s.replace('**NI-AAA priority: integrate reviewed AAA102 cliffside tree scale/contact candidate.**','**NI-AAA priority: AAA103 cliffside trees delivered; coherent vegetation transitions next.**',1);p.write_text(s,encoding='utf-8')
p=R/'docs/goals/NEW-ISLAND-PROMPT.md';s=p.read_text(encoding='utf-8');a=s.index('**AAA102 —');p.write_text(s[:a]+note+'\n'+s[a:],encoding='utf-8')
p=R/'.gitattributes';s=p.read_text(encoding='utf-8')
for pattern in ('artifacts/islands/island_02/cliffside-growth-delivery-v001/*.gz','artifacts/islands/island_02/cliffside-growth-delivery-v001/*.rollback','docs/audits/new-island/2026-09-22-cliffside-delivery/*.png'):
 line=pattern+' filter=lfs diff=lfs merge=lfs -text'
 if line not in s:s+='\n'+line+'\n'
p.write_text(s,encoding='utf-8');print(json.dumps(dict(archived=len(archived),raw=len(raw),map_sha256=saved['map_sha256'],whole_goal_accepted=False)))
