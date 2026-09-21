"""Keep actual inspected trial views and receipts separate from production delivery."""
from pathlib import Path
import json,shutil,hashlib
H=Path(__file__).parent;R=H.parents[3];A=R/'docs/audits/new-island/2026-09-21-coast-continuity';B=Path('D:/SeaplaneVR-Authoring/new-island/art-native')
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
names=[('aaa84-toe-original','toe'),('aaa84-toe-noshelf','toe'),('aaa84-toe-dry','toe'),('aaa84-toe-dry-noshelf','toe'),('aaa84-entrance-original','entrance'),('aaa84-entrance-noshelf','entrance'),('aaa84-entrance-dry','entrance'),('aaa84-entrance-original-2','entrance'),('aaa84-entrance-dry-original-2','entrance'),('aaa84-entrance-dry-candidate-1','entrance'),('aaa84-entrance-candidate-1','entrance'),('aaa84-center-candidate-1','center'),('aaa84-center-original-2','center')]
rows=[]
for folder,name in names:
 p=B/folder/(name+'.png');dest=A/(folder+'-'+name+'.png');shutil.copyfile(p,dest);rows.append(dict(path=str(p),copy=dest.name,sha256=sha(p),actually_inspected=True))
(A/'viewed-images.json').write_text(json.dumps(rows,indent=2)+'\n')
raw=[]
for directory in list(B.glob('aaa84-*'))+list((R/'gates/mcp').glob('aaa84-coast-continuity-*')):
 for p in directory.rglob('*'):
  if p.is_file():raw.append(dict(path=str(p),bytes=p.stat().st_size,sha256=sha(p)))
(A/'raw-evidence-manifest.json').write_text(json.dumps(raw,indent=2)+'\n')
rejected=[]
for name in ('DriftwoodCove_ShallowCorner01.blend','SM_Island02_ShallowCorner01.fbx','native-expectations01-rejected.npz','proposal.npz','proposal-navigation.npz','rejected-refinement.npz'):
 p=H/name;rejected.append(dict(path=str(p),sha256=sha(p),bytes=p.stat().st_size,status='REJECTED_OR_SUPERSEDED_LOCAL_ONLY_DO_NOT_IMPORT'))
(H/'rejected-local-artifacts.json').write_text(json.dumps(rejected,indent=2)+'\n')
print(json.dumps(dict(result='SHALLOW_CORNER_TRIAL_PERSISTED',images=len(rows),raw_files=len(raw),rejected_local=len(rejected))))
