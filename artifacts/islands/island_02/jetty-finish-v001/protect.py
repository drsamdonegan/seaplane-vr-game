from pathlib import Path
import hashlib, json, subprocess
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;P=H.with_name('leaf-shade-v001')
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
prior=json.loads((R/'docs/audits/new-island/2026-09-19-leaf-shade/preservation.json').read_text())
changes={r['path']:r for r in prior['intended_changes']}
rows=json.loads((P/'protected-before.json').read_text())['rows']
for row in rows:
    expected=changes[row['path']]['after'] if row['path'] in changes else row['sha256']
    assert sha(R/row['path'])==expected,row['path']
    row['sha256']=expected
for p in (R/'unreal/SeaplaneVR/Content/SeaplaneVR/Islands/Island02/LeafShade_V1Trial').glob('*.uasset'):
    rows.append(dict(path=p.relative_to(R).as_posix(),sha256=sha(p),category='exact'))
for name in ['source-ao-02/BoughOcclusionSource01.blend','source-ao-02/BoughOcclusion01_Padded.png']:
    p=P/name;rows.append(dict(path=p.relative_to(R).as_posix(),sha256=sha(p),category='exact'))
assert not (H/'protected-before.json').exists()
(H/'protected-before.json').write_text(json.dumps(dict(parent=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),rows=rows),indent=2))
print(len(rows))
