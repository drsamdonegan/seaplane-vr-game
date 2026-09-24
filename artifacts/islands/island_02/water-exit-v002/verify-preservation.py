"""Read-only pins for a diagnostic-only checkpoint; no production asset writes."""
from pathlib import Path
import json,hashlib
H=Path(__file__).parent;R=H.parents[3]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
b=read(H/'baseline.json');pins=read(H/'protected-before.json');s=b['saved'];content=R/'unreal/SeaplaneVR/Content'
for row in pins+b['external_files']:
 p=Path(row['path']);p=p if p.is_absolute() else R/p
 assert sha(p)==row['sha256'],str(p)
for row in b['selectors']:assert sha(Path(row['config']))==row['after_sha256']
assert sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1.umap')==s['map_sha256']
assert sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData.uasset')==s['built_data_sha256']
v=read(H/'controls-verified.json');assert v['result']=='WATER_EXIT_CONTROLS_VERIFIED_UNASSIGNED'
for p,digest in v['packages'].items():assert sha(content/p)==digest,p
assert read(H/'ownership-released.json')['result']=='ALL_OWNERS_RELEASED'
r=dict(result='WATER_EXIT_DIAGNOSTIC_PRESERVATION_PASS',protected=len(pins),external=len(b['external_files']),selectors=len(b['selectors']),controls=v['controls'],trial_packages=len(v['packages']),map_sha256=s['map_sha256'],built_data_sha256=s['built_data_sha256'],original_world_exact=v['original_world_exact'],whole_goal_accepted=False)
(H/'preservation.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
