from pathlib import Path
import json,hashlib,subprocess
H=Path(__file__).parent;R=H.parents[3];P=H.with_name('entrance-review-v001')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
b=read(P/'baseline.json');saved=read(P/'production-manifest.json')
for name,digest in b['unrelated'].items():assert sha(R/name)==digest,name
selectors=read(P/'launcher-selection.json')['selectors']
for row in selectors:assert sha(Path(row['config']))==row['after_sha256']
r=dict(parent=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),saved=saved,unrelated=b['unrelated'],external_files=b['external_files'],selectors=selectors,previous_turn='PROGRESS: AAA111 delivered entrance lighting; full NI-AAA active.',hypothesis='An overlapping limestone talus group may break the rectangular submerged corner silhouette; new composition trial, not prior XY cliff deformation or optical tint trial.')
assert not (H/'baseline.json').exists();(H/'baseline.json').write_text(json.dumps(r,indent=2)+'\n');print('Recorded canonical source,19unrelated files and2selectors.')
