"""Focused asset/config preservation, plus full scene proof and tracked Content scope."""
from pathlib import Path
import json,hashlib,subprocess
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;P=H.with_name('beach-foot-v001');A=R/'docs/audits/new-island/2026-09-19-grass-coverage'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
rows=[r for r in read(P/'protected-before.json')['rows'] if any(k in r['path'] for k in ('Groundcover_V1','GroundDressing_V1Trial/M_CoveGrass','Config/','game_tunables.json','continuous_cliff_native.json','lagoon_flight_review.py','new_island_flight_review.py','summarize_new_island_flight.py','verify_eastern_cliff_native.py'))]
prior=read(P/'transition-v002/saved-manifest.json')
rows += [dict(path='unreal/SeaplaneVR/Content/'+p,sha256=d) for p,d in prior['new_packages'].items()]
rows += [dict(path=prior['source_file'],sha256=prior['source_sha256'])]
grass_prior=read(H.with_name('beach-grass-v001')/'saved-manifest.json')
rows += [dict(path='unreal/SeaplaneVR/Content/'+p,sha256=d) for p,d in grass_prior['new_packages'].items()]
rows += [dict(path=grass_prior['source_file'],sha256=grass_prior['source_sha256'])]
for row in rows:assert sha(R/row['path'])==row['sha256'],row['path']
changed=subprocess.check_output(['git','diff','--name-only','--','unreal/SeaplaneVR/Content'],cwd=R,text=True).splitlines()
assert changed==['unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap'],changed
saved=read(H/'saved-manifest.json');assert sha(R/changed[0])==saved['map_sha256']
assert sha(R/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData.uasset')==saved['built_data_sha256']
assert read(H/'scope-proof.json')['result']=='GRASS_COVERAGE_SCOPE_VERIFIED'
for row in read(R/'gates/mcp/aaa24-grass-coverage-package-1/unrelated-before.json'):assert sha(R/row['path'])==row['sha256'],row['path']
for row in read(H/'launcher-selection.json')['selectors']:
 assert sha(Path(row['config']))==row['after_sha256'];assert read(Path(row['config']))==dict(json.loads(row['before_text']),packaged_build=row['selected_package'])
proof=dict(result='GRASS_COVERAGE_PROTECTED_STATE_VERIFIED',asset_and_config_files_exact=len(rows),rows=rows,tracked_content_changes=changed,built_data_exact=True,unrelated_edits_exact=7,full_world_scope='scope-proof.json',scope='Focused original grass assets, previous beach contact assets/source, configuration and unrelated files; all enumerated world fields scoped separately. New assets are versioned beach material/alpha and four offline reflection assets. No broader hidden-property claim.')
(A/'preservation.json').write_text(json.dumps(proof,indent=2)+'\n');print(json.dumps({k:v for k,v in proof.items() if k!='rows'}))
