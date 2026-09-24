from pathlib import Path
import json,hashlib
H=Path(__file__).parent;R=H.parents[3]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
b=read(H/'baseline.json');s=b['saved']
for category in ('pins','unrelated'):
 for p,d in b[category].items():assert sha(R/p)==d,p
for row in b['external_files']:assert sha(R/row['path'])==row['sha256'],row['path']
for row in b['selectors']:assert sha(Path(row['config']))==row['after_sha256']
for p,d in s['packages'].items():assert sha(R/p)==d,p
assert sha(Path(s['source']['source']))==s['source']['sha256'];assert sha(Path(s['package']))==s['package_sha256'];pkg=read(Path(s['package']))
for row in pkg['package_files']:assert sha(Path(row['path']))==row['sha256'],row['path']
r=dict(result='CURRENT_SCENE_SOURCE_ARCHIVE_SELECTORS_UNCHANGED',pins=len(b['pins']),unrelated=len(b['unrelated']),external_files=len(b['external_files']),selected_packages=len(s['packages']),archive_files=len(pkg['package_files']),map_sha256=s['map_sha256'],package_sha256=s['package_sha256'],whole_goal_accepted=False)
(H/'preservation.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
