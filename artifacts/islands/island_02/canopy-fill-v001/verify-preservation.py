from pathlib import Path
import json,hashlib
H=Path(__file__).parent;R=H.parents[3]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
pins=read(H/'protected-before.json');external=read(H/'baseline.json')['external_files']
for row in pins+external:
    p=Path(row['path']);p=p if p.is_absolute() else R/p
    assert sha(p)==row['sha256'],str(p)
selectors=read(H.with_name('entrance-delivery-v001')/'launcher-selection.json')['selectors']
for row in selectors:assert sha(Path(row['config']))==row['after_sha256']
source=read(H/'root-source-manifest.json');trial=read(H/'root-trial-manifest.json')
assert sha(Path(source['source']))==source['source_sha256']
native=R/'unreal/SeaplaneVR/Content'/(trial['map'][6:]+'.umap')
assert sha(native)==trial['map_sha256']
result=dict(result='CANOPY_FILL_PROTECTED_FILES_EXACT',protected_unique=len({r['path'] for r in pins}),protected_rows=len(pins),external=len(external),selectors=selectors,source_sha256=source['source_sha256'],trial_sha256=trial['map_sha256'],production_promoted=False)
(H/'preservation-final.json').write_text(json.dumps(result,indent=2)+'\n')
print({k:v for k,v in result.items() if k!='selectors'})
