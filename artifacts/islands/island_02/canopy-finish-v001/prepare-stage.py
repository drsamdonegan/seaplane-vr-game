"""Pin delivered AAA51 before a bounded canopy finish investigation."""
from pathlib import Path
import json,hashlib,subprocess,shutil
H=Path(__file__).parent;R=H.parents[3];P=H.with_name('shoreline-form-v001');C=R/'gates/mcp/aaa52-canopy-finish-native-1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip();assert head==read(R/'gates/mcp/aaa51-shoreline-form-checkpoint/checkpoint-head-verified.json')['head']
base=read(P/'baseline.json');base.update(parent=head,previous_turn='AAA51 ShorelineForm01 saved/reopened/packaged: PROGRESS',saved=read(P/'saved-manifest.json'),selectors=read(P/'launcher-selection.json')['selectors'],source_cycles=0,native_cycles=0)
rows=read(P/'protected-before.json')
for path,digest in base['saved']['new_packages'].items():rows.append(dict(path='unreal/SeaplaneVR/Content/'+path,sha256=digest,category='exact'))
rows.append(dict(path=Path(base['saved']['source_file']).relative_to(R).as_posix(),sha256=base['saved']['source_sha256'],category='exact'))
assert len(rows)==249 and len(base['external_files'])==31
for row in rows+base['external_files']:assert sha(R/row['path'])==row['sha256'],row['path']
for row in base['selectors']:assert sha(row['config'])==row['after_sha256']
assert sha(R/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap')==base['saved']['map_sha256']
for name,data in [('baseline.json',base),('protected-before.json',rows)]:assert not (H/name).exists();(H/name).write_text(json.dumps(data,indent=2)+'\n')
shutil.copy2(P/'world-candidate.json.gz',H/'world-baseline.json.gz')
t=(R/'gates/mcp/aaa51-shoreline-form-native-1/launch.ps1').read_text().replace('aaa51-shoreline-form-native-1',C.name).replace('scratch/aaa51','scratch/aaa52').replace('7bcb5304c2053d8748f995a1c9442193e2516591',head);(C/'launch.ps1').write_text(t)
print('Pinned 249 protected /31 external; AAA51 PROGRESS')
