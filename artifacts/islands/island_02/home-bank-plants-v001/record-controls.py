from pathlib import Path
import json,hashlib
H=Path(__file__).parent;R=H.parents[3]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
runs=[]
for folder in ['runtime-controls','runtime-lods']:
 p=H/folder;assert read(p/'result.json')['exit_code']==0
 frames={f.name:sha(f) for f in (p/'Frames').glob('*.png')};assert len(frames)==5
 runs.append(dict(folder=folder,plan=read(p/'plan.json'),result=read(p/'result.json'),frames_sha256=frames))
assert runs[0]['frames_sha256']['baseline.png']==runs[1]['frames_sha256']['baseline.png']
r=dict(result='FOLIAGE_DITHER_PATH_ISOLATED',runs=runs,actual_images_reviewed=['runtime-controls/'+x for x in runs[0]['frames_sha256']]+['runtime-lods/'+x for x in runs[1]['frames_sha256']],findings=['Baseline lacks five shaded bank trees; two sunlit trees remain.','No occlusion, terrain LOD0 and rebuilding HISM trees do not restore the five trees.','Each forced foliage LOD0/1/2/3 restores all seven bank trees.','Automatic LOD with foliage.DitheredLOD=0 also restores all seven bank trees.','Latest engine-audio-worn-1 baseline is pixel-identical to H218 baseline.'],source_hypothesis='Engine HISM CPU traversal adds max WPO extent to its LOD sphere radius, while InstancedStaticMesh dither shader parameters do not. The retained root material declares28cm; branch/leaf wind declares10cm. Inspect fresh materials and trial explicit WPO bounds before accepting a fix.',no_asset_changes=True,no_flight_tests=True)
(H/'runtime-controls-analysis.json').write_text(json.dumps(r,indent=2)+'\n')
p=R/'docs/goals/GAME-STATE.md';s=p.read_text(encoding="utf-8");a=s.index('**AAA219 ');b=s.index('**AAA218 DELIVERED',a)
block='''**AAA219 ACTIVE — home-bank foliage distance transition correction.**
Previous goal turn PROGRESS: fresh editor/PIE data and ten packaged control views.
H219=artifacts/islands/island_02/home-bank-plants-v001 (D-backed). NI-D15: no flight tests.
All12 retained plants have exact editor/PIE poses and bounds;72 spatial queries pass.
Five shaded bank trees disappear only in automatic dithered LOD. All four forced
foliage LODs and automatic LOD without dithering restore them. Occlusion disabling,
terrainLOD0 and HISM rebuild do not. All actual control images reviewed; both
runs exit0. Latest engine-audio-worn-1 baseline is pixel-identical to H218.
Engine code suggests a CPU-versus-shader LOD-radius mismatch from WPO bounds;
not yet a proven scene fix. Fresh material inspection and a bounded candidate next.
Audio native ownership RELEASED; preserve audio b070ac4 and its current launchers.
No scene/asset changes yet. Temporary BANK_PLANTS1 dispatcher retained; exact
rollback dispatcher-before.py. Do not rerun setup.py. Inspect active owner records
before any native launch. Read runtime-controls-analysis.json and README.md.
Upper-bank study locates strongest corners at0.4–1m height;2m contour already
smoother. No source deformation applied. H218 source remains authoritative.
Latest delivery engine-audio-worn-1 includes unchanged H218 scenery. NI-AAA open.

'''
p.write_text(s[:a]+block+s[b:],encoding="utf-8")
p=R/'docs/goals/NEW-ISLAND-PROMPT.md';s=p.read_text(encoding="utf-8");a=s.index('H219 ');b=s.index('H218 home-low-shore',a)
s=s[:a]+'''H219 home-bank-plants-v001 has isolated the five missing bank trees to automatic
dithered foliage LOD. All forced LODs and no-dither automatic LOD restore them.
Read runtime-controls-analysis.json, README.md and live owner records. Audio slot
released; latest delivery/launcher is engine-audio-worn-1 (includes H218 scenery).
No source/scene edits yet. Candidate must retain exact plants, wind and allLODs.
Do not rerun setup.py; dispatcher-before.py is the exact rollback. No flight tests.

'''+s[b:]
s=s.replace('H218 home-low-shore-v001 is DELIVERED. Both launchers select\nhome-low-shore-1;','H218 home-low-shore-v001 scenery is DELIVERED; newer audio launchers select\nengine-audio-worn-1;')
p.write_text(s,encoding="utf-8")
print('Control findings and ownership persisted.')
