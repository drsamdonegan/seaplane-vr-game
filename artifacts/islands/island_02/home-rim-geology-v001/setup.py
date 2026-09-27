from pathlib import Path
import json,hashlib,shutil,subprocess
H=Path(__file__).parent;R=H.parents[3];P=H.with_name('home-rim-joins-v001')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
files=json.loads((P/'before.json').read_text())['files']
(H/'before.json').write_text(json.dumps(dict(previous_turn='PROGRESS:'+subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),files={p:sha(R/p) for p in files}),indent=2))
for src,dst in [(R/'scripts/game/new_island_rock_patch_native.py',H/'dispatcher-before.py'),(R/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap',H/'map-before.umap')]:shutil.copy2(src,dst)
for n in ['native-batch.py','capture.py','launch-editor.ps1','call-blender.py','.gitignore','.gitattributes','views.json']:
 t=(P/n).read_text(encoding='utf-8').replace('aaa215','aaa216').replace('RIM_JOINS1_','RIM_GEO1_');(H/n).write_text(t,encoding='utf-8')
t=(H/'dispatcher-before.py').read_text();t=t.replace("    sub='rock-patch-v007'","    if mode.startswith('RIM_GEO1_'):\n        p=N.ROOT/'artifacts/islands/island_02/home-rim-geology-v001/native.py'\n        spec=i.spec_from_file_location('home_rim_geology',p);m=i.module_from_spec(spec);spec.loader.exec_module(m)\n        return m.main(N,mode.removeprefix('RIM_GEO1_'),run_id)\n    sub='rock-patch-v007'")
(R/'scripts/game/new_island_rock_patch_native.py').write_text(t)
print('H216 prepared; no native asset mutation.')
