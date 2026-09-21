"""Commit this integrated environment delivery without staging unrelated work."""
from pathlib import Path
import json,subprocess,hashlib
H=Path(__file__).parent;R=H.parents[3];A=R/'docs/audits/new-island/2026-09-21-integrated-delivery'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def git(*args):return subprocess.check_output(['git',*args],cwd=R,text=True).strip()
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
b=read(H/'baseline.json');assert git('rev-parse','HEAD')==b['parent']
assert read(H/'ownership-released.json')['result']=='ALL_OWNERS_RELEASED'
assert read(H/'preservation.json')['result']=='INTEGRATED_PRESERVATION_PASS'
selected=read(H/'launcher-selection.json');assert selected['result']=='CURRENT_INTEGRATED_BUILD_SELECTED'
assert read(H/'production-fresh.json')['map_sha256']==read(H/'production-manifest.json')['map_sha256']
paths=[R/p for p in ['.gitattributes','scripts/game/new_island_rock_patch_native.py','docs/goals/GAME-STATE.md','docs/goals/NEW-ISLAND-PROMPT.md','unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap']]
unused={'motion.py','perf.py','capture-motion.py'}
paths += [p for p in H.iterdir() if p.is_file() and p.name not in unused and p.suffix in ('.py','.ps1','.json','.md','.txt','.gz','.rollback')]
paths += [p for p in A.iterdir() if p.is_file()]
paths += list((R/'unreal/SeaplaneVR/Content/SeaplaneVR/Islands/Island02/CoastFinish_V1Trial').glob('*.uasset'))
names=sorted(p.relative_to(R).as_posix() for p in paths);before={p:sha(R/p) for p in names}
assert not git('diff','--cached','--name-only')
for p,digest in b['unrelated'].items():assert sha(R/p)==digest,p
git('add','--',*names);assert sorted(git('diff','--cached','--name-only').splitlines())==names
git('diff','--cached','--check');lfs=[]
for p,digest in before.items():
 if git('check-attr','filter','--',p).endswith(': lfs'):assert 'oid sha256:'+digest in git('show',':'+p);lfs.append(p)
git('commit','-m','Deliver the integrated island foliage beach and coastal scene')
head=git('rev-parse','HEAD');assert git('rev-parse','HEAD^')==b['parent'];assert sorted(git('diff-tree','--no-commit-id','--name-only','-r',head).splitlines())==names
for p,digest in before.items():assert sha(R/p)==digest
for p,digest in b['unrelated'].items():assert sha(R/p)==digest
for row in b['external_files']:assert sha(R/row['path'])==row['sha256']
for row in selected['selectors']:assert sha(Path(row['config']))==row['after_sha256']
assert not git('diff','--cached','--name-only')
out=R/'gates/mcp/aaa75-integrated-checkpoint';out.mkdir(exist_ok=True)
(out/'checkpoint-head-verified.json').write_text(json.dumps(dict(result='SCOPED_HEAD_VERIFIED',parent=b['parent'],head=head,files=before,lfs=lfs,unrelated_tracked=len(b['unrelated']),whole_goal_accepted=False),indent=2)+'\n')
print(json.dumps(dict(head=head,files=len(names),lfs=len(lfs),unrelated=len(b['unrelated']))))
