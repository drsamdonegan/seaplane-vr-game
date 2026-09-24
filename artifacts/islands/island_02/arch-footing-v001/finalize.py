"""Record the rejected native comparison without promoting experimental assets."""
from pathlib import Path
import hashlib,json,shutil,subprocess
H=Path(__file__).parent;R=H.parents[3];RAW=Path('D:/SeaplaneVR-Authoring/new-island/art-native')
A=R/'docs/audits/new-island/2026-09-22-arch-footing'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def write(p,x):p.write_text(json.dumps(x,indent=2)+'\n',encoding='utf-8')
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert read(RAW/'aaa116-close-1/result.json')['result']=='COAST_CONTINUITY_RESTORED_CLOSED'
assert read(H/'source-closed.json')['result']=='ARCH_FOOTING_SOURCE_CLOSED'
assert 'LogExit: Exiting.' in (R/'gates/mcp/aaa116-arch-footing-native-1/editor.log').read_text(encoding='utf-8')
source=read(H/'source-manifest.json');export=read(H/'export-manifest.json')
assert sha(Path(source['source']))==source['sha256'];assert sha(Path(export['fbx']))==export['fbx_sha256']
images=[('aaa116-before-down-1','entrance_down'),('aaa116-candidate-down-1','entrance_down'),('aaa116-before-exit-1','exit'),('aaa116-candidate-exit-1','exit'),('aaa116-rock-bed-down-1','entrance_down')]
assert A.is_dir()
for run,name in images:shutil.copyfile(RAW/run/(name+'.png'),A/(run+'.png'))
write(H/'visual-review.json',dict(result='REJECT_ARCH_FOOTING01_FOR_PRODUCTION',actually_inspected=[str(A/(run+'.png')) for run,_ in images],findings=['The broad continuous footing makes the underwater support mass larger and more slab-like; the left side becomes a dark sloping curtain. The prominent straight edge persists.','The matched taxi-height view does not show a convincing improvement sufficient to retain the added geometry.','One diagnostic on ORIGINAL terrain replaced only seabed slot3 with cliff slot0 material. The straight underwater edge remains visible. Material identity alone is not the cause; geometry and normals remain unresolved. This whole-seabed substitution is not a proposed art treatment.','Original geometry, water and all material overrides restored, full 625-actor baseline reloaded, editor closed.'],scope='Five actual Unreal stills; matched camera poses, live wave phases differ. Not a pixel difference, motion, cost, fresh candidate, packaged candidate, full played route or stereo acceptance.',whole_goal_accepted=False))
packages={str(p.relative_to(R)).replace('\\','/'):sha(p) for p in (R/'unreal/SeaplaneVR/Content/SeaplaneVR/Islands/Island02/ArchFooting_V1Trial').glob('*.uasset')}
assert len(packages)==9;write(H/'native-packages.json',packages)
raw={}
for folder in list(RAW.glob('aaa116-*'))+list((R/'gates/mcp').glob('aaa116-arch-footing-*-1')):
 for p in folder.rglob('*'):
  if p.is_file():raw[str(p)]=dict(bytes=p.stat().st_size,sha256=sha(p))
write(H/'raw-evidence.json',raw)
write(H/'ownership-released.json',dict(result='ALL_AUTHORING_OWNERS_CLOSED',blender_pid=26588,unreal_pid=26224,source_clean=True,native_full_world_restored=True))
text='''**AAA116 — broad submerged footing rejected; NI-AAA ACTIVE / PROGRESS.**
H116=artifacts/islands/island_02/arch-footing-v001. Previous AAA115 delivery remains
current: horizon-water-1, checkpoint c334cf6f. Flowing cliff caustics are delivered.
Blender MCP26588 surveyed the original ShorelineForm01 with2193 vertical,816 side
and357 lagoon-facing rays. The rear support at X14,Y94.24 is vertical for six metres.
Standalone ArchFooting01 extends its submerged foundation lagoonward up to9m.
Source da5981da / FBX f26bcd03 saved/reopened/exported, original8509-object source
preserved.3437034triangles (+451860/+15.14%); no new unmatched topology edges or
float32 face reversals. Dry refinement error<=.000007548m; complete central22m
face corridor protected by pinning15 underside vertices.1367vertices constrained
for face orientation/gradient, max adjustment1.431m. Source owner closed cleanly.

Native26224 imported/saved9unassigned packages in ArchFooting_V1Trial. All imported
corner positions/UVs exact, packed-normal error<=.3891degrees;6174742render colours
verified within8bit quantization.279source/native rays agree within.001682cm;
51protected route/jetty contact pairs pass predeclared roundoff guards. Not a full
aircraft sweep or self-intersection proof. Combined bathymetry15935pixels changed,
9619encoded; prior reconstruction error<=.000015371cm, unchanged.05cm guard.
Current HorizonFiltered01 copied with only its measured bathymetry sample AND
TextureObject3 changed. Full explicit bindings/graph match; zero compiler errors.

Four matched actual downward/taxi views inspected. The broader footing enlarges
the slab/curtain appearance and leaves the straight edge prominent: REJECTED,
not pending promotion. One further ORIGINAL-terrain diagnostic assigns cliff
material to seabed slot3; its actual downward view retains the straight underwater
edge. Material identity alone is not the cause. This is not a production candidate.
All geometry/water/materials restored, full625-actor baseline reloaded and editor
26224 closed. Production map a3ed9b08, BuiltData148e438f and both horizon-water-1
launchers remain exact. No rebuild or new performance acceptance for rejected work.

Next: user review of the existing actual cliff-caustics motion preview and playable
build. NI-V56-BED-01 remains open. Do not repeat detached rock coverage, small relief,
one-axis broad footing warps or whole-seabed material replacement. Further bed work
needs a different geological shape/topology concept, with source cross-sections and
a coarse visual proof before high-density refinement, atlas generation or import.
Preserve accepted dry cliffs and central route. Normal played arrival/taxi/escape,
stereo90Hz performance and final user visual review remain outstanding. The overall
goal stays ACTIVE; no full AAA acceptance. All authoring owners released.
'''
(H/'RESUME.md').write_text(text,encoding='utf-8')
(H/'AUTHORING.md').write_text('# ArchFooting01: rejected source and native experiment\n\n'+text,encoding='utf-8')
(A/'README.md').write_text('# Broad submerged footing comparison\n\n'+text+'\nThe five PNGs are actual Unreal captures; see visual-review.json for the bounded decision.\n',encoding='utf-8')
p=R/'docs/goals/GAME-STATE.md';s=p.read_text(encoding='utf-8');i=s.index('**AAA116');j=s.index('**AAA115',i);p.write_text(s[:i]+text+'\n'+s[j:],encoding='utf-8')
(R/'docs/goals/NEW-ISLAND-PROMPT.md').write_text('# Resume NI-AAA\nRead CLAUDE.md, NEW-ISLAND-AAA-GOAL.md and GAME-STATE first.\n\n'+text,encoding='utf-8')
print(json.dumps(dict(result='REJECTED_RESTORED_RECORDED',raw_files=len(raw),packages=len(packages))))
