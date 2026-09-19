from pathlib import Path
import json,hashlib,subprocess
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
rows=json.loads((H.with_name('water-planar-v001')/'protected-before.json').read_text())['rows']
for row in rows:assert sha(R/row['path'])==row['sha256'],row['path']
for p in (R/'unreal/SeaplaneVR/Content/SeaplaneVR/Islands/Island02/WaterPlanar_V1Trial').glob('*.uasset'):
 rows.append(dict(path=p.relative_to(R).as_posix(),sha256=sha(p),category='exact'))
assert not (H/'protected-before.json').exists();(H/'protected-before.json').write_text(json.dumps(dict(parent=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),rows=rows),indent=2));print(len(rows))
