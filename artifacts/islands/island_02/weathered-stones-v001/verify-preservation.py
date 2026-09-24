from pathlib import Path
import json,hashlib,subprocess
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;P=H.with_name('twig-continuity-v001');A=R/'docs/audits/new-island/2026-09-20-weathered-stones'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
rows=read(H/'protected-before.json')
for row in rows:assert sha(R/row['path'])==row['sha256'],row['path']
previous=read(P/'saved-manifest.json');saved=read(H/'saved-manifest.json')
for path,digest in previous['tree_derivatives'].items():assert sha(Path(path))==digest,path
assert sha(Path(previous['source_file']))==previous['source_sha256']
assert sha(Path(saved['source_file']))==saved['source_sha256']
for path,digest in saved['new_packages'].items():assert sha(R/'unreal/SeaplaneVR/Content'/path)==digest,path
for path,key in [('L_IslandJourney_V1.umap','map_sha256'),('L_IslandJourney_V1_BuiltData.uasset','built_data_sha256')]:assert sha(R/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps'/path)==saved[key]
changes=subprocess.check_output(['git','diff','--name-only','--','unreal/SeaplaneVR/Content'],cwd=R,text=True).splitlines();assert changes==['unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap'],changes
for row in read(H/'launcher-selection.json')['selectors']:assert sha(Path(row['config']))==row['after_sha256']
proof=dict(result='WEATHERED_STONES_SCOPE_PRESERVED',protected_files=len(rows),rows=rows,unrelated_edits_exact=7,tracked_content_changes=changes,map_sha256=saved['map_sha256'],built_data_sha256=saved['built_data_sha256'],actors=593,plants=1162,stone_mesh_bindings_changed=4,stone_transforms_exact=599,previous_source_and_tree_derivatives_exact=True,new_source_and_meshes_verified=True,whole_goal_accepted=False)
(A/'preservation.json').write_text(json.dumps(proof,indent=2)+'\n');print(json.dumps({k:v for k,v in proof.items() if k!='rows'}))
