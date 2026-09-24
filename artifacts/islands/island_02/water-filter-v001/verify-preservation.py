"""Compare protected hashes and the complete observed world after save/reopen/package."""
from pathlib import Path
import json,hashlib,gzip,subprocess,runpy
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;A=R/'docs/audits/new-island/2026-09-19-crest-waves'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
rows=read(R/'docs/audits/new-island/2026-09-19-reef-shelf/preservation.json')['rows']
prior=read(H.with_name('reef-shelf-v001')/'saved-manifest.json')
rows += [dict(path='unreal/SeaplaneVR/Content/'+p,sha256=d) for p,d in prior['new_packages'].items()]
rows.append(dict(path='artifacts/islands/island_02/reef-shelf-v001/DriftwoodCove_ReefShelf01.blend',sha256=prior['source_sha256']))
for row in rows:assert sha(R/row['path'])==row['sha256'],row['path']
before=json.loads(gzip.decompress((H/'world-before.json.gz').read_bytes()));after=json.loads(gzip.decompress((H/'world-candidate.json.gz').read_bytes()));assert len(before['actors'])==len(after['actors'])==593
sea='/Game/SeaplaneVR/Maps/L_IslandJourney_V1.L_IslandJourney_V1:PersistentLevel.StaticMeshActor_146';component=sea+'.StaticMeshComponent0';candidate=read(H/'CrestWaves-prepared.json')['material']
for field in ('materials','override_materials'):
 assert after['actors'][sea]['components'][component][field]==[candidate]
 after['actors'][sea]['components'][component][field]=before['actors'][sea]['components'][component][field]
stable_color=runpy.run_path(str(R/'scripts/game/navigation_scene_contract.py'))['stable_color_repr']
def normalize(v):
 if isinstance(v,dict):return {k:normalize(x) for k,x in v.items()}
 if isinstance(v,list):return [normalize(x) for x in v]
 return stable_color(v)
assert normalize(before)==normalize(after)
changed=subprocess.check_output(['git','diff','--name-only','--','unreal/SeaplaneVR/Content'],cwd=R,text=True).splitlines();assert changed==['unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap'],changed
saved=read(H/'saved-manifest.json');assert sha(R/changed[0])==saved['map_sha256'];assert sha(R/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData.uasset')==saved['built_data_sha256']
for row in read(R/'gates/mcp/aaa27-crest-waves-package-2/unrelated-before.json'):assert sha(R/row['path'])==row['sha256'],row['path']
for row in read(H/'launcher-selection.json')['selectors']:
 assert sha(Path(row['config']))==row['after_sha256'];assert read(Path(row['config']))==dict(json.loads(row['before_text']),packaged_build=row['selected_package'])
proof=dict(result='CREST_WAVES_PROTECTED_STATE_VERIFIED',asset_and_config_files_exact=len(rows),rows=rows,tracked_content_changes=changed,built_data_exact=True,unrelated_edits_exact=7,actors_exact_except_one_material_binding=593,added_actors=0,scope='Protected file hashes and full native observer record exact except the one sea material. Graph and instance values checked by native scope-proof. Not an assertion about every unobserved engine property.')
(A/'preservation.json').write_text(json.dumps(proof,indent=2)+'\n');print(json.dumps({k:v for k,v in proof.items() if k!='rows'}))
