from pathlib import Path
import subprocess,json,hashlib
H=Path(__file__).parent;R=H.parents[3];A=R/'docs/audits/new-island/2026-09-20-water-band'
def git(*args):return subprocess.check_output(['git',*args],cwd=R,text=True).strip()
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert not git('diff','--cached','--name-only'),'Unowned index changes'
parent=json.loads((H/'baseline.json').read_text())['parent'];assert git('rev-parse','HEAD')==parent
paths=[R/p for p in ['.gitattributes','docs/goals/GAME-STATE.md','docs/goals/NEW-ISLAND-PROMPT.md','scripts/game/new_island_rock_patch_native.py']]
paths += [p for p in H.iterdir() if p.is_file() and p.suffix in ('.md','.json','.py','.gz')]
paths += [p for p in A.iterdir() if p.is_file()]
paths += list((R/'unreal/SeaplaneVR/Content/SeaplaneVR/Islands/Island02/WaterBand_V1Trial').glob('*.uasset'))
names=sorted(p.relative_to(R).as_posix() for p in paths)
before={name:sha(R/name) for name in names}
unrelated=git('diff','--name-only').splitlines();unrelated={name:sha(R/name) for name in unrelated if name not in names}
assert len(unrelated)==19
git('add','--',*names)
assert sorted(git('diff','--cached','--name-only').splitlines())==names
git('diff','--cached','--check')
lfs=[]
for name in names:
 attr=git('check-attr','filter','--',name)
 if attr.endswith(': lfs'):
  pointer=git('show',':'+name);assert 'oid sha256:'+before[name] in pointer;lfs.append(name)
git('commit','-m','Prototype exterior cliff reflections and diagnose pale coastal water')
head=git('rev-parse','HEAD');assert git('rev-parse','HEAD^')==parent
assert sorted(git('diff-tree','--no-commit-id','--name-only','-r',head).splitlines())==names
for name,h in before.items():assert sha(R/name)==h
for name,h in unrelated.items():assert sha(R/name)==h
assert not git('diff','--cached','--name-only')
baseline=json.loads((H/'baseline.json').read_text())
for row in baseline['external_files']:assert sha(R/row['path'])==row['sha256']
out=R/'gates/mcp/aaa57-water-band-checkpoint';out.mkdir(exist_ok=True)
proof=dict(result='SCOPED_HEAD_VERIFIED',parent=parent,head=head,files=before,lfs=lfs,unrelated_tracked=len(unrelated),external_exact=len(baseline['external_files']),whole_goal_accepted=False)
(out/'checkpoint-head-verified.json').write_text(json.dumps(proof,indent=2));print(json.dumps(dict(head=head,files=len(names),lfs=len(lfs),unrelated=len(unrelated))))
