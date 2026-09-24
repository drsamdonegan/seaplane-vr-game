"""Persist original-terrain shading isolation and restore evidence."""
from pathlib import Path
import json,hashlib,shutil
H=Path(__file__).parent;R=H.parents[3];RAW=Path('D:/SeaplaneVR-Authoring/new-island/art-native')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def write(p,x):p.write_text(json.dumps(x,indent=2)+'\n',encoding='utf-8')
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert read(RAW/'aaa119-close-1/result.json')['result']=='COAST_CONTINUITY_RESTORED_CLOSED'
assert 'LogExit: Exiting.' in (R/'gates/mcp/aaa119-arch-shading-native-1/editor.log').read_text(encoding='utf-8')
assert all(not m['compile_errors'] for m in read(H/'materials.json')['materials'])
images={};cameras={}
for variant in ('original','neutral','face'):
 for name,shot in [('down','entrance_down'),('close','corner_close')]:
  take=2 if (variant,name)==('original','down') else 1
  folder=RAW/f'aaa119-{variant}-{name}-{take}';src=folder/(shot+'.png');dst=H/(variant+'-'+name+'.png');shutil.copyfile(src,dst);images[dst.name]=sha(dst)
  view=read(folder/'result.json');pose=[view['camera_cm'],view['rotation_deg']]
  assert view['hidden']==['deep','water'] and view['selected']==('Original' if variant=='original' else variant.upper())
  if name in cameras:assert pose==cameras[name]
  cameras[name]=pose
assert 'cap=math.radians(35)' in (H.with_name('shoreline-form-v001')/'author.py').read_text(encoding='utf-8')
findings=[
 'Six actual native captures inspected. Original full-resolution terrain, identical poses, same lighting and component visibility. Only five terrain material overrides changed; water and deep-ocean surface components hidden for all captures. Shelf/apron/light functions remained unchanged.',
 'The large straight submerged side and corner remain in both grey controls: the blocklike form is geometric, not solely a colour/normal-map artifact. Original underwater colours accentuate it.',
 'The narrow faceted strip is more conspicuous with interpolated normals; face-normal lighting reduces its appearance. Face-normal lighting also facets accepted upper detail, so it is not a production replacement. Neither grey control resolves the large form.',
 'Source arrays are hash-pinned. In the declared 3101-face corner region,17 faces have corner-normal disagreement over30degrees and none over60; max35.00030degrees matches the deliberate35degree cap in original author.py. This is no evidence of import corruption or automatically invalid normals.',
 'Initial downward capture absent after asynchronous shader compilation and subsequent capture; discarded, then recaptured with actual-file completion checks. Engine CustomDepthWorldUnits diagnostic shader emitted D3D11 compiler warnings. Both newly authored controls compiled without errors; no claim about the failed engine diagnostic mode.',
 'All material/visibility changes restored, full625-actor production world reloaded, editor13880 closed. No terrain, production material, map or package changed.'
]
write(H/'visual-review.json',dict(result='SHAPE_AND_SHADING_CONTRIBUTIONS_ISOLATED',images=images,cameras=cameras,findings=findings,whole_goal_accepted=False))
assets={p.relative_to(R).as_posix():sha(p) for p in (R/'unreal/SeaplaneVR/Content/SeaplaneVR/Islands/Island02/ArchShadingStudy_V1Trial').glob('*.uasset')};assert len(assets)==2
write(H/'native-packages.json',dict(result='TWO_SAVED_UNASSIGNED_DIAGNOSTIC_MATERIALS',files=assets,production_assigned=False))
raw={}
for folder in list(RAW.glob('aaa119-*'))+[R/'gates/mcp/aaa119-arch-shading-native-1']:
 for f in folder.rglob('*'):
  if f.is_file():raw[str(f)]=dict(bytes=f.stat().st_size,sha256=sha(f))
write(H/'raw-evidence.json',raw);write(H/'ownership-released.json',dict(result='ALL_OWNERS_CLOSED',unreal_pid=13880,world_restored=True))
text='''**AAA119 — original arch shape and shading isolated; scene restored.**
NI-AAA ACTIVE / PROGRESS. H119=artifacts/islands/island_02/arch-shading-study-v001.
Parent AAA118 checkpoint8a69416a rejected coarse radius erosion. Native13880 opened
the canonical625-actor AAA115 world. Two texture-free grey diagnostic materials
compiled with zero errors, explicitly saved unassigned in ArchShadingStudy_V1Trial.
One keeps interpolated normals; one uses derivative geometric face normals aligned
to vertex orientation. Full original ShorelineForm01 mesh unchanged throughout.

Six actual1280x900 native captures inspected: production/neutral/face-normal shading
at matching downward and oblique-close poses, with water/deep surfaces hidden.
The broad straight underwater face persists in both grey controls, proving a
geometric contribution. Production colour strengthens it. Interpolated normals
make the narrow triangular strip more conspicuous; face normals reduce the strip
but facet upper detail and do not fix the broad form. Neither control is production art.
Read-only hash-pinned source survey:3101 faces in absX12..20,Y85..108,Z-12..2m;
17 faces over30deg corner-to-face normal disagreement, none over60deg, maximum
35.00030deg. Original author.py explicitly caps these normals at35deg: deliberate
smoothing, not evidence of corrupt import. Do not replace all normals or dry cliffs.

Initial documentation UTF8 read corrected before write. First downward capture
was absent after asynchronous shader compilation/subsequent capture; discarded and
recaptured after waiting for actual files. Built-in CustomDepthWorldUnits SM5
diagnostic shader emitted D3D11 compiler warnings; new control materials had zero
compile errors. No use of that failed engine mode as evidence. All six reviewed
images are saved, with matching camera/visibility receipts and source survey.

Original five material overrides and visibility restored; full world reloaded and
editor13880 closed. Map a3ed9b08/BuiltData148e438f and both horizon-water-1 launchers
unchanged. Accepted flowing caustics, home, cliffs, trees, beach and jetty preserved.
No Blender/C++/Blueprint/package change; two diagnostic assets remain unassigned.

NEXT: if continuing NI-V56-BED-01, separate the narrow normal transition from the
broad vertical face. A local source normal experiment should target surveyed corner
faces only and retain all positions/UVs/colours/materials/dry normals; judge against
production shading in actual native views, not grey controls. It cannot by itself
resolve the larger geometric form. Any later landform concept must propose a clear
rock-to-bed relationship before another dense export; do not repeat rejected radius
erosion, talus cover, minor relief or broad one-axis footing. Keep user-accepted dry
cliffs intact and prioritise coherent water/shore appearance. Live normal journey
still requires new readiness evidence; do not repeat unchanged resume attempts.
Played arrival/taxi/escape, final package journey, stereo measurement and user visual
review remain open; this diagnostic is progress, not final AAA acceptance.
'''
(H/'RESUME.md').write_text(text,encoding='utf-8');(H/'README.md').write_text('# Arch shape and shading isolation\n\n'+text,encoding='utf-8')
p=R/'docs/goals/GAME-STATE.md';s=p.read_text(encoding='utf-8');i=s.index('**AAA119');j=s.index('**AAA118',i);p.write_text(s[:i]+text+'\n'+s[j:],encoding='utf-8')
(R/'docs/goals/NEW-ISLAND-PROMPT.md').write_text('# Resume NI-AAA\nRead CLAUDE.md, NEW-ISLAND-AAA-GOAL.md and GAME-STATE first.\n\n'+text,encoding='utf-8')
print(json.dumps(dict(result='DIAGNOSTIC_RESTORED_RECORDED',raw_files=len(raw),native_packages=len(assets),reviewed_images=len(images))))
