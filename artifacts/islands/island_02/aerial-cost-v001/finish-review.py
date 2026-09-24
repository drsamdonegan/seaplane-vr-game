"""Keep measured costs, exact failed-run scope and the next fidelity-preserving experiment."""
from pathlib import Path
import json,shutil,hashlib,ast
H=Path(__file__).parent;R=H.parents[3];native=Path('D:/SeaplaneVR-Authoring/new-island/art-native')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def write(p,x):p.write_bytes((json.dumps(x,indent=2)+'\n').encode())
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
records=[]
for run in ['aaa134-overhead-before-1','aaa134-overhead-restored-1','aaa134-close-1']:
 for p in (native/run).iterdir():
  if p.suffix not in ['.png','.json']:continue
  q=H/(run+'-'+p.name);shutil.copyfile(p,q);records.append(dict(file=q.name,sha256=sha(q)))
for run in ['aaa134-overhead-cost-1','aaa134-overhead-terrain-1']:
 for p in (R/'unreal/SeaplaneVR/Saved/Profiling/CSV').glob(run+'-*.csv'):
  q=H/p.name
  if q.exists():assert sha(q)==sha(p)
  else:shutil.copyfile(p,q)
  records.append(dict(file=q.name,sha256=sha(q)))
 for name in ['executed-perf.py','executed-helper.py','result.json']:
  p=native/run/name;q=H/(run+'-'+name);shutil.copyfile(p,q);records.append(dict(file=q.name,sha256=sha(q)))
write(H/'evidence-index.json',dict(files=records,opened_images=['aaa134-overhead-before-1-lagoon_overhead.png','aaa134-overhead-restored-1-lagoon_overhead.png'],restored_world_exact=True,visual_changes=False,performance_acceptance=False))
plan=dict(result='NEXT_OPTIMIZATION_HYPOTHESIS',priority='Terrain render LOD trial before additional water/ground compromises',basis='Current single-LOD terrain renders 3028866 triangles at every distance. Removing it lowers GPU time 4.384ms in the selected overhead view, including 2.808ms base pass and 1.262ms shadow depths. This is a diagnostic upper bound, not an achievable saving or isolated geometry cost.',source_mesh=read(H/'terrain-lods.json')[0]['mesh'],required_steps=['Inspect fresh source/native state and original bounds, collision, topology, UVs, normals, vertex colors and material slots.','Create a versioned copy with render-only reduced distant LODs. Retain original LOD0 and collision exactly; never decimate the accepted production source in place.','Choose transition screens from actual world bounds and cameras, and record their values. Compare same-camera GPU timing, full-island/overhead/approach, entrance, waterline and shore views.','Inspect moving transitions for popping, arch/shore silhouette changes, cracks and depth-atlas mismatch. Keep caustics, shading and all material bindings unchanged.','Only retain an improvement with actual visual and timing evidence; save/reopen, focused collision/berth checks and verified package follow promotion.'],fallback='If geometry reduction does not pay for acceptable visual error, inspect terrain shading cost separately before changing it. Canopy is second priority; do not remove plants or disable shadows to claim a win.',whole_goal_accepted=False)
write(H/'next-optimization.json',plan)
for p in list(H.glob('*.py'))+[R/'scripts/game/new_island_rock_patch_native.py']:ast.parse(p.read_text(encoding='utf-8-sig'),filename=str(p))
write(H/'syntax-check.json',dict(result='PYTHON_SYNTAX_PASS',files=len(list(H.glob('*.py')))+1))
block='''**AAA134 — aerial cost diagnosis RECORDED; NI-AAA ACTIVE.**
H134=artifacts/islands/island_02/aerial-cost-v001. Read REVIEW.md/next-optimization.json.
Previous turn PROGRESS: AAA133 completed/rejected a narrow shoreline retreat study.
Current625world/map6e835473 and H132 launchers exact; no production asset changes.
Native26172 inspected21canopy components/1337instances,33ground/7775instances,
one sea and one continuous terrain. Before/restored overhead views opened.
First nine-phase run hit300s watchdog during final baseline; restored cleanly.
Only first seven complete600frame phases support canopy/ground/sea comparisons;
unbracketed terrain and partial final baseline excluded. Failed receipt retained.
Separate baseline/terrain/baseline run completed in48.2s,600frames each,restored exact.
GPU savings when hidden (diagnostic, NOT shipped/additive): canopy3.770ms,
ground0.194ms,sea0.633ms,terrain4.384ms. Baselines13.21..13.29ms; drift<1%.
Mono editor fixed overhead camera, not stereo90Hz or played acceptance.
Current terrain has ONE LOD of3,028,866triangles. Canopy748large trees use
258427/9891/8116/8116triangles (last2screen thresholds0);589small plants use
31907/22874/3513/1587. Actual meshes/settings/material graphs recorded.
Native26172 closed cleanly; no saved visibility/LOD changes. Owners/listeners absent.
NEXT trial render-only distant terrain LODs in a versioned copy. Preserve original
LOD0/collision/source, arch/shore silhouettes, materials/caustics and water atlas.
Measure visual and GPU changes; no removing canopy or shadows to manufacture savings.
Canopy secondary. No water/ground simplification justified by this overhead profile.
Full played arrival/berthing, stereo/90Hz and user AAA review remain open.
Scoped receipt: gates/mcp/aaa134-aerial-cost-checkpoint/head-verified.json.

'''
p=R/'docs/goals/GAME-STATE.md';s=p.read_text(encoding='utf-8');i=s.index('**AAA134');j=s.index('**AAA133',i);p.write_bytes((s[:i]+block+s[j:]).encode())
(R/'docs/goals/NEW-ISLAND-PROMPT.md').write_bytes(('# Resume NI-AAA\nRead CLAUDE.md, goal and GAME-STATE.\n\n'+block.rstrip()+'\n').encode())
p=R/'.gitattributes';s=p.read_text(encoding='utf-8');line='artifacts/islands/island_02/aerial-cost-v001/** -text whitespace=cr-at-eol';assert line not in s;p.write_bytes((s.rstrip()+'\n\n'+line+'\nartifacts/islands/island_02/aerial-cost-v001/*.png filter=lfs diff=lfs merge=lfs -text\n').encode())
print(json.dumps(dict(result='AERIAL_COST_REVIEW_RECORDED',evidence_files=len(records),next=plan['priority'])))
