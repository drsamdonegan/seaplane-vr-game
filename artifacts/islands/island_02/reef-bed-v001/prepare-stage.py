"""Pin delivered AAA45 and prepare a sole Blender inspection owner."""
from pathlib import Path
import json,hashlib,subprocess,shutil
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;P=H.with_name('lagoon-volume-v001');C=R/'unreal/SeaplaneVR/Content'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip();assert head=='397e80b1fd6b68d7f144c2ada4a7dd5957bd742d';assert read(R/'gates/mcp/aaa45-lagoon-volume-checkpoint/checkpoint-head-verified.json')['head']==head
saved=read(P/'saved-manifest.json');rows=read(P/'protected-before.json');external=read(P/'baseline.json')['external_files']
for path,digest in saved['new_packages'].items():rows.append(dict(path=(C/path).relative_to(R).as_posix(),sha256=digest,category='exact'))
for row in rows+external:assert sha(R/row['path'])==row['sha256'],row['path']
assert sha(C/'SeaplaneVR/Maps/L_IslandJourney_V1.umap')==saved['map_sha256'];selectors=read(P/'launcher-selection.json')['selectors']
for row in selectors:assert sha(Path(row['config']))==row['after_sha256']
for name,value in [('baseline.json',dict(parent=head,previous_turn='PROGRESS',saved=saved,external_files=external,selectors=selectors)),('protected-before.json',rows)]:assert not (H/name).exists();(H/name).write_text(json.dumps(value,indent=2)+'\n')
shutil.copy2(P/'world-candidate.json.gz',H/'world-baseline.json.gz')
c=R/'gates/mcp/aaa46-reef-bed-source-1';t=(R/'gates/mcp/aaa30-reef-clusters-source-1/launch.ps1').read_text().replace('aaa30-reef-clusters-source-1',c.name);t=t.replace("New-Item -ItemType Directory -Force -Path $logs | Out-Null","if(Test-Path -LiteralPath (Join-Path $logs 'blender-mcp-process.json')){throw 'Preserve existing owner'}")
(c/'launch.ps1').write_text(t)
print('AAA45 PROGRESS pinned:',len(rows),'protected and',len(external),'external files; launch prepared')
