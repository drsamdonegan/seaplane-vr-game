from pathlib import Path
import subprocess,json,hashlib
H=Path(__file__).parent;R=H.parents[3];A=R/'docs/audits/new-island/2026-09-21-coast-fracture'
def git(*args):return subprocess.check_output(['git',*args],cwd=R,text=True).strip()
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
assert read(H/'ownership-released.json')['result']=='ALL_OWNERS_RELEASED'
assert read(H/'preservation.json')['result']=='COAST_FRACTURE_PRESERVATION_PASS'
parent=read(H/'baseline.json')['parent'];assert git('rev-parse','HEAD')==parent
paths=[R/p for p in ['.gitattributes','docs/goals/GAME-STATE.md','docs/goals/NEW-ISLAND-PROMPT.md','scripts/game/new_island_rock_patch_native.py']]
paths += [p for p in H.iterdir() if p.is_file() and p.suffix in ('.md','.json','.py','.ps1','.gz','.blend','.fbx','.npz','.png')]
paths += [p for p in A.iterdir() if p.is_file()]
paths += [R/'unreal/SeaplaneVR/Content'/p for p in read(H/'assets-verified-23872.json')['packages']]
names=sorted(p.relative_to(R).as_posix() for p in paths);before={n:sha(R/n) for n in names}
staged=sorted(git('diff','--cached','--name-only').splitlines());assert not staged or staged==names
unrelated={n:sha(R/n) for n in git('diff','--name-only').splitlines() if n not in names};assert len(unrelated)==19
git('add','--',*names);assert sorted(git('diff','--cached','--name-only').splitlines())==names;git('diff','--cached','--check');lfs=[]
for name in names:
    if git('check-attr','filter','--',name).endswith(': lfs'):
        assert 'oid sha256:'+before[name] in git('show',':'+name);lfs.append(name)
git('commit','-m','Sculpt fractured coastal rock shelf and retain native visual and cost evidence')
head=git('rev-parse','HEAD');assert git('rev-parse','HEAD^')==parent;assert sorted(git('diff-tree','--no-commit-id','--name-only','-r',head).splitlines())==names
for name,digest in before.items():assert sha(R/name)==digest
for name,digest in unrelated.items():assert sha(R/name)==digest
for row in read(H/'baseline.json')['external_files']:assert sha(R/row['path'])==row['sha256']
for row in read(H/'baseline.json')['selectors']:assert sha(Path(row['config']))==row['after_sha256']
assert not git('diff','--cached','--name-only');out=R/'gates/mcp/aaa71-coast-fracture-checkpoint';out.mkdir(exist_ok=True)
(out/'checkpoint-head-verified.json').write_text(json.dumps(dict(result='SCOPED_HEAD_VERIFIED',parent=parent,head=head,files=before,lfs=lfs,unrelated_tracked=len(unrelated),external_exact=31,production_map_unmodified=True,whole_goal_accepted=False),indent=2)+'\n');print(json.dumps(dict(head=head,files=len(names),lfs=len(lfs),unrelated=len(unrelated))))
