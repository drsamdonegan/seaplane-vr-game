"""Persist rejected packaged candidate and exact native rollback, not a delivery."""
from pathlib import Path
import json,hashlib,shutil,zipfile
H=Path(__file__).parent;R=H.parents[3];A=R/'docs/audits/new-island/2026-09-21-coherent-water-delivery';B=Path('D:/SeaplaneVR-Authoring/new-island/art-native');run=R/'gates/journey-package/runtime-coherent-water-review-1';motion=run.with_name('runtime-coherent-water-motion-1');build=run.with_name('build-new-island-coherent-water-1')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def write(p,x):p.write_text(json.dumps(x,indent=2)+'\n',encoding='utf-8')
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert read(H/'rollback-manifest.json')['result']=='REJECTED_WATER_PRIOR_MAP_RESTORED'
assert read(H/'ownership-released.json')['result']=='ALL_OWNERS_RELEASED'
assert read(H/'preservation.json')['result']=='INTEGRATED_PRESERVATION_PASS'
assert read(motion/'visual-review.json')['result']=='PACKAGED_MOTION_VISUAL_REGRESSION_REJECTED'
assert not (H/'launcher-selection.json').exists()
for row in read(H/'baseline.json')['selectors']:assert sha(Path(row['config']))==row['sha256']
state='''**AAA81 — packaged water regression rejected and rolled back; NI-AAA ACTIVE / PROGRESS.**
The previous jetty-only response was NO PROGRESS for NI-AAA. This pass completed
packaged review and discovered a regression that changes the next action.
CoherentShallows18 looked better at the arch/shore, but packaged aerial orbit shows
a large rectangular offshore colour boundary (NI-V81-WATER-BOUNDS). Actually
compared runtime-coherent-water-motion-1/orbit-000 with prior
runtime-integrated-motion-2/orbit-000: the rectangle is absent in AAA75.
Do not deliver CoherentShallows18 or call the rectangle a terrain defect without
isolation. Angular near-coast underwater shelf joins are a separate retained defect.

Native PID21948 inspected all607actors, archived the rejected map, unloaded it,
restored exact prior saved bytes through serial Unreal MCP, reloaded and verified
the complete AAA75 world, then closed. Production SHA8efd414759c3f5862ad1e2eee5f09ddf8dfdb6452ebdffe64f462f1d61c36733;
BuiltData148e438ff455bf0e38e27abe7cba44cdf4364ba0e2d22675b210fd6b03b11589 unchanged.
Both launcher files are byte-exact and still select new-island-integrated-2.
The rejected696ac9b map is retained as JourneyRejectedCoherentWater81.umap.rollback.
production-manifest.json/world.json.gz in this experiment describe the REJECTED
trial; rollback-manifest.json supersedes them. Current canonical world remains
coast-finish-v001/production-world.json.gz. No C++/Blueprint/geometry change.

Candidate build new-island-coherent-water-1 completed integrity checks,619required
dependencies and source/cook/archive hashes BEFORE rollback. It is a rejected
diagnostic archive, not the current source package; no launcher promotion occurred.
Nine fixed packaged views inspected,600verified CSVposes each; GPU medians
10.100-12.640ms desktop1600x900D3D11SM5. Startup explorer/aircraft/gangway and
24part combat rival checks pass, without claiming gameplay. Approach/orbit each
1200CSVframes and150distinct poses verified; ten of38images inspected.
Diagnostic capture hitches retained: frame maxima199.421/189.759ms, including
command/screenshot overhead. No complete temporal, played arrival, headset90Hz
or final reference acceptance. No reflection-rebuild warning in inspected images.
565pins,31external and19unrelated files preserved; build-generated logs restored.
All native/build/runtime owners released. Initial historical AAA58 helper collision
was repaired byte-exact before MCP work (setup-recovery.json).

**Next:** diagnose NI-V81-WATER-BOUNDS before promoting any water revision.
CoherentShallows18 Custom3/20/22 use an atlas-edge mask fading over0.02UV (10m
on a500m atlas), whereas Custom24 emission uses a240-320m radial region. This
scope mismatch and changed deep treatment are hypotheses, not a verified root
cause. Isolate against ColumnShelf03 at the SAME distant aerial/orbit cameras,
then make all changed depth/colour/transmission/emission converge coherently to
the original offshore treatment. Preserve turquoise shallow clarity and accepted
dry cliffs,18.5m/82board jetty, geometry/routes, home water and controls. Include
wide orbit at native stage before another package. Retain rejected18 as a trial.
Then address NI-V56-BED-01 outer submerged shelf continuity, close canopy
repetition/density/cost, beach/camp and played arrival/taxi/escape/reference/stereo
review. Full NI-AAA scope remains active; no blocker or final AAA approval.
Evidence:docs/audits/new-island/2026-09-21-coherent-water-delivery.

'''
for rel in ['docs/goals/GAME-STATE.md','docs/goals/NEW-ISLAND-PROMPT.md']:
 p=R/rel;s=p.read_text(encoding='utf-8');start=s.index('**AAA81 IN PROGRESS');end=s.index('**AAA80',start);s=s[:start]+state+s[end:];p.write_text(s,encoding='utf-8')
(H/'AUTHORING.md').write_text('# AAA81 rejected water delivery\n\n'+state+'''## Resume safely

Use serial official NewIslandTools.operate, prefix ART_ROCK_PATCH_WATER_DELIVERY1_.
OPEN now detects rollback-manifest.json and expects the exact AAA75 canonical
world. PROMOTE and ROLLBACK_REJECTED already ran once; do not repeat them.
All24water trial assets remain as authored in AAA80; fresh graph/parent proofs
exist for PID24608. No new native material assets were created here.
select-build.py intentionally rejects the motion visual-review result. Do not
change the result to make it pass. reverify-package.py describes the candidate
before rollback; it must now fail current source matching, as intended.
Capture scripts retain reproducible diagnostic plans and prior package receipts.
No need to repeat the whole build just to confirm the known rectangle.
persist.py was a never-executed planned delivery finalizer; superseded by this
persist-rejection.py. Its launcher precondition is unsatisfied and must stay so.
''',encoding='utf-8')
(A/'README.md').write_text('# Water candidate rejected after packaged orbit\n\n'+state+'''![Rejected candidate](runtime-coherent-water-motion-1-orbit-000.png)

![Previous retained water](previous-integrated-orbit-000.png)

The broad rectangle is a new regression, distinct from the existing angular
submerged coast. The prior source and launchers have been restored/preserved.
''',encoding='utf-8')
viewed=[]
for row in read(H/'native-visual-review.json')['viewed']:
 p=B/row['file'];name=p.parent.name+'-'+p.name;shutil.copy2(p,A/name);viewed.append(dict(file=name,source=str(p),sha256=sha(p),assessment=row['assessment']))
for base in [run,motion]:
 for name in read(base/'visual-review.json')['viewed']:
  p=base/(name+'.png');dest=base.name+'-'+p.name;shutil.copy2(p,A/dest);viewed.append(dict(file=dest,source=str(p),sha256=sha(p),assessment='Actually inspected packaged image; diagnostic scope'))
p=run.with_name('runtime-integrated-motion-2')/'orbit-000.png';dest='previous-integrated-orbit-000.png';shutil.copy2(p,A/dest);viewed.append(dict(file=dest,source=str(p),sha256=sha(p),assessment='Prior package same-camera comparison; no rectangular offshore boundary'))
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
write(A/'evidence-manifest.json',dict(viewed_images=viewed,raw_records=records,archive_sha256=sha(A/'raw-evidence.zip'),delivery_accepted=False,whole_goal_accepted=False))
print(json.dumps(dict(viewed=len(viewed),raw_files=len(records),goal='ACTIVE',delivery='REJECTED')))
