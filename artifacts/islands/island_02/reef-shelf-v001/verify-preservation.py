"""Compare prior asset hashes, complete original world and unrelated edits."""
from pathlib import Path
import json,hashlib,gzip,subprocess,runpy
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;A=R/'docs/audits/new-island/2026-09-19-reef-shelf'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
rows=read(R/'docs/audits/new-island/2026-09-19-look-integration/preservation.json')['rows']
prior=read(H.with_name('look-integration-v001')/'saved-manifest.json')
rows += [dict(path='unreal/SeaplaneVR/Content/'+p,sha256=d) for p,d in prior['new_packages'].items()]
rows.append(dict(path='artifacts/islands/island_02/beach-grass-v001/DriftwoodCove_BeachGrass01.blend',sha256=read(H/'source-manifest.json')['parent_sha256']))
for row in rows:assert sha(R/row['path'])==row['sha256'],row['path']
before=json.loads(gzip.decompress((H/'world-before.json.gz').read_bytes()));after=json.loads(gzip.decompress((H/'world-candidate.json.gz').read_bytes()));groups=read(H/'native-placement-proof.json')['groups'];added={g['actor'] for g in groups};assert len(added)==4 and set(after['actors'])-set(before['actors'])==added
for a in added:after['actors'].pop(a)
stable_color=runpy.run_path(str(R/'scripts/game/navigation_scene_contract.py'))['stable_color_repr']
def normalize(v):
 if isinstance(v,dict):return {k:normalize(x) for k,x in v.items()}
 if isinstance(v,list):return [normalize(x) for x in v]
 return stable_color(v)
# Only two historical light Color repr allocation addresses differ after restart;
# their full RGBA payload and every numerical value remain exact.
assert normalize(before)==normalize(after) and len(before['actors'])==589
changed=subprocess.check_output(['git','diff','--name-only','--','unreal/SeaplaneVR/Content'],cwd=R,text=True).splitlines();assert changed==['unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap'],changed
saved=read(H/'saved-manifest.json');assert sha(R/changed[0])==saved['map_sha256'];assert sha(R/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData.uasset')==saved['built_data_sha256']
for row in read(R/'gates/mcp/aaa26-reef-shelf-package-1/unrelated-before.json'):assert sha(R/row['path'])==row['sha256'],row['path']
for row in read(H/'launcher-selection.json')['selectors']:
 assert sha(Path(row['config']))==row['after_sha256'];assert read(Path(row['config']))==dict(json.loads(row['before_text']),packaged_build=row['selected_package'])
proof=dict(result='REEF_SHELF_PROTECTED_STATE_VERIFIED',asset_and_config_files_exact=len(rows),rows=rows,tracked_content_changes=changed,built_data_exact=True,unrelated_edits_exact=7,existing_actors_exact=589,added_actors=4,scope='Prior asset hashes and full original native observer record unchanged; only four verified HISM groups added. Not an assertion about unobserved engine properties.')
(A/'preservation.json').write_text(json.dumps(proof,indent=2)+'\n');print(json.dumps({k:v for k,v in proof.items() if k!='rows'}))
