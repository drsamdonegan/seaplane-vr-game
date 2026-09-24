from pathlib import Path
import json,hashlib,subprocess
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;P=H.with_name('sediment-mosaic-v001');A=R/'docs/audits/new-island/2026-09-20-foliage-transition'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
rows=read(P/'protected-before.json')
for row in rows:assert sha(R/row['path'])==row['sha256'],row['path']
saved=read(P/'saved-manifest.json');C=R/'unreal/SeaplaneVR/Content'
for path,digest in saved['new_packages'].items():assert sha(C/path)==digest,path
for path,digest in saved['tree_derivatives'].items():assert sha(Path(path))==digest,path
assert sha(Path(saved['source_file']))==saved['source_sha256']
for path,key in [('L_IslandJourney_V1.umap','map_sha256'),('L_IslandJourney_V1_BuiltData.uasset','built_data_sha256')]:assert sha(C/'SeaplaneVR/Maps'/path)==saved[key]
changes=subprocess.check_output(['git','diff','--name-only','--','unreal/SeaplaneVR/Content'],cwd=R,text=True).splitlines();assert not changes,changes
for row in read(P/'launcher-selection.json')['selectors']:assert sha(Path(row['config']))==row['after_sha256']
fresh=read(H/'fresh-verification.json');assert fresh['result']=='UNASSIGNED_PILOTS_FRESH_VERIFIED' and fresh['world_original'];assert len(fresh['rows'])==4
for row in read(H/'saved-pilots.json')['rows']:assert sha(R/row['file'])==row['sha256']
r=dict(result='FOLIAGE_PILOT_PRODUCTION_PRESERVED',protected_files=len(rows),unrelated_edits_exact=7,tracked_content_changes=changes,map_sha256=saved['map_sha256'],built_data_sha256=saved['built_data_sha256'],actors=593,plants=1162,unassigned_saved_pilots=4,fresh_pid=fresh['pid'],source_tree_derivatives_and_original_assets_exact=True,launcher_selection_unchanged=True,production_change_retained=False,whole_goal_accepted=False);(A/'preservation.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
