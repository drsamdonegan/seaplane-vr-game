"""Record observed AAA86 results and the exact next action, keeping NI-AAA active."""
from pathlib import Path
import json,hashlib,shutil
H=Path(__file__).parent;R=H.parents[3];A=R/'docs/audits/new-island/2026-09-21-coast-seam';B=Path('D:/SeaplaneVR-Authoring/new-island/art-native')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert read(H/'ownership-released.json')['result']=='ALL_OWNERS_RELEASED';assert read(H/'preservation.json')['result']=='CURRENT_PRODUCTION_PRESERVED';source=read(H/'source-manifest.json');export=read(H/'export-manifest.json');assert sha(Path(source['source']))==source['sha256'];assert sha(Path(export['fbx']))==export['fbx_sha256']
stills=[('aaa86-entrance-original-1','entrance'),('aaa86-entrance-noapron-1','entrance'),('aaa86-entrance-dry-cliff-apron-1','entrance'),('aaa86-entrance-dry-cliff-only-1','entrance'),('aaa86-entrance-scattering21-1','entrance'),('aaa86-entrance-extinction22-1','entrance'),('aaa86-center-extinction22-1','center'),('aaa86-center-original-1','center'),('aaa86-jetty-original-1','jetty'),('aaa86-jetty-extinction22-1','jetty')]
rows=[]
for folder,name in stills:
 p=B/folder/(name+'.png');target=A/(folder+'.png');shutil.copyfile(p,target);rows.append(dict(source=str(p),copy=target.name,sha256=sha(target),actually_inspected=True))
shutil.copyfile(H/'source-sections.png',A/'source-sections.png');rows.append(dict(source=str(H/'source-sections.png'),copy='source-sections.png',sha256=sha(A/'source-sections.png'),actually_inspected=True,kind='source diagnostic, not native visual acceptance'))
(A/'viewed-images.json').write_text(json.dumps(rows,indent=2)+'\n')
raw=[]
for directory in list(B.glob('aaa86-*'))+list((R/'gates/mcp').glob('aaa86-*')):
 for p in directory.rglob('*'):
  if p.is_file():raw.append(dict(path=str(p),bytes=p.stat().st_size,sha256=sha(p)))
(A/'raw-evidence-manifest.json').write_text(json.dumps(raw,indent=2)+'\n')
state='''**AAA86 — broader submerged support source saved; NI-AAA ACTIVE / PROGRESS.**
Previous goal turn PROGRESS: AAA85 delivered the giant coastal rocks and playable build.
Ten actual native views isolate the entrance seam and compare two water derivatives.
The support edge remains with the apron hidden. ColumnScattering21/ColumnExtinction22
do not resolve it; both are saved unassigned trials, not production improvements.
Original water and all 622 actors restored/reloaded before Unreal owner15316 closed.

Blender MCP owner12884 authored PassageSlope01 from the accepted ShorelineForm01.
Unlike earlier small corner trials, this recesses the full submerged passage supports
by up to8m. Source has1,610,842 vertices/3,221,640 triangles. Dry surface above-.8m,
Y/Z and central22m corridor stay exact. Closed topology and float32 orientation pass;
edge-gradient constraints remove spikes in the first unconstrained proposal. Prior
failed projections and unpromoted water variants are retained; see AUTHORING.md.
Source explicitly saved/reopened/exported, UVs/colours/custom normals checked.
Source SHA77d2da31207d002050bab719e40bd065bf20b237a664e49219e8bc5024b4d591;
FBX SHAfe4dd385ee65f9decb4cbe3b19ed705c0667c888f644ca190a08ebdec48229d8.
The inspected source-sections plot is diagnostic, not Unreal visual acceptance.
Blender closed. No native mesh import, candidate collision, new motion or package
acceptance yet. Current map7cb9e738 / BuiltData148e438f and both launchers remain
AAA85 new-island-coastal-boulders-1. Giant rocks, accepted dry cliffs, home island,
controls and18.5m/82-board jetty are preserved. All owners released.

**Next:** import PassageSlope01 into a unique native trial through serial Unreal MCP;
verify geometry/UV/normal/colour fidelity and affected collision. Recompute combined
terrain/apron/shelf bathymetry while retaining CoastalEnvelope20 and the complete-
footprint raster guard. Compare entrance/center/coast/lagoon/jetty and dry/moving views.
Reject new overhangs/joins; do not promote based only on source checks. Continue full
AAA-01..08 including canopy, beach/camp, lighting, played arrival/taxi/escape and final
stereo/performance evidence. No blocker and no final visual acceptance.
Source/resume: artifacts/islands/island_02/coast-seam-v001/AUTHORING.md.
Evidence: docs/audits/new-island/2026-09-21-coast-seam.

'''
p=R/'docs/goals/GAME-STATE.md';text=p.read_text(encoding='utf-8');a=text.index('**AAA85 —');text=text[:a]+state+text[a:];text=text.replace('AAA85 giant coastal boulders delivered; water/coast and canopy refinement remain open.','AAA86 underwater slope source saved; native comparison pending.');p.write_text(text,encoding='utf-8')
p=R/'docs/goals/NEW-ISLAND-PROMPT.md';text=p.read_text(encoding='utf-8');a=text.index('**AAA85 —');p.write_text(text[:a]+state+text[a:],encoding='utf-8')
(A/'README.md').write_text('# AAA86 — underwater support refinement\n\n'+state+'\nSee the source AUTHORING.md for exact rejected trials and verification limits.\n',encoding='utf-8');print(json.dumps(dict(result='AAA86_SOURCE_CHECKPOINT_PERSISTED',images=len(rows),raw_files=len(raw))))
