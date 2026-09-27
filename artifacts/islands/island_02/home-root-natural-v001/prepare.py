from pathlib import Path
import json,hashlib,shutil
H=Path(__file__).parent;R=H.parents[3];prior=H.with_name('home-water-depth-v001')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert not (H/'before.json').exists()
files=read(prior/'before.json')['files']
before={p:sha(R/p) for p in files}
assert before['unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap']==read(prior/'saved-manifest.json')['map_sha256']
(H/'before.json').write_text(json.dumps(dict(previous_turn='PROGRESS:7a1cb326887eb7a09244826f304cbebef9ce6734',files=before),indent=2))
for name in ['.gitattributes','.gitignore','views.json','launch-editor.ps1']:
 shutil.copyfile(prior/name,H/name)
for name in ['capture.py','native-batch.py']:
 s=(prior/name).read_text().replace('HOME_DEPTH1_','ROOT_NATURAL1_').replace('aaa212','aaa213')
 (H/name).write_text(s)
p=R/'scripts/game/new_island_rock_patch_native.py';shutil.copyfile(p,H/'dispatcher.before.py');s=p.read_text()
s=s.replace('def main(N,mode,run_id):',"def main(N,mode,run_id):\n    if mode.startswith('ROOT_NATURAL1_'):\n        import runpy\n        return runpy.run_path(str(N.ROOT/'artifacts/islands/island_02/home-root-natural-v001/native.py'))['main'](N,mode.removeprefix('ROOT_NATURAL1_'),run_id)")
p.write_text(s)
print('H213 prepared with preserved current map, dispatcher and unrelated files')
