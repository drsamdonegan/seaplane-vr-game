from pathlib import Path
import json,hashlib,subprocess,os
H=Path(__file__).parent;R=H.parents[3];G=R/'gates/mcp/aaa146-waterline-capture-checkpoint'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def git(*args):return subprocess.check_output(['git',*args],cwd=R)
assert read(H/'preservation.json')['result']=='TIMING_ONLY_PRESERVATION_PASS';assert read(H/'owners-released.json')['result']=='OWNERS_RELEASED';assert not git('diff','--cached','--name-only').strip()
b=read(H/'baseline.json');parent=git('rev-parse','HEAD').decode().strip();assert parent==b['parent']
paths=[R/p for p in ['.gitattributes','docs/goals/GAME-STATE.md','docs/goals/NEW-ISLAND-PROMPT.md','docs/goals/NEW-ISLAND-RUNBOOK.md']]+sorted(p for p in H.iterdir() if p.is_file());files={p.relative_to(R).as_posix():sha(p) for p in paths};(G/'scope.json').write_text(json.dumps(dict(parent=parent,files=files),indent=2)+'\n')
temp=Path('D:/SeaplaneVR-Authoring/new-island/tmp/aaa146-git');temp.mkdir(parents=True,exist_ok=True);env=os.environ.copy();env.update(TEMP=str(temp),TMP=str(temp));subprocess.run(['git','add','--',*files],cwd=R,env=env,check=True);assert set(git('diff','--cached','--name-only','-z').decode().strip('\0').split('\0'))==set(files);subprocess.run(['git','diff','--cached','--check'],cwd=R,check=True)
def check(ref):
 for name,digest in files.items():
  assert sha(R/name)==digest;blob=git('show',ref+name)
  if blob.startswith(b'version https://git-lfs.github.com/spec/v1\n'):assert ('oid sha256:'+digest).encode() in blob,name
  else:assert hashlib.sha256(blob).hexdigest()==digest,name
check(':')
with (G/'commit.log').open('wb') as log:subprocess.run(['git','commit','-m','Isolate waterline profiler startup overhead and preserve timing limits'],cwd=R,env=env,stdout=log,stderr=subprocess.STDOUT,check=True)
head=git('rev-parse','HEAD').decode().strip();assert git('rev-parse','HEAD^').decode().strip()==parent;assert set(git('diff-tree','--no-commit-id','--name-only','-r','HEAD','-z').decode().strip('\0').split('\0'))==set(files);check('HEAD:')
for p,d in {**b['unrelated'],**b['saved']['packages']}.items():assert sha(R/p)==d,p
for q in b['external_files']:assert sha(R/q['path'])==q['sha256']
for q in b['selectors']:assert sha(Path(q['config']))==q['after_sha256']
assert not git('diff','--cached','--name-only').strip();r=dict(result='SCOPED_HEAD_VERIFIED',head=head,parent=parent,files=files,unrelated=19,external=31,selectors=2,whole_goal_accepted=False);(G/'head-verified.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(dict(result=r['result'],head=head,files=len(files))))
