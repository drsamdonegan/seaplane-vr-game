"""Verify retained production, prior art, unrelated work and launcher selections."""
from pathlib import Path
import json,hashlib,subprocess
H=Path(__file__).parent;P=H.with_name('coastal-boulders-v001');R=H.parents[3]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
b=read(P/'baseline.json');rows=read(P/'protected-before.json');mapfile='unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap'
for row in rows:
 expected=read(P/'production-manifest.json')['map_sha256'] if row['path']==mapfile else row['sha256']
 assert sha(R/row['path'])==expected,row['path']
for row in b['external_files']:assert sha(R/row['path'])==row['sha256'],row['path']
for name,digest in b['unrelated'].items():assert sha(R/name)==digest,name
for row in read(P/'launcher-selection.json')['selectors']:assert sha(Path(row['config']))==row['after_sha256'],row['config']
previous=read(R/'gates/mcp/aaa85-boulders-checkpoint/checkpoint-head-verified.json');exceptions={'.gitattributes','scripts/game/new_island_rock_patch_native.py','docs/goals/GAME-STATE.md','docs/goals/NEW-ISLAND-PROMPT.md'}
for name,digest in previous['files'].items():
 if name not in exceptions:assert sha(R/name)==digest,name
result=dict(result='CURRENT_PRODUCTION_PRESERVED',parent=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),pins=len(rows),prior_checkpoint_files=len(previous['files'])-len(exceptions),external=len(b['external_files']),unrelated=len(b['unrelated']),selectors=2,map_sha256=sha(R/mapfile),whole_goal_accepted=False)
(H/'preservation.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
