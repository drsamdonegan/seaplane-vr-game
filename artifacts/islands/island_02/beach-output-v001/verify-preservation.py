from pathlib import Path
import json,hashlib
H=Path(__file__).parent;R=H.parents[3]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
b=read(H/'baseline.json')
for category in ['pins','unrelated']:
 for p,d in b[category].items():assert sha(R/p)==d,p
for row in b['external_files']:assert sha(R/row['path'])==row['sha256'],row['path']
for row in b['selectors']:assert sha(Path(row['config']))==row['after_sha256']
s=b['saved']
for p,d in s['packages'].items():assert sha(R/p)==d,p
assert sha(Path(s['source']['source']))==s['source']['sha256']
assert sha(Path(s['package']))==s['package_sha256']
pkg=read(Path(s['package']))
for row in pkg['package_files']:assert sha(Path(row['path']))==row['sha256'],row['path']
for name in ['BaseOnly01','AmbientOnly01','NeutralLit01','ShallowBlend01']:
 for p,d in read(H/(name+'.json'))['packages'].items():assert sha(R/p)==d,p
for directory in read(H/'storage-offload.json')['directories']:
 for row in directory['files']:assert sha(Path(directory['source'])/row['path'])==row['sha256'],row['path']
r=dict(result='PRODUCTION_SOURCE_PACKAGES_ARCHIVE_AND_UNRELATED_WORK_EXACT',pins=len(b['pins']),unrelated=len(b['unrelated']),external_files=len(b['external_files']),selectors=len(b['selectors']),selected_packages=len(s['packages']),payload_files=len(pkg['package_files']),source_sha256=s['source']['sha256'],map_sha256=s['map_sha256'],package_sha256=s['package_sha256'],whole_goal_accepted=False)
(H/'preservation.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
