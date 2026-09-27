"""Commit review evidence/recipes only; current playable scene is unchanged."""
from pathlib import Path
import subprocess,json
H=Path(__file__).parent;R=H.parents[3]
assert json.loads((H/'preview01-closure.json').read_text())['map_restored_exact']
assert not subprocess.check_output(['git','diff','--cached','--name-only'],cwd=R,text=True).strip()
paths=['docs/goals/GAME-STATE.md','docs/goals/NEW-ISLAND-PROMPT.md']
for p in H.rglob('*'):
 if not p.is_file() or '__pycache__' in p.parts:continue
 if p.suffix not in {'.py','.ps1','.json','.md','.png','.gz'} and p.name not in {'.gitattributes','proposal03.npz','proposal04.npz'}:continue
 rel=p.relative_to(R).as_posix()
 if subprocess.run(['git','check-ignore','-q','--',rel],cwd=R).returncode==0:continue
 paths.append(rel)
subprocess.run(['git','add','--pathspec-from-file=-','--pathspec-file-nul'],cwd=R,input='\0'.join(paths)+'\0',text=True,check=True)
# The audio task left its checkpoint in this shared worktree. Preserve it there,
# but keep this commit restricted to the environment task's own state update.
p=R/'docs/goals/GAME-STATE.md';s=p.read_text(encoding='utf-8');start='<!-- ENGINE-AUDIO-REVIEW -->';end='<!-- /ENGINE-AUDIO-REVIEW -->'
head=subprocess.check_output(['git','show','HEAD:docs/goals/GAME-STATE.md'],cwd=R).decode('utf-8')
if s.startswith(start) and start not in head:
 staged=s[s.index(end)+len(end):].lstrip('\n');oid=subprocess.check_output(['git','hash-object','-w','--stdin'],cwd=R,input=staged.encode('utf-8')).decode().strip()
 subprocess.run(['git','update-index','--cacheinfo','100644',oid,'docs/goals/GAME-STATE.md'],cwd=R,check=True)
staged=subprocess.check_output(['git','diff','--cached','--name-only'],cwd=R,text=True).splitlines();assert set(staged)<=set(paths)
manifest=H/'staged-scope.json';manifest.write_text(json.dumps(dict(result='REJECTED_TRIAL_EVIDENCE_AND_CONTINUATION_ONLY',files=staged,excluded=['Unassigned rejected Unreal asset','Local rejected .blend/.fbx','Redundant regenerated arrays','Map and runtime assets','Foreign audio checkpoint','Logs and rollback']),indent=2));subprocess.run(['git','add','--',manifest.relative_to(R).as_posix()],cwd=R,check=True)
print('Staged',len(staged)+1,'owned evidence/recipe/checkpoint files; no playable asset changes.')
