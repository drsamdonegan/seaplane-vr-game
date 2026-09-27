"""Stage the chosen source, recipe, saved assets and review evidence only."""
from pathlib import Path
import subprocess,json
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent
audit=json.loads((H/'closure-audit.json').read_text());assert audit['result']=='SCOPED_DELIVERY_CLOSED'
paths=['.gitattributes','docs/goals/GAME-STATE.md','docs/goals/NEW-ISLAND-PROMPT.md','unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap',*audit['native_assets']]
for p in H.rglob('*'):
 if not p.is_file() or any(k in p.parts for k in ['__pycache__','native-arrays']) or p.suffix in ['.log','.txt','.pyc']:continue
 rel=p.relative_to(R).as_posix()
 if subprocess.run(['git','check-ignore','-q','--',rel],cwd=R).returncode==0:continue
 paths.append(rel)
assert len(paths)==len(set(paths));subprocess.run(['git','add','--pathspec-from-file=-','--pathspec-file-nul'],input='\0'.join(paths)+'\0',text=True,cwd=R,check=True)
staged=subprocess.run(['git','diff','--cached','--name-only'],cwd=R,capture_output=True,text=True,check=True).stdout.splitlines();assert set(staged)<=set(paths),set(staged)-set(paths)
manifest=(H/'staged-scope.json').relative_to(R).as_posix();staged=sorted(set(staged)|{manifest});(H/'staged-scope.json').write_text(json.dumps(dict(result='ONLY_DECLARED_ART_FILES_STAGED',files=staged,regenerable_native_arrays_retained_locally=True),indent=2));subprocess.run(['git','add','--',manifest],cwd=R,check=True);print('Staged',len(staged),'owned art files')
