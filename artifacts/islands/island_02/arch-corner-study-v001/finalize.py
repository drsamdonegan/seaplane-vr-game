"""Record a rejected coarse visual concept without promoting it."""
from pathlib import Path
import json,hashlib,shutil
H=Path(__file__).parent;R=H.parents[3];RAW=Path('D:/SeaplaneVR-Authoring/new-island/art-native')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def write(p,x):p.write_text(json.dumps(x,indent=2)+'\n',encoding='utf-8')
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert read(RAW/'aaa118-close-1/result.json')['result']=='COAST_CONTINUITY_RESTORED_CLOSED'
assert 'LogExit: Exiting.' in (R/'gates/mcp/aaa118-arch-corner-native-1/editor.log').read_text(encoding='utf-8')
assert read(H/'native-shape-check.json')['result']=='COARSE_NATIVE_SHAPE_PASS'
images={}
for variant in ('control','eroded'):
 for name,shot in [('down','entrance_down'),('close','corner_close')]:
  src=RAW/f'aaa118-{variant}-{name}-1'/(shot+'.png');dst=H/(variant+'-'+name+'.png');shutil.copyfile(src,dst);images[dst.name]=sha(dst)
findings=['Four actual Unreal captures inspected: matched coarse control and eroded concept, downward and oblique close views. Water and deep-water surface components hidden identically; existing apron/shelf and accepted materials unchanged. These are cropped concept meshes, not the original full-resolution cliffs.',
 'The erosion produces a pinched horizontal recess near the wave-contact transition and retains a conspicuous straight underwater edge. It does not deliver a convincing geological transition. Reject this radius projection; do not spend a full-resolution refinement or bathymetry/package cycle on it.',
 'No claim that material seams or normals are the sole cause. Coarse simplification and geometric normals limit attribution. A later investigation should isolate the silhouette with neutral material and independently inspect material/normal transitions before changing terrain again.',
 'All 625 production actors restored, original map reloaded, no map save. Both public launchers retain horizon-water-1 and accepted flowing cliff caustics.']
write(H/'visual-review.json',dict(result='COARSE_RADIUS_EROSION_REJECTED',images=images,findings=findings,whole_goal_accepted=False))
assets={}
for p in (R/'unreal/SeaplaneVR/Content/SeaplaneVR/Islands/Island02/ArchCornerStudy_V1Trial').glob('*.uasset'):assets[p.relative_to(R).as_posix()]=sha(p)
assert len(assets)==7
write(H/'native-packages.json',dict(result='SEVEN_SAVED_UNASSIGNED_STUDY_PACKAGES',files=assets,production_assigned=False))
raw={}
for folder in list(RAW.glob('aaa118-*'))+list((R/'gates/mcp').glob('aaa118-arch-corner-*-*')):
 for f in folder.rglob('*'):
  if f.is_file():raw[str(f)]=dict(bytes=f.stat().st_size,sha256=sha(f))
write(H/'raw-evidence.json',raw)
write(H/'ownership-released.json',dict(result='ALL_OWNERS_CLOSED',blender_pids=[13724,14372],unreal_pid=17724,world_restored=True))
text='''**AAA118 — coarse corner erosion reviewed and rejected; current island preserved.**
NI-AAA ACTIVE / PROGRESS. H118=artifacts/islands/island_02/arch-corner-study-v001.
Parent AAA117 checkpoint eb370fb7; its live journey remains unverified. No new
readiness response; do not repeat the unchanged foreground/resume attempts.

Source cross-sections (10 heights, 3688 segments) confirm the arch side near local
X14,Y94.24 is almost vertical between -6m and -1m; the adjoining bed curves with
depth. Exact source faces and geometric/corner normals inspected. No sole-cause
claim. Original ShorelineForm01 source and full terrain remain untouched.
Blender13724 made a cropped decimated matched concept pair, with a bounded inward
multi-axis corner radius and narrow waterline fade. Concept01 failed orientation
preflight (33 reversals, five original near-zero faces). Blender14372 saved/reopened
Concept02 after pinning underside caps, reducing local displacement and removing
the same five near-zero faces from both controls. Each has 11,631 vertices and
22,213 triangles; 317 adjusted vertices, maximum movement 3.011m. This is a cropped
shape study, not closed production topology or a gameplay mesh. Both Blender owners closed.

Source02 f47a51e3; control FBX5415ef4e, eroded FBXabff03d5. Native17724 imported and
explicitly saved seven unassigned ArchCornerStudy_V1Trial packages. Initial import
stopped because FBX omitted the unused fifth beach-contact slot: inspected four
occupied slots, restored original fifth slot for component compatibility, then
continued. Read-only inspection serialization and offline Python-environment errors
were corrected; no production mutation. All imported positions exact and material
section triangle connectivity matched source02. Not UV/normal/colour/collision acceptance.

Four actual native water-hidden captures compared. Radius erosion pinches the
waterline into an artificial shelf and leaves a straight underwater edge: REJECTED.
Do not promote, regenerate a depth atlas, refine the full mesh or package this study.
Full625-actor world restored and reloaded; editor17724 closed. Production map
a3ed9b08/BuiltData148e438f and both horizon-water-1 launchers unchanged. Existing
flowing caustics, accepted cliffs, trees, beach and rickety jetty remain current.

NEXT: show/review the existing moving caustics with the user. Independent NI-V56-BED-01
work should first isolate silhouette using neutral shading, then compare material
and normal transitions on the accepted terrain; do not repeat radius erosion,
detached talus, minor relief or broad one-axis footing. Coarse concept failure is
not evidence for another dense terrain edit. Normal played arrival/taxi/escape,
current packaged journey, final stereo measurement and user visual review remain
open. Continue from new user feedback or a clearly discriminating diagnostic.
'''
(H/'RESUME.md').write_text(text,encoding='utf-8');(H/'README.md').write_text('# Arch-corner concept review\n\n'+text,encoding='utf-8')
f=R/'docs/goals/GAME-STATE.md';s=f.read_text(encoding='utf-8');i=s.index('**AAA118');j=s.index('**AAA117',i);f.write_text(s[:i]+text+'\n'+s[j:],encoding='utf-8')
(R/'docs/goals/NEW-ISLAND-PROMPT.md').write_text('# Resume NI-AAA\nRead CLAUDE.md, NEW-ISLAND-AAA-GOAL.md and GAME-STATE first.\n\n'+text,encoding='utf-8')
print(json.dumps(dict(result='COARSE_STUDY_REJECTED_RESTORED_RECORDED',raw_files=len(raw),native_packages=len(assets))))
