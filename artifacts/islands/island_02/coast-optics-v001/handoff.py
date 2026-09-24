from pathlib import Path
import json,hashlib,subprocess
H=Path(__file__).parent;R=H.parents[3]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(p,v):p.write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
baseline=read(H/'baseline.json');rows=read(H/'protected-before.json')
for row in rows:assert sha(R/row['path'])==row['sha256'],row['path']
for row in baseline['external_files']:assert sha(R/row['path'])==row['sha256'],row['path']
for row in baseline['selectors']:assert sha(Path(row['config']))==row['after_sha256'],row['config']
B=Path('D:/SeaplaneVR-Authoring/new-island/art-native')
assert read(B/'aaa68-restore-production-1/result.json')['result']=='COAST_ORIGINAL_RESTORED'
assert read(B/'aaa68-close-1/result.json')['result']=='COAST_NATIVE_CLOSED'
write(H/'preservation.json',dict(result='COAST_OPTICS_PRESERVATION_PASS',pin_rows=len(rows),unique_files=len({r['path'] for r in rows}),external_files=len(baseline['external_files']),selectors=len(baseline['selectors']),production_restored=True,whole_goal_accepted=False))
images=[p for p in sorted(B.glob('aaa68-*/coast.png'))]
write(H/'evidence-index.json',dict(images=[dict(path=str(p),sha256=sha(p)) for p in images],raw_directories=[str(p) for p in sorted(B.glob('aaa68-*')) if p.is_dir()],fresh_reload_verified=False,whole_goal_accepted=False))
text='''**AAA68 checkpoint — coast water diagnosis retained, production restored.**
Eight diagnostic water materials remain saved and UNASSIGNED in CoastOptics_V1Trial.
Single-output refraction, opacity, base colour, emissive and specular controls did
not remove the projected coast edge. Disabling fog and shadows also left it present;
both console settings were restored. Raw and capped depth visualizations retain the
edge; constant unlit grey removes it. Next: inspect actual SceneDepth/PixelDepth,
world-to-local UV and coverage values at the boundary before another optical change.
This is diagnostic progress, not a delivered water improvement or AAA acceptance.
Native17612 verified the 16 saved packages in-session, restored all594 original actor
records and the exact production map, then closed. No fresh asset reload this pass.
11 completed coast images and raw receipts remain indexed in
artifacts/islands/island_02/coast-optics-v001/evidence-index.json.
Protected files, external work and both AAA66 launch selectors verified unchanged.
The latest jetty request is already delivered by AAA54:37m to18.5m,82 uneven split
boards. Its packaged view was rechecked; do not halve it a second time.
NI-AAA remains ACTIVE. See coast-optics-v001/AUTHORING.md for resume details.
'''
p=R/'docs/goals/GAME-STATE.md';s=p.read_text(encoding='utf-8');start=s.index('**AAA68 in progress');end=s.index('**AAA67 —',start);p.write_text(s[:start]+text+'\n'+s[end:],encoding='utf-8')
p=R/'docs/goals/NEW-ISLAND-PROMPT.md';s=p.read_text(encoding='utf-8');idx=s.index('**AAA67 —');p.write_text(s[:idx]+text+'\n'+s[idx:],encoding='utf-8')
(H/'AUTHORING.md').write_text('# Coast optical diagnostics — AAA68\n\n'+text+'\nResume with a new guarded native owner and fresh inspection; the old in-memory state is gone.\nRead native-pilot.py and water.py. The coast shelf fixture and RayCoast02 parent remain\nAAA67 assets. No geometry was authored this pass. All changes are currently uncommitted.\nProduction restoration and close receipts are in art-native/aaa68-restore-production-1\nand aaa68-close-1. Do not present the diagnostic materials as production improvements.\n',encoding='utf-8')
print(json.dumps(read(H/'preservation.json')))
