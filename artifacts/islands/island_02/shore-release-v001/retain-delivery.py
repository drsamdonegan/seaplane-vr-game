from pathlib import Path
import json,hashlib,shutil
H=Path(__file__).parent;R=H.parents[3];rows=[]
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def keep(p,name):
 t=H/name;shutil.copyfile(p,t);assert sha(p)==sha(t);rows.append(dict(source=str(p),retained=t.name,sha256=sha(t)))
B=R/'gates/journey-package/build-new-island-shore-release-2'
for name in ['build-inputs.json','build-process.json','build.log','build.stderr.log','cook-response.txt','package.json','staged-files.json']:keep(B/name,'build-'+name)
for run,label in [('runtime-shore-release-review-1','runtime'),('runtime-shore-release-motion-1','motion')]:
 d=R/'gates/journey-package'/run;keep(d/'game.log',label+'-game.log');keep(d/'Binaries/commands.txt',label+'-commands.txt')
 for p in (d/'User/Saved/Profiling/CSV').glob('*.csv'):keep(p,p.name)
 for p in d.glob('*-camera-proof.png'):keep(p,label+'-'+p.name)
for name in ['unrelated-before.json','unrelated-restored.json']:keep(R/'gates/mcp/aaa145-shore-package-1'/name,name)
(H/'delivery-evidence.json').write_text(json.dumps(rows,indent=2)+'\n');print(len(rows))
