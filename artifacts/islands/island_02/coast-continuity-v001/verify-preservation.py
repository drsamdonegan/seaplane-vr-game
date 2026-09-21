from pathlib import Path
import json,hashlib
H=Path(__file__).parent;R=H.parents[3]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
b=read(H/'baseline.json');pins=read(H/'protected-before.json')
for row in pins:assert sha(R/row['path'])==row['sha256'],row['path']
for row in b['external_files']:assert sha(R/row['path'])==row['sha256'],row['path']
for p,digest in b['unrelated'].items():assert sha(R/p)==digest,p
for row in b['selectors']:assert sha(Path(row['config']))==row['sha256'],row['config']
assert sha(H.with_name('shoreline-form-v001')/'DriftwoodCove_ShorelineForm01.blend')==read(H/'source-manifest.json')['parent_source_sha256']
r=dict(result='SOURCE_CANDIDATE_PRESERVATION_PASS',pins=len(pins),external=len(b['external_files']),unrelated=len(b['unrelated']),selectors=len(b['selectors']),scope='Production map, prior native assets, original Blender master, external and unrelated files and both delivered launchers remain exact.',whole_goal_accepted=False)
(H/'preservation.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
