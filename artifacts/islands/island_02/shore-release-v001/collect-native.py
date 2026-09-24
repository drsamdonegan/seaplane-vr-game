from pathlib import Path
import hashlib,json,shutil
H=Path(__file__).parent;R=H.parents[3];A=Path('D:/SeaplaneVR-Authoring/new-island/art-native');rows=[]
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
for run in ['aaa145-open-1','aaa145-apply-1','aaa145-save-1','aaa145-close-1','aaa145-fresh-open-1','aaa145-fresh-close-1']:
 for p in sorted((A/run).iterdir()):
  if p.is_file():
   target=H/(run+'--'+p.name);shutil.copyfile(p,target);assert sha(p)==sha(target);rows.append(dict(source=str(p),retained=target.name,sha256=sha(target)))
for i in [1,2]:
 for name in ['editor-process.json','editor.log']:
  p=R/'gates/mcp'/('aaa145-shore-release-native-'+str(i))/name;t=H/('native-'+str(i)+'-'+name);shutil.copyfile(p,t);rows.append(dict(source=str(p),retained=t.name,sha256=sha(t)))
(H/'native-evidence.json').write_text(json.dumps(rows,indent=2)+'\n');print(len(rows))
