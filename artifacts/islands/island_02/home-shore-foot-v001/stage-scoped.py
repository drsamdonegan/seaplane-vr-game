"""Stage only this art increment after delivery has closed."""
from pathlib import Path
import subprocess,json
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent
audit=json.loads((H/'closure-audit.json').read_text());assert audit['result']=='SCOPED_DELIVERY_CLOSED'
paths=['docs/goals/GAME-STATE.md','docs/goals/NEW-ISLAND-PROMPT.md',
       'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap',*audit['native_assets']]
for p in [*H.rglob('*'),*H.with_name('home-shore-planting-v001').rglob('*')]:
    if not p.is_file() or '__pycache__' in p.parts:continue
    relative=p.relative_to(R).as_posix()
    if subprocess.run(['git','check-ignore','-q','--',relative],cwd=R).returncode==0:continue
    paths.append(relative)
assert len(paths)==len(set(paths))
subprocess.run(['git','add','--pathspec-from-file=-','--pathspec-file-nul'],input='\0'.join(paths)+'\0',text=True,cwd=R,check=True)
staged=subprocess.run(['git','diff','--cached','--name-only'],cwd=R,capture_output=True,text=True,check=True).stdout.splitlines()
assert set(staged)<=set(paths),set(staged)-set(paths)
manifest_path=(H/'staged-scope.json').relative_to(R).as_posix()
staged=sorted(set(staged)|{manifest_path})
(H/'staged-scope.json').write_text(json.dumps(dict(result='ONLY_DECLARED_ART_FILES_STAGED',files=staged),indent=2))
subprocess.run(['git','add','--',(H/'staged-scope.json').relative_to(R).as_posix()],cwd=R,check=True)
print('Staged',len(staged),'owned art files.')
