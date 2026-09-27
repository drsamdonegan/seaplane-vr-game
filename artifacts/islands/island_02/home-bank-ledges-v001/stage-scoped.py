"""Stage only the H223 native/source increment and its goal checkpoint."""
from pathlib import Path
import subprocess,json
H=Path(__file__).parent;R=H.parents[3]
assert json.loads((H/'closure-audit.json').read_text())['result']=='SCOPED_NATIVE_AUTHORING_CLOSED'
assert not subprocess.check_output(['git','diff','--cached','--name-only'],cwd=R,text=True).strip()
paths=['docs/goals/GAME-STATE.md','docs/goals/NEW-ISLAND-PROMPT.md','unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap']
paths.extend(json.loads((H/'saved-manifest.json').read_text())['packages'])
for p in H.rglob('*'):
 if not p.is_file() or any(x in ['__pycache__','User','native-arrays'] for x in p.relative_to(H).parts):continue
 allowed=p.suffix in {'.py','.ps1','.json','.md','.png','.gz'} or p.name in ['.gitattributes','HomeBankLedges01.blend','proposal01.npz']
 if not allowed:continue
 rel=p.relative_to(R).as_posix()
 if subprocess.run(['git','check-ignore','-q','--',rel],cwd=R).returncode==0:continue
 paths.append(rel)
subprocess.run(['git','add','--pathspec-from-file=-','--pathspec-file-nul'],cwd=R,input='\0'.join(paths)+'\0',text=True,check=True)
p=R/'docs/goals/GAME-STATE.md';s=p.read_text(encoding='utf-8');start='<!-- ENGINE-AUDIO-REVIEW -->';end='<!-- /ENGINE-AUDIO-REVIEW -->';head=subprocess.check_output(['git','show','HEAD:docs/goals/GAME-STATE.md'],cwd=R).decode('utf-8')
if s.startswith(start) and start not in head:
 text=s[s.index(end)+len(end):].lstrip('\n');oid=subprocess.check_output(['git','hash-object','-w','--stdin'],cwd=R,input=text.encode('utf-8')).decode().strip();subprocess.run(['git','update-index','--cacheinfo','100644',oid,'docs/goals/GAME-STATE.md'],cwd=R,check=True)
staged=subprocess.check_output(['git','diff','--cached','--name-only'],cwd=R,text=True).splitlines();assert set(staged)<=set(paths)
manifest=H/'staged-scope.json';manifest.write_text(json.dumps(dict(result='SCOPED_HOME_BANK_LEDGES_SOURCE_NATIVE_CHECKPOINT',files=staged,excluded=['Foreign aircraft/audio/combat work','Generated FBX, native arrays and geometry dumps','Runtime data, logs and rollback maps']),indent=2));subprocess.run(['git','add','--',manifest.relative_to(R).as_posix()],cwd=R,check=True)
print('Staged',len(staged)+1,'owned files.')
