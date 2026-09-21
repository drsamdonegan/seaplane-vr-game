"""Persist only verified current delivery; keep the full NI-AAA goal active."""
from pathlib import Path
import json,hashlib,shutil,zipfile
H=Path(__file__).parent;R=H.parents[3];A=R/'docs/audits/new-island/2026-09-21-coastal-envelope-delivery';B=Path('D:/SeaplaneVR-Authoring/new-island/art-native');run=R/'gates/journey-package/runtime-coastal-envelope-review-1';motion=run.with_name('runtime-coastal-envelope-motion-1');build=run.with_name('build-new-island-coastal-envelope-1')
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
state=f'''**AAA83 — corrected coastal water delivered; NI-AAA ACTIVE / PROGRESS.**
Previous turn PROGRESS: shared-depth envelope corrected rejected18's offshore
rectangle in native/fresh/moving review. CoastalEnvelope20 is now production.
Serial Unreal owners14404 and7536 inspect/verify the exact607actor world and all28
retained water packages. Same-map save/reopen changes only GEN_Sea material and
preserves BuiltData148e438f. Production SHA{saved['map_sha256']}.
Prior AAA75 map8efd4147 and BuiltData are retained in coastal-envelope-delivery-v001
rollback. No geometry, collision, physics, lighting, C++ or Blueprint change.

Both launchers now select D:/SeaplaneVR-Builds/new-island-coastal-envelope-1/archive/Windows.
Previous integrated-2 archive remains intact. Candidate18's rejected archive remains
unselected. Package receipt SHA{sha(build/'package.json')};619required scene/graph
dependencies and full source/cook/archive hashes verified after runtime review.
Nine packaged static views inspected, each600verified native camera frames; GPU
medians{min(medians):.3f}-{max(medians):.3f}ms desktop1600x900D3D11SM5.
Approach/orbit each1200CSVframes with actual poses/directions verified; ten image
samples inspected across38retained screenshots. The large offshore rectangle is
absent in inspected orbital samples; arch waterline is softer and shallow beach/
jetty turquoise retained. Home water retained. No reflection-rebuild warning in
inspected images. Startup explorer/aircraft/gangway and24part rival checks pass.
This is diagnostic camera/startup evidence, not played arrival, complete temporal,
headset90Hz or final reference/AAA acceptance. Timing hitches remain in raw metrics.

569prior pins (explicit map promotion excepted),31external and19unrelated files
preserved. Build-generated unrelated logs restored exactly. Native/build/runtime
owners released. Accepted cliffs, canopy/beach, controls and18.5m/82board jetty
unchanged. Evidence:docs/audits/new-island/2026-09-21-coastal-envelope-delivery.

**Next:** use this canonical map/package as baseline and address NI-V56-BED-01:
the angular submerged shelf and straight near-entrance joins remain visible. This
delivery corrects shader scope, not coastal geometry. Inspect actual source/native
silhouette and depth before a bounded submerged continuity pass; preserve accepted
dry cliffs, clear shallow treatment and navigation. Do not repeat18/19 global
offshore treatment or deep arch-recess deformation. Then close canopy repetition/
density/cost, beach/camp detail, integrated lighting/reference comparison and played
arrival/taxi/escape plus final stereo/performance review. Keep full AAA-01..08 scope.
No blocker and no final visual approval; NI-AAA remains ACTIVE.

'''
for rel in ['docs/goals/GAME-STATE.md','docs/goals/NEW-ISLAND-PROMPT.md']:
 p=R/rel;s=p.read_text(encoding='utf-8');start=s.index('**AAA83 IN PROGRESS');end=s.index('**AAA82',start);s=s[:start]+state+s[end:];s=s.replace('AAA75 integrated foliage/beach/coast package selected','AAA83 corrected water/foliage/beach package selected');p.write_text(s,encoding='utf-8')
(H/'AUTHORING.md').write_text('# AAA83 coastal water delivery\n\n'+state+'''## Resume safely

Serial official NewIslandTools.operate prefix ART_ROCK_PATCH_ENVELOPE_DELIVERY1_.
OPEN expects this folder's production-world.json.gz/production-manifest.json.
VERIFY_FIELDS checks coherent-offshore-v001 fields and all28saved package hashes.
PROMOTE ran once; never repeat. Before promotion the helper used coast-finish-v001.
Older AAA82 OPEN expects AAA75 and rejects the new production map; use this helper
or a new versioned helper based on this exact production state for continuation.
build-owned.ps1 runs through gates/mcp/aaa83-water-package-1/build.ps1 with D cache/
temp. Unique run IDs and owned process receipts prevent concurrent GPU owners.
verify-cook.py checks619dependencies; reverify-package.py verifies the complete
source/cook/archive inventory. restore-build-logs.ps1 preserves unrelated work.
Fixed and chained moving packaged camera plans retain actual native telemetry.
Inspected images are named in visual-review.json; no full temporal claim is made.
select-build.py requires all receipts before changing only packaged_build in the
two machine configs. The preceding AAA82 audit owns native candidate comparisons,
source formulas, moving orbit/approach, ABAB cost and fresh material compilation.
''',encoding='utf-8')
(A/'README.md').write_text('# Corrected coastal water delivered\n\n'+state+'''![Packaged lagoon](runtime-coastal-envelope-review-1-beach_to_water.png)

![Packaged offshore view](runtime-coastal-envelope-motion-1-orbit-000.png)

CoastalEnvelope20 converges to the original open-ocean treatment with increasing
bathymetric depth. It retains clear turquoise shallows without the rejected broad
rectangular offshore colour boundary. Near-coast geometry refinement remains open.
''',encoding='utf-8')
viewed=[]
for base in [run,motion]:
 for name in read(base/'visual-review.json')['viewed']:
  p=base/(name+'.png');dest=base.name+'-'+p.name;shutil.copy2(p,A/dest);viewed.append(dict(file=dest,source=str(p),sha256=sha(p),assessment='Actually inspected packaged diagnostic image'))
records=[];assert not (A/'raw-evidence.zip').exists()
with zipfile.ZipFile(A/'raw-evidence.zip','w',zipfile.ZIP_DEFLATED,compresslevel=3) as z:
 roots=[(d,'native/'+d.name) for d in B.glob('aaa83-*')]
 roots += [(d,'control/'+d.name) for d in (R/'gates/mcp').glob('aaa83-*')]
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
