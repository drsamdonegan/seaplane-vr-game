from pathlib import Path
import hashlib,json,subprocess
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;P=H.with_name('home-lagoon-unify-v001')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert not (H/'before.json').exists()
files={p:sha(R/p) for p in read(P/'before.json')['files']}
assert files['unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap']==read(P/'saved-manifest.json')['map_sha256']
(H/'before.json').write_text(json.dumps(dict(previous_turn='PROGRESS',head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),files=files),indent=2))
d=R/'scripts/game/new_island_rock_patch_native.py';(H/'dispatcher.before.py').write_bytes(d.read_bytes())
t=d.read_text();needle='def main(N,mode,run_id):\n';assert needle in t
t=t.replace(needle,needle+"    if mode.startswith('HOME_RIM1_'):\n        path=N.ROOT/'artifacts/islands/island_02/home-rim-v001/native.py'\n        spec=i.spec_from_file_location('_home_rim',path);m=i.module_from_spec(spec);spec.loader.exec_module(m)\n        return m.main(N,mode.removeprefix('HOME_RIM1_'),run_id)\n",1);d.write_text(t)
(H/'.gitignore').write_text('__pycache__/\n*.log\n*.blend1\n*.npz\n')
for name in ['capture.py','call-blender.py']:(H/name).write_text((P/name).read_text().replace('HOME_UNIFY1_','HOME_RIM1_').replace('aaa207','aaa208'))
views=read(P/'views.json');views['home_upper']=dict(position_cm=[0,-15000,2100],target_cm=[7500,-21000,4400]);(H/'views.json').write_text(json.dumps(views,indent=2))
p=R/'docs/goals/GAME-STATE.md';t=p.read_text(encoding='utf-8');note='''**AAA208 ACTIVE — natural home upper cliff forms and wooded rim.**
Previous turn PROGRESS:39682f248e1f46388cad25e19b87508940d006a3.
H208=artifacts/islands/island_02/home-rim-v001 (D-backed).
H207 delivered and selected. Its packaged home water view and original photo-2
freshly reviewed: remaining smooth upper recess and thin crest need real massing.
No native assets changed yet. Current editor23832/session60779 opened for fresh
surface/bounds inspection. Serial Unreal MCP only; no flight tests.
Next: identify the visible upper surfaces, capture a fresh upper view, then author
a bounded connected crest/ledge revision through Blender MCP. Preserve lower wall,
shoreline, planting, compact island and unrelated files. NI-AAA ACTIVE/incomplete.

''';t=t.replace('**AAA207 DELIVERED',note+'**AAA207 DELIVERED',1);p.write_text(t,encoding='utf-8')
print('H208 checkpoint and temporary inspection route prepared.')
