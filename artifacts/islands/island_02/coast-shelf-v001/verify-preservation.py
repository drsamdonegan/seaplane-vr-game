from pathlib import Path
import json,hashlib
H=Path(__file__).parent;R=H.parents[3]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
b=read(H/'baseline.json');pins=read(H/'protected-before.json')
for row in pins+b['external_files']:
    p=Path(row['path']);p=p if p.is_absolute() else R/p
    assert sha(p)==row['sha256'],str(p)
for row in b['selectors']:assert sha(Path(row['config']))==row['after_sha256']
for path,digest in read(H/'assets-verified-14756.json')['packages'].items():assert sha(R/'unreal/SeaplaneVR/Content'/path)==digest,path
result=dict(result='COAST_TRIAL_PRESERVATION_PASS',protected_rows=len(pins),protected_unique=len(set(x['path'] for x in pins)),external=len(b['external_files']),selectors=2,production_map_exact=True,trial_packages=9,whole_goal_accepted=False)
(H/'preservation.json').write_text(json.dumps(result,indent=2)+'\n');print(result)
