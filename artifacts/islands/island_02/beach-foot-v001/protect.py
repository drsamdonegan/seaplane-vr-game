from pathlib import Path
import json,hashlib,subprocess
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;P=H.with_name('beach-scatter-v001')
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
prior=json.loads((R/'docs/audits/new-island/2026-09-19-beach-scatter/preservation.json').read_text());changes={x['path']:x for x in prior['intended_changes']}
rows=json.loads((P/'protected-before.json').read_text())['rows']
for row in rows:
 expected=changes[row['path']]['after'] if row['path'] in changes else row['sha256'];assert sha(R/row['path'])==expected,row['path'];row['sha256']=expected
for p in list((R/'unreal/SeaplaneVR/Content/SeaplaneVR/Islands/Island02/BeachScatter_V1Trial').glob('*.uasset'))+[P/'DriftwoodCove_BeachScatter01.blend',P/'placements.json']:
 rows.append(dict(path=p.relative_to(R).as_posix(),sha256=sha(p),category='exact'))
assert not (H/'protected-before.json').exists()
(H/'protected-before.json').write_text(json.dumps(dict(parent=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),rows=rows),indent=2))
print(json.dumps(dict(protected_files=len(rows))))
