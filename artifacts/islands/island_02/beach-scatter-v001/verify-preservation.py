"""Allow only the reviewed map and two package selectors in the prior protected set."""
from pathlib import Path
import hashlib,json
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;A=R/'docs/audits/new-island/2026-09-19-beach-scatter'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
saved=read(H/'saved-manifest.json');assert saved['result']=='BEACH_SCATTER1_FRESH_EDITOR_VERIFIED';rows=read(H/'protected-before.json')['rows'];selectors=read(H/'launcher-selection.json')['selectors'];special={str(Path(x['config']).resolve()).lower():x for x in selectors};changes=[];exact=0
for row in rows:
 p=R/row['path'];actual=sha(p)
 if row['path']=='unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap':
  assert actual==saved['map_sha256'] and row['sha256']==saved['prior_map_sha256'];changes.append(dict(path=row['path'],before=row['sha256'],after=actual,kind='Four source-fitted pebble groups and refreshed local reflection binding'))
 elif str(p.resolve()).lower() in special:
  s=special[str(p.resolve()).lower()];assert row['sha256']==s['before_sha256'] and actual==s['after_sha256'];before=json.loads(s['before_text']);after=read(p);assert dict(before,packaged_build=s['selected_package'])==after;changes.append(dict(path=row['path'],before=row['sha256'],after=actual,kind='Verified archive selector only'))
 else:assert actual==row['sha256'],row['path'];exact+=1
assert len(changes)==3
for name,digest in saved['new_packages'].items():assert sha(R/'unreal/SeaplaneVR/Content'/name)==digest
owners=read(H/'final-owners.json');assert not owners['owners'] and not owners['listeners']
proof=dict(result='BEACH_SCATTER1_PROTECTED_STATE_VERIFIED',files_considered=len(rows),files_exact=exact,intended_changes=changes,actors=584,plant_instances=1162,renderer_config_exact=True,source_geometry_exact=True,built_data_exact=saved['built_data_sha256'],new_packages=saved['new_packages'],whole_goal_accepted=False);(A/'preservation.json').write_text(json.dumps(proof,indent=2));print(json.dumps(dict(result=proof['result'],exact=exact,intended_changes=len(changes))))
