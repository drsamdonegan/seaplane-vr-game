"""Commit the bounded AAA86 source/evidence and preserve unrelated work."""
from pathlib import Path
import json,hashlib,subprocess
H=Path(__file__).parent;R=H.parents[3];A=R/'docs/audits/new-island/2026-09-21-coast-seam';P=H.with_name('coastal-boulders-v001')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def git(*args):return subprocess.check_output(['git',*args],cwd=R,text=True).strip()
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
parent='71de807f7bab9ab9d94cf43e34cb09dead7956ed';assert git('rev-parse','HEAD')==parent;assert read(H/'ownership-released.json')['result']=='ALL_OWNERS_RELEASED';assert read(H/'preservation.json')['result']=='CURRENT_PRODUCTION_PRESERVED'
native=[]
for row in read(H/'water-manifest.json')['candidates'].values():
 for item in row['packages']:
  p=R/'unreal/SeaplaneVR/Content'/(item['path'].split('.')[0][6:]+'.uasset');assert sha(p)==item['sha256'];native.append(p)
paths=[R/p for p in ('.gitattributes','scripts/game/new_island_rock_patch_native.py','docs/goals/GAME-STATE.md','docs/goals/NEW-ISLAND-PROMPT.md')]
paths += [p for p in H.iterdir() if p.is_file() and p.suffix in ('.py','.json','.md','.png','.blend','.fbx')]
paths += [H/p for p in ('rejected-refinement.npz','proposal-closed.npz','native-expectations.npz')]
paths += native+[p for p in A.iterdir() if p.is_file()]
names=sorted(set(p.relative_to(R).as_posix() for p in paths));digests={p:sha(R/p) for p in names};assert set(git('diff','--cached','--name-only').splitlines()).issubset(names)
baseline=read(P/'baseline.json')
for name,digest in baseline['unrelated'].items():assert sha(R/name)==digest,name
git('add','--',*names);assert sorted(git('diff','--cached','--name-only').splitlines())==names;git('diff','--cached','--check');lfs=[]
for name,digest in digests.items():
 if git('check-attr','filter','--',name).endswith(': lfs'):assert 'oid sha256:'+digest in git('show',':'+name);lfs.append(name)
git('commit','-m','Author broader submerged passage slope candidate and coast comparisons')
head=git('rev-parse','HEAD');assert git('rev-parse','HEAD^')==parent;assert sorted(git('diff-tree','--no-commit-id','--name-only','-r',head).splitlines())==names
for name,digest in digests.items():assert sha(R/name)==digest,name
for name,digest in baseline['unrelated'].items():assert sha(R/name)==digest,name
for row in read(P/'launcher-selection.json')['selectors']:assert sha(Path(row['config']))==row['after_sha256']
out=R/'gates/mcp/aaa86-source-checkpoint';out.mkdir();(out/'head-verified.json').write_text(json.dumps(dict(result='SCOPED_HEAD_VERIFIED',parent=parent,head=head,files=digests,lfs=lfs,whole_goal_accepted=False),indent=2)+'\n');print(json.dumps(dict(head=head,files=len(names),lfs=len(lfs),unrelated=len(baseline['unrelated']))))
