"""Commit only this retained native water experiment and its evidence."""
from pathlib import Path
import json,subprocess,hashlib
H=Path(__file__).parent;R=H.parents[3];A=R/'docs/audits/new-island/2026-09-21-arch-recess'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def git(*args):return subprocess.check_output(['git',*args],cwd=R,text=True).strip()
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
b=read(H/'baseline.json');parent=b['parent'];b=b['prior_baseline'];b['parent']=parent;assert git('rev-parse','HEAD')==b['parent']
assert read(H/'ownership-released.json')['result']=='ALL_OWNERS_RELEASED'
assert read(H/'preservation.json')['result']=='ARCH_RECESS_PRESERVATION_PASS'
assert read(H/'asset-verification-14368.json')['asset']==read(H/'asset-hash.json')
assert read(H/'water-verification-14368.json')['assets']==read(H/'water-hashes.json')
for p,digest in b['unrelated'].items():assert sha(R/p)==digest,p
paths=[R/p for p in ('.gitattributes','scripts/game/new_island_rock_patch_native.py','docs/goals/GAME-STATE.md','docs/goals/NEW-ISLAND-PROMPT.md')]
paths += [p for p in H.iterdir() if p.is_file() and p.suffix in ('.py','.json','.md','.csv','.npz','.png','.gz','.blend','.fbx')]
paths += [p for p in A.iterdir() if p.is_file()]
paths += list((R/'unreal/SeaplaneVR/Content/SeaplaneVR/Islands/Island02/ArchRecess_V1Trial').glob('*.uasset'))
names=sorted(p.relative_to(R).as_posix() for p in paths);digests={p:sha(R/p) for p in names}
assert set(git('diff','--cached','--name-only').splitlines()).issubset(set(names))
git('add','--',*names);assert sorted(git('diff','--cached','--name-only').splitlines())==names;git('diff','--cached','--check');lfs=[]
for p,digest in digests.items():
 if git('check-attr','filter','--',p).endswith(': lfs'):assert 'oid sha256:'+digest in git('show',':'+p);lfs.append(p)
git('commit','-m','Retain tested arch recess without promoting insufficient visual change')
head=git('rev-parse','HEAD');assert git('rev-parse','HEAD^')==b['parent'];assert sorted(git('diff-tree','--no-commit-id','--name-only','-r',head).splitlines())==names
for p,digest in digests.items():assert sha(R/p)==digest
for p,digest in b['unrelated'].items():assert sha(R/p)==digest
for row in b['selectors']:assert sha(Path(row['config']))==row['sha256']
assert not git('diff','--cached','--name-only')
out=R/'gates/mcp/aaa78-coast-checkpoint';out.mkdir();(out/'checkpoint-head-verified.json').write_text(json.dumps(dict(result='SCOPED_HEAD_VERIFIED',head=head,parent=b['parent'],files=digests,lfs=lfs,unrelated=len(b['unrelated']),whole_goal_accepted=False),indent=2)+'\n')
print(json.dumps(dict(head=head,files=len(names),lfs=len(lfs),unrelated=len(b['unrelated']))))
