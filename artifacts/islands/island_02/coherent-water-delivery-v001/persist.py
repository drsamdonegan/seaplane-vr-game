"""Record only completed integrated delivery evidence; retain the full AAA goal."""
from pathlib import Path
import json,hashlib,shutil,zipfile
H=Path(__file__).parent;R=H.parents[3];A=R/'docs/audits/new-island/2026-09-21-coherent-water-delivery';B=Path('D:/SeaplaneVR-Authoring/new-island/art-native');run=R/'gates/journey-package/runtime-coherent-water-review-1';motion=run.with_name('runtime-coherent-water-motion-1');build=run.with_name('build-new-island-coherent-water-1')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def write(p,x):p.write_text(json.dumps(x,indent=2)+'\n',encoding='utf-8')
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert read(H/'launcher-selection.json')['result']=='CURRENT_INTEGRATED_BUILD_SELECTED'
assert read(H/'ownership-released.json')['result']=='ALL_OWNERS_RELEASED'
assert read(H/'preservation.json')['result']=='INTEGRATED_PRESERVATION_PASS'
assert read(run/'visual-review.json')['result']=='PACKAGED_INTEGRATED_VISUALLY_REVIEWED'
assert read(motion/'visual-review.json')['result']=='PACKAGED_MOTION_SAMPLES_REVIEWED'
metrics=read(run/'metrics.json');moving=read(motion/'motion-metrics.json');saved=read(H/'production-manifest.json');medians=[x['statistics']['GPUTime']['median'] for x in metrics['views']]
state=f'''**AAA81 — coherent water delivered; NI-AAA ACTIVE / PROGRESS.**
CoherentShallows18 is now the production water. Native home/west/east comparisons
and fresh reopening verify the single GEN_Sea material change across607actors.
Map SHA{saved['map_sha256']}; BuiltData148e438f unchanged.
AAA75 previous8efd4147 map and BuiltData retained in coherent-water-delivery-v001
rollback. Same-map save preserved reflection association; no Save As or geometry edit.

Both launchers now select D:/SeaplaneVR-Builds/new-island-coherent-water-1/archive/Windows.
Package receipt SHA{sha(build/'package.json')}.
All619required dependencies and complete source/cook/archive hashes verified.
Nine packaged static views inspected, each600verified native camera frames; GPU
medians{min(medians):.3f}-{max(medians):.3f}ms desktop1600x900D3D11/SM5.
Packaged approach/orbit each1200CSVframes with verified actual poses; ten images
inspected across38retained screenshots. Diagnostic cameras, not flown arrival,
complete temporal, headset90Hz or final reference acceptance. Startup confirms one
explorer, independent aircraft, home gangway BOARD and24part rival. No new C++/BP.

The passage transition is smoother and beach/jetty turquoise retained; home water
visually preserved. Outer angular submerged skirt/joins remain visible. One initial
native candidate home image had unsettled/absent water: excluded, settled/fresh
repeats valid. Accepted dry cliffs, canopy/beach/camp geometry and18.5m/82board
jetty unchanged.565pins (declared map excepted),31external and19unrelated files
preserved; build-generated logs restored. Native/build/runtime owners released.
Initial helper-directory collision touched three historical AAA58 files; recovered
against their original checkpoint SHA256 before MCP work. See setup-recovery.json.

**Next:** continue from this canonical map and package. Address NI-V56-BED-01's
angular outer submerged shelf/straight joins with a bounded source continuity pass
based on actual silhouette/depth. Preserve the accepted dry cliffs and route envelopes;
retain CoherentShallows18 as the water baseline. Do not repeat deep arch recess or
global tint tuning. Then close canopy repetition/density/cost, beach/camp details,
played arrival/taxi/escape and final reference/stereo review. No blocker, no final
AAA approval. Evidence:docs/audits/new-island/2026-09-21-coherent-water-delivery.

'''
for rel in ['docs/goals/GAME-STATE.md','docs/goals/NEW-ISLAND-PROMPT.md']:
 p=R/rel;s=p.read_text(encoding='utf-8');start=s.index('**AAA81 IN PROGRESS');end=s.index('**AAA80',start);s=s[:start]+state+s[end:]
 s=s.replace('AAA75 integrated foliage/beach/coast package selected','AAA81 coherent water/foliage/beach package selected');p.write_text(s,encoding='utf-8')
(H/'AUTHORING.md').write_text('# AAA81 coherent water delivery\n\n'+state+'''## Reproduction and continuation

Use serial official NewIslandTools.operate, prefix ART_ROCK_PATCH_WATER_DELIVERY1_.
native-pilot.py OPEN observes the exact607actor production-world.json.gz and checks
production-manifest.json; VERIFY_FIELDS checks all24retained trial graphs/parents
against AAA80 asset-hashes-expanded.json. This helper does not add a new toolset.
All one-shot native runs use aaa81-water-delivery-native-* ownership gates.
PROMOTE already ran; do not run it again. CLOSE reloads/restores the current baseline.
Older AAA80 OPEN expects AAA75 and must not be used on the newly promoted map.

build-owned.ps1 through gates/mcp/aaa81-water-package-1/build.ps1 uses D cache/temp,
the source/config/content/package checker and a unique preserved archive. Do not
reuse completed run IDs. restore-build-logs.ps1 restores the unrelated prebuild
logs; hashes of all seven recorded files were checked. verify-cook.py checks current
scene/selected water/leaf textures/BuiltData/combat dependencies. reverify-package.py
validates complete current source/cook/archive after runtime review. No target C++
or Blueprint change was made, so no new C++ automation claim is made.

prepare-runtime.py and capture-runtime.ps1 use the packaged native debug camera
for9static views. summarize-runtime.py verifies all600CSVposes per view, renderer
dimensions and frame statistics. prepare-motion-chain.py uses the prior inspected
approach/orbit plan with small chained EXEC files; capture-motion-runtime.ps1 and
verify-motion.py check native camera calls/1200CSVframes per route. This is not
simulated aircraft input, played collision, stereo or full temporal acceptance.
Actual inspected images are enumerated in the visual-review records. No new source
mesh or water/collision height change. select-build.py updates launchers only after
all package, visual, startup, preservation and motion evidence passes.
''',encoding='utf-8')
(A/'README.md').write_text('# Coherent lagoon water delivered\n\n'+state+'''![Packaged lagoon](runtime-coherent-water-review-1-beach_to_water.png)

![Packaged coast](runtime-coherent-water-review-1-coast_entrance.png)

The new material blends the original clear-shallow treatment into consistent
scene-depth shading through deeper water. Angular submerged coastline forms remain
an explicit follow-up; lighting, dry cliff geometry and navigation were preserved.
The current playable package contains this improvement. Raw evidence and the
actually viewed image list are retained in evidence-manifest.json.
''',encoding='utf-8')
viewed=[]
for row in read(H/'native-visual-review.json')['viewed']:
 p=B/row['file'];name=p.parent.name+'-'+p.name;shutil.copy2(p,A/name);viewed.append(dict(file=name,source=str(p),sha256=sha(p),assessment=row['assessment']))
for base in [run,motion]:
 for name in read(base/'visual-review.json')['viewed']:
  p=base/(name+'.png');dest=base.name+'-'+p.name;shutil.copy2(p,A/dest);viewed.append(dict(file=dest,source=str(p),sha256=sha(p),assessment='Actually inspected packaged image; diagnostic scope'))
records=[];assert not (A/'raw-evidence.zip').exists()
with zipfile.ZipFile(A/'raw-evidence.zip','w',zipfile.ZIP_DEFLATED,compresslevel=3) as z:
 roots=[(d,'native/'+d.name) for d in B.glob('aaa81-*')]
 roots += [(d,'control/'+d.name) for d in (R/'gates/mcp').glob('aaa81-*')]
 roots += [(run,'runtime/'+run.name),(motion,'runtime/'+motion.name)]
 for root,prefix in roots:
  for p in root.rglob('*'):
   if not p.is_file() or '__pycache__' in p.parts:continue
   name=prefix+'/'+p.relative_to(root).as_posix();z.write(p,name);records.append(dict(file=name,bytes=p.stat().st_size,sha256=sha(p)))
 for p in build.iterdir():
  if not p.is_file():continue
  name='package/'+p.name;z.write(p,name);records.append(dict(file=name,bytes=p.stat().st_size,sha256=sha(p)))
with zipfile.ZipFile(A/'raw-evidence.zip') as z:
 for row in records:
  with z.open(row['file']) as f:assert hashlib.file_digest(f,'sha256').hexdigest()==row['sha256']
write(A/'evidence-manifest.json',dict(viewed_images=viewed,raw_records=records,archive_sha256=sha(A/'raw-evidence.zip'),whole_goal_accepted=False))
print(json.dumps(dict(viewed=len(viewed),raw_files=len(records),goal='ACTIVE')))
