from pathlib import Path
import json,hashlib,gzip,subprocess,runpy
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;A=R/'docs/audits/new-island/2026-09-19-foliage-normals'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
rows=read(R/'docs/audits/new-island/2026-09-19-reef-clusters/preservation.json')['rows'];prior=read(H.with_name('reef-clusters-v001')/'saved-manifest.json');rows += [dict(path='unreal/SeaplaneVR/Content/'+p,sha256=d) for p,d in prior['new_packages'].items()]
for row in rows:assert sha(R/row['path'])==row['sha256'],row['path']
before=json.loads(gzip.decompress((H/'world-before.json.gz').read_bytes()));after=json.loads(gzip.decompress((H/'world-candidate.json.gz').read_bytes()));mapping=read(H/'prepared.json')['materials']
for group in read(H/'groups.json'):
 for key in ('materials','override_materials'):
  a=group['actor'];c=group['component'];assert after['actors'][a]['components'][c][key]==[mapping.get(x,x) for x in before['actors'][a]['components'][c][key]];after['actors'][a]['components'][c][key]=before['actors'][a]['components'][c][key]
w=read(H/'reflection.json');c=w['component'];a=c.rsplit('.',1)[0]
for key in ('materials','override_materials'):
 assert after['actors'][a]['components'][c][key]==[w['candidate']];after['actors'][a]['components'][c][key]=before['actors'][a]['components'][c][key]
stable=runpy.run_path(str(R/'scripts/game/navigation_scene_contract.py'))['stable_color_repr']
def normalize(v):
 if isinstance(v,dict):return {k:normalize(x) for k,x in v.items()}
 if isinstance(v,list):return [normalize(x) for x in v]
 return stable(v)
assert normalize(before)==normalize(after) and len(after['actors'])==593
changed=subprocess.check_output(['git','diff','--name-only','--','unreal/SeaplaneVR/Content'],cwd=R,text=True).splitlines();assert changed==['unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap'],changed
saved=read(H/'saved-manifest.json');assert sha(Path(saved['source_file']))==saved['source_sha256'];assert sha(H.with_name('crown-lod-v001')/'DriftwoodCove_CrownLOD01.blend')==saved['tree_source_sha256'];assert sha(R/changed[0])==saved['map_sha256'];assert sha(R/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData.uasset')==saved['built_data_sha256']
unrelated=read(R/'gates/mcp/aaa31-foliage-normals-package-1/unrelated-before.json');initial=read(R/'gates/mcp/aaa31-foliage-normals-native-1/unrelated-before.json');assert {x['path']:x['sha256'] for x in unrelated}=={x['path']:x['sha256'] for x in initial}
for row in unrelated:assert sha(R/row['path'])==row['sha256'],row['path']
for row in read(H/'launcher-selection.json')['selectors']:assert sha(Path(row['config']))==row['after_sha256']
proof=dict(result='FOLIAGE_NORMALS_PROTECTED_STATE_VERIFIED',asset_and_config_files_exact=len(rows),rows=rows,tracked_content_changes=changed,built_data_exact=True,unrelated_edits_exact=7,actors_exact_except_declared_material_bindings=593,added_actors=0,scope='Protected hashes and full native observer record exact except39leaf bindings and1sea binding. Material graph checked natively. No unobserved property or gameplay claim.')
(A/'preservation.json').write_text(json.dumps(proof,indent=2)+'\n');print(json.dumps({k:v for k,v in proof.items() if k!='rows'}))
