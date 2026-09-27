"""Stage only closed H227 environment work; retain the other owner's audio block."""
from pathlib import Path
import subprocess,json
H=Path(__file__).parent;R=H.parents[3]
assert json.loads((H/'closure-audit.json').read_text())['result']=='SCOPED_DELIVERY_CLOSED'
assert not subprocess.check_output(['git','diff','--cached','--name-only'],cwd=R,text=True).strip()
paths=['docs/goals/GAME-STATE.md','docs/goals/NEW-ISLAND-PROMPT.md','unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap']
paths.extend(json.loads((H/'saved-manifest.json').read_text())['packages'])
paths.append('unreal/SeaplaneVR/Content/SeaplaneVR/Islands/HomeWoodedRelief_V1/SM_HomeWoodedRelief01.uasset')
for p in H.rglob('*'):
 if not p.is_file() or '__pycache__' in p.parts or p.suffix in ['.log','.rollback'] or 'protected-build-logs' in p.parts:continue
 rel=p.relative_to(R).as_posix()
 if subprocess.run(['git','check-ignore','-q','--',rel],cwd=R).returncode==0:continue
 paths.append(rel)
subprocess.run(['git','add','--pathspec-from-file=-','--pathspec-file-nul'],cwd=R,input='\0'.join(paths)+'\0',text=True,check=True)
p=R/'docs/goals/GAME-STATE.md';s=p.read_text(encoding='utf-8');start='<!-- ENGINE-AUDIO-REVIEW -->';end='<!-- /ENGINE-AUDIO-REVIEW -->';head=subprocess.check_output(['git','show','HEAD:docs/goals/GAME-STATE.md'],cwd=R).decode('utf-8')
if s.startswith(start) and start not in head:
 content=s[s.index(end)+len(end):].lstrip('\n');oid=subprocess.check_output(['git','hash-object','-w','--stdin'],cwd=R,input=content.encode('utf-8')).decode().strip();subprocess.run(['git','update-index','--cacheinfo','100644',oid,'docs/goals/GAME-STATE.md'],cwd=R,check=True)
staged=subprocess.check_output(['git','diff','--cached','--name-only'],cwd=R,text=True).splitlines();assert set(staged)<=set(paths)
print('Staged',len(staged),'H227 environment files; foreign aircraft/audio/combat work excluded.')
