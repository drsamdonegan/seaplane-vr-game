"""Focused asset/config preservation and complete observed world scope."""
from pathlib import Path
import json,hashlib,subprocess
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;A=R/'docs/audits/new-island/2026-09-19-look-integration'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
rows=read(R/'docs/audits/new-island/2026-09-19-grass-coverage/preservation.json')['rows']
prior=read(H.with_name('grass-coverage-v001')/'saved-manifest.json')
rows += [dict(path='unreal/SeaplaneVR/Content/'+p,sha256=d) for p,d in prior['new_packages'].items()]
for row in rows:assert sha(R/row['path'])==row['sha256'],row['path']
changed=subprocess.check_output(['git','diff','--name-only','--','unreal/SeaplaneVR/Content'],cwd=R,text=True).splitlines()
assert changed==['unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap'],changed
saved=read(H/'saved-manifest.json');assert sha(R/changed[0])==saved['map_sha256'];assert sha(R/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData.uasset')==saved['built_data_sha256']
assert read(H/'scope-proof.json')['result']=='LOOK_INTEGRATION_SCOPE_VERIFIED'
for row in read(R/'gates/mcp/aaa25-look-integration-package-1/unrelated-before.json'):assert sha(R/row['path'])==row['sha256'],row['path']
for row in read(H/'launcher-selection.json')['selectors']:
 assert sha(Path(row['config']))==row['after_sha256'];assert read(Path(row['config']))==dict(json.loads(row['before_text']),packaged_build=row['selected_package'])
proof=dict(result='LOOK_INTEGRATION_PROTECTED_STATE_VERIFIED',asset_and_config_files_exact=len(rows),rows=rows,tracked_content_changes=changed,built_data_exact=True,unrelated_edits_exact=7,full_world_scope='scope-proof.json',scope='Focused prior shoreline/grass sources and native assets, shared configuration and unrelated edits. Full observed589-actor world, original leaf graphs and water parameters scoped separately. No broader hidden-property claim.')
(A/'preservation.json').write_text(json.dumps(proof,indent=2)+'\n');print(json.dumps({k:v for k,v in proof.items() if k!='rows'}))
