"""Commit only camp integration, delivery evidence, current map and resume state."""
from pathlib import Path
import json,hashlib,subprocess
H=Path(__file__).parent;R=H.parents[3];A=R/'docs/audits/new-island/2026-09-21-camp-review'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def git(*a):return subprocess.check_output(['git',*a],cwd=R,text=True).strip()
b=read(H/'baseline.json');assert git('rev-parse','HEAD')==b['parent'];assert read(H/'ownership-released.json')['result']=='ALL_OWNERS_RELEASED';assert read(H/'launcher-selection.json')['result']=='CURRENT_INTEGRATED_BUILD_SELECTED';assert read(H/'preservation.json')['result']=='INTEGRATED_PRESERVATION_PASS'
paths=[R/p for p in ('.gitattributes','scripts/game/new_island_rock_patch_native.py','docs/goals/GAME-STATE.md','docs/goals/NEW-ISLAND-PROMPT.md','unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap')]
paths += [p for p in H.iterdir() if p.is_file() and p.suffix in ('.py','.json','.md','.ps1','.gz','.rollback','.csv')];paths += [p for p in A.iterdir() if p.is_file()]
names=sorted(set(p.relative_to(R).as_posix() for p in paths));digests={p:sha(R/p) for p in names};staged=git('diff','--cached','--name-only').splitlines();assert not staged or sorted(staged)==names
for p in paths:
 if p.suffix=='.py':compile(p.read_text(encoding='utf-8-sig'),str(p),'exec')
for name,digest in b['unrelated'].items():assert sha(R/name)==digest,name
git('add','--',*names);assert sorted(git('diff','--cached','--name-only').splitlines())==names;git('diff','--cached','--check');lfs=[]
for name,digest in digests.items():
 if git('check-attr','filter','--',name).endswith(': lfs'):assert 'oid sha256:'+digest in git('show',':'+name);lfs.append(name)
git('commit','-m','Integrate camp canvas and repaired bedroll with verified playable package');head=git('rev-parse','HEAD');assert git('rev-parse','HEAD^')==b['parent'];assert sorted(git('diff-tree','--no-commit-id','--name-only','-r',head).splitlines())==names
for name,digest in digests.items():assert sha(R/name)==digest,name
for name,digest in b['unrelated'].items():assert sha(R/name)==digest,name
for row in read(H/'launcher-selection.json')['selectors']:assert sha(Path(row['config']))==row['after_sha256']
out=R/'gates/mcp/aaa90-camp-checkpoint';out.mkdir();(out/'head-verified.json').write_text(json.dumps(dict(result='SCOPED_HEAD_VERIFIED',parent=b['parent'],head=head,files=digests,lfs=lfs,whole_goal_accepted=False),indent=2)+'\n');print(json.dumps(dict(head=head,files=len(names),lfs=len(lfs))))
