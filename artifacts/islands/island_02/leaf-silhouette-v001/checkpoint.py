from pathlib import Path
import json,subprocess,hashlib
H=Path(__file__).parent;R=H.parents[3];A=R/'docs/audits/new-island/2026-09-21-leaf-silhouette'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def git(*args):return subprocess.check_output(['git',*args],cwd=R,text=True).strip()
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
b=read(H/'baseline.json');assert git('rev-parse','HEAD')==b['parent'];assert read(H/'ownership-released.json')['result']=='ALL_OWNERS_RELEASED';assert read(H/'preservation.json')['result']=='LEAF_SILHOUETTE_PRESERVATION_PASS'
saved=read(H/'study-manifest.json');assert read(H/'study-fresh.json')['map_sha256']==saved['map_sha256']
paths=[R/p for p in ['.gitattributes','scripts/game/new_island_rock_patch_native.py','docs/goals/GAME-STATE.md','docs/goals/NEW-ISLAND-PROMPT.md']]
paths += [p for p in H.iterdir() if p.is_file() and p.suffix in ('.py','.json','.md','.gz')]
paths += [p for p in A.iterdir() if p.is_file() and p.suffix!='.partial']
paths += [R/'unreal/SeaplaneVR/Content'/(saved['map'][6:]+'.umap')]
paths += list((R/'unreal/SeaplaneVR/Content/SeaplaneVR/Islands/Island02/LeafSilhouette_V1Trial').glob('*.uasset'))
names=sorted(p.relative_to(R).as_posix() for p in paths);before={name:sha(R/name) for name in names};staged=git('diff','--cached','--name-only').splitlines();assert not staged or sorted(staged)==names
for name,digest in b['unrelated'].items():assert sha(R/name)==digest
git('add','--',*names);assert sorted(git('diff','--cached','--name-only').splitlines())==names;git('diff','--cached','--check');lfs=[]
for name,digest in before.items():
 if git('check-attr','filter','--',name).endswith(': lfs'):assert 'oid sha256:'+digest in git('show',':'+name);lfs.append(name)
git('commit','-m','Improve leaf silhouette coverage in the integrated island working scene')
head=git('rev-parse','HEAD');assert git('rev-parse','HEAD^')==b['parent'];assert sorted(git('diff-tree','--no-commit-id','--name-only','-r',head).splitlines())==names
for name,digest in before.items():assert sha(R/name)==digest
for name,digest in b['unrelated'].items():assert sha(R/name)==digest
for row in b['external_files']:assert sha(R/row['path'])==row['sha256']
for row in b['selectors']:assert sha(Path(row['config']))==row['after_sha256']
assert not git('diff','--cached','--name-only');out=R/'gates/mcp/aaa74-leaf-silhouette-checkpoint';out.mkdir(exist_ok=True);(out/'checkpoint-head-verified.json').write_text(json.dumps(dict(result='SCOPED_HEAD_VERIFIED',parent=b['parent'],head=head,files=before,lfs=lfs,unrelated_tracked=len(b['unrelated']),whole_goal_accepted=False),indent=2)+'\n');print(json.dumps(dict(head=head,files=len(names),lfs=len(lfs),unrelated=len(b['unrelated']))))
