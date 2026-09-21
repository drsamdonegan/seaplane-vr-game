"""Commit only this attribution experiment and its resume/evidence records."""
from pathlib import Path
import json,hashlib,subprocess
H=Path(__file__).parent;R=H.parents[3];A=R/'docs/audits/new-island/2026-09-21-camp-geometry';P=H.with_name('coastal-boulders-v001')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def git(*args):return subprocess.check_output(['git',*args],cwd=R,text=True).strip()
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
parent='1674e3a8b154b2990b18116bf96da2bc5fb7ba5d';assert git('rev-parse','HEAD')==parent
assert read(H/'ownership-released.json')['result']=='ALL_OWNERS_RELEASED'
assert read(H/'preservation.json')['result']=='CURRENT_PRODUCTION_PRESERVED'
paths=[R/p for p in ('.gitattributes','scripts/game/new_island_rock_patch_native.py','docs/goals/GAME-STATE.md','docs/goals/NEW-ISLAND-PROMPT.md')]
paths += [p for p in H.iterdir() if p.is_file() and p.suffix in ('.py','.json','.md','.png','.npz','.blend','.fbx','.gz','.txt')]
paths += [p for p in A.iterdir() if p.is_file()]
for row in read(H/'native-packages.json')['packages']:
 assert sha(R/row['path'])==row['sha256'];paths.append(R/row['path'])
names=sorted(set(p.relative_to(R).as_posix() for p in paths));digests={p:sha(R/p) for p in names}
staged=git('diff','--cached','--name-only').splitlines();assert not staged or sorted(staged)==names
for p in paths:
 if p.suffix=='.py':compile(p.read_text(encoding='utf-8-sig'),str(p),'exec')
baseline=read(P/'baseline.json')
for name,digest in baseline['unrelated'].items():assert sha(R/name)==digest,name
git('add','--',*names);assert sorted(git('diff','--cached','--name-only').splitlines())==names
git('diff','--cached','--check');lfs=[]
for name,digest in digests.items():
 if git('check-attr','filter','--',name).endswith(': lfs'):
  assert 'oid sha256:'+digest in git('show',':'+name);lfs.append(name)
git('commit','-m','Save camp cloth geometry study and repaired rolled blanket')
head=git('rev-parse','HEAD');assert git('rev-parse','HEAD^')==parent
assert sorted(git('diff-tree','--no-commit-id','--name-only','-r',head).splitlines())==names
for name,digest in digests.items():assert sha(R/name)==digest,name
for name,digest in baseline['unrelated'].items():assert sha(R/name)==digest,name
for row in read(P/'launcher-selection.json')['selectors']:assert sha(Path(row['config']))==row['after_sha256']
out=R/'gates/mcp/aaa89-camp-checkpoint';out.mkdir()
(out/'head-verified.json').write_text(json.dumps(dict(result='SCOPED_HEAD_VERIFIED',parent=parent,head=head,files=digests,lfs=lfs,whole_goal_accepted=False),indent=2)+'\n')
print(json.dumps(dict(head=head,files=len(names),lfs=len(lfs),unrelated=len(baseline['unrelated']))))
