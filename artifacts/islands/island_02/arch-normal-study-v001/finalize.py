"""Record an unsuccessful bounded normal experiment and exact restoration."""
from pathlib import Path
import json,hashlib,shutil
H=Path(__file__).parent;R=H.parents[3];RAW=Path('D:/SeaplaneVR-Authoring/new-island/art-native')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def write(p,x):p.write_text(json.dumps(x,indent=2)+'\n',encoding='utf-8')
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert read(RAW/'aaa120-close-1/result.json')['result']=='COAST_CONTINUITY_RESTORED_CLOSED'
assert 'LogExit: Exiting.' in (R/'gates/mcp/aaa120-arch-normal-native-1/editor.log').read_text(encoding='utf-8')
assert read(H/'source-closed.json')['pid']==12676
assert read(H/'scope-proof.json')['result']=='EXPORTED_NORMAL_ONLY_SCOPE_PASS'
assert read(H/'native-fidelity-review.json')['result']=='SHORELINE_FORM1_NATIVE_FIDELITY_PASS'
images={};cameras={}
for variant in ('original','candidate'):
 for name,shot in [('down','entrance_down'),('close','corner_close')]:
  folder=RAW/f'aaa120-{variant}-{name}-1';src=folder/(shot+'.png');dst=H/(variant+'-'+name+'.png');shutil.copyfile(src,dst);images[dst.name]=sha(dst)
  view=read(folder/'result.json');pose=[view['camera_cm'],view['rotation_deg']];assert view['hidden']==[] and view['selected']==variant.title()
  if name in cameras:assert pose==cameras[name]
  cameras[name]=pose
findings=['Four actual native1280x900 captures inspected: original and candidate downward/oblique-close, matching poses with normal production water and materials. Animation phase was not locked, so water/caustic pixel changes are not evidence of the normal edit.',
 'The normal change produces at most a small local shading difference; the long hard corner and conspicuous vertical underwater face remain. No clear worthwhile visual improvement established. Reject the normal-only candidate and stop this micro-adjustment branch.',
 'Full source positions/topology/UVs/colours/materials and dry/unselected normals preserved;8508otherobjects exact. Every native triangle position and UV matched source; normals within.38910degree packing precision. Native colours and collision were not separately evaluated because the visual trial was rejected.',
 'Original625-actor world reloaded, original mesh/materials/water restored, both owners closed. Source and six native study packages retained unassigned. No production map, bathymetry, material or package change.']
write(H/'visual-review.json',dict(result='NORMAL_ONLY_TRIAL_REJECTED_INSUFFICIENT_VISIBLE_BENEFIT',images=images,cameras=cameras,findings=findings,whole_goal_accepted=False))
assets={p.relative_to(R).as_posix():sha(p) for p in (R/'unreal/SeaplaneVR/Content/SeaplaneVR/Islands/Island02/ArchNormalStudy_V1Trial').glob('*.uasset')};assert len(assets)==6
write(H/'native-packages.json',dict(result='SIX_SAVED_UNASSIGNED_STUDY_PACKAGES',files=assets,production_assigned=False))
raw={}
for folder in list(RAW.glob('aaa120-*'))+[R/'gates/mcp/aaa120-arch-normal-native-1',R/'gates/mcp/aaa120-arch-normal-source-1']:
 for f in folder.rglob('*'):
  if f.is_file():raw[str(f)]=dict(bytes=f.stat().st_size,sha256=sha(f))
write(H/'raw-evidence.json',raw);write(H/'ownership-released.json',dict(result='ALL_OWNERS_CLOSED',blender_pid=12676,unreal_pid=25660,world_restored=True))
text='''**AAA120 — local normal test rejected; accepted island preserved.**
NI-AAA ACTIVE / PROGRESS. H120=artifacts/islands/island_02/arch-normal-study-v001.
Parent AAA119 checkpoint5506f9f8 isolated geometry and shading. Blender12676 inspected
the original8509-object ShorelineForm01; source hash58f19911 unchanged. Authored a
normal-only derivative limited to wholly submerged seabed triangles beside the arch.
10degree cap with spatial fades changes881corner normals on567faces (max25degree
delta). Every vertex, triangle, UV, colour, material, dry/unselected normal and8508
otherobjects exact. Saved/reopened source8950b450, FBX3cd2279a; Blender closed.

Native25660 opened exact canonical625-actor world, imported and explicitly saved
six unassigned ArchNormalStudy_V1Trial packages. Mesh f677fd1e,2,985,174triangles;
build/collision settings and material slots preserved. Every imported triangle
position and UV exact; maximum normal packing error.38910degrees. Exported arrays
independently confirm only567 submerged slot3 faces changed normals. Native colours
and collision not separately evaluated; rejected visual test does not claim those passes.

Four actual native views compared with production water visible, matching downward
and oblique-close cameras. At most a small shading difference; the hard corner and
vertical underwater slab remain. Insufficient visible benefit: REJECTED. Animation
phase not locked, so water/caustic pixel differences are not attributed to normals.
Do not promote or iterate another small normal clamp; no bathymetry/package work.
Original terrain restored, full world reloaded and editor25660 closed. Production
map a3ed9b08/BuiltData148e438f, water, accepted caustics and horizon-water-1 launchers
unchanged. No C++/Blueprint change or new package. All owners released.

Generated Saved/Logs and ShaderDebugInfo moved with211file hashes preserved and
junctions retaining original paths. Saved was already D-backed, so this did not
materially free C. When C reached0free, three completed historical read-evidence
folders (right35-read-1/right35-fresh-read-1/right29-read-1) were relocated to D
with every file hash checked and original paths retained by junctions. C then had
495,607,808bytes free. No evidence deleted; evidence-relocation.json owns the receipts.
Heavy source/native/evidence/temp files use D. Initial Unreal tool-description transport
failure recovered on the same live editor; no restart or duplicated import.

NEXT: the normal micro-adjustment branch is exhausted. Reassess the remaining
environment from integrated lagoon/approach views before allocating another pass
to NI-V56-BED-01. A geometric solution must change the broad sidewall-to-bed form,
with a clearly reviewed low-complexity silhouette/section concept before another
full terrain export; preserve accepted dry cliffs and the measured route. Do not
repeat normal caps, detached talus, minor relief, radius erosion or broad one-axis
footing. Prioritize meaningful reference alignment across water/beach/trees rather
than an imperceptible corner change. Normal played journey still awaits new readiness
evidence; no repeated unchanged resume attempts. Final played/package/headset and
user visual acceptance remain open. Goal stays ACTIVE.
'''
(H/'RESUME.md').write_text(text,encoding='utf-8');(H/'README.md').write_text('# Local arch normal test\n\n'+text,encoding='utf-8')
p=R/'docs/goals/GAME-STATE.md';s=p.read_text(encoding='utf-8');i=s.index('**AAA120');j=s.index('**AAA119',i);p.write_text(s[:i]+text+'\n'+s[j:],encoding='utf-8')
(R/'docs/goals/NEW-ISLAND-PROMPT.md').write_text('# Resume NI-AAA\nRead CLAUDE.md, NEW-ISLAND-AAA-GOAL.md and GAME-STATE first.\n\n'+text,encoding='utf-8')
print(json.dumps(dict(result='NORMAL_TRIAL_REJECTED_RESTORED_RECORDED',raw_files=len(raw),native_packages=len(assets),reviewed_images=len(images))))
