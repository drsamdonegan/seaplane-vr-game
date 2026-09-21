"""Preserve all pinned prior art and unrelated work except the declared production promotion."""
from pathlib import Path
import json,hashlib
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
b=read(H/'baseline.json');promotion=read(H/'production-manifest.json');pins=read(H/'protected-before.json');mapfile='unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap'
rolled=read(H/'rollback-manifest.json') if (H/'rollback-manifest.json').exists() else None
assert sha(R/mapfile)==(rolled['map_sha256'] if rolled else promotion['map_sha256'])
assert sha(H/'JourneyBeforeCoastalEnvelope83.umap.rollback')==promotion['prior_map_sha256']
for row in pins:
 if row['path']==mapfile:
  assert row['sha256']==promotion['prior_map_sha256'];continue
 assert sha(R/row['path'])==row['sha256'],row['path']
for row in b['external_files']:assert sha(R/row['path'])==row['sha256'],row['path']
for p,digest in b['unrelated'].items():assert sha(R/p)==digest,p
r=dict(result='INTEGRATED_PRESERVATION_PASS',pins=len(pins),external=len(b['external_files']),unrelated=len(b['unrelated']),production_promotion=promotion,rollback=rolled,scope='All prior art pins except the explicitly promoted production map remain byte-exact; its previous bytes remain in rollback. Unrelated files are exact. Launcher selection is checked separately.',whole_goal_accepted=False)
(H/'preservation.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({k:v for k,v in r.items() if k!='production_promotion'}))
