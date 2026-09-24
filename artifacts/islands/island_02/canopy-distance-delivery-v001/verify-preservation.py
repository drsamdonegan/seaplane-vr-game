"""Fresh affected-input audit linked to the immediately preceding full preservation audit."""
from pathlib import Path
import json,hashlib,subprocess
H=Path(__file__).parent;R=H.parents[3];T=H.with_name('canopy-distance-v001')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
b=read(H/'baseline.json');head=read(R/'gates/mcp/aaa137-canopy-distance-checkpoint/head-verified.json');assert head['head']==b['parent']==subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip();assert read(T/'preservation.json')['result']=='INTEGRATED_PRESERVATION_PASS';assert read(T/'post-preservation.json')['result']=='SCOPED_POST_PRESERVATION_PASS'
exclude={'.gitattributes','docs/goals/GAME-STATE.md','docs/goals/NEW-ISLAND-PROMPT.md','scripts/game/new_island_rock_patch_native.py'};checked={}
for p,d in head['files'].items():
 if p not in exclude:assert sha(R/p)==d,p;checked[p]=d
for p,d in b['unrelated'].items():assert sha(R/p)==d,p;checked[p]=d
for row in b['external_files']:assert sha(R/row['path'])==row['sha256'];checked[row['path']]=row['sha256']
for row in b['selectors']:assert sha(Path(row['config']))==row['after_sha256']
for p,d in b['saved']['packages'].items():assert sha(R/p)==d,p;checked[p]=d
for name,key in [('L_IslandJourney_V1.umap','map_sha256'),('L_IslandJourney_V1_BuiltData.uasset','built_data_sha256')]:
 p='unreal/SeaplaneVR/Content/SeaplaneVR/Maps/'+name;assert sha(R/p)==b['saved'][key];checked[p]=b['saved'][key]
assert sha(Path(b['saved']['source']['source']))==b['saved']['source']['sha256']
for row in read(T/'storage-offload.json')['files']:assert sha(R/'blender'/row['relative'])==row['sha256']
goal='docs/goals/NEW-ISLAND-AAA-GOAL.md';assert (R/goal).read_text(encoding='utf-8')==subprocess.check_output(['git','show','HEAD:'+goal]).decode('utf-8')
r=dict(result='INTEGRATED_PRESERVATION_PASS',files=checked,external=len(b['external_files']),unrelated=len(b['unrelated']),selectors=2,selected_new_package=False,selected_existing_package_preserved=True,map_sha256=b['saved']['map_sha256'],prior_full_audit=dict(path=str(T/'preservation.json'),sha256=sha(T/'preservation.json')),scope='Fresh immediately prior checkpoint payload hashes; current canonical map/BuiltData/materials/terrain/canopy; original source blend and all14offloaded source files; all19unrelated/31external files and2launchers. The prior broad historical audit is linked, not falsely claimed rehashed.',whole_goal_accepted=False);(H/'preservation.json').write_text(json.dumps(r,indent=2)+'\n',encoding='utf-8');(H/'preservation-prepromotion.json').write_text(json.dumps(r,indent=2)+'\n',encoding='utf-8');print(json.dumps(dict(result=r['result'],files=len(checked),scope=r['scope'])))
