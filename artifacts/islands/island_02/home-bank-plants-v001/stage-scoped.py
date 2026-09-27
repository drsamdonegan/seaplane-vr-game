"""Stage this environment increment only; keep unrelated work and runtime user data out."""
from pathlib import Path
import subprocess,json
H=Path(__file__).parent;R=H.parents[3]
audit=json.loads((H/'closure-audit.json').read_text());assert audit['result']=='SCOPED_DELIVERY_CLOSED'
assert not subprocess.check_output(['git','diff','--cached','--name-only'],cwd=R,text=True).strip(),'Another staged change exists; coordinate first'
paths=['docs/goals/GAME-STATE.md','docs/goals/NEW-ISLAND-PROMPT.md','unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap',*audit['native_assets']]
allowed={'.py','.ps1','.json','.md','.png','.npz','.gz','.csv'}
for p in H.rglob('*'):
 if not p.is_file() or any(part in ['User','__pycache__','protected-build-logs'] for part in p.relative_to(H).parts):continue
 if p.suffix not in allowed and p.name!='.gitattributes':continue
 rel=p.relative_to(R).as_posix()
 if subprocess.run(['git','check-ignore','-q','--',rel],cwd=R).returncode==0:continue
 paths.append(rel)
assert len(paths)==len(set(paths))
subprocess.run(['git','add','--pathspec-from-file=-','--pathspec-file-nul'],cwd=R,input='\0'.join(paths)+'\0',text=True,check=True)
staged=subprocess.check_output(['git','diff','--cached','--name-only'],cwd=R,text=True).splitlines();assert set(staged)<=set(paths)
manifest=(H/'staged-scope.json').relative_to(R).as_posix();(H/'staged-scope.json').write_text(json.dumps(dict(result='ONLY_DECLARED_ART_FILES_STAGED',files=sorted(set(staged)|{manifest}),excluded=['Runtime User directory','Raw logs','Rollback map','Foreign work']),indent=2))
subprocess.run(['git','add','--',manifest],cwd=R,check=True);print('Staged',len(set(staged)|{manifest}),'owned files')
