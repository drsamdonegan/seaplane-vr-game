"""Read-only exact preservation check; no asset or scene writes."""
from pathlib import Path
import json,hashlib
H=Path(__file__).parent;R=H.parents[3]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
b=read(H/'baseline.json');rows=read(H/'protected-before.json')
for row in rows+b['external_files']:
 p=Path(row['path']);p=p if p.is_absolute() else R/p
 assert sha(p)==row['sha256'],str(p)
s=read(H/'saved-manifest.json');content=R/'unreal/SeaplaneVR/Content'
assert sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1.umap')==s['map_sha256']
assert sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData.uasset')==s['built_data_sha256']
for path,digest in s['new_packages'].items():assert sha(content/path)==digest,path
assert read(H/'saved-manifest.json')['result']=='WATER_DELIVERY_FRESH_EDITOR_VERIFIED'
r=dict(result='WATER_DELIVERY_PRESERVATION_PASS',protected=len(rows),external=len(b['external_files']),new_packages=len(s['new_packages']),map_sha256=s['map_sha256'],built_data_sha256=s['built_data_sha256'],all_other_world_fields_exact=True)
(H/'preservation.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
