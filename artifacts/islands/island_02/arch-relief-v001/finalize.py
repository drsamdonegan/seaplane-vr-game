"""Persist the inspected source/native experiment; no production promotion."""
from pathlib import Path
import json,hashlib,shutil
H=Path(__file__).parent;R=H.parents[3];RAW=Path('D:/SeaplaneVR-Authoring/new-island/art-native');A=R/'docs/audits/new-island/2026-09-22-arch-relief'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def write(p,x):p.write_text(json.dumps(x,indent=2)+'\n',encoding='utf-8')
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert read(RAW/'aaa113-close-1/result.json')['result']=='COAST_CONTINUITY_RESTORED_CLOSED'
assert read(H/'source-closed.json')['result']=='ARCH_RELIEF_SOURCE_CLOSED'
assert 'LogExit: Exiting.' in (R/'gates/mcp/aaa113-arch-relief-native-1/editor.log').read_text(encoding='utf-8')
source=read(H/'source-manifest.json');export=read(H/'export-manifest.json');assert sha(Path(source['source']))==source['sha256'];assert sha(Path(export['fbx']))==export['fbx_sha256']
roundoff=read(H/'protected-ray-roundoff.json');assert len(roundoff['rows'])==51 and all(x['exact'] for x in roundoff['rows'])
images=[('aaa113-before-down-1','entrance_down'),('aaa113-candidate-down-1','entrance_down'),('aaa113-before-exit-1','exit'),('aaa113-candidate-exit-1','exit')]
A.mkdir(exist_ok=False)
for run,name in images:shutil.copyfile(RAW/run/(name+'.png'),A/(run+'.png'))
write(H/'visual-review.json',dict(result='REJECT_ARCH_RELIEF01_FOR_PRODUCTION',actually_inspected=[str(A/(run+'.png')) for run,_ in images],reference='docs/reference/new-island-compact-arch-2026-09-13/photo-6.jpg',findings=['Candidate changes the submerged wall contour and adds local surface relief, but the large straight support edge remains prominent.','Matched taxi-height view does not show a convincing improvement sufficient to retain added geometry.','Current EntranceVolume02 equations and texture bindings are preserved except both references to the measured bathymetry. This comparison includes the updated depth atlas.'],scope='Four actual matched stationary views with live waves at different phases; not pixel-difference, motion, performance, fresh candidate, package, full played route or stereo acceptance.',whole_goal_accepted=False))
packages={str(p.relative_to(R)).replace('\\','/'):sha(p) for p in (R/'unreal/SeaplaneVR/Content/SeaplaneVR/Islands/Island02/ArchRelief_V1Trial').glob('*.uasset')};assert len(packages)==9;write(H/'native-packages.json',packages)
raw={}
for folder in list(RAW.glob('aaa113-*'))+list((R/'gates/mcp').glob('aaa113-arch-relief-*-1')):
 for p in folder.rglob('*'):
  if p.is_file():raw[str(p)]=dict(bytes=p.stat().st_size,sha256=sha(p))
write(H/'raw-evidence.json',raw);write(H/'ownership-released.json',dict(result='ALL_AUTHORING_OWNERS_CLOSED',blender_pid=26576,unreal_pid=19948,source_clean=True,native_full_world_restored=True))
text='''**AAA113 — continuous submerged relief trial rejected; NI-AAA ACTIVE / PROGRESS.**
Previous AAA112 disproved detached rock coverage and located long support faces.
H113=artifacts/islands/island_02/arch-relief-v001. Blender MCP26576 inspected original
ShorelineForm01, authored/saved/reopened/exported standalone ArchRelief01 and closed.
Source acec4d76 / FBX ff8d1d99.3,028,800triangles (+43,626/+1.46%);21,813new vertices.
Deterministic layered relief recesses the submerged support up to.726m, unlike the
earlier8m broad slope. Only4vertices needed bounded orientation correction. Whole
edge-valence audit has zero new gaps; no float32 face reversals. Dry surface above-.8m
and central22m corridor retained; refined dry-plane error<=.000003811m. Unchanged
corner normals exact, changed normals transported; UVs/contact colours interpolated.

Native19948 imported/saved9unassigned packages in ArchRelief_V1Trial. Every imported
corner position/UV exact, maximum packed-normal error.3891degrees,5,017,725render
colours verified.240support rays agree within.000526791cm;51protected route/jetty
pairs are actually exact. The predeclared numerical roundoff tolerances were not
needed. This is not a full aircraft sweep or all-contact/self-intersection proof.
Combined atlas prior reconstruction error<=2.274e-13cm, unchanged.05cm guard;
4,346raw/2,121encoded pixels changed. Copied current EntranceVolume02 changes only
the measured bathymetry sample AND TextureObject3. Explicit texture-binding equality
supplements graph proof, whose TextureObject properties are otherwise omitted.
Water compiled/saved with zero returned errors; original roof field/waves/reflections
and home atlas remain. Original625actors and current assets were never saved over.

Four actual matched original/candidate downward and taxi stills and compactreference6
inspected. The support edge remains prominent; added relief is too subtle to justify
retention. REJECTED, not pending promotion. Original terrain/water restored, complete
625actor world reloaded and editor19948 closed. Map56085884/BuiltData148e438f and both
entrance-light-1 launchers remain current. Accepted cliffs, flowing caustics, foliage,
beach,15coastal rocks and18.5m jetty preserved. No new package or fresh/motion/cost
acceptance for the rejected candidate. Two proposal-generator syntax errors occurred
before execution and were corrected; no failed source mutation. All owners closed.

Next independent quality issue: inspect initial texture/readiness behaviour in the
CURRENT entrance-light-1 package before its normal warmed captures. AAA111's blurred
first native motion frame is an editor observation, not proof of a packaged defect.
Measure early actual frames and texture/shader readiness through a bounded startup
and arrival-camera sequence; compare to settled frames, then fix a demonstrated cause.
Do not rebuild unchanged content or repeat successful static warmup/package checks.
Read entrance-review-v001/prepare-runtime.py and capture-runtime.ps1 first: current
review deliberately waits280frames before telemetry and does not cover cold arrival.
Use the actual player/input path where feasible, and label diagnostic camera evidence
accurately. NI-V56-BED-01 remains open; park further small recess/scatter/tint trials
until a materially different visual solution is justified. Full AAA01..08, normal
played arrival/taxi/escape, stereo90Hz and final user visual review remain active.
'''
(H/'RESUME.md').write_text(text,encoding='utf-8');(H/'AUTHORING.md').write_text('# ArchRelief01: source and native experiment\n\n'+text+'\nRaw receipts, explicit texture bindings and all nine package hashes are retained here. No candidate/source should be reauthored or reimported merely to resume.\n',encoding='utf-8');(A/'README.md').write_text('# Continuous submerged relief comparison\n\n'+text+'\nThe four PNGs are actual Unreal captures.\n',encoding='utf-8')
p=R/'docs/goals/GAME-STATE.md';s=p.read_text(encoding='utf-8');i=s.index('**AAA113 LIVE');j=s.index('**AAA112',i);p.write_text(s[:i]+text+'\n'+s[j:],encoding='utf-8');(R/'docs/goals/NEW-ISLAND-PROMPT.md').write_text('# Resume NI-AAA\nRead CLAUDE.md, NEW-ISLAND-AAA-GOAL.md and GAME-STATE first.\n\n'+text,encoding='utf-8')
print(json.dumps(dict(raw_files=len(raw),packages=len(packages),decision='rejected',source_sha256=source['sha256'])))
