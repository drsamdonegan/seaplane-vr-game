"""Select the reviewed beach composition package in both existing launchers."""
from pathlib import Path
import json,hashlib,os
H=Path(__file__).parent;R=H.parents[3]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert read(H/'runtime-verification.json')['result']=='PACKAGED_SCENERY_CAPTURED'
review=read(H/'visual-review.json');assert not review['packaged_review_pending'] and len(review['packaged_views_reviewed'])==6
for row in review['packaged_views_reviewed']:assert sha(H/row['file'])==row['sha256']
assert read(H/'cook-verification.json')['result']=='CURRENT_SCENERY_COOKED'
bp=R/'gates/journey-package/build-beach-stone-composition-2/package.json';package=read(bp);assert package['result']=='PASS'
for row in [package['build_process'],package['cook_response'],package['staged_inventory']]:assert sha(Path(row['path']))==row['sha256']
saved=read(H/'saved-manifest.json');assert sha(R/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap')==saved['map_sha256']
for path,digest in read(H/'protected-current.json').items():assert sha(R/path)==digest,path
assert sha(R/'scripts/game/new_island_rock_patch_native.py')==read(H/'before.json')['dispatcher_sha256']
rows=[]
for folder in ['seaplane-vr-game','seaplane-vr-playtest']:
 path=Path('C:/Users/User/Desktop')/folder/'tools/psvr2/.local/machine.json';before=read(path);assert 'home-bank-plants-1' in before['packaged_build']
 rows.append(dict(file=str(path),before=before,after=dict(before,packaged_build=package['archive'])))
for row in rows:
 path=Path(row['file']);tmp=path.with_suffix('.json.aaa221.tmp');assert not tmp.exists();tmp.write_text(json.dumps(row['after'],indent=2)+'\n',encoding='utf-8');os.replace(tmp,path);row['sha256']=sha(path)
(H/'delivery.json').write_text(json.dumps(dict(result='BEACH_STONE_BUILD_SELECTED',archive=package['archive'],package_sha256=sha(bp),selectors=rows,map_sha256=saved['map_sha256'],home_bank_candidate_rejected=True,audio_retained=True,whole_goal_accepted=False),indent=2),encoding='utf-8')
print(package['archive'])
