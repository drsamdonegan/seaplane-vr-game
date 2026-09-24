"""Checkpoint only this read-only runtime study and continuation notes."""
from pathlib import Path
import subprocess,json,hashlib
H=Path(__file__).parent;R=H.parents[3];G=R/'gates/mcp/aaa114-startup-readiness-checkpoint'
def git(*args):return subprocess.check_output(['git',*args],cwd=R,text=True).strip()
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert read(H/'preservation.json')['result']=='INTEGRATED_PRESERVATION_PASS'
assert read(H/'visual-review.json')['result']=='RETAIN_PRODUCTION_NO_STREAMING_CHANGE_JUSTIFIED'
assert git('rev-parse','HEAD')==read(H/'baseline.json')['parent']
staged=git('diff','--cached','--name-only')
if staged:
 assert (G/'scope.json').exists() and not (G/'head-verified.json').exists()
 assert set(staged.splitlines())==set(read(G/'scope.json')['files']),'Only this failed checkpoint may be resumed'
files=[str(p.relative_to(R)).replace('\\','/') for p in H.iterdir() if p.is_file() and p.suffix in ('.json','.py','.ps1','.md')]
files += [str(p.relative_to(R)).replace('\\','/') for p in (R/'docs/audits/new-island/2026-09-22-startup-readiness').iterdir() if p.is_file()]
files += ['.gitattributes','docs/goals/GAME-STATE.md','docs/goals/NEW-ISLAND-PROMPT.md']
files=sorted(set(files));G.mkdir(exist_ok=True);assert not (G/'head-verified.json').exists()
if (G/'scope.json').exists():(G/'scope-before-whitespace-repair.json').write_bytes((G/'scope.json').read_bytes())
digests={p:sha(R/p) for p in files};(G/'scope.json').write_text(json.dumps(dict(parent=git('rev-parse','HEAD'),files=digests),indent=2)+'\n')
subprocess.run(['git','add','--',*files],cwd=R,check=True)
assert set(git('diff','--cached','--name-only').splitlines())==set(files)
subprocess.run(['git','diff','--cached','--check'],cwd=R,check=True)
with (G/'commit.log').open('w',encoding='utf-8') as log:subprocess.run(['git','commit','-m','Record packaged first-visibility readiness and distant water artifact'],cwd=R,check=True,stdout=log,stderr=subprocess.STDOUT)
head=git('rev-parse','HEAD');objects={}
for p in files:
 assert sha(R/p)==digests[p]
 actual=git('hash-object','--',p);assert actual==git('rev-parse','HEAD:'+p),p;objects[p]=actual
assert not git('diff','--cached','--name-only')
record=dict(result='SCOPED_HEAD_VERIFIED',head=head,parent=read(H/'baseline.json')['parent'],files=digests,git_objects=objects,production_map_changed=False,whole_goal_accepted=False)
(G/'head-verified.json').write_text(json.dumps(record,indent=2)+'\n');print(json.dumps(dict(head=head,files=len(files),result=record['result'])))
