"""Checkpoint observed delivery and evidence without claiming whole-goal acceptance."""
from pathlib import Path
import json,hashlib,shutil,re
H=Path(__file__).parent;R=H.parents[3];A=R/'docs/audits/new-island/2026-09-21-coastal-boulders';B=Path('D:/SeaplaneVR-Authoring/new-island/art-native');run=R/'gates/journey-package/runtime-coastal-boulders-review-1';motion=run.with_name('runtime-coastal-boulders-motion-1')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(p,x):p.write_text(json.dumps(x,indent=2)+'\n')
assert read(H/'launcher-selection.json')['result']=='CURRENT_INTEGRATED_BUILD_SELECTED';assert read(H/'ownership-released.json')['result']=='ALL_OWNERS_RELEASED';assert read(H/'preservation.json')['result']=='INTEGRATED_PRESERVATION_PASS'
saved=read(H/'production-manifest.json');metrics=read(run/'metrics.json');medians=[v['statistics']['GPUTime']['median'] for v in metrics['views']];cook=read(H/'island-cook-verification.json');images=[]
for folder,name in [('aaa85-boulders-wide-1','wide'),('aaa85-boulders-coast-1','coast'),('aaa85-boulders-east-1','east'),('aaa85-boulders-entrance-1','entrance'),('aaa85-boulders-fresh-coast-1','coast')]:images.append(B/folder/(name+'.png'))
for name in read(run/'visual-review.json')['views_inspected']:images.append(run/name)
for name in read(motion/'visual-review.json')['images_inspected']:images.append(motion/name)
records=[]
for p in images:
 dest=A/(p.parent.name+'-'+p.name);shutil.copyfile(p,dest);records.append(dict(source=str(p),copy=dest.name,sha256=sha(dest),actually_inspected=True))
write(A/'viewed-images.json',records)
raw=[]
for directory in list(B.glob('aaa85-boulders-*'))+list((R/'gates/mcp').glob('aaa85-boulders-*'))+[run,motion,run.with_name('build-new-island-coastal-boulders-1')]:
 for p in directory.rglob('*'):
  if p.is_file() and p.suffix in ('.json','.py','.ps1','.png','.csv','.log','.txt'):raw.append(dict(path=str(p),bytes=p.stat().st_size,sha256=sha(p)))
write(A/'raw-evidence-manifest.json',raw)
state=f'''**AAA85 — giant coastal boulders delivered; NI-AAA ACTIVE / PROGRESS.**
Previous goal turn PROGRESS: source trial saved/exported and preservation verified.
NI-D11:15giant irregular limestone rocks now scatter around the exterior cliff feet,
15-29m across and5-12m above water. Reused closed scanned boulder with four LODs and
accepted limestone material. Five terrain support samples per rock;45paired route
rays unchanged and15rock collision controls pass. All607previous actors preserved;
world now622actors. Accepted cliffs, home island, controls and18.5m/82board jetty intact.
Four native views and a fresh-editor coast view inspected; owners19376/23788closed.
Saved/reopened map SHA{saved['map_sha256']}; BuiltData148e438f unchanged.
Prior AAA83 map89ca8310 is retained in coastal-boulders-v001 rollback.

Both launchers select D:/SeaplaneVR-Builds/new-island-coastal-boulders-1/archive/Windows.
Previous CoastalEnvelope archive remains intact. Full source/cook/archive checked;
{len(cook['cooked_dependencies'])}required scene/graph dependencies verified. Six packaged views inspected,
600camera-verified frames each; GPU medians{min(medians):.3f}-{max(medians):.3f}ms desktop1600x900D3D11SM5.
Approach/orbit each1200CSVframes verified;{len(read(motion/'visual-review.json')['images_inspected'])}actual motion samples inspected.
Player/aircraft/gangway and airborne rival startup pass. No played arrival, physical
headset90Hz, complete temporal review or final AAA acceptance is claimed. Raw hitches retained.
569pins (declared map promotion excepted),31external and19unrelated files preserved;
build-generated logs restored exactly. Native/build/runtime owners released.
Evidence: docs/audits/new-island/2026-09-21-coastal-boulders.

AAA84 ShallowCorner02 remains a separate UNPROMOTED trial. Source topology, native
positions/UVs/normals/colours and matched bathymetry pass; original/candidate native
views still show the wide entrance boundary. Exact production restored before NI-D11.
Do not repeat its import or claim it solved NI-V56-BED-01. Collision/fresh trial review
remain unrun; see coast-continuity-v001/AUTHORING.md for failed trials and raster fix.

**Next:** review these giant rocks with the user and continue the largest visible
water/coast and canopy gaps. Outer shelf joins and straight entrance seam remain
visible between rocks. Diagnose their actual visible contributors before another
bounded geometry change. Continue canopy repetition/density/cost, beach/camp detail,
integrated lighting/reference comparison and played arrival/taxi/escape plus final
stereo/performance review. Preserve full AAA-01..08 scope. No blocker; goal ACTIVE.

'''
p=R/'docs/goals/GAME-STATE.md';text=p.read_text(encoding='utf-8');a=text.index('**AAA85 —');b=text.index('**AAA84 — shallow-corner source candidate checkpoint',a);text=text[:a]+state+text[b:];text=re.sub(r'Updated 2026-09-21\. \*\*User accepts[^\n]+','Updated 2026-09-21. **NI-AAA priority: AAA85 giant coastal boulders delivered; water/coast and canopy refinement remain open.**',text,count=1);p.write_text(text,encoding='utf-8')
p=R/'docs/goals/NEW-ISLAND-PROMPT.md';text=p.read_text(encoding='utf-8');old=text[text.index('**AAA83 —'):];p.write_text('# Resume NI-AAA\nRead CLAUDE.md, NEW-ISLAND-AAA-GOAL.md and GAME-STATE first.\n\n'+state+old,encoding='utf-8')
(A/'README.md').write_text('# Giant coastal boulders — AAA85\n\n'+state+'\n![Packaged coast](runtime-coastal-boulders-review-1-coast.png)\n',encoding='utf-8')
print(json.dumps(dict(result='COASTAL_BOULDERS_DELIVERY_PERSISTED',viewed_images=len(records),raw_files=len(raw))))
