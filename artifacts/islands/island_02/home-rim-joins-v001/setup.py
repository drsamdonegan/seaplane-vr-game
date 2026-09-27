from pathlib import Path
import json,hashlib,shutil,subprocess
H=Path(__file__).parent;R=H.parents[3];P=H.with_name('home-root-natural-v002')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
files=json.loads((P/'before.json').read_text())['files']
before={p:sha(R/p) for p in files}
(H/'before.json').write_text(json.dumps(dict(previous_turn='PROGRESS:'+subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),files=before),indent=2))
shutil.copy2(R/'scripts/game/new_island_rock_patch_native.py',H/'dispatcher-before.py')
shutil.copy2(R/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap',H/'map-before.umap')
for name in ['native-batch.py','capture.py']:
 s=(P/name).read_text().replace('aaa214','aaa215').replace('ROOT_NATURAL2_','RIM_JOINS1_');(H/name).write_text(s)
views=json.loads((P/'views.json').read_text())
views.update(rim_water=dict(position_cm=[30500,-11600,240],target_cm=[25300,-14600,2700]),rim_coast=dict(position_cm=[36000,-14500,1600],target_cm=[25000,-15700,2700]),rim_top=dict(position_cm=[27500,-13800,5100],target_cm=[24800,-14800,2900]))
(H/'views.json').write_text(json.dumps(views,indent=2))
s=(H/'dispatcher-before.py').read_text();s=s.replace("    sub='rock-patch-v007'","    if mode.startswith('RIM_JOINS1_'):\n        p=N.ROOT/'artifacts/islands/island_02/home-rim-joins-v001/native.py'\n        spec=i.spec_from_file_location('home_rim_joins',p);m=i.module_from_spec(spec);spec.loader.exec_module(m)\n        return m.main(N,mode.removeprefix('RIM_JOINS1_'),run_id)\n    sub='rock-patch-v007'")
(R/'scripts/game/new_island_rock_patch_native.py').write_text(s)
print('H215 baseline and serial tools prepared')
