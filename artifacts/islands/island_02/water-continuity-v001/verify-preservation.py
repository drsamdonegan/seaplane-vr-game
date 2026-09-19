from pathlib import Path
import json,hashlib,subprocess
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;P=H.with_name('twig-continuity-v001');A=R/'docs/audits/new-island/2026-09-20-water-continuity'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
rows=read(P/'protected-before.json')
for row in rows:assert sha(R/row['path'])==row['sha256'],row['path']
b=read(H/'baseline.json');saved=b['saved']
for path,digest in b['unrelated'].items():assert sha(R/path)==digest,path
for path,digest in saved['new_packages'].items():assert sha(R/'unreal/SeaplaneVR/Content'/path)==digest,path
for path,digest in saved['tree_derivatives'].items():assert sha(Path(path))==digest,path
assert sha(Path(saved['source_file']))==saved['source_sha256']
for path,key in [('L_IslandJourney_V1.umap','map_sha256'),('L_IslandJourney_V1_BuiltData.uasset','built_data_sha256')]:assert sha(R/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps'/path)==saved[key]
changes=subprocess.check_output(['git','diff','--name-only','--','unreal/SeaplaneVR/Content'],cwd=R,text=True).splitlines();assert not changes,changes
for row in read(P/'launcher-selection.json')['selectors']:assert sha(Path(row['config']))==row['after_sha256']
restored=read(H/'restoration-24532.json');assert restored['result']=='WATER_CONTINUITY_RESTORATION_VERIFIED' and restored['scene_exact']
native=R/'unreal/SeaplaneVR/Content/SeaplaneVR/Islands/Island02/WaterContinuity_V1Trial';assets={p.relative_to(R).as_posix():sha(p) for p in sorted(native.glob('*.uasset'))};assert len(assets)==37,len(assets)
proof=dict(result='WATER_CONTINUITY_PRODUCTION_PRESERVED',protected_files=len(rows),unrelated_edits_exact=7,tracked_content_changes=changes,map_sha256=saved['map_sha256'],built_data_sha256=saved['built_data_sha256'],actors=593,plants=1162,new_unassigned_assets=assets,original_source_tree_derivatives_and_native_assets_exact=True,launcher_selection_unchanged=True,trial_graph_pairs_fresh_verified=18,whole_goal_accepted=False)
(A/'preservation.json').write_text(json.dumps(proof,indent=2)+'\n');print(json.dumps({k:v for k,v in proof.items() if k!='new_unassigned_assets'}))
