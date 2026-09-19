from pathlib import Path
import json,hashlib,subprocess
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
old=json.loads((H.with_name('crown-lod-v001')/'protected-before.json').read_text())['rows'];rows=[]
for x in old:
 p=R/x['path'];rows.append(dict(path=x['path'],sha256=sha(p),category='exact'))
root=R/'unreal/SeaplaneVR/Content/SeaplaneVR/Islands/Island02'
for folder in ('CrownLOD_V1Trial','LeafPolish_V1Trial','WaterReflection_V1Trial'):
 for p in (root/folder).glob('*.uasset'):
  path=p.relative_to(R).as_posix()
  if not any(x['path']==path for x in rows):rows.append(dict(path=path,sha256=sha(p),category='exact'))
for name in ('saved-manifest.json','DriftwoodCove_CrownLOD01.blend'):
 p=H.with_name('crown-lod-v001')/name;rows.append(dict(path=p.relative_to(R).as_posix(),sha256=sha(p),category='exact'))
record=dict(parent=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),rows=rows)
assert not (H/'protected-before.json').exists();(H/'protected-before.json').write_text(json.dumps(record,indent=2));print(len(rows))
