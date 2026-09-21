"""Archive inspected delivery evidence and advance the persistent art queue."""
from pathlib import Path
import json,hashlib,shutil
H=Path(__file__).parent;R=H.parents[3];A=R/'docs/audits/new-island/2026-09-22-beach-stone-delivery'
run=R/'gates/journey-package/runtime-scanned-beach-review-1';motion=run.with_name('runtime-beach-stones-motion-1')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert read(H/'launcher-selection.json')['result']=='CURRENT_INTEGRATED_BUILD_SELECTED'
assert read(H/'ownership-released.json')['result']=='ALL_AUTHORING_OWNERS_RELEASED'
assert read(run/'visual-review.json')['result']=='PACKAGED_INTEGRATED_VISUALLY_REVIEWED'
assert read(motion/'visual-review.json')['result']=='PACKAGED_MOTION_SAMPLES_REVIEWED'
A.mkdir(exist_ok=True);rows=[]
for base,names in [(run,['pebble_close.png','beach_detail.png','shore.png','home_water.png','metrics.json','visual-review.json','result.json','startup-contract.json','combat-startup.json']),(motion,['waterline-000.png','waterline-090.png','waterline-179.png','motion-metrics.json','visual-review.json','result.json'])]:
 for name in names:
  src=base/name;dest=A/(('motion-' if base==motion else 'runtime-')+name);shutil.copy2(src,dest);rows.append(dict(source=str(src),audit=dest.relative_to(R).as_posix(),sha256=sha(src)))
native=Path('D:/SeaplaneVR-Authoring/new-island/art-native/aaa101-fresh-pebbles-1/pebble_close.png');shutil.copy2(native,A/'fresh-native-pebble-close.png');rows.append(dict(source=str(native),audit=(A/'fresh-native-pebble-close.png').relative_to(R).as_posix(),sha256=sha(native)))
(H/'archived-evidence.json').write_text(json.dumps(rows,indent=2)+'\n')
raw=[]
for root,pattern in [(R/'gates/mcp','aaa101-*'),(Path('D:/SeaplaneVR-Authoring/new-island/art-native'),'aaa101-*')]:
 for folder in root.glob(pattern):
  for p in folder.rglob('*'):
   if p.is_file():raw.append(dict(path=str(p),sha256=sha(p),bytes=p.stat().st_size))
for base in (run,motion):
 for p in base.rglob('*'):
  if p.is_file():raw.append(dict(path=str(p),sha256=sha(p),bytes=p.stat().st_size))
(H/'raw-evidence.json').write_text(json.dumps(dict(files=raw),indent=2)+'\n')
m=read(run/'metrics.json');ms=read(motion/'motion-metrics.json')['sequences'][0]['statistics'];saved=read(H/'production-manifest.json')
times=', '.join(x['view']['name']+' '+str(round(x['statistics']['GPUTime']['median'],3))+'ms' for x in m['views'])
peaks=', '.join(x['view']['name']+' '+str(round(x['statistics']['FrameTime']['maximum'],3))+'ms' for x in m['views'])
note='''**AAA101 — scanned beach stones and matching contact delivered; NI-AAA ACTIVE / PROGRESS.**
Previous turn PROGRESS: AAA100 checkpoint272072e3 prepared/reviewed source02 and matching AO.
Current beach uses irregular scan-derived limestone chips plus one rounded prototype,
preserving all1855 placements and their existing material. Matching baked ground contact
removes stale old stone halos. Original planar-cut candidate01 and no-AO diagnostic remain
unassigned. Source100 source/native assets are exact; no repeated authoring/import/bake.

Saved production map'''+saved['map_sha256']+'''; BuiltData148e438f exact.
Full625actor comparison proves only four dry-pebble mesh and terrain1&3 material references
changed. Owner22876 saved/reloaded; fresh23064 verified assets/world and actual close view.
Both closed. Accepted cliffs/caustics,1757plants,15coastal rocks,18.5m jetty, home and gameplay
remain exact. Rollback JourneyBeforeBeachStones.umap.rollback preserves2134beaf map.

Current package source/cook/archive and integrated direct/graph dependencies verified.
Four actual packaged views reviewed,600pose-verified frames each. Packaged beach motion
has1200telemetry-verified frames; actual image samples000/090/179 reviewed. Normal initial
player/aircraft/lowered-gangway and combat startup pass. This is not a played arrival.
GPU medians: '''+times+'''.
Static FrameTime maxima: '''+peaks+'''.
Motion maximum FrameTime'''+str(ms['FrameTime']['maximum'])+'''ms and GPU'''+str(ms['GPUTime']['maximum'])+'''ms.
Raw tails retained.1600x900D3D11SM5 desktop diagnostics do not establish stable90Hz or VR.
Read-only preservation hashing overlapped the static capture; it is not an isolated benchmark.
Motion capture retains240frames initial settling; not a streaming correction.

Both launchers now select new-island-scanned-beach-1/archive/Windows. Previous beach-light-1
archive retained.569pins,31external,19unrelated and priorAAA85..100checkpoint files preserved.
All authoring/build/runtime owners and MCP listeners released. No C++/Blueprint changes.

Next substantive art work: inspect whole-scene beach/water/woodland composition against
the compact references and address the largest remaining visible gap. Stone shape/contact
is now delivered; avoid another micro-tint/stone iteration. Sparse repetitive beach grass
and weakly integrated vegetation transitions remain. Prefer a coherent composition pass
after inspecting actual source placements, shoreline paths and light/material conditions.
AAA43 already tripled each of283 BeachTufts02 clumps using shorter rotated scan copies;
AAA23 already reduced heights. Read those AUTHORING files; do not repeat their density/
width/scale experiments. Evaluate grouping and integration in broad views first.
Preserve the accepted cliff geometry, existing caustics, route envelopes and current water.
NI-V56-BED-01 entrance contrast, initial arrival streaming, played arrival/taxi/escape,
stereo performance and final user visual review remain open. FullAAA01..08 remains active.

H101=artifacts/islands/island_02/beach-stone-delivery-v001; read AUTHORING.md/RESUME.md and
docs/audits/new-island/2026-09-22-beach-stone-delivery/. Do not repeat completed promotion,
build/capture/selector operations. Fresh native uses BEACH_STONE_DELIVERY1_OPEN_PRODUCTION,
VERIFY_ASSETS,VIEW_*,CLOSE serially through Unreal MCP with a new owned editor session.
'''
for name in ('final-note.md','RESUME.md'):(H/name).write_text(note,encoding='utf-8')
(A/'README.md').write_text(note,encoding='utf-8')
(H/'AUTHORING.md').write_text('''# AAA101 scanned beach delivery

Source/art work is in beach-limestone-v001 (AAA100). This stage integrates its reviewed
candidate02 and matching contact MI into the existing map. No new artistic variation.
scope-verification.json compares the complete625actor observations against exactly four
HISM mesh references and two terrain material slots. All1855 instance poses stay exact;
the stones remain non-colliding. The terrain geometry and collision are untouched.

Native mutations use serial Unreal MCP. native-pilot.py explicitly saves a map rollback,
saves the changed level, reloads it, compares the world, and verifies seven asset hashes.
Fresh editor rechecks imported render positions/topology/normals and the material graph.
Its render-buffer proofs are written here; the prior AAA100 checkpoint remains unchanged.

Build archive: D:/SeaplaneVR-Builds/new-island-scanned-beach-1/archive/Windows.
Owned wrapper receipts: gates/journey-package/build-new-island-scanned-beach-1.
Runtime static and motion receipts: runtime-scanned-beach-review-1 and
runtime-beach-stones-motion-1. The initial old static/build name was already occupied by
historicalAAA40 work; its preparation refused before mutation. Unique scanned-beach names
were adopted and historical folders preserved. No failed build or capture was restarted.
An early UTF8 state-read and startup connection retry made no scene mutations.

verify-cook.py includes saved scene references, all seven stone/contact packages, their
contact material texture graph, prior water/cliff/leaf graphs and combat startup assets.
reverify-package.py checks the complete source/cook/archive after runtime. No new C++ or
Blueprint was changed, so no new code-specific test campaign is claimed. Native startup
and full observed scene/collision invariants are the scoped regressions for this art change.

Only images named in visual-review.json were inspected.600fixed-camera frames per view
and1200moving diagnostic frames have position/direction telemetry. No flown route, player
input, stereo, VR90Hz or full temporal acceptance is inferred. Raw timing tails remain.
Read-only protected-file hashing overlapped the static capture; static timings are not an
isolated benchmark. Motion timing includes screenshot/deferred-command overhead and retains
the183.1423ms frame peak. The public selectors change only after visual, archive, startup, motion and preservation
receipts pass. Previous archive and map rollback remain. Final whole-goal acceptance open.
''',encoding='utf-8')
state=R/'docs/goals/GAME-STATE.md';s=state.read_text(encoding='utf-8');i=s.index('**AAA101 LIVE');j=s.index('**AAA100 —',i);s=s[:i]+note+'\n'+s[j:];s=s.replace('**NI-AAA priority: integrate freshly reviewed AAA100 beach stones and matching contact.**','**NI-AAA priority: AAA101 beach stones delivered; coherent vegetation/shore composition next.**',1);state.write_text(s,encoding='utf-8')
p=R/'docs/goals/NEW-ISLAND-PROMPT.md';s=p.read_text(encoding='utf-8');i=s.index('**AAA100 —');p.write_text(s[:i]+note+'\n'+s[i:],encoding='utf-8')
attrs=R/'.gitattributes';s=attrs.read_text(encoding='utf-8')
for pattern in ('artifacts/islands/island_02/beach-stone-delivery-v001/*.rollback','artifacts/islands/island_02/beach-stone-delivery-v001/*.gz','docs/audits/new-island/2026-09-22-beach-stone-delivery/*.png'):
 line=pattern+' filter=lfs diff=lfs merge=lfs -text'
 if line not in s:s+='\n'+line+'\n'
attrs.write_text(s,encoding='utf-8')
print('Final delivery evidence and persistent queue written.')
